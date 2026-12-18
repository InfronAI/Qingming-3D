// Verify every local reference, scroll stop, and direct link in a browser.
const { run } = require("./browser.cjs"),
  assert = require("node:assert/strict");
run(async ({ open, snap, kind }) => {
  const narrow = kind === "webkit";
  const p = await open("research/index.html", narrow ? 390 : 1380, narrow ? 844 : 910);
  const ready = async (id) => {
    await p.waitForFunction((v) => document.querySelector("#scroll").dataset.ready === v, id);
    assert(await p.locator("#loading").isHidden(), "not all panels available");
    assert(await p.locator("#file").getAttribute("href"));
  };
  const q = (s) => p.locator(s);
  const ofs = async () =>
    assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  await ready("S01");
  await ofs();
  const caption = () => q("#work").textContent();
  assert.equal(await caption(), "虹桥");
  await snap(p, "reader");
  await q("#onward").click();
  await ready("S01");
  assert.equal(await caption(), "桥市");
  await q("#backward").click();
  await ready("S01");
  const a = await q("#scope").evaluate((v) => parseFloat(v.style.width));
  await q("#more").click();
  await p.waitForFunction((v) => parseFloat(document.querySelector("#scope").style.width) < v, a);
  await q("#wide").click();
  await p.keyboard.press("Escape");
  assert(!(await p.evaluate(() => document.body.classList.contains("spread"))));
  await q("#reset").click();
  const box = await q("#map").boundingBox();
  await p.mouse.click(box.x + box.width * 0.104, box.y + box.height * 0.5);
  await p.waitForFunction(() => document.getElementById("work").textContent !== "虹桥");
  for (const roll of ["S01", "M01", "Q01"]) {
    await q('[data-roll="' + roll + '"]').click();
    const stops = await p.evaluate((r) => BOOK.stops.filter((s) => s.image === r), roll);
    for (let i = 0; i < stops.length; i++) {
      await q("#stops button")
        .nth(i)
        .evaluate((e) => e.click());
      await ready(roll);
      assert.equal(await caption(), stops[i].title);
      await ofs();
    }
  }
  await q("#types button").last().click();
  const ids = await q("#grid button").evaluateAll((nodes) => nodes.map((n) => n.dataset.key));
  for (const id of ids) {
    await q('[data-key="' + id + '"]').evaluate((e) => e.click());
    await ready(id);
    assert(
      await q("#code")
        .textContent()
        .then((s) => s.startsWith(id)),
    );
    await ofs();
  }
  assert.equal(ids.length, 52);
  await q("#compare").scrollIntoViewIfNeeded();
  await p.waitForFunction(() => document.querySelectorAll("#compare canvas").length === 5);
  for (const kind of ["#kinds", "#topics"]) {
    const buttons = q(kind + " button"),
      n = await buttons.count();
    for (let i = n - 1; i >= 0; i--) {
      const bb = buttons.nth(i);
      await bb.click();
      const expected = Number((await bb.textContent()).match(/[0-9]+$/)[0]);
      assert.equal(await q(kind === "#kinds" ? ".movie" : ".book").count(), expected);
      await ofs();
    }
  }
  for (const test of ["#R07", "#V09", "#S01-2", "#B10"]) {
    await p.evaluate((hash) => (location.hash = hash), test);
    if (test.startsWith("#R") || test.startsWith("#V")) await q(test).waitFor({ state: "visible" });
    else await ready(test.substring(1, 4));
  }
  await p.setViewportSize({ width: 1920, height: 540 });
  await q('[data-roll="S01"]').click();
  await q("#stops button").first().click();
  await ready("S01");
  assert.equal(await caption(), "郊野");
  await q("#stops button").last().click();
  await ready("S01");
  assert.equal(await caption(), "收卷");
  for (const size of [
    [320, 568],
    [375, 812],
    [667, 375],
    [812, 520],
    [980, 1380],
    [1536, 980],
  ]) {
    await p.setViewportSize({ width: size[0], height: size[1] });
    await p.evaluate(
      () => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => ok()))),
    );
    await ofs();
  }
  const shots=await p.evaluate(()=>BOOK.shots);
  assert.equal(shots.length,54);
  for(const shot of shots){
    await p.evaluate(s=>location.hash="shot-"+s,shot.slug);
    await p.waitForFunction(s=>document.querySelector("#work").textContent===s,shot.name);
    await ready("S01");
    assert.equal(await q("#edits a").first().getAttribute("href"),"../index.html#shot-"+shot.slug);
    assert.deepEqual(await q("#words .marginal strong").allTextContents(),["原卷","推演"]);
    assert.deepEqual(await q("#words .marginal span").allTextContents(),[shot.view,shot.added]);
    assert(shot.refs.includes("S01"));
    if (["barrow","inn","avenue"].includes(shot.slug)) {
      assert.equal(await q("#edits a").last().getAttribute("href"), "https://www.dpm.org.cn/forum_detail/99722.html");
    }
    await ofs();
  }
  console.log(kind, "all pictures, stops, 54 linked shots, lists and sizes passed", ids.length);
});
