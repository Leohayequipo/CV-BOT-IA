import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import type { Page } from '@playwright/test';

const axeSource = readFileSync(
  createRequire(import.meta.url).resolve('axe-core/axe.min.js'),
  'utf8',
);

type AxeResults = { violations: { id: string; help: string }[] };

/** What axe finds wrong on the page as it is now. */
export async function a11yViolations(page: Page): Promise<string[]> {
  // Through the debugging protocol: the page's CSP rightly refuses an injected script tag
  await page.evaluate(axeSource);
  return page.evaluate(async () => {
    const axe = (window as unknown as { axe: { run: () => Promise<AxeResults> } }).axe;
    const results = await axe.run();
    return results.violations.map((violation) => `${violation.id}: ${violation.help}`);
  });
}
