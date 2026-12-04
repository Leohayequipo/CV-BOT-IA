import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { expect, test, type Page } from '@playwright/test';

/**
 * The main journeys of a recruiter, in a real browser against the real backend in mock mode.
 * Queries go by role and visible text, as in the unit tests.
 */

const axeSource = readFileSync(
  createRequire(import.meta.url).resolve('axe-core/axe.min.js'),
  'utf8',
);

// Long enough for the backend to read it as a pasted offer (mock.py, JOB_OFFER_MIN_CHARS)
const JOB_OFFER = [
  'AI Engineer, remote in the EU.',
  'We are a product company building AI assistants for customer support teams.',
  'Requirements: Python and FastAPI, experience building RAG systems with citations,',
  'LangGraph or a similar agent framework, PostgreSQL, Docker, AWS,',
  'English C1, five or more years of professional software development,',
  'and the ability to explain technical trade-offs to non-technical stakeholders.',
].join('\n');

function conversation(page: Page, name = 'Conversation') {
  return page.getByRole('list', { name });
}

async function ask(page: Page, question: string, label = 'Your question') {
  const box = page.getByRole('textbox', { name: label });
  await box.fill(question);
  await box.press('Enter');
}

async function a11yViolations(page: Page): Promise<string[]> {
  // Through the debugging protocol: the page's CSP rightly refuses an injected script tag
  await page.evaluate(axeSource);
  return page.evaluate(async () => {
    const axe = (window as unknown as { axe: { run: () => Promise<AxeResults> } }).axe;
    const results = await axe.run();
    return results.violations.map((violation) => `${violation.id}: ${violation.help}`);
  });
}

type AxeResults = { violations: { id: string; help: string }[] };

test.beforeEach(async ({ page }) => {
  await page.goto('/');
});

test('the first screen greets the visitor, offers questions and passes axe', async ({ page }) => {
  await expect(conversation(page)).toContainText("Hi, I'm Leonardo's assistant.");
  await expect(page.getByRole('button', { name: 'What is ServiME?' }).first()).toBeVisible();

  expect(await a11yViolations(page)).toEqual([]);
});

test('a suggested question gets a streamed answer with its sources', async ({ page }) => {
  await page.getByRole('button', { name: 'What is ServiME?' }).first().click();

  await expect(conversation(page)).toContainText('What is ServiME?');
  await expect(
    conversation(page)
      .getByText(/Sources?/)
      .first(),
  ).toBeVisible();
  await expect(page.getByRole('textbox', { name: 'Your question' })).toBeEnabled();
});

test('a pasted job offer gets the fit report card', async ({ page }) => {
  await ask(page, JOB_OFFER);

  await expect(conversation(page).getByText('Fit with the offer')).toBeVisible();
  await expect(conversation(page).getByText(/Meets \d+ of \d+ requirements/)).toBeVisible();
});

test('a message for Leonardo is confirmed on its summary, then sent', async ({ page }) => {
  await ask(page, "I'd like to leave him a message");

  await expect(conversation(page).getByText('Message for Leonardo')).toBeVisible();
  await conversation(page).getByRole('button', { name: 'Send message' }).click();

  await expect(conversation(page).getByText('Message sent')).toBeVisible();
});

test('an answer that fails partway offers to retry', async ({ page }) => {
  await ask(page, 'mock: fail');

  const retry = conversation(page).getByRole('button', { name: 'Retry' });
  await expect(retry).toBeVisible();
});

test('the question box works with the keyboard alone', async ({ page, isMobile }) => {
  test.skip(isMobile, 'A phone has no Tab key; the desktop run covers the keyboard');
  await expect(conversation(page)).toContainText("Hi, I'm Leonardo's assistant.");

  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to the question box' })).toBeFocused();
  await page.keyboard.press('Enter');

  await page.keyboard.type('Has he led teams?');
  await page.keyboard.press('Enter');

  await expect(conversation(page)).toContainText('Has he led teams?');
  await expect(page.getByRole('textbox', { name: 'Your question' })).toBeFocused();
});

test('the interface switches to Spanish', async ({ page, isMobile }) => {
  test.skip(isMobile, 'The ES / EN switch is on desktop only, as in the design');

  await page.getByRole('button', { name: 'ES, Español' }).click();

  await expect(page.getByRole('textbox', { name: 'Tu pregunta' })).toBeVisible();
  await ask(page, '¿Lideró equipos?', 'Tu pregunta');
  await expect(conversation(page, 'Conversación')).toContainText('¿Lideró equipos?');
});

test('the page runs under its content security policy without a violation', async ({ page }) => {
  const violations: string[] = [];
  page.on('console', (message) => {
    if (message.type() === 'error' && message.text().includes('Content Security Policy')) {
      violations.push(message.text());
    }
  });
  await page.reload();

  await ask(page, 'What is ServiME?');
  await expect(
    conversation(page)
      .getByText(/Sources?/)
      .first(),
  ).toBeVisible();

  expect(violations).toEqual([]);
});
