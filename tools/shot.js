// HTML → PNG 캡처. 사용: node tools/shot.js jobs.json   (jobs: [{"html": "/abs/a.html", "out": "/abs/a.png", "w":1080, "h":1350}])
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  for (const j of jobs) {
    const page = await browser.newPage({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: 1 });
    await page.goto('file://' + j.html);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    await page.screenshot({ path: j.out });
    await page.close();
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
