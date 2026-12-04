import { defineConfig, devices } from '@playwright/test';

const API = 'http://localhost:8001';
const SITE = 'http://localhost:4180';
const ci = Boolean(process.env.CI);

/**
 * End-to-end tests: the built site in a real browser, against the real backend in mock mode
 * (ADR-022, ADR-037). The HTTP, the stream, CORS and the limits are the production code; only the
 * answers are scripted, so no model is called. Contact details are made up, so no real phone or
 * email reaches a test or a screenshot.
 */
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: ci,
  retries: ci ? 1 : 0,
  reporter: ci ? 'github' : 'list',
  // The mock streams at the pace of the designs, and a job-fit report takes a few seconds
  expect: { timeout: 15_000 },
  use: { baseURL: SITE, trace: 'retain-on-failure' },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile', use: { ...devices['Pixel 7'] } },
  ],
  webServer: [
    {
      command: 'uv run uvicorn app.main:app --port 8001',
      cwd: '../backend',
      url: `${API}/health`,
      reuseExistingServer: !ci,
      env: {
        CHAT_MODE: 'mock',
        CORS_ORIGINS: JSON.stringify([SITE]),
        CONTACT_EMAIL: 'leonardo@example.com',
        CONTACT_PHONE: '+00 0000 0000',
        // Every test asks from the same address; the limits have their own tests
        CHAT_IP_LIMIT: '10000',
        CHAT_SESSION_LIMIT: '10000',
        CONTACT_IP_LIMIT: '10000',
      },
    },
    {
      command: 'npm run build && npm run preview',
      url: SITE,
      reuseExistingServer: !ci,
      timeout: 120_000,
      env: {
        VITE_API_URL: API,
        VITE_SITE_URL: SITE,
        VITE_CONTACT_PHONE: '+00 0000 0000',
        VITE_CV_URL: '',
      },
    },
  ],
});
