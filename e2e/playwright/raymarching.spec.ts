import { expect, test } from '@playwright/test';

// NOTE: set E2E_BASE_URL to override where the demo is served.
const DEMO_PATH = process.env.RAYMARCH_PATH || '/raymarching-cinema.html';
const BASE = process.env.E2E_BASE_URL || 'http://127.0.0.1:8000';
const URL = `${BASE.replace(/\/$/, '')}${DEMO_PATH.startsWith('/') ? DEMO_PATH : '/' + DEMO_PATH}`;

test.describe('Raymarching Cinema (smoke)', () => {
  test('loads demo and exposes core UI + canvas', async ({ page }) => {
    await page.goto(URL, { waitUntil: 'domcontentloaded' });

    // core interactive IDs
    await expect(page.locator('#canvas-container')).toBeVisible({ timeout: 5000 });
    await expect(page.locator('#record-btn')).toBeVisible();
    await expect(page.locator('#download-btn')).toBeVisible();
    await expect(page.locator('#complexity')).toBeVisible();

    // ensure a canvas was created and has non-zero size
    const canvas = page.locator('#canvas-container canvas').first();
    await expect(canvas).toHaveCount(1);
    const box = await canvas.boundingBox();
    expect(box).not.toBeNull();
    expect(box!.width).toBeGreaterThan(10);
    expect(box!.height).toBeGreaterThan(10);

    // quick interaction: change complexity and ensure uniform updates (no crash)
    await page.locator('#complexity').evaluate((el: HTMLInputElement, v) => (el.value = String(v)), 12);
    await page.waitForTimeout(300);

    // take lightweight screenshot for visual review (artifact on CI)
    await page.screenshot({ path: 'e2e/playwright/artifacts/raymarching.smoke.png', fullPage: false });
  });
});
