// Builds the site and publishes it on GitHub Pages (ADR-043).
// Usage, from frontend/: npm run publish:site  (needs push access to the Pages repository)
//
// The Pages repository holds only the built files, and each publication replaces them all.

import { spawnSync } from 'node:child_process';
import { cpSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = 'https://leohayequipo.github.io';
const API = 'https://api-production-a369f22f.up.railway.app';
const PAGES_REPO = 'https://github.com/Leohayequipo/leohayequipo.github.io.git';

const frontend = resolve(dirname(fileURLToPath(import.meta.url)), '..');

function run(command, args, options = {}) {
  const result = spawnSync(command, args, { cwd: frontend, encoding: 'utf8', ...options });
  if (result.status !== 0) {
    console.error(result.stderr || result.error || `${command} failed`);
    process.exit(1);
  }
  return result.stdout?.trim();
}

if (run('git', ['status', '--porcelain'])) {
  console.error('Commit your changes first: the site must match a commit.');
  process.exit(1);
}
const commit = run('git', ['rev-parse', '--short', 'HEAD']);
const author = ['name', 'email'].flatMap((key) => [
  '-c',
  `user.${key}=${run('git', ['config', `user.${key}`])}`,
]);

run(process.execPath, ['node_modules/vite/bin/vite.js', 'build'], {
  stdio: 'inherit',
  // Set here, so a developer's .env can't reach the public site
  env: {
    ...process.env,
    VITE_API_URL: API,
    VITE_SITE_URL: SITE,
    VITE_CONTACT_PHONE: '',
    VITE_CV_URL: '',
  },
});

const checkout = mkdtempSync(join(tmpdir(), 'cv-site-'));
const git = (...args) => run('git', args, { cwd: checkout });
git('init', '--quiet', '--initial-branch=main');
cpSync(join(frontend, 'dist'), checkout, { recursive: true });
// Apache's settings mean nothing on Pages; .nojekyll serves the files as they are
rmSync(join(checkout, '.htaccess'), { force: true });
writeFileSync(join(checkout, '.nojekyll'), '');
writeFileSync(
  join(checkout, 'README.md'),
  `# leohayequipo.github.io\n\nThe built files of <${SITE}>. The source is in [CV-BOT-IA](https://github.com/Leohayequipo/CV-BOT-IA), commit ${commit}.\n`,
);
git('add', '--all');
git(...author, 'commit', '--quiet', '-m', `Publish CV-BOT-IA ${commit}`);
git('push', '--quiet', '--force', PAGES_REPO, 'main');
rmSync(checkout, { recursive: true, force: true });
console.log(`Published ${commit} on ${SITE}`);
