/* Offline playback, navigation, cue-sheet and responsive layout checks.
   Uses the locally installed Chrome and WebKit with no web server. */
const u = require("node:assert/strict");
const {run} = require("./browser.cjs");
const {fileURLToPath} = require("node:url");
const fs = require("node:fs");
const file = process.argv.includes("--draft")?".preview.html":"index.html";
run(async ({open,snap,kind})=>{
  const narrow = kind === "webkit";
  const w = narrow?390:1390, h = narrow?844:970;
  const p = await open(file,w,h);
  p.setDefaultTimeout(27000);
  const get = s => p.locator(s);
  const state = () => p.evaluate(()=> {
    const v = document.querySelector("video");
    return [v.paused,v.currentTime,v.readyState,v.duration,document.querySelector("#words").textContent,location.hash];
  });
  const step = async n => {
    await p.evaluate(i => {
      const bar=document.querySelector("#seek");
      bar.value=String(i);
      bar.dispatchEvent(new Event("input"));
    },n);
    await at(n);
  };
  const at = async (n,time=null) => {
    try {
      await p.waitForFunction(([i,t]) => {
        const v = document.querySelector("video");
        return !v.seeking && v.readyState>=2 && (t===null || v.duration===t) &&
          Math.floor(v.currentTime*24+.0001)===i && Number(document.querySelector("#seek").value)===i;
      },[n,time]);
    } catch(e){console.error("Expected frame",n,"actual",await state());throw e;}
  };
  const running = async second => {
    try{
      await p.waitForFunction(t => {
        const v = document.querySelector("video");
        return !v.paused && !v.seeking && v.currentTime>t && v.currentTime<t+2.8;
      },second);
    }catch(e){console.error("Playback",second,"actual",await state());throw e;}
  };
  const pause = () => p.evaluate(()=>document.querySelector("video").pause());
  const select = name=>get("button[data-panel="+name+"]").click();
  const edition = name=>get("[data-cut="+name+"]").click();
  const cue = name=>get("#captions").selectOption(name);
  const role = id=>get("#role").selectOption(String(id));
  u.ok(await p.evaluate(()=>{
    const v = document.querySelector("video");
    return !v.muted && v.volume > 0;
  }),"Sound should be enabled when a viewer first presses play");
  const data = await p.evaluate(()=>{document.querySelector("video").muted = true;return window.SHOW;});
  u.equal(data.story.lines.length,65);
  u.equal(data.scroll.lines.length,98);
  // The page builds the download links when loaded, so inspect its DOM.
  for(const column of ["story","scroll"]){
    const links=await get("#"+column+"Links a").evaluateAll(list=>list.map(a=>a.href));
    u.equal(links.length,data.draft?4:9);
    for(const link of links)u.ok(fs.statSync(fileURLToPath(link)).size>0,link);
    if(!data.draft){
      u.ok(links[0].endsWith(data[column].src));
      u.ok(links[1].endsWith(data[column].share));
      u.ok(links[8].endsWith(data[column].src.replace(".mp4","-Edit.blend")));
    }
  }
  u.equal(await get(".entry").count(),9);
  u.equal(await get(".person").count(),5);
  u.equal(await get(".entry strong").first().textContent(),"蚂蚁听见了");
  u.equal(await get(".entry strong").last().textContent(),"爹，再来一回");
  await p.waitForFunction(()=>[...document.images].every(x=>x.complete && x.naturalWidth>0));
  await snap(p,"start");
  for(const width of [320,338,364,390,434,560,601,725,769,805,901,1020,1021,1060,1201,1280,1440,1920]){
    await p.setViewportSize({width,height:h});
    const spill = await p.evaluate(()=>{
      const a = [...document.querySelectorAll(".entry,.entry strong,.tools,.now p,.person,header,#editions,footer,.downloads,.more")];
      const bad = a.filter(e => e.scrollWidth>e.clientWidth+1 || e.getBoundingClientRect().right>innerWidth+1)
        .map(e => e.className+" "+e.scrollWidth+" / "+e.clientWidth);
      if(document.body.scrollWidth>innerWidth)bad.push("body");
      const list = document.querySelector("#list");
      if(innerWidth>1020 && list.scrollHeight>list.clientHeight+2)bad.push("hidden row");
      const player = document.querySelector("video").getBoundingClientRect();
      if(player.bottom>document.querySelector("#controls").getBoundingClientRect().top+1)bad.push("controls");
      return bad;
    });
    u.deepEqual(spill,[],width+"px layout "+spill);
  }
  await p.setViewportSize({width:w,height:h});
  await get("#start").click();
  await running(.26);await pause();
  await get('.entry[data-key="pact"]').click();
  await running(data.story.shots.find(x=>x.id==="pact").start+.7);
  await pause();
  const signal = data.story.lines.find(l=>l.id==="three");
  await step(signal.in+5);
  const text = ()=>get("#words").textContent();
  u.equal(await text(),signal.zh);
  await snap(p,"signal");
  await cue("en");u.equal(await text(),signal.en);
  await cue("cc");u.match(await text(),/阿川/);
  await cue("off");u.equal(await get("#words").isVisible(),false);
  await cue("zh");
  await p.evaluate(()=>document.activeElement.blur());
  await p.keyboard.press("ArrowRight");await at(signal.in+6);
  await p.keyboard.press("ArrowLeft");await at(signal.in+5);
  await p.keyboard.press("c");u.equal(await text(),signal.en);
  await p.keyboard.press("c");u.match(await text(),/第三声/);
  await p.keyboard.press("c");u.equal(await text(),"");
  await p.keyboard.press("c");u.equal(await text(),signal.zh);
  await edition("scroll");
  const again = data.scroll.lines.find(l=>l.id==="three");
  await at(again.in+5,450);u.equal(await text(),signal.zh);
  await select("all");
  u.equal(await get(".entry").count(),63);
  u.equal(await get(".group").count(),6);
  await select("lines");
  u.equal(await get(".line").count(),98);
  u.equal(await get("#role option").count(),39);
  u.deepEqual(await get(".line span").allTextContents(),data.scroll.lines.map(l=>l.zh));
  // Load every isolated voice in each playback engine without making
  // any sound. Reuse three elements to avoid the per-page media limit.
  const tested = await p.evaluate(async()=>{
    const lines=window.SHOW.scroll.lines.slice();
    const seen=[];
    async function verifyVoice(){
      const voice=new Audio();
      voice.muted=true;
      voice.preload="auto";
      while(lines.length){
        const clip=lines.shift();
        const file="assets/actors/"+clip.id+".wav";
        await new Promise((resolve,reject)=>{
          const timer=setTimeout(()=>reject(new Error("Timed out: "+file)),18000);
          voice.onloadeddata=()=>{clearTimeout(timer);resolve();};
          voice.onerror=()=>{clearTimeout(timer);reject(new Error("Cannot play "+file));};
          voice.src=file;
          voice.load();
        });
        if(!Number.isFinite(voice.duration) || Math.abs(voice.duration-clip.end+clip.start) > .001)
          throw new Error("Wrong duration for "+file+" ("+voice.duration+")");
        seen.push(clip.id);
      }
    }
    await Promise.all([verifyVoice(),verifyVoice(),verifyVoice()]);
    return seen.sort();
  });
  u.deepEqual(tested,data.scroll.lines.map(c=>c.id).sort());
  for(const c of data.cast){
    await get('[data-actor="'+c.id+'"]').click();
    u.equal(await get("#role").inputValue(),String(c.id));
    u.deepEqual(await get(".line span").allTextContents(),data.scroll.lines.filter(l=>l.person===c.id).map(l=>l.zh));
  }
  await role(9102);
  await get('.line[data-key="hawker"] button').click();
  await p.waitForSelector(".line.active");
  u.equal((await state())[0],true);
  await snap(p,"voices");
  u.equal(await p.evaluate(()=>document.querySelector("video").muted),true);
  await get('.line[data-key="hawker"] a').click();
  u.equal(await get(".line.active").count(),0);
  await running(381.1);
  await edition("story");await running(192.2);await pause();
  await select("lines");u.equal(await get(".line").count(),65);
  await cue("cc");
  const pair=data.story.cc.find(l=>l.cc==="［咚，咚］");
  await step(pair.in+1);u.equal(await text(),pair.cc);
  const waiting=data.story.shots.find(x=>x.id==="listen").first-1;
  await step(waiting+151);u.equal(await text(),"〔阿梨〕哥？");
  await step(waiting+152);u.equal(await text(),"［像一声口哨］");
  await snap(p,"waiting");
  await step(waiting+168);u.equal(await text(),"［吱呀，吱呀……］");
  const pay=data.story.shots.find(x=>x.id==="sale").first-1;
  await step(pay+254);u.equal(await text(),"［叮，铜钱落案］\n〔小七〕姐姐，给你钱！");
  await snap(p,"coin");
  await step(pay+288);u.equal(await text(),"［咚，咚］");
  await step(pay+289);u.equal(await text(),"［一声口哨］");
  await cue("zh");
  await select("new");
  const end=data.story.shots.find(s=>s.id==="answer");
  await step(end.last-9);
  await get("#repeat").click();
  await get("#play").click();
  await running(end.start+.1);await pause();
  u.equal(await get("#repeat").getAttribute("aria-pressed"),"true");
  await get("#repeat").click();
  await edition("scroll");await at(Number(await get("#seek").inputValue()),450);
  const extra=data.scroll.shots.find(s=>s.id==="hoof");
  await step(extra.first+11);
  await edition("story");
  await at(30*24,240);
  await step(5759);
  await get("#full").click();
  await p.waitForFunction(()=>document.fullscreenElement||document.querySelector(".enlarged"));
  await get("#full").click();
  await p.waitForFunction(()=>!document.fullscreenElement&&!document.querySelector(".enlarged"));
  await p.goto(p.url().split("#")[0]+"#scroll-line-voice");
  await at(data.scroll.lines.find(l=>l.id==="voice").in,450);
  u.match(await text(),/喊我一声/);
  await get("#mute").click();
  u.equal(await p.evaluate(()=>document.querySelector("video").muted),false);
  u.ok(await p.evaluate(()=>[...document.querySelector("video").textTracks].every(t=>t.mode==="disabled")));
  await p.close();
  const link=await open(file+"#story-line-ants",w,h);
  await link.waitForFunction(()=>document.querySelector("video").readyState>1 && !document.querySelector("video").seeking);
  u.equal(await link.locator("#words").textContent(),"蚂蚁听见了。");
  u.equal(await link.locator("#act").textContent(),"第 01 章");
  await snap(link,"ants");
  await link.close();
  console.log(kind,file,"OK · both cuts, 9 scenes, 38 people, 98 cues, 98 voice files, 18 widths, captions, stepping, loop, full-screen, deep links");
});
