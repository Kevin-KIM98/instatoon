// HTML 한 장을 PNG로 저장한다. 장면이면 window.seek(t)를 먼저 부른다.
// 사용법: node pipeline/snapshot.js <page.html> <out.png> [width height [t]]
const path = require("path");
const { chromium } = require("playwright");

(async () => {
  const [page, out, w = "1080", h = "1920", t] = process.argv.slice(2);
  if (!page || !out) {
    console.error("usage: node pipeline/snapshot.js <page.html> <out.png> [width height [t]]");
    process.exit(2);
  }
  const browser = await chromium.launch();
  const tab = await browser.newPage({ viewport: { width: +w, height: +h } });
  const errors = [];
  tab.on("pageerror", (e) => errors.push(e.message));
  tab.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  await tab.goto("file://" + path.resolve(page));
  if (t !== undefined) await tab.evaluate((v) => window.seek(v), +t);
  await tab.screenshot({ path: out });
  await browser.close();
  if (errors.length) {
    console.error(errors.join("\n"));
    process.exit(1);
  }
  console.log(out);
})();
