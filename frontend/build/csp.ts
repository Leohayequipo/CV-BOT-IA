/**
 * The Content-Security-Policy of the built page, as a meta tag (ADR-039).
 *
 * It is written at build time because it depends on two things only the build knows: the API's
 * address, the one origin the page may talk to, and the hash of the inline script that applies
 * the theme before the first paint. Every other script, style and image comes from the site
 * itself. The end-to-end tests run against this build, so a policy that breaks the page fails
 * them. Headers a meta tag can't set (framing, HSTS) are in public/.htaccess.
 */
import { createHash } from 'node:crypto';
import type { Plugin } from 'vite';

// The same default as src/config.ts: the backend's local port
const LOCAL_API = 'http://localhost:8001';

// Inline scripts the browser runs: no src, and not a data block such as JSON-LD
const INLINE_SCRIPT =
  /<script(?![^>]*\bsrc=)(?![^>]*application\/ld\+json)[^>]*>([\s\S]*?)<\/script>/g;

export function inlineScriptHashes(html: string): string[] {
  return [...html.matchAll(INLINE_SCRIPT)].map(([, body]) => `'sha256-${sha256(body ?? '')}'`);
}

export function policy(html: string, apiUrl?: string): string {
  const api = new URL(apiUrl?.trim() || LOCAL_API).origin;
  return [
    "default-src 'self'",
    `script-src 'self' ${inlineScriptHashes(html).join(' ')}`.trim(),
    "style-src 'self'",
    "img-src 'self' data:",
    "font-src 'self'",
    `connect-src 'self' ${api}`,
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'self'",
  ].join('; ');
}

export function contentSecurityPolicy(apiUrl?: string): Plugin {
  return {
    name: 'content-security-policy',
    // The dev server injects scripts of its own; the policy guards what is deployed
    apply: 'build',
    transformIndexHtml: {
      order: 'post',
      handler: (html) =>
        html.replace(
          '<meta charset="UTF-8" />',
          `<meta charset="UTF-8" />\n    <meta http-equiv="Content-Security-Policy" content="${policy(html, apiUrl)}" />`,
        ),
    },
  };
}

function sha256(text: string): string {
  return createHash('sha256').update(text).digest('base64');
}
