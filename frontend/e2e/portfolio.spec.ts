import { expect, test } from '@playwright/test';

/** The portfolio page (ADR-041) in a real browser, against the backend in mock mode. */

test.beforeEach(async ({ page }) => {
  await page.goto('/portfolio/');
});

test('asking about a project gets an answer from the assistant', async ({ page, isMobile }) => {
  await page.getByRole('button', { name: 'Ask about this: ServiME' }).last().click();

  // On a phone the chat opens over the page; on desktop it was already there
  await expect(page.getByRole('dialog')).toHaveCount(isMobile ? 1 : 0);
  const conversation = page.getByRole('list', { name: 'Conversation' });
  await expect(conversation).toContainText('Tell me about his project: ServiME');
  await expect(conversation.getByText(/Sources?/).first()).toBeVisible();
});

test('on a phone, the chat closes and gives the page back', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'On desktop the chat is always next to the CV');
  const open = page.getByRole('button', { name: 'Ask his AI assistant' });
  await open.click();
  await expect(page.getByRole('textbox', { name: 'Your question' })).toBeVisible();

  await page.getByRole('button', { name: 'Close chat' }).click();

  await expect(page.getByRole('dialog')).toHaveCount(0);
  await expect(open).toBeFocused();
});

test('the page never scrolls sideways', async ({ page }) => {
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );

  expect(overflow).toBe(0);
});
