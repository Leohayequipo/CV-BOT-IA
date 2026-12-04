// Takes the visual baselines on Linux, in Playwright's own image, so they match CI (ADR-038).
// Usage, from frontend/: npm run e2e:visual:update  (needs Docker running)
//
// The repository is copied into the container without node_modules, .venv, dist or .env, the
// dependencies are installed for Linux there, and only the screenshots come back.

import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const frontend = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const repo = resolve(frontend, '..');
const { version } = JSON.parse(
  readFileSync(resolve(frontend, 'node_modules/@playwright/test/package.json'), 'utf8'),
);
const image = `mcr.microsoft.com/playwright:v${version}-noble`;
const snapshots = 'frontend/e2e/visual.spec.ts-snapshots';

const steps = [
  'set -e',
  'mkdir /work',
  'tar -C /src --exclude=node_modules --exclude=.venv --exclude=dist --exclude=test-results --exclude=.env -cf - . | tar -C /work -xf -',
  'curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null',
  'export PATH="$HOME/.local/bin:$PATH"',
  'cd /work/backend && uv sync --locked --quiet',
  'cd /work/frontend && npm ci --silent',
  'npx playwright test e2e/visual.spec.ts --update-snapshots',
  `rm -rf /src/${snapshots} && cp -r /work/${snapshots} /src/${snapshots}`,
].join(' && ');

const run = spawnSync(
  'docker',
  ['run', '--rm', '--ipc=host', '-e', 'CI=', '-v', `${repo}:/src`, image, 'bash', '-c', steps],
  { stdio: 'inherit' },
);
process.exit(run.status ?? 1);
