# NeuroPilot — Sugestões de Correção do Code Review Independente (I1)

- **Status da revisão:** `APPROVED WITH MINOR CHANGES`
- **Data:** 2026-12-09
- **Referência:** Revisão independente do incremento I1 (`src/neuropilot_local/`, `configs/i1.example.json`, `tests/`, `pytest.ini`, `.gitignore`).
- **Objetivo deste documento:** Orientar correções pontuais pelo Codex dentro do escopo exclusivo de I1, antes de avançar para I2.

## Regras e escopo para aplicação das correções

- Manter estritamente o escopo aprovado de I1 (`src/neuropilot_local/`, `tests/` e documentação correspondente).
- **Não** iniciar I2, **não** instalar dependências, **não** executar capturas, **não** acessar dispositivos/rede, **não** alterar configurações do sistema operacional e **não** criar commits sem autorização explícita.
- Preservar `requirements.txt`, `.gitignore`, `tests/output/test_nvenc.mp4` e os diretórios vazios `src/controller/` e `src/dataset/`.
- Todas as 86 verificações atuais devem continuar passando após os ajustes, acrescidas dos novos testes de regressão.

---

## Correções recomendadas antes de I2 (MEDIUM)

### M-01 — `SessionStorage.write_manifest()` não deve criar manifesto em diretório órfão/inválido nem vazar caminho `.tmp` para sessão inexistente

- **Arquivos/linhas:** `src/neuropilot_local/storage.py` (linhas 60–83).
- **Problema comprovado:**
  - `create()` chama `self.write_manifest(data)` (linha 70) após `session_dir.mkdir(mode=0o700, exist_ok=False)`. Por isso, `write_manifest()` protege `self.read()` com `if target.exists():` (linha 80).
  - Se um diretório `<root>/<uuid>/` já existir sem `manifest.json` (por exemplo, órfão de uma falha anterior em `create()`), `catalog()` o marca como `invalid`, mas chamar `write_manifest()` ignora `self.read()` e grava `manifest.json`, convertendo o diretório órfão em `valid`.
  - Se `session_dir` não existir, `write_manifest()` levanta `FileNotFoundError` referenciando o temporário interno (`.manifest-<rand>.tmp`) em vez de `ValidationError`.
- **Correção solicitada:**
  1. Extrair um helper privado (ex.: `_persist_manifest(self, session_dir: Path, data: dict[str, Any]) -> None`) usado por `create()` após `session_dir.mkdir(mode=0o700, exist_ok=False)`.
  2. Em `write_manifest(self, value: dict[str, Any]) -> None`, exigir que `session_dir` seja um diretório existente e chamar `self.read(data["session_id"])` incondicionalmente (sem `if target.exists():`) antes de gravar via `atomic_write_json(target, data)`.
  3. Garantir que `write_manifest()` falhe com `ValidationError` tanto para sessão inexistente quanto para diretório órfão sem `manifest.json` ou com `manifest.json` inválido/desconhecido.

### M-02 — Rejeitar `sessions_root` não canônico em manifestos validados

- **Arquivos/linhas:** `src/neuropilot_local/manifest.py` (linhas 65–71) e `src/neuropilot_local/storage.py` (linhas 51–52).
- **Problema comprovado:**
  - `validate_manifest()` chama `validate_config(configuration, base_dir=Path("/"))` na linha 71 e descarta o objeto `Configuration` normalizado.
  - `storage.py:51` compara `Path(data["configuration"]["sessions_root"]) != self.root`, que considera equivalentes caminhos não canônicos como `"/tmp/sessions/."`, `"/tmp/sessions/"` ou `"/tmp//sessions"`.
  - Assim, `validate_manifest()` aceita caminhos com `..` (ex.: `"/tmp/sessions/fake/.."`) e `SessionStorage.read()`/`write_manifest()` aceitam e persistem `sessions_root` não normalizado (ex.: `"/tmp/sessions/."`).
- **Correção solicitada:**
  1. Em `validate_manifest()`, validar que `configuration["sessions_root"] == os.path.abspath(configuration["sessions_root"])` (rejeitando `.`, `..`, barras duplicadas e barra final não raiz com `ValidationError`).
  2. Em `storage.py:51`, comparar também `data["configuration"]["sessions_root"] != str(self.root)`.

### M-03 — Evitar `UnicodeEncodeError` não tratado na CLI `list` com nomes de diretório não-UTF-8

- **Arquivos/linhas:** `src/neuropilot_local/cli.py` (linhas 43–47) e `src/neuropilot_local/storage.py` (linhas 99–110).
- **Problema comprovado:**
  - No Linux, um subdiretório dentro de `sessions_root` com bytes inválidos em UTF-8 (ex.: `b"\xffbad"`) é decodificado via `surrogateescape` (`\udcffbad`).
  - `catalog()` grava `path.name` diretamente no campo `session_id` da entrada `invalid`. Na CLI (`cli.py:43`), `print(json.dumps(result, ensure_ascii=False, ...))` falha com `UnicodeEncodeError` não capturado (traceback em `stderr`), impedindo listar as sessões válidas do mesmo catálogo.
- **Correção solicitada:**
  1. Em `catalog()`, sanitizar nomes contendo surrogates ao construir entradas `invalid` (por exemplo, `path.name.encode("utf-8", errors="surrogateescape").decode("utf-8", errors="replace")`, ou representação determinística segura em UTF-8) para que o resultado seja sempre serializável em UTF-8 sem falhar.
  2. Garantir que a CLI `list` retorne código `0` e inclua tanto as sessões válidas quanto a entrada inválida diagnosticada.

### M-04 — Rejeitar `--root ""` (e caminhos vazios ou com byte nulo) na CLI e em `paths.py`

