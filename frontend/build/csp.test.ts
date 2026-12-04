import { createHash } from 'node:crypto';
import { describe, expect, it } from 'vitest';
import { inlineScriptHashes, policy } from './csp.ts';

const THEME_SCRIPT = "document.documentElement.dataset.theme = 'dark';";
const PAGE = `<head>
  <script>${THEME_SCRIPT}</script>
  <script type="application/ld+json">{"@type": "Person"}</script>
  <script type="module" src="/assets/index.js"></script>
</head>`;

describe('content security policy', () => {
  it('allows only the inline scripts the page has, by their hash', () => {
    const hash = createHash('sha256').update(THEME_SCRIPT).digest('base64');

    expect(inlineScriptHashes(PAGE)).toEqual([`'sha256-${hash}'`]);
  });

  it('lets the page call the API and nothing else besides itself', () => {
    const csp = policy(PAGE, 'https://api.example.com/');

    expect(csp).toContain("connect-src 'self' https://api.example.com;");
    expect(csp).toContain("object-src 'none'");
    expect(csp).toContain("style-src 'self';");
  });

  it('uses the local backend when the build has no API address', () => {
    expect(policy(PAGE)).toContain("connect-src 'self' http://localhost:8001;");
  });
});
