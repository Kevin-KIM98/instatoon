// 렌더 호스트(host.html)를 열어 프레임을 뽑는다. render.py·qa가 부른다.
//   node pipeline/frames.js <hostUrl> video <fps> <frameCount> <showEnglish 0|1>   → stdout으로 JPEG 연속 출력
//   node pipeline/frames.js <hostUrl> still <t> <out.jpg|png> <subs 0|1> <showEnglish 0|1>
const { chromium } = require("playwright");

(async () => {
  const [url, mode, ...a] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ["--no-proxy-server"] }); // 로컬 서버(127.0.0.1)를 프록시로 보내지 않게
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  await page.goto(url);
  const fail = async (msg) => { console.error(msg); await browser.close(); process.exit(1); };

  if (mode === "video") {
    const [fps, count, en] = [+a[0], +a[1], a[2] === "1"];
    await page.evaluate((e) => window.init(e), en);
    for (let i = 0; i < count; i++) {
      await page.evaluate((t) => window.frame(t), i / fps);
      if (errors.length) await fail(errors.join("\n"));
      const buf = await page.screenshot({ type: "jpeg", quality: 92 });
      if (!process.stdout.write(buf)) await new Promise((r) => process.stdout.once("drain", r));
      if (i % 60 === 0) process.stderr.write(`frame ${i}/${count}\n`);
    }
  } else if (mode === "still") {
    const [t, out, subs, en] = [+a[0], a[1], a[2] === "1", a[3] === "1"];
    await page.evaluate((e) => window.init(e), en);
    await page.evaluate(([tt, s]) => window.frame(tt, s), [t, subs]);
    const type = out.endsWith(".png") ? "png" : "jpeg";
    await page.screenshot(type === "png" ? { path: out, type } : { path: out, type, quality: 92 });
  } else {
    await fail("unknown mode " + mode);
  }
  if (errors.length) await fail(errors.join("\n"));
  await browser.close();
})();
