// Verify the real media clock, optional captions and handscroll routes.
const {run}=require("./browser.cjs");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const {fileURLToPath}=require("node:url");
const preview=process.argv.includes("preview");
const rehearsal=process.argv.includes("tracks");
const file=rehearsal?".track-check.html":preview?".preview.html":"index.html";
run(async ({open,snap,kind})=>{
 const phone=kind==="webkit";
 const w=phone?390:1420,h=phone?844:920;
 const fits=async p=>{
  const [v,total]=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]);
  assert(total<=v+1,"page overflow "+v+" "+total);
  const bad=await p.evaluate(()=>Array.from(document.querySelectorAll("button, #thumbs .thumbLabel, .downloads a")).filter(el=>
    el.clientWidth>0&&(el.scrollWidth>el.clientWidth+2||el.getBoundingClientRect().right>innerWidth+1)).map(x=>x.textContent.slice(0,30)));
  assert.deepEqual(bad,[]);
 };
 const checkLocal=async p=>{
   if(preview||rehearsal)return;
   for(const url of await p.evaluate(()=>Array.from(document.querySelectorAll("a[href],img[src],video[src]"),el=>el.href||el.src).filter(u=>u.startsWith("file:")))){
    const local=fileURLToPath(url);
    assert(fs.existsSync(local),local);
   }
 };
 const p=await open(file,w,h);
 const q=s=>p.locator(s);
 await p.waitForFunction(()=>document.querySelector("#player").readyState>=1);
 const duration=await q("#player").evaluate(v=>v.duration);
 assert.equal(duration,300);
 const exact=async f=>{
    await p.waitForFunction(n=>{
       const v=document.querySelector("#player");
       return v.paused&&!v.seeking&&Math.abs(v.currentTime*24-(n-1))<.25
          &&document.querySelector("#frame").title.startsWith("第 "+n+" 帧 ");
    },f);
 };
 await fits(p);
 await checkLocal(p);
 assert.equal(await q("#acts button").count(),6);
 assert.equal(await q("#thumbs a").count(),8);
 assert.equal(await q("#scene").textContent(),"桥上有人喊了一声");
 await snap(p,"cover");
 await q("#player").evaluate(v=>v.muted=true);
 await q("#begin").click();
 await p.waitForFunction(()=>document.getElementById("player").currentTime>.21);
 await q("#player").evaluate(v=>v.pause());
 assert.equal(await q("#scene").textContent(),"野水疏林");
 assert.equal(await q("#begin").isHidden(),true);
 // AVFoundation exposes MP4 chapters as a separate TextTrack in WebKit.
 // Check every native chapter and every subtitle cue against its own clock.
 const trackData=await q("#player").evaluate(v=>Array.from(v.textTracks,t=>{
   const mode=t.mode;
   t.mode="hidden";
   const cues=Array.from(t.cues||[],c=>[c.startTime,c.endTime,c.text]);
   t.mode=mode;
   return {label:t.label,kind:t.kind,cues};
 }));
 const captions=trackData.filter(t=>t.kind==="captions"||t.kind==="subtitles");
 const labels=["普通话对白","人物与对白","English dialogue"];
 const subs=labels.map(label=>captions.find(t=>t.label===label));
 assert(subs.every(Boolean),"Missing subtitle menus");
 const native=captions.filter(t=>!subs.includes(t));
 assert([0,2].includes(native.length));
 assert(subs.every(t=>t.cues.length===47));
 assert(subs[1].cues[0][2].includes("赶脚人"));
 const expected=await p.evaluate(()=>["zh-Hans","zh-Hans.cc","en"].map(key=>
   SHOW.tracks[key].map(([a,b,s])=>[a/SHOW.fps,b/SHOW.fps,s])));
 assert.deepEqual(subs.map(t=>t.cues),expected);
 const chapters=trackData.filter(t=>t.kind==="chapters");
 // AVFoundation mirrors each optional tx3g track as a forced-only view.
 const forced=trackData.filter(t=>t.kind==="forced");
 assert([0,2].includes(forced.length));
 if(!preview){
   if(kind==="webkit")assert.equal(chapters.length,1);
   for(const t of chapters)assert.deepEqual(t.cues,await p.evaluate(()=>SHOW.acts.map(
     act=>[act.a,act.z,String(act.no).padStart(2,"0")+"  "+act.name])));
 }
 assert.equal(trackData.length,captions.length+chapters.length+forced.length);
 await q("#acts button").nth(2).click();
 await exact(2641);
 assert.equal(await q("#scene").textContent(),"汴水来舟");
 const folder=(preview||rehearsal)?"work/web":"review";
 assert.equal(await q("#comparison").getAttribute("href"),folder+"/sequence/03.jpg");
 await q("#thumbs a[data-watch='hull']").click();
 await exact(2881);
 assert.equal(await q("#scene").textContent(),"橹声");
 assert.equal(await q("#zoom").getAttribute("href"),"research/index.html#shot-hull");
 await p.keyboard.press("ArrowRight");await exact(2882);
 await p.keyboard.press("ArrowLeft");await exact(2881);
 await q("#back").click();await exact(2880);
 assert.equal(await q("#scene").textContent(),"牵缆");
 await q("#advance").click();await exact(2881);
 await p.evaluate(()=>location.hash="frame-2938");
 await exact(2938);
 assert.equal(await q("#frame").textContent(),"02:02:09");
 await snap(p,"hull");
 await p.evaluate(()=>location.hash="frame-3121");
 await exact(3121);
 await p.keyboard.press("c");
 const active=async label=>p.waitForFunction(title=>{
   const on=Array.from(document.querySelector("#player").textTracks).filter(t=>t.mode==="showing");
   return on.length===1 && on[0].label===title && on[0].activeCues?.length===1;
 },label);
 await active("普通话对白");
 const activeText=await q("#player").evaluate(v=>Array.from(v.textTracks).find(t=>t.mode==="showing").activeCues[0].text);
 assert(activeText.includes("当心桅杆"));
 await snap(p,"warning");
 await p.keyboard.press("c");await active("人物与对白");
 await p.keyboard.press("c");await active("English dialogue");
 await p.keyboard.press("c");await p.waitForFunction(()=>document.querySelector("#caption").value==="off");
 await p.evaluate(()=>location.hash="frame-2969");await exact(2969);
 await p.keyboard.press("l");
 assert.equal(await q("#repeat").getAttribute("aria-pressed"),"true");
 await q("#player").evaluate(v=>v.play());
 await p.waitForFunction(()=>{const v=document.querySelector("#player");return v.currentTime<122&&!v.seeking;});
 await q("#player").evaluate(v=>v.pause());
 assert.equal(await q("#scene").textContent(),"橹声");
 await p.keyboard.press("l");
 await q("#forward").click();await exact(2977);
 assert.equal(await q("#scene").textContent(),"赶集");
 await q("#prev").click();await exact(2881);
 await q("#all").click();assert.equal(await q("#thumbs a").count(),54);
 assert.equal(await q("#comparison").getAttribute("href"),folder+"/story.jpg");
 await checkLocal(p);
 for(const px of [320,375,414,667,768,1024,1060,1280,1600]){
   await p.setViewportSize({width:px,height:h});
   await fits(p);
   if(px===375)await snap(p,"small");
 }
 await q("#theatre").click();
 assert(await q("#reference").isHidden());await q("#theatre").click();
 assert(await q("#reference").isVisible());
 await q("#all").click();
 await q("#chapter").selectOption("6");
 assert.equal(await q("#thumbs a").count(),7);
 assert.equal(await q("#comparison").getAttribute("href"),folder+"/sequence/06.jpg");
 for(const n of [1,2,3,4,5,6])assert(fs.existsSync(folder+"/sequence/0"+n+".jpg"));
 {
    await q("[data-watch='avenue']").click();await exact(6985);
    await p.evaluate(()=>location.hash="frame-7200");await exact(7200);
    assert(await q("#advance").isDisabled());
    assert.equal(await q("#scene").textContent(),"街巷未尽");
 }
 await p.setViewportSize({width:w,height:h});
 const entries=await p.evaluate(()=>SHOW.shots.map(s=>[s.first,s.slug,s.title,s.image,s.original,s.scene]));
 assert.equal(entries.length,54);
 for(const [n,name,title,img,ref,scene] of entries){
    for(const x of [img,ref,scene])assert(fs.existsSync(x),x);
    if(n>duration*24)break;
    await p.evaluate(id=>location.hash="shot-"+id,name);
    await exact(n);
    assert.equal(await q("#scene").textContent(),title);
    assert.equal(await q("#seen b").textContent(),"原卷");
    assert.equal(await q("#move b").textContent(),"推演");
    assert.deepEqual(await p.evaluate(name=>{
      const shot=SHOW.shots.find(v=>v.slug===name);
      return ["seen","move"].map(k=>document.querySelector("#"+k+" span").textContent===shot[k]);
    },name),[true,true]);
    assert((await q("#fragment").getAttribute("src"))===ref);
    await p.waitForFunction(()=>{const img=document.getElementById("fragment");return img.complete&&img.naturalWidth>0;});
    await fits(p);
    if(["sedan","hull","avenue"].includes(name))await snap(p,"play-"+name);
 }
 console.log(kind,"screened",duration,"s, 54 references, 3 caption options, loop, frame step and all release shots");
 await p.close();
 const s=await open(file+"#shot-hull",w,h);
 await s.waitForFunction(()=>Math.abs(document.querySelector("#player").currentTime-120)<.02);
 assert.equal(await s.locator("#scene").textContent(),"橹声");
 await s.close();
});

