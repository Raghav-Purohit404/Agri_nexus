import { mkdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { test, expect, type Page, type TestInfo } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const credentialText = readFileSync(resolve(process.cwd(), '..', '.env.local-credentials'), 'utf8');
const demoPassword = credentialText.split(/\r?\n/).find(line => line.startsWith('FARM_TWIN_DEMO_FARMER_PASSWORD='))?.split('=').slice(1).join('=');
if (!demoPassword) throw new Error('Missing ignored .env.local-credentials farmer password.');
const screenshots = resolve(process.cwd(), '..', 'docs', 'screenshots');
mkdirSync(screenshots, { recursive: true });

async function signIn(page: Page) {
  await page.goto('/');
  await page.getByLabel('Demo user').selectOption('farmer');
  await page.getByLabel('Password').fill(demoPassword!);
  await page.getByRole('button', { name: 'Open demo workspace' }).click();
  await expect(page.getByRole('heading', { name: 'Make room for a better season.' })).toBeVisible();
  await expect(page.getByText('DEMO DATA', { exact: true }).first()).toBeVisible();
}

async function saveScreenshot(page: Page, name: string, info: TestInfo) {
  await page.screenshot({ path: resolve(screenshots, `${name}-${info.project.name}.png`), fullPage: true });
}

test.describe.configure({ mode: 'serial' });
test.beforeEach(async ({ page }) => signIn(page));

test('loads plots and providers from the authenticated PostGIS API', async ({ page }, info) => {
  await expect(page.getByRole('img', { name: /plot map/ })).toBeVisible();
  await expect(page.getByText('2,700', { exact: false })).toBeVisible();
  await expect(page.getByText('AGMARKNET: NOT CONFIGURED')).toBeVisible();
  await expect(page.getByText('IMD: NOT CONFIGURED')).toBeVisible();
  await saveScreenshot(page, 'login-dashboard', info);
});

test('draws a drip zone, persists it, and evaluates the selected plot through the API', async ({ page }, info) => {

  const reset = page.waitForResponse(response => response.url().includes('/zones') && response.request().method() === 'PUT' && response.ok());
  await page.getByRole('button', { name: 'Reset plan' }).click();
  await reset;
  await page.getByLabel('Irrigation style').selectOption('drip');
  await page.getByRole('button', { name: /Paint a zone/ }).click();
  const saved = page.waitForResponse(response => response.url().includes('/zones') && response.request().method() === 'PUT' && response.ok());
  const box = await page.locator('svg.plot-svg').boundingBox();
  expect(box).not.toBeNull();
  if (info.project.name === 'mobile') {
    for (const [type, x, y] of [['pointerdown', 90, 90], ['pointermove', 315, 285], ['pointerup', 315, 285]] as const) {
      await page.locator('svg.plot-svg').evaluate((svg, point) => {
        const target = svg as SVGSVGElement;
        target.dispatchEvent(new PointerEvent(point.type, { bubbles: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: point.x, clientY: point.y }));
      }, { type, x: box!.x + x, y: box!.y + y });
    }
  } else {
    await page.mouse.move(box!.x + 90, box!.y + 90);
    await page.mouse.down();
    await page.mouse.move(box!.x + 315, box!.y + 285, { steps: 5 });
    await page.mouse.up();
  }
  await saved;
  await expect(page.locator('.canvas-foot')).toContainText('1 zones');
  await expect(page.getByLabel('Irrigation style')).toHaveValue('drip');
  await saveScreenshot(page, 'plot-map-drip', info);
  await page.getByRole('button', { name: 'Evaluate current plot' }).click();
  await expect(page.getByText('Geometry evaluation complete')).toBeVisible();
  await expect(page.getByText(/ESTIMATED.*NOT_VALIDATED/)).toBeVisible();
  await saveScreenshot(page, 'geometry-evaluation', info);
  await page.getByRole('button', { name: 'Select', exact: true }).click();
  await page.locator('svg.plot-svg [data-zone-id]').first().click({ force: true });
  await expect(page.locator('.selected-note')).toBeVisible();
  await page.getByRole('button', { name: 'Edit corners' }).click();
  const handle = page.getByRole('button', { name: 'Move corner 1' });
  const vertex = await handle.boundingBox();
  expect(vertex).not.toBeNull();
  const edited = page.waitForResponse(response => response.url().includes('/zones') && response.request().method() === 'PUT' && response.ok());
  if (info.project.name === 'mobile') {
    for (const [type, x, y] of [['pointerdown', 0, 0], ['pointermove', 20, -20], ['pointerup', 20, -20]] as const) {
      await page.locator('svg.plot-svg').evaluate((svg, point) => {
        const target = point.type === 'pointerdown' ? svg.querySelector('[aria-label="Move corner 1"]') : svg;
        target?.dispatchEvent(new PointerEvent(point.type, { bubbles: true, pointerId: 23, pointerType: 'touch', isPrimary: true, clientX: point.x, clientY: point.y }));
      }, { type, x: vertex!.x + vertex!.width / 2 + x, y: vertex!.y + vertex!.height / 2 + y });
    }
  } else {
    await page.mouse.move(vertex!.x + vertex!.width / 2, vertex!.y + vertex!.height / 2);
    await page.mouse.down();
    await page.mouse.move(vertex!.x + vertex!.width / 2 + 20, vertex!.y + vertex!.height / 2 - 20);
    await page.mouse.up();
  }
  await edited;
  const deleted = page.waitForResponse(response => response.url().includes('/zones') && response.request().method() === 'PUT' && response.ok());
  await page.getByRole('button', { name: 'Delete selected' }).click();
  await deleted;
  await expect(page.locator('.canvas-foot')).toContainText('0 zones');
});

test('cancels mobile drawing and ignores degenerate touch geometry', async ({ page }, info) => {
  test.skip(info.project.name !== 'mobile', 'Pointer cancellation and degenerate touch geometry are mobile-specific checks.');
  const reset = page.waitForResponse(response => response.url().includes('/zones') && response.request().method() === 'PUT' && response.ok());
  await page.getByRole('button', { name: 'Reset plan' }).click();
  await reset;
  await page.waitForTimeout(200);
  await page.getByRole('button', { name: /Paint a zone/ }).click();
  const map = page.locator('svg.plot-svg');
  const box = await map.boundingBox();
  expect(box).not.toBeNull();
  const send = (type: string, x: number, y: number) => map.evaluate((svg, point) => {
    (svg as SVGSVGElement).dispatchEvent(new PointerEvent(point.type, {
      bubbles: true, pointerId: 19, pointerType: 'touch', isPrimary: true, clientX: point.x, clientY: point.y,
    }));
  }, { type, x: box!.x + x, y: box!.y + y });
  const unexpectedSave = page.waitForRequest(request => request.url().includes('/zones') && request.method() === 'PUT', { timeout: 1000 }).catch(() => undefined);
  await send('pointerdown', 100, 100);
  await send('pointercancel', 210, 210);
  await send('pointerdown', 100, 100);
  await send('pointerup', 100, 100);
  await expect(page.locator('.canvas-foot')).toContainText('0 zones');
  expect(await unexpectedSave).toBeUndefined();
});

test('switches between the three persisted plot geometries and exact nominal areas', async ({ page }) => {
  const plot = page.getByLabel('Plot', { exact: true });
  await expect(plot).toContainText('800 sq ft');
  await page.getByRole('button', { name: /Plot B \(600 sqft\)/ }).click();
  await expect(page.getByRole('heading', { name: 'Plot B (600 sqft)' })).toBeVisible();
  await expect(plot).toContainText('600 sq ft');
  await page.getByRole('button', { name: /Plot C \(1300 sqft\)/ }).click();
  await expect(page.getByRole('heading', { name: 'Plot C (1300 sqft)' })).toBeVisible();
  await expect(plot).toContainText('1,300 sq ft');
});

test('opens farm setup and reads existing farms and plot associations from PostGIS', async ({ page }) => {
  await page.getByRole('button', { name: 'Manage farms and plots' }).click();
  await expect(page.getByRole('heading', { name: 'Set up farms and plots' })).toBeVisible();
  await expect(page.getByRole('option', { name: /Jodhpur Farm Twin/ })).toBeAttached();
  await expect(page.getByRole('heading', { name: 'Saved plots' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Documents and uploads' })).toBeVisible();
  await expect(page.getByRole('alert')).toHaveCount(0);
});

test('captures plot boundaries from basemap geographic events with explicit CRS metadata', async ({ page }) => {
  await page.getByRole('button', { name: 'Manage farms and plots' }).click();
  await page.getByLabel('Farm', { exact: true }).selectOption({ label: 'DEMO DATA — Jodhpur Farm Twin' });
  await expect(page.locator('.boundary-map')).toBeVisible();
  await expect(page.getByText(/EPSG:4326 input.*EPSG:32643/)).toBeVisible();
  const map = page.locator('.boundary-map');
  await expect(map.locator('.leaflet-tile').first()).toBeAttached();
  const box = await map.boundingBox();
  expect(box).not.toBeNull();
  await map.click({ position: { x: box!.width * .38, y: box!.height * .40 } });
  await map.click({ position: { x: box!.width * .62, y: box!.height * .40 } });
  await map.click({ position: { x: box!.width * .58, y: box!.height * .63 } });
  await expect(map.locator('.leaflet-marker-icon')).toHaveCount(3);
  const raw = await page.getByLabel('Boundary GeoJSON').inputValue();
  const polygon = JSON.parse(raw) as { type: string; coordinates: number[][][] };
  expect(polygon.type).toBe('Polygon');
  expect(polygon.coordinates[0]!.length).toBe(4);
  expect(polygon.coordinates[0]!.every(([lon, lat]) => Math.abs(lon!) > 60 && Math.abs(lat!) > 20)).toBe(true);
  expect(polygon.coordinates[0]![0]).toEqual(polygon.coordinates[0]![3]);
});

test('edits a saved plot through Farm setup and restores its demo name', async ({ page }) => {
  await page.getByRole('button', { name: 'Manage farms and plots' }).click();
  await page.getByLabel('Farm', { exact: true }).selectOption({ label: 'DEMO DATA — Jodhpur Farm Twin' });
  const row = page.locator('.farm-list li').filter({ hasText: 'DEMO Plot A (800 sqft)' });
  await expect(row).toBeVisible();
  await row.getByRole('button', { name: 'Edit plot' }).click();
  const name = page.getByLabel('Plot name or identifier');
  await name.fill('DEMO Plot A edit verification');
  await page.getByRole('button', { name: 'Save plot changes' }).click();
  await expect(page.locator('.farm-list')).toContainText('DEMO Plot A edit verification');
  const edited = page.locator('.farm-list li').filter({ hasText: 'DEMO Plot A edit verification' });
  await edited.getByRole('button', { name: 'Edit plot' }).click();
  await name.fill('DEMO Plot A (800 sqft)');
  await page.getByRole('button', { name: 'Save plot changes' }).click();
  await expect(page.locator('.farm-list')).toContainText('DEMO Plot A (800 sqft)');
});

test('zooms and pans the plot map on touch and resets to the whole plot', async ({ page }, info) => {
  const map = page.locator('svg.plot-svg');
  const before = await map.getAttribute('viewBox');
  await page.getByRole('button', { name: 'Zoom in' }).click();
  const zoomed = await map.getAttribute('viewBox');
  expect(zoomed).not.toBe(before);
  await page.getByRole('button', { name: 'Reset map view' }).click();
  expect(await map.getAttribute('viewBox')).toBe(before);
  await page.getByRole('button', { name: 'Select', exact: true }).click();
  const box = await map.boundingBox();
  expect(box).not.toBeNull();
  if (info.project.name === 'mobile') {
    for (const [type, x, y] of [['pointerdown', 360, 300], ['pointermove', 330, 280], ['pointerup', 330, 280]] as const) {
      await map.evaluate((svg, point) => (svg as SVGSVGElement).dispatchEvent(new PointerEvent(point.type, {
        bubbles: true, pointerId: 31, pointerType: 'touch', isPrimary: true, clientX: point.x, clientY: point.y,
      })), { type, x: box!.x + x, y: box!.y + y });
    }
  }
  if (info.project.name === 'mobile') expect(await map.getAttribute('viewBox')).not.toBe(before);
});

test('shows optimization as not configured when no payoff/capex inputs exist', async ({ page }) => {
  await page.getByRole('tab', { name: 'Compare' }).click();
  await expect(page.getByText(/No measured payoff matrix or capex data/)).toBeVisible();
  await expect(page.getByText(/no returns fabricated/)).toBeVisible();
});

test('reports no invented water or financial estimates', async ({ page }) => {
  await page.getByRole('tab', { name: 'Numbers' }).click();
  await expect(page.getByText('Water supply not entered')).toBeVisible();
  await expect(page.getByText('Prices and costs are not configured')).toBeVisible();
});

test('signs out and returns to the credential form', async ({ page }) => {
  await page.getByRole('button', { name: 'Sign out' }).click();
  await expect(page.getByRole('heading', { name: 'Sign in to the farm workspace' })).toBeVisible();
});

test('passes serious and critical axe checks on the live planner', async ({ page }) => {
  const scan = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
  expect(scan.violations.filter(item => item.impact === 'serious' || item.impact === 'critical')).toEqual([]);
});
test('language switch updates planner navigation and headline in Hindi', async ({ page }) => {
  await page.getByRole('button', { name: 'Change language' }).click();
  await expect(page.getByRole('heading', { name: 'बेहतर मौसम के लिए जगह बनाएं।' })).toBeVisible();
  // The compact mobile header hides the desktop navigation links; verify the
  // translated navigation label in the DOM while checking visible Hindi UI below.
  await expect(page.locator('.topbar .nav-current')).toHaveText('खेत की योजना');
  await expect(page.getByRole('button', { name: 'Change language' })).toBeVisible();
});
