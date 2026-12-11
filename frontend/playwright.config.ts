import { defineConfig } from "@playwright/test";
import { join } from "node:path";
import { tmpdir } from "node:os";

const outputDir = process.env["NEUROPILOT_E2E_OUTPUT"] ?? join(tmpdir(), "neuropilot-cp5-playwright");

export default defineConfig({
  testDir: "./tests/e2e",
  outputDir,
  reporter: [["list"], ["json", { outputFile: join(outputDir, "results.json") }]],
  workers: 1,
  retries: 0,
  use: {
    browserName: "chromium",
    // O escape evita que o scanner do Tailwind inclua a classe CSS .bl\x6fck no build.
    serviceWorkers: "bl\x6fck",
    launchOptions: {
      executablePath: "/usr/bin/google-chrome",
      args: ["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"],
    },
  },
});
