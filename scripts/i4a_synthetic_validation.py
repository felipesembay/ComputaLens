"""I4a local integration OUTSIDE the automated suite: real FFmpeg/FFprobe on synthetic CPU videos only.

Generates generic test-pattern videos (lavfi testsrc2, libx264 on CPU) inside an isolated temporary directory,
derives empty/truncated/corrupted/unreadable/gapped copies, runs ``analyze_video`` on each and checks the
expected verdicts. No screen capture, GPU, NVENC, private recording, session data or network is used; the
temporary directory is removed at the end. Synthetic CPU video does not demonstrate capture or NVENC quality.

Usage (repository root): PYTHONPATH=src neuropilot/bin/python scripts/i4a_synthetic_validation.py
"""

import hashlib
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from neuropilot_local.errors import NeuroPilotError, ValidationError
from neuropilot_local.quality import MIB, Expectations, QualityDeps, analyze_video, compare_previous, limited_run

FULL_HD = Expectations(codec="h264", width=1920, height=1080, fps=60, duration_seconds=10.0)


def ffmpeg(*args: str) -> None:
    executable = shutil.which("ffmpeg")
    if executable is None:
        raise SystemExit("ffmpeg não encontrado; nenhuma instalação é feita por este script.")
    subprocess.run([executable, "-nostdin", "-hide_banner", "-v", "error", *args], check=True, timeout=600)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    results: list[tuple[str, bool, str]] = []
    notes: list[tuple[str, str]] = []  # Informational records: never counted as passed checks.
    with tempfile.TemporaryDirectory(prefix="neuropilot-i4a-") as raw:
        work = Path(raw)
        ok = work / "ok.mkv"
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=60", "-t", "10", "-an", "-c:v", "libx264",
               "-preset", "veryfast", "-bf", "2", "-pix_fmt", "yuv420p", "-f", "matroska", str(ok))
        gap = work / "gap.mkv"
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=60", "-t", "10", "-an",
               "-vf", "settb=1/1000,setpts='N*1000/60',select='not(between(n,120,131))'",
               "-fps_mode", "passthrough", "-enc_time_base", "1/1000", "-c:v", "libx264", "-preset", "veryfast",
               "-pix_fmt", "yuv420p", "-f", "matroska", str(gap))
        jitter = work / "jitter.mkv"
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=60", "-t", "10", "-an",
               "-vf", "settb=1/1000,setpts='N*1000/60+if(eq(mod(N,7),3),5,0)'", "-fps_mode", "passthrough",
               "-enc_time_base", "1/1000", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
               "-f", "matroska", str(jitter))
        payload = ok.read_bytes()
        (work / "empty.mkv").write_bytes(b"")
        (work / "truncated.mkv").write_bytes(payload[: len(payload) * 4 // 10])
        corrupted = bytearray(payload)
        for offset in range(len(payload) * 4 // 10, len(payload) * 6 // 10, 997):
            corrupted[offset] ^= 0xFF
        (work / "corrupted.mkv").write_bytes(bytes(corrupted))
        (work / "garbage.mkv").write_bytes(hashlib.sha256(b"seed").digest() * 4096)

        def run(name: str, expectations: Expectations = FULL_HD) -> dict:
            path = work / name
            before = sha(path)
            started = time.monotonic()
            report = analyze_video(path, expectations)
            elapsed = time.monotonic() - started
            preserved = sha(path) == before
            results.append((f"{name}: origem preservada (SHA-256 antes == depois)", preserved, before[:16]))
            report["_elapsed"] = elapsed
            return report

        def check(label: str, condition: bool, detail: object) -> None:
            results.append((label, bool(condition), str(detail)))

        def info(label: str, detail: object) -> None:
            notes.append((label, str(detail)))

        def verdicts(report: dict) -> dict:
            return {name: c["status"] for name, c in report["analysis"]["checks"].items()}

        first = run("ok.mkv")
        a = first["analysis"]
        check("íntegro: integridade/completude/conformidade passed", verdicts(first) == {
            "integrity": "passed", "completeness": "passed", "conformance": "passed"}, verdicts(first))
        check("íntegro: 600 quadros decodificados", a["decode"]["frames"] == 600, a["decode"]["frames"])
        check("íntegro: pacotes reportados separadamente (DTS ausente no MKV é informativo)",
              a["packets"]["count"] == 600, (a["packets"]["count"], a["packets"]["dts_missing"]))
        check("íntegro: sem intervalos > 100 ms e sem posições nominais vazias",
              a["temporal"]["intervals_over_100ms"] == 0 and a["temporal"]["nominal_slots_without_frame"] == 0,
              a["temporal"]["intervals_ms"])
        info("tempo de uma análise do vídeo íntegro (observação única, não é medição de desempenho)",
             f"{first['_elapsed']:.2f} s para 10 s de vídeo 1080p60 sintético")
        second = run("ok.mkv")
        repro = compare_previous(second, first)
        check("reprodutibilidade: mesmo digest em análise repetida",
              second["analysis_digest"] == first["analysis_digest"] and repro["status"] == "passed",
              repro["status"])

        empty = run("empty.mkv")
        check("vazio: integridade e completude failed",
              verdicts(empty)["integrity"] == "failed" and verdicts(empty)["completeness"] == "failed", verdicts(empty))
        truncated = run("truncated.mkv")
        t = truncated["analysis"]
        check("truncado: integridade failed (mensagens do decodificador)",
              verdicts(truncated)["integrity"] == "failed", t["decode"]["messages"])
        check("truncado: completude failed (apresentação termina antes da duração declarada)",
              verdicts(truncated)["completeness"] == "failed", t["checks"]["completeness"]["reasons"])
        corrupt = run("corrupted.mkv")
        c = corrupt["analysis"]
        check("corrompido: integridade failed apesar de código de saída 0",
              verdicts(corrupt)["integrity"] == "failed" and c["decode"]["returncode"] == 0,
              (c["decode"]["returncode"], c["decode"]["frames"], c["decode"]["messages"]["count"]))
        garbage = run("garbage.mkv")
        check("ilegível: integridade failed e decodificação não executada",
              verdicts(garbage)["integrity"] == "failed" and garbage["analysis"]["decode"]["status"] == "not_run",
              garbage["analysis"]["container"]["unavailable_reason"])
        mismatch = run("ok.mkv", Expectations(codec="hevc", width=1280, height=720, fps=60, duration_seconds=600.0))
        check("conformidade divergente: failed com itens codec/resolução/duração",
              {k: v["status"] for k, v in mismatch["analysis"]["checks"]["conformance"]["items"].items()}
              == {"codec": "failed", "resolution": "failed", "duration": "failed"},
              mismatch["analysis"]["checks"]["conformance"]["reasons"])
        gapped = run("gap.mkv", Expectations(codec="h264", width=1920, height=1080, fps=60))
        g = gapped["analysis"]["temporal"]
        check("lacuna de timestamps: 1 intervalo > 100 ms e 12 posições nominais sem quadro",
              g["intervals_over_100ms"] == 1 and g["nominal_slots_without_frame"] == 12, (g["intervals_ms"]["max"],
                                                                                            g["histogram"]))
        check("lacuna de timestamps: integridade continua passed (lacuna é descrita, não classificada)",
              verdicts(gapped)["integrity"] == "passed", verdicts(gapped))
        jit = run("jitter.mkv", Expectations(codec="h264", width=1920, height=1080, fps=60))
        stats = jit["analysis"]["temporal"]["intervals_ms"]
        check("base de tempo do demuxer preservada (jitter de 5 ms visível em ms)",
              jit["analysis"]["decode"]["time_base"] == "1/1000" and stats["min"] < 16 and stats["max"] > 17,
              (jit["analysis"]["decode"]["time_base"], stats["min"], stats["max"]))
        # ---- I4a.1 hardening cases with the real tools
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=60", "-t", "4", "-an", "-c:v", "libx264",
               "-pix_fmt", "yuv420p", "-f", "mpegts", str(work / "ok.ts"))
        ts = (work / "ok.ts").read_bytes()
        (work / "cut.ts").write_bytes(ts[: len(ts) // 2])
        small = Expectations(codec="h264", width=320, height=180, fps=60)
        whole_ts = run("ok.ts", small)
        check("I4A-02 TS íntegro: completude inconclusive (duração estimada, sem cabeçalho)",
              verdicts(whole_ts)["completeness"] == "inconclusive"
              and whole_ts["analysis"]["container"]["duration_source"] == "estimated", verdicts(whole_ts))
        cut_ts = run("cut.ts", small)
        check("I4A-02 TS truncado: completude nunca passed; integridade failed pelas mensagens",
              verdicts(cut_ts)["completeness"] == "inconclusive" and verdicts(cut_ts)["integrity"] == "failed",
              verdicts(cut_ts))
        reports = work / "ffreport"
        reports.mkdir()
        previous_cwd, previous_env = Path.cwd(), os.environ.get("FFREPORT")
        os.environ["FFREPORT"] = f"file={reports}/report-%p.log"
        os.chdir(reports)
        try:
            run("ok.ts", small)
        finally:
            os.chdir(previous_cwd)
            if previous_env is None:
                os.environ.pop("FFREPORT")
            else:
                os.environ["FFREPORT"] = previous_env
        created = sorted(p.name for p in reports.iterdir())
        check("I4A-03 FFREPORT do ambiente não cria arquivos de relatório", created == [], created)
        reports.rmdir()
        stalled = analyze_video(work / "ok.mkv", FULL_HD,
                                deps=QualityDeps(decode_timeout_base=0.05, decode_timeout_factor=0.0))
        check("I4A-03/04 timeout real da decodificação: integridade inconclusive, nunca failed",
              stalled["analysis"]["decode"]["status"] == "timeout"
              and verdicts(stalled)["integrity"] == "inconclusive", stalled["execution"]["phases"][2])
        link = work / "link.mkv"
        link.symlink_to(work / "ok.mkv")
        try:
            analyze_video(link, FULL_HD)
            refused = False
        except NeuroPilotError:
            refused = True
        link.unlink()
        check("I4A-05 origem por link simbólico recusada", refused, refused)
        try:
            Expectations(fps=0)
            rejected = False
        except ValidationError:
            rejected = True
        check("I4A-06 expectativa inválida (fps=0) recusada antes de qualquer ferramenta", rejected, rejected)
        flood = limited_run([shutil.which("ffmpeg") or "ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
                             "testsrc2=size=640x360:rate=30", "-t", "5", "-f", "rawvideo", "-"], timeout=60,
                            memory_bytes=4096 * MIB, output_bytes=1 * MIB, stderr_bytes=4096)
        check("I4A-03 limite de saída efetivo (processo encerrado por SIGXFSZ em 1 MiB)",
              flood.returncode == -signal.SIGXFSZ and len(flood.stdout) <= MIB, (flood.returncode, len(flood.stdout)))
        try:
            analyze_video(work / "ok.mkv", FULL_HD, deps=QualityDeps(memory_bytes=256 * MIB))
            starved = "relatório produzido"
        except NeuroPilotError as exc:
            starved = f"recusada: {exc}"
        check("I4A-03/04 limite de memória efetivo: ferramenta sem memória não gera veredito sobre o arquivo",
              starved.startswith("recusada"), starved)
        leftovers = sorted(p.name for p in work.iterdir())
        check("nenhum arquivo extra criado pela análise", leftovers == sorted(
            ["ok.mkv", "gap.mkv", "jitter.mkv", "empty.mkv", "truncated.mkv", "corrupted.mkv", "garbage.mkv",
             "ok.ts", "cut.ts"]), leftovers)
    failures = [r for r in results if not r[1]]
    for label, passed, detail in results:
        print(f"{'OK   ' if passed else 'FALHA'} {label} — {detail}")
    for label, detail in notes:
        print(f"INFO  {label} — {detail}")
    print(f"\n{len(results) - len(failures)}/{len(results)} verificações efetivas aprovadas; "
          f"{len(notes)} registro(s) informativo(s) não contabilizado(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
