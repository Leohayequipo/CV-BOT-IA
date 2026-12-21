import { expect, test, type Page } from '@playwright/test';

/**
 * Visual regression (ADR-038): the key screens of DESIGN.md in both themes, on desktop and on a
 * phone. The baselines are taken on Linux, the system CI runs on, because the site uses the
 * system fonts and they differ between systems. To update them after an intended change, run
 * `npm run e2e:visual:update` (it uses Docker, so the result matches CI) and commit the images
 * with a before/after in the PR.
 */

test.skip(process.platform !== 'linux', 'The baselines are Linux screenshots, as in CI');

const JOB_OFFER = [
  'AI Engineer, remote in the EU.',
  'We are a product company building AI assistants for customer support teams.',
  'Requirements: Python and FastAPI, experience building RAG systems with citations,',
  'LangGraph or a similar agent framework, PostgreSQL, Docker, AWS,',
  'English C1, five or more years of professional software development,',
  'and the ability to explain technical trade-offs to non-technical stakeholders.',
].join('\n');

async function ask(page: Page, question: string) {
  const box = page.getByRole('textbox', { name: 'Your question' });
  await box.fill(question);
  await box.press('Enter');
}

async function snapshot(page: Page, name: string) {
  await expect(page).toHaveScreenshot(`${name}.png`, {
    animations: 'disabled',
    // Message times change on every run
    mask: [page.locator('time')],
  });
}

for (const colorScheme of ['light', 'dark'] as const) {
  test.describe(`${colorScheme} theme`, () => {
    test.use({ colorScheme, reducedMotion: 'reduce' });

    test.beforeEach(async ({ page }) => {
      await page.goto('/chat/');
      await expect(page.getByRole('list', { name: 'Conversation' })).toContainText(
        "Hi, I'm Leonardo's assistant.",
      );
    });

    test('first screen', async ({ page }) => {
      await snapshot(page, `first-screen-${colorScheme}`);
    });

    test('job-fit report', async ({ page }) => {
      await ask(page, JOB_OFFER);
      await expect(page.getByText('Fit with the offer')).toBeVisible();
      await expect(page.getByRole('textbox', { name: 'Your question' })).toBeEnabled();

      await snapshot(page, `job-fit-${colorScheme}`);
    });

    test('contact summary', async ({ page }) => {
      await ask(page, "I'd like to leave him a message");
      await expect(page.getByText('Message for Leonardo')).toBeVisible();
      await expect(page.getByRole('textbox', { name: 'Your question' })).toBeEnabled();

      await snapshot(page, `contact-summary-${colorScheme}`);
    });
  });

  test.describe(`${colorScheme} theme, portfolio page`, () => {
    test.use({ colorScheme, reducedMotion: 'reduce' });

    test('first screen', async ({ page }) => {
      await page.goto('/');
      await expect(page.getByRole('heading', { level: 1 })).toBeVisible();

      await snapshot(page, `portfolio-${colorScheme}`);
    });
  });
}
