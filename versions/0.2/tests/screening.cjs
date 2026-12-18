// Exercise the offline file URLs, including links from the handscroll reader.
const { run } = require("./browser.cjs");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { fileURLToPath } = require("node:url");
run(async ({ open, snap, kind }) => {
  const mobile = kind === "webkit",
    width = mobile ? 390 : 1400,
    height = mobile ? 844 : 900;
  const fits = async (p) =>
    assert(
      await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
      "overflow at " + p.viewportSize().width,
    );
  async function links(p) {
    const local = await p.evaluate(() =>
      Array.from(
        document.querySelectorAll("a[href],img[src],video[src],audio[src]"),
        (el) => el.href || el.src,
      ).filter((x) => x.startsWith("file:")),
    );
    for (const x of local) assert(fs.existsSync(fileURLToPath(x)), x);
  }
  const root = await open("../../index.html", width, height);
  await fits(root);
  await snap(root, "foyer");
  await links(root);
  await root.close();
  const p = await open("index.html", width, height);
  const q = (s) => p.locator(s),
    ready = () =>
      p.waitForFunction(
        () => !document.querySelector("video").seeking && document.querySelector("video").readyState >= 1,
      );
  await ready();
  await snap(p, "screening");
  await fits(p);
  await links(p);
  const doc = await p.evaluate(() => REEL);
  assert.equal(await q(".shot").count(), doc.shots.length);
  assert.equal(await q("video").evaluate((v) => v.duration), doc.length);
  // WebKit also exposes the MP4 chapter table as a text track.
  const subtitleLanguages = await q("video").evaluate((v) =>
    [...v.textTracks].filter((t) => t.kind === "subtitles").map((t) => t.language),
  );
  assert.deepEqual(subtitleLanguages.sort(), ["en", "zh-Hans"]);
  const hasCue = (code) =>
    p.waitForFunction(
      (language) =>
        [...document.querySelector("video").textTracks].some(
          (t) =>
            t.kind === "subtitles" &&
            t.language === language &&
            t.mode === "showing" &&
            t.activeCues?.length === 1,
        ),
      code,
    );
  for (const [i, row] of doc.shots.entries()) {
    await q(".shot")
      .nth(i)
      .evaluate((a) => a.click());
    await ready();
    assert.equal(await q("#name").textContent(), row.title);
    assert.equal(await q("#origin").getAttribute("href"), "research/index.html#S01-" + row.stop);
    assert.equal(await q(".shot[aria-current=true]").count(), 1);
    assert.equal(await q("video").evaluate((v) => Math.floor(v.currentTime * REEL.fps)), row.first - 1);
    assert.equal(await q("#refs a").count(), row.refs.length);
    await fits(p);
  }
  await q(".shot")
    .nth(7)
    .evaluate((a) => a.click());
  await ready();
  await p.keyboard.press("ArrowLeft");
  await ready();
  assert.equal(await q("#clock").textContent(), "00:29:23");
  await q("#next").click();
  await ready();
  assert.equal(await q("#clock").textContent(), "00:30:00");
  await q("#lang").selectOption("zh");
  await q("#loop").click();
  await q("video").evaluate(async (v) => {
    v.muted = true;
    await v.play();
  });
  await hasCue("zh-Hans");
  await q("#lang").selectOption("en");
  await hasCue("en");
  await snap(p, "playing");
  await q("video").evaluate((v) => {
    v.currentTime = 34.68;
  });
  await p.waitForFunction(() => {
    const v = document.querySelector("video");
    return !v.seeking && v.currentTime >= 30 && v.currentTime < 31;
  });
  await q("video").evaluate((v) => v.pause());
  await q("#loop").click();
  await q("#lang").selectOption("off");
  await q("details summary").click();
  assert.equal(await q("details a").count(), 9);
  for (const width of [320, 390, 481, 700, 840, 980, 1200, 1680]) {
    await p.setViewportSize({ width, height: 860 });
    await fits(p);
  }
  await p.close();
  const direct = await open("index.html#shot-belly", width, height);
  await direct.waitForFunction(() => document.querySelector("#clock").textContent === "00:47:00");
  await direct.locator("#origin").click();
  await direct.waitForFunction(() => document.querySelector("#work")?.textContent === "虹桥");
  await direct.locator('a[href="../index.html#shot-belly"]').first().click();
  await direct.waitForFunction(() => document.querySelector("#clock")?.textContent === "00:47:00");
  console.log(
    kind,
    "passed · chapters, stepping, captions, loop, reader round trip, local links and widths",
  );
});
