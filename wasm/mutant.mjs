import { spawnSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';

const result = spawnSync(process.execPath, ['node_modules/@playwright/test/cli.js', 'test', '--reporter=json'], {
  cwd: import.meta.dirname,
  env: { ...process.env, VICE_WASM_MUTANT: '1', VICE_WASM_EMULATOR: 'x64' },
  encoding: 'utf8',
  maxBuffer: 8 * 1024 * 1024,
});
mkdirSync(new URL('.build', import.meta.url), { recursive: true });
writeFileSync(new URL('.build/mutant.json', import.meta.url), result.stdout);
if (result.error) throw result.error;
if (result.status !== 1) throw Error(`Mutant must fail the acceptance suite: exit ${result.status}\n${result.stderr}`);
const report = JSON.parse(result.stdout);
const specs = [];
const visit = suite => { specs.push(...suite.specs); suite.suites?.forEach(visit); };
report.suites.forEach(visit);
if (specs.length !== 1 || specs.some(spec => !spec.tests.some(test => test.results.some(result =>
  result.status === 'failed' && result.errors.some(error => error.message.includes('scanline parameter changes pixels')))))) {
  throw Error('Mutant failed outside the scanline pixel assertion; inspect .build/mutant.json');
}
console.log('Ignored-scanline mutant killed by the fast-emulator pixel assertion.');