- **Arquivos/linhas:** `src/neuropilot_local/cli.py` (linhas 22–27) e `src/neuropilot_local/paths.py` (linhas 8–19).
- **Problema comprovado:**
  - `argparse` com `type=Path` converte `""` em `Path(".")`. Assim, `list --root ""` (ex.: variável de shell vazia) varre silenciosamente o diretório de trabalho atual (`CWD`) e retorna código `0`, contradizendo a rejeição de `sessions_root: ""` na configuração JSON.
  - Em chamadas programáticas, `Path("foo\x00bar").is_symlink()` e `.exists()` silenciam `ValueError` no Python 3.12, fazendo `catalog()` retornar `[]` com código `0`.
- **Correção solicitada:**
  1. Na CLI, validar `--config` e `--root` contra string vazia, somente espaços ou presença de `"\x00"` (levantando `ValidationError` tratada com código `1`, ou erro de argumento consistente com a política da CLI).
  2. Em `paths.py` (`reject_symlinks()` / `validate_root()`), rejeitar explicitamente `"\x00" in str(path)` com `ValidationError` antes de consultar `is_symlink()`/`exists()`.

### M-05 — Ampliar cobertura de testes para `configs/i1.example.json`, `--root` relativo e casos de borda

- **Arquivos:** `tests/test_config.py`, `tests/test_storage.py`, `tests/test_cli.py`.
- **Lacunas comprovadas:**
  - Nenhum teste atual valida `configs/i1.example.json`.
  - Nenhum teste em `test_cli.py` exercita `--root` relativo resolvido a partir do diretório de execução (`CWD`), comportamento documentado no `README.md`.
- **Testes a adicionar:**
  1. Validação de `configs/i1.example.json` via `load_config` (verificando `global_region`, orçamento e ausência de criação de diretórios).
  2. Teste de CLI (`list` e `show`) usando `--root` relativo com `monkeypatch.chdir(tmp_path)`.
  3. Regressões para `M-01` (`write_manifest` em diretório órfão sem `manifest.json`, em diretório inexistente e sobre `manifest.json` corrompido `{`).
  4. Regressões para `M-02` (`sessions_root` com `/.`, `//` e `..` em `validate_manifest`, `read` e `write_manifest`).
  5. Regressão para `M-03` (diretório com nome não-UTF-8 `b"\xffbad"` em `sessions_root` junto de sessão válida, verificando saída JSON UTF-8 válida e código `0` na CLI `list`).
  6. Regressão para `M-04` (`--root ""`, `--root "   "`, `--config ""` e caminho com `"\x00"`).
  7. Limites adicionais de validação: `video.cq` em `-1`, `0`, `51`; `video.preset` em `"p0"`, `"p1"`, `"p7"`; `region.height` ímpar; `video.duration_seconds` com `False`, `True`, `0`, `-inf`, `1e400` em JSON e `10**400`; roundtrip com `global_region` válido e `global_region` com tipos inválidos (`float`/`bool`); UUID v4 maiúsculo e UUID não-v4/não-RFC4122; `versions.ffmpeg` vazio ou não-string; referência de artefato com barra final (`"a/b/"`) e chave vazia em `artifacts`; `SessionStorage.create()` com `config.sessions_root != storage.root`.

---

## Melhorias opcionais (LOW)

### L-01 — Proteger limpeza de temporário em `atomic_write_json()`

- **Arquivo/linhas:** `src/neuropilot_local/storage.py` (linhas 28–31).
- **Ajuste sugerido:** Atribuir `temporary = None` logo após `os.replace(temporary, path)` (evitando `unlink` redundante no caminho de sucesso) e envolver `temporary.unlink(missing_ok=True)` no `finally` com `try: ... except OSError: pass` para não mascarar uma exceção original de `write`/`fsync`/`replace`.

### L-02 — Casos de borda de caminho em artefatos e espaços em `sessions_root`

- **Arquivos/linhas:** `src/neuropilot_local/storage.py` (linhas 53–57) e `src/neuropilot_local/config.py` (linhas 39–42).
- **Ajuste sugerido:**
  - Em `_check_manifest()`, rejeitar referência de artefato cujo componente ancestral existente dentro de `session_dir` seja um arquivo não-diretório (evitando que `ENOTDIR` passe despercebido por `is_symlink()` e `resolve()`).
  - Avaliar rejeitar espaços no início/fim de `sessions_root` (atualmente `"  /tmp/sessions  "` é aceito e tratado como caminho relativo).

### L-03 — Higiene de código, tipagem e notas preventivas para I2

- **Arquivos/linhas:**
  - `src/neuropilot_local/storage.py` (linha 37): adicionar `-> None` em `SessionStorage.__init__`; ao separar `_persist_manifest()` (M-01), eliminar a validação triplicada em `create()` e duplicada em `write_manifest()`.
  - `src/neuropilot_local/cli.py` (linhas 7 e 15): importar `Sequence` de `collections.abc` e definir `prog="python -m neuropilot_local"` (ou `"neuropilot_local"`) no `ArgumentParser`.
  - **Nota preventiva para I2 (não bloqueante em I1):** antes de passar `display` e `global_region` ao `ffmpeg -f x11grab`, endurecer a validação sintática de `display` em `config.py:68` (impedindo valores iniciados por `-` ou com espaços) e confirmar se `monitor.left`/`monitor.top` (ou `global_region.left`/`top`) devem exigir `>= 0` em X11. Também confirmar na documentação que arquivos regulares soltos em `sessions_root` são intencionalmente ignorados por `catalog()`.

---

## Validação esperada após as correções

Executar no sandbox (sem instalar pacotes e sem criar commits) e registrar os resultados em `docs/DEVELOPMENT_LOG.md`:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local validate-config --config configs/i1.example.json
```
