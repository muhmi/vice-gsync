import { defineConfig } from '@playwright/test';
import { resolve } from 'node:path';

const evidence = process.env.VICE_WASM_EVIDENCE;

export default defineConfig({
  testDir: './tests',
  outputDir: evidence || './test-results',
  reporter: [['list'], ['json', { outputFile: resolve(evidence || '.build', 'acceptance.json') }]],
  timeout: 90000,
  workers: 1,
  use: { headless: true, baseURL: 'http://127.0.0.1:8765' },
  webServer: {
    command: `${process.execPath} server.mjs`,
    url: 'http://127.0.0.1:8765',
    reuseExistingServer: false,
  },
});
