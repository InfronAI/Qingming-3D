// Run the comparison against the two delivered reels. No external site.
const {run}=require("./browser.cjs");
const assert=require("node:assert/strict");
const preview=process.argv.includes("preview");
const file=preview?".preview.html":"index.html";
run(async({open,snap,kind})=>{
  const small=kind==="webkit";
  const page=await open(file+"#oar-298",small?390:1440,small?844:930);
  const q=s=>page.locator(s);
  const stop=async (frame,phase=0,fine=false)=>{
    const local=((frame-241)*(fine?4:1)+phase);
    await page.waitForFunction(k=>{
      const sample=document.querySelector("#sample");
      return sample.paused&&!sample.seeking&&sample.readyState>=2&&Math.abs(sample.currentTime*24-k)<.25;
    },local);
    assert.equal(+await q("#still").inputValue(),local);
    assert.equal(await q("#correspond").getAttribute("href"),"#frame-"+(frame+2640));
  };
  const fits=async()=>{
    const check=await q("dialog").evaluate(d=>[d.scrollWidth<=d.clientWidth+1,d.getBoundingClientRect().right<=innerWidth+1,d.getBoundingClientRect().top>=0]);
    assert.deepEqual(check,[true,true,true]);
  };
  await q("dialog").waitFor({state:"visible"});
  await stop(298);
  await fits();
  assert.equal(await q("#sample").evaluate(v=>v.duration),22);
  await snap(page,"pair");
  for(const n of [244,250,292,298,310,316]){
    const b=q("#poses button").filter({hasText:String(n)});
    await b.click();await stop(n);
    assert.equal(await b.getAttribute("aria-pressed"),"true");
  }
  await q("#fine").click();await stop(316,0,true);
  assert.equal(await q("#sample").evaluate(v=>v.duration),16);
  await page.keyboard.press("ArrowRight");await stop(316,1,true);
  await q("#minus").click();await stop(316,0,true);
  await q("#plus").click();await stop(316,1,true);
  await snap(page,"sample");
  await q("#paired").click();await stop(316);
  const glide=async n=>{
    await q("#still").evaluate((el,i)=>{el.value=i;el.dispatchEvent(new Event("input",{bubbles:true}));},n);
  };
  await glide(0);await stop(241);assert(await q("#minus").isDisabled());
  await glide(89);await stop(330);
  await q("#demo").click();await stop(336);assert(await q("#plus").isDisabled());
  await q("#demo").click();
  await page.waitForFunction(()=>{const v=document.querySelector("#sample");return !v.paused&&v.currentTime<2;});
  await q("#demo").click();
  await page.keyboard.press("Escape");await q("dialog").waitFor({state:"hidden"});
  assert(await q("#sample").evaluate(v=>v.paused));
  await q("#inspectOar").click();await stop(298);
  for(const [width,height] of [[320,568],[375,667],[700,375],[768,1024],[1120,710],[1700,1100]]){
    await page.setViewportSize({width,height});await fits();
  }
  await q("#correspond").click();
  await page.waitForFunction(()=>{
    const v=document.querySelector("#player");
    return !document.querySelector("#study").open&&!v.seeking&&Math.abs(v.currentTime-122.375)<.015;
  });
  assert.equal(await q("#scene").textContent(),"橹声");
  assert.equal(await q("#frame").textContent(),"02:02:09");
  await page.close();
  console.log(kind,"oars · six poses, sample steps, scrub, playback, modal and return to frame 2938 passed");
});

