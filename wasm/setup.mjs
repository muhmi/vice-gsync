import { existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';

process.chdir(import.meta.dirname);
if (process.version !== 'v22.14.0') throw Error('Run make setup with the pinned local Node');
if (!existsSync('.tools/emsdk/emsdk')) {
  execFileSync('git', ['clone', '--depth', '1', '--branch', '4.0.4', 'https://github.com/emscripten-core/emsdk.git', '.tools/emsdk'], { stdio: 'inherit' });
}
const sdk = resolve('.tools/emsdk');
const env = { ...process.env, EMSDK: sdk, EM_CACHE: resolve('.tools/em-cache') };
execFileSync(`${sdk}/emsdk`, ['install', '4.0.4'], { env, stdio: 'inherit' });
execFileSync(`${sdk}/emsdk`, ['activate', '4.0.4', '--embedded'], { env, stdio: 'inherit' });
