const { run } = require("./browser.cjs"),
  assert = require("node:assert/strict");
run(async ({ open, snap, kind }) => {
  const narrow = kind === "webkit";
  const p = await open("studio/index.html", narrow ? 390 : 1370, narrow ? 844 : 835);
  const ready = (m) => p.waitForFunction((m) => document.querySelector("#model").dataset.ready === m, m);
  const q = (x) => p.locator(x);
  const idle = () =>
    p.evaluate(() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => ok()))));
  await ready("bridge");
  assert.equal(await q("#parts button").count(), 9);
  await q("#tint").click();
  await q("#keys button").nth(3).click();
  await idle();
  assert.equal(await q("#tc").textContent(), "08.0s");
  await snap(p, "split");
  await q("#keys button").first().click();
  await q("#presets button").nth(1).click();
  await idle();
  // Front orthographic projection. Test the top of the packed road
  // at its crown, 6.66 m over water and 3.46 m above the view centre.
  const b=await q("#model").boundingBox();
  const units=await q("#measure").evaluate(el=>parseFloat(el.textContent)/parseFloat(el.querySelector("span").style.width));
  await p.mouse.click(b.x+b.width/2,b.y+b.height/2-3.46/units);
  assert(await q("#picked").isVisible(), "select member");
  console.log("picked", await q("#pickedText").textContent());
  await q("#clear").click();
  await p.evaluate(() => document.querySelectorAll("#parts button").forEach((b) => b.click()));
  await q("#none").waitFor({ state: "visible" });
  await q("#none").click();
  await idle();
  assert.equal(await q("#parts [aria-pressed=true]").count(), 9);
  await q("#expand").click();
  await q("#reset").click();
  await q("#grid").click();
  await idle();
  assert(await q("#measure").isHidden());
  await q("#grid").click();
  await p.keyboard.press("Escape");
  for (const m of ["ship", "pass", "bridge"]) {
    await q('[data-mode="' + m + '"]').click();
    await ready(m);
    await q("#speed").click();
    await q("#play").click();
    const current = Number(await q("#moment").inputValue());
    await p.waitForFunction((a) => +document.getElementById("moment").value > a + 0.25, current);
    await q("#play").click();
    await p.evaluate(() => document.querySelectorAll("#presets button").forEach((b) => b.click()));
    await q("#reset").click();
    for (const t of m === "bridge" ? [0, 5, 8, 18] : [5, 31, 42.05, 51, 69]) {
      await q("#moment").evaluate((el, n) => {
        el.value = n;
        el.dispatchEvent(new Event("input"));
      }, t);
      await idle();
      assert.equal(Number.parseFloat(await q("#tc").textContent()), Number(t.toFixed(1)));
    }
    if (m === "ship") assert.equal(await q("#degrees").textContent(), "86.6°");
    if (m === "pass") {
      await q("#keys button").nth(3).click();
      await q("#parts button").nth(1).click();
      await q("#presets button").nth(1).click();
      await idle();
      await snap(p, "section");
    }
  }
  await p.evaluate(()=>location.hash="pass-12.375");
  await ready("pass");
  await p.waitForFunction(()=>document.querySelector("#watch-in-film").getAttribute("href")==="../index.html#frame-2938");
  const originalTiming=await p.evaluate(()=>STUDY.timing);
  assert.equal(originalTiming.length,16);
  for(const shot of originalTiming){
    assert.equal(shot.filmFrame,2641+24*shot.start);
    await q("#moment").evaluate((el,n)=>{el.value=n;el.dispatchEvent(new Event("input"));},shot.start);
    await idle();
    assert.equal(await q("#watch-in-film").getAttribute("href"),"../index.html#frame-"+shot.filmFrame);
  }
  for (const [width, height] of [
    [320, 568],
    [390, 844],
    [720, 375],
    [1024, 780],
    [1640, 1260],
  ]) {
    await p.setViewportSize({ width, height });
    await idle();
    assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
  assert.equal(await q("#model").evaluate((e) => e.getContext("webgl2").getError()), 0);
  console.log(kind, "studio · selection, layers, animation, time and sizes passed");
});
