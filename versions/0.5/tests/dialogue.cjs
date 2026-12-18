// Audition all 18 real stem edits in both engines. Exercise the complete
// cue list, browser navigation, mobile layouts and competing media sources.
const assert=require("node:assert/strict");
const {run}=require("./browser.cjs");
const file=process.argv.includes("preview")?".preview.html":"index.html";
run(async({open,snap,kind})=>{
 const small=kind==="webkit";
 const p=await open(file+"#voices",small?390:1392,small?836:921);
 const q=s=>p.locator(s);
 p.setDefaultTimeout(13000);
 await p.evaluate(()=>document.querySelectorAll("video,audio").forEach(m=>m.muted=true));
 const {cues,segments}=await p.evaluate(()=>({cues:SHOW.dialogue,segments:SHOW.exchanges}));
 assert.equal(cues.length,47);
 assert.equal(new Set(cues.map(x=>x.person)).size,34);
 assert.equal(segments.length,18);
 assert.deepEqual(segments.flatMap(x=>x.members),cues.map(x=>x.id));
 const phrase=id=>q('#lines [href="#line-'+id+'"]');
 assert.equal(await q(".audition").count(),47);
 for(const width of [320,362,390,430,667,734,840,920,1010,1228,1735]){
    await p.setViewportSize({width,height:850});
    const bad=await p.evaluate(()=>[...document.querySelectorAll(".speechRow,.speechRow b,.speechRow span,.speechRow time,.voiceTop,#voiceName")].filter(x=>
       x.scrollWidth>x.clientWidth+1||x.getBoundingClientRect().right>innerWidth+1).map(x=>x.textContent));
    assert.deepEqual(bad,[],"Overflow at "+width);
    assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth));
 }
 await p.setViewportSize({width:small?390:1392,height:small?836:921});
 for(let i=1;i<=6;i++){
    await q("#voiceAct").selectOption(String(i));
    const group=cues.filter(c=>c.chapter===i);
    assert.equal(await q(".phrase").count(),group.length);
    assert.equal(await q(".voiceTop small").textContent(),group.length+" 句");
    for(const c of group){
       assert.equal(await phrase(c.id).locator("b").textContent(),c.role);
       assert.equal(await phrase(c.id).locator("span").textContent(),c.zh);
    }
 }
 await q("#voiceAct").selectOption("0");
 await q("#playEx").click();
 await p.waitForFunction(()=>document.querySelector("#sampler").currentTime>.12);
 assert.equal(await q("#sampler").evaluate(m=>m.duration),45);
 const waiting=async e=>p.waitForFunction(x=>{
    const s=document.querySelector("#solo"),v=document.querySelector("#player"),
          demo=document.querySelector("#sampler");
    return s.currentSrc.endsWith(x.file)&&!s.paused&&s.currentTime>.003&&v.paused&&demo.paused
       &&Math.abs(s.duration-x.seconds)<.06&&document.querySelector(".audition[aria-pressed=true]");
 },e);
 for(const e of segments){
    const tap=q(".audition[data-take='"+e.n+"']").first();
    await tap.click();
    await waiting(e);
    if(e.members.length>1){
       const i=e.members.length-1;
       await q("#solo").evaluate((m,t)=>{m.currentTime=t;},e.entries[i][1]+.08);
       await p.waitForFunction(id=>document.querySelector(".phrase[data-spoken]")?.hash==="#line-"+id,e.members[i]);
    }
    if(e.name==="隔水递绳")await snap(p,"stem");
    await tap.click();
    await p.waitForFunction(()=>document.querySelector("#solo").paused&&!document.querySelector(".phrase[data-spoken]"));
 }
 await q("#voiceAct").selectOption("3");
 await q(".audition").first().click();
 await waiting(segments[7]);
 await phrase("rope").click();
 await p.waitForFunction(()=>{
    const v=document.querySelector("#player");
    return v.currentTime>=131.57&&!v.paused&&document.querySelector("#solo").paused&&
      location.hash==="#line-rope"&&document.querySelector(".phrase[aria-current]")?.hash==="#line-rope";
 });
 await q("#caption").selectOption("zh-Hans.cc");
 await p.waitForFunction(()=>Array.from(document.querySelector("#player").textTracks)
       .some(t=>t.mode==="showing"&&t.activeCues?.[0]?.text?.includes("递绳人")));
 await q("#player").evaluate(v=>v.pause());
 await snap(p,"spoken");
 await q("#playEx").click();
 await p.waitForFunction(()=>!document.querySelector("#sampler").paused&&document.querySelector("#player").paused);
 await q("#voiceAct").selectOption("0");
 for(const c of cues){
    await p.evaluate(id=>location.hash="line-"+id,c.id);
    await p.waitForFunction(n=>{
       const v=document.querySelector("#player");
       return v.paused&&!v.seeking&&Math.abs(v.currentTime*24-n)<.20&&document.querySelector("#sampler").paused;
    },c.in-10);
 }
 await p.close();
 const tab=await open(file+"#line-order",small?390:1312,840);
 await tab.waitForFunction(()=>{
   const v=document.querySelector("#player"),order=SHOW.dialogue.find(c=>c.id==="order");
   return v.paused&&!v.seeking&&Math.abs(v.currentTime*24-order.in+10)<.2;
 });
 await tab.close();
 console.log(kind,"dialogue verified, 47 routes, 18 isolated exchanges, 34 roles, sample and movie");
});
