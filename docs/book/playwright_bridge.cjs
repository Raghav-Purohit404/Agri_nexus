const { chromium } = require(process.cwd() + '/node_modules/@playwright/test');
(async () => {
  const [html, pdf] = process.argv.slice(2);
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1000, height: 1414 }, deviceScaleFactor: 1 });
  await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'networkidle' });
  await page.evaluate(() => window.__BOOK_MATH_READY);
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: pdf, format: 'A4', printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false, tagged: true, outline: true });
  await browser.close();
})().catch(error => { console.error(error); process.exit(1); });
