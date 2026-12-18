// Local file:// playback, including exact timebase conversion between films.
const { run } = require("./browser.cjs");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { fileURLToPath } = require("node:url");
const preview = process.argv.includes("preview");
const index = preview ? ".screen-test.html" : "index.html";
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
    for (const x of local) {
      const path = fileURLToPath(x);
      if (preview && /Paper-Swallow(-Clean)?\.(mov|mp4)$/.test(path)) continue;
      assert(fs.existsSync(path), path);
    }
  }
  if (!preview) {
    const root = await open("../../index.html", width, height);
    await fits(root);
    await snap(root, "foyer");
    await links(root);
    await root.close();
  }
  const p = await open(index, width, height);
  const q = (s) => p.locator(s),
    film = q("#film");
  const ready = () =>
    p.waitForFunction(() => {
      const v = document.querySelector("#film");
      return !v.seeking && v.readyState >= 1 && !v.error;
    });
  const jump = async (selector) => {
    await q(selector).evaluate((a) => a.click());
    await ready();
  };
  const now = () => film.evaluate((v) => Math.floor(v.currentTime * REEL.fps + 1e-4));
  const doc = await p.evaluate(() => REEL);
  await ready();
  // WebKit defers the first picture with preload=metadata until playback.
  if (!mobile) await p.waitForFunction(() => document.querySelector("#film").readyState >= 2);
  await snap(p, "screening");
  await fits(p);
  await links(p);
  assert.equal(doc.shots.length, 61);
  assert.equal(doc.chapters.length, 6);
  assert.equal(doc.cues.length, 23);
  assert.equal(await q(".shot").count(), doc.shots.length);
  assert.equal(await q(".chapter").count(), doc.chapters.length);
  assert.equal(await film.evaluate((v) => v.duration), doc.length);
  assert.equal(await q("#lang").inputValue(), "zh");
  const subtitleLanguages = await film.evaluate((v) =>
    [...v.textTracks].filter((t) => t.kind === "subtitles").map((t) => t.language),
  );
  assert.deepEqual(subtitleLanguages.sort(), ["en", "zh-Hans"]);
  const hasCue = (code) =>
    p.waitForFunction(
      (language) =>
        [...document.querySelector("#film").textTracks].some(
          (t) =>
            t.kind === "subtitles" &&
            t.language === language &&
            t.mode === "showing" &&
            t.activeCues?.length === 1,
        ),
      code,
    );
  for (const act of doc.chapters) {
    const idx = act.n - 1;
    await q(".chapter").nth(idx).click();
    await ready();
    assert.equal(await now(), act.start * doc.fps);
    assert.equal(await q(".chapter[aria-current=true] strong").textContent(), act.name);
    assert.equal(await q(".shot:visible").count(), doc.shots.filter((s) => s.chapter === act.n).length);
    if (act.n === 4) {
      await q("#chapters").evaluate((el) => el.scrollIntoView());
      await p.waitForFunction(() =>
        [...document.querySelectorAll(".shot:not([hidden]) img")]
          .slice(0, 4)
          .every((i) => i.complete && i.naturalWidth),
      );
      await snap(p, "chapters");
    }
  }
  for (const [i, row] of doc.shots.entries()) {
    await q(".shot")
      .nth(i)
      .evaluate((a) => a.click());
    await ready();
    assert.equal(await q("#name").textContent(), row.title);
    assert.equal(await q("#scene").getAttribute("href"), row.src);
    assert(fs.existsSync(row.src), row.src);
    assert(fs.existsSync(row.picture), row.picture);
    assert.equal(
      await q("#origin").getAttribute("href"),
      row.refs ? "research/index.html#S01-" + row.stop : null,
    );
    assert.equal(await q(".shot[aria-current=true]:visible").count(), 1);
    assert.equal(await q("#refs a").count(), row.refs?.length || 0);
    assert.equal(await now(), row.first - 1);
    assert.equal(
      await q("#model").getAttribute("href"),
      row.sourceStart == null ? null : "studio/index.html#pass-" + row.sourceStart.toFixed(5),
    );
    await fits(p);
  }
  console.log(kind, "61 shots, source clocks and 6 chapters verified");
  await jump("#in-feature");
  assert.equal(await q("#clock").textContent(), "02:27:00");
  await p.keyboard.press("ArrowLeft");
  await ready();
  assert.equal(await q("#clock").textContent(), "02:26:23");
  await q("#next").click();
  await ready();
  assert.equal(await q("#clock").textContent(), "02:27:00");
  await jump("#frame-link");
  assert.equal(await q("#clock").textContent(), "02:29:09");
  assert.equal(await now(), 3585);
  assert.equal(await q("#model").getAttribute("href"), "studio/index.html#pass-12.37500");
  await q("#rate").selectOption("0.25");
  assert.equal(await film.evaluate((v) => v.playbackRate), 0.25);
  await snap(p, "oar");
  await q("#rate").selectOption("1");
  await jump('.shot[href="#shot-willow"]');
  await q("#loop").click();
  await film.evaluate(async (v) => {
    v.muted = true;
    await v.play();
  });
  await hasCue("zh-Hans");
  await q("#lang").selectOption("en");
  await hasCue("en");
  await snap(p, "playing");
  await film.evaluate((v) => {
    v.currentTime = 11.63;
  });
  await p.waitForFunction(() => {
    const v = document.querySelector("#film");
    return !v.seeking && v.currentTime >= 6 && v.currentTime < 7;
  });
  await film.evaluate((v) => v.pause());
  await q("#loop").click();
  await q("#lang").selectOption("off");
  await film.focus();
  await p.keyboard.press("c");
  assert.equal(await q("#lang").inputValue(), "zh");
  assert.equal(doc.sounds.length, 54);
  await q("#lang").selectOption("cc");
  const checkKnocks = async (sec, match) => {
    await film.evaluate((v, t) => (v.currentTime = t), sec);
    await ready();
    await p.waitForFunction((pattern) => {
      const all = [...document.querySelector("#film").textTracks].filter((t) => t.mode === "showing");
      return all.length === 1 && all[0].kind === "captions" && all[0].activeCues?.[0]?.text.includes(pattern);
    }, match);
  };
  await checkKnocks(198.56, "木轮轻响");
  await checkKnocks(257.56, "船舷上");
  await checkKnocks(263.25, "叩船声传到岸边");
  await snap(p, "sound-captions");
  await q("#lang").selectOption("zh");
  await q("#oars").evaluate((el) => el.scrollIntoView());
  await snap(p, "compare");
  const missing = [244, 250, 292, 298, 310, 316];
  assert.deepEqual(
    doc.oars.map(([n]) => n),
    missing,
  );
  const checkPair = async (i) => {
    const n = missing[i];
    await p.waitForFunction((target) => {
      const aligned = (selector, origin) => {
        const v = document.querySelector(selector);
        return (
          v.paused && v.readyState >= 2 && !v.seeking && Math.floor(v.currentTime * 24) === target - origin
        );
      };
      return aligned("#short", 1) && aligned("#comparison", 241);
    }, n);
    assert.equal(await q("#holds button[aria-pressed=true]").textContent(), String(n));
    assert.equal(await q("#frame-link").getAttribute("href"), "#frame-" + (3288 + n));
  };
  const buttons = q("#holds button");
  assert.equal(await buttons.count(), 6);
  for (const i of [0, 1, 2, 4, 5, 3]) {
    await buttons.nth(i).click();
    await checkPair(i);
  }
  await snap(p, "held");
  await buttons.nth(1).click();
  await checkPair(1);
  await q("#detail").click();
  await p.waitForFunction(() => {
    const v = document.querySelector("#fine");
    return v.readyState >= 2 && v.paused && !v.seeking && Math.floor(v.currentTime * 24) === 36;
  });
  assert.equal(await q("#fine-back").getAttribute("href"), "#frame-3538");
  await q("#loupe-close").click();
  await buttons.evaluateAll((b) => [b[3], b[1], b[4]].forEach((el) => el.click()));
  await checkPair(4);
  await q("#short").evaluate((v) => {
    v.muted = true;
  });
  await q("#in-short").click();
  await p.waitForFunction(() => {
    const v = document.querySelector("#short");
    return v.playbackRate === 0.25 && !v.paused && v.currentTime >= 10 && v.currentTime < 12;
  });
  assert.equal(await q("#short").evaluate((v) => v.duration), 70);
  assert.equal(await q("#holds button[aria-pressed=true]").count(), 0);
  await q("#comparison").evaluate(async (v) => {
    v.muted = true;
    await v.play();
  });
  assert.equal(await q("#short").evaluate((v) => v.paused), true);
  assert.equal(await q("#comparison").evaluate((v) => v.duration), 22);
  await q("audio").evaluate(async (v) => {
    v.muted = true;
    await v.play();
  });
  assert.equal(await q("#comparison").evaluate((v) => v.paused), true);
  assert.equal(await q("audio").evaluate((v) => v.duration), 300);
  await q("audio").evaluate((v) => v.pause());
  await q("#detail").click();
  await p.waitForFunction(() => {
    const v = document.querySelector("#fine");
    return v.readyState >= 2 && !v.paused && v.currentTime > 0;
  });
  assert.equal(await q("#fine").evaluate((v) => v.duration), 16);
  const assertSample = async (n, label, shotFrame) => {
    await p.waitForFunction((k) => {
      const v = document.querySelector("#fine");
      return v.paused && !v.seeking && Math.floor(v.currentTime * 24) === k;
    }, n);
    assert.equal(await q("#fine-clock").textContent(), "短片 " + label + " 帧");
    assert.equal(await q("#fine-back").getAttribute("href"), "#frame-" + shotFrame);
  };
  await q("#fine-cue").click();
  await assertSample(228, "298", 3586);
  const order = await q(".loupe-step").evaluate((el) =>
    ["#fine-prev", "#fine-next"].map((s) => el.querySelector(s).getBoundingClientRect().left),
  );
  assert(order[0] < order[1]);
  await snap(p, "loupe");
  await q("#fine-next").click();
  await assertSample(229, "298¼", 3586);
  await q("#fine-prev").click();
  await assertSample(228, "298", 3586);
  await p.keyboard.press("ArrowLeft");
  await assertSample(227, "297¾", 3585);
  await p.keyboard.press("ArrowRight");
  await assertSample(228, "298", 3586);
  assert.equal(await q("#loupe").evaluate((d) => d.scrollWidth <= d.clientWidth), true);
  await jump("#fine-back");
  assert.equal(await now(), 3585);
  assert.equal(await q("#loupe").isVisible(), false);
  await q("#detail").click();
  await q("#loupe-close").click();
  await p.waitForFunction(() => document.querySelector("#fine").paused);
  await q("details summary").click();
  assert.equal(await q("details a").count(), 11);
  for (const width of [320, 360, 390, 481, 560, 700, 840, 955, 980, 1200, 1680]) {
    await p.setViewportSize({ width, height: 860 });
    await fits(p);
  }
  await p.close();
  const direct = await open(index + "#shot-belly", width, height);
  const target = doc.shots.find((s) => s.slug === "belly");
  const atBelly = () =>
    direct.waitForFunction((t) => {
      const f = document.querySelector("#film");
      return f && !f.seeking && Math.floor(f.currentTime * 24) === t;
    }, target.first - 1);
  await atBelly();
  await direct.locator("#origin").click();
  await direct.waitForFunction(() => document.querySelector("#work")?.textContent === "虹桥");
  const back = direct.locator('a[href="../index.html#shot-belly"]').first();
  assert.equal(await back.count(), 1);
  if (!preview) {
    await back.click();
    await atBelly();
  }
  await direct.close();
  const exact = await open(index + "#frame-3586", width, height);
  await exact.waitForFunction(() => document.querySelector("#clock")?.textContent === "02:29:09");
  await exact.locator("#model").click();
  await exact.waitForFunction(() => document.querySelector("#model")?.dataset.ready === "pass");
  await exact.waitForFunction(
    () => document.querySelector("#watch-in-film")?.getAttribute("href") === "../index.html#frame-3586",
  );
  if (!preview) {
    await exact.locator("#watch-in-film").evaluate((a) => a.click());
    await exact.waitForFunction(() => document.querySelector("#clock")?.textContent === "02:29:09");
  }
  await exact.close();
  console.log(
    kind,
    "pass · oars, stepping, cue sheets, chapter loops, reading, model, offline assets & 11 widths",
  );
});
