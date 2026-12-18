"use strict";
(() => {
  const q = id => document.getElementById(id);
  const {acts,shots,length,fps,last,tracks,offset,extent} = SHOW;
  const pad = x => String(x).padStart(2,"0");
  const time = x => pad(Math.floor(x/60))+":"+pad(Math.floor(x)%60);
  const clamp = (x,a,b)=>Math.min(b,Math.max(a,x));
  const video=q("player");
  const preview=q("sampler");
  const cues=SHOW.dialogue;
  const solo=q("solo");
  const takes=SHOW.exchanges;
  const byLine=new Map(cues.map(c=>[c.id,c]));
  const exchange=new Map(takes.flatMap(e=>e.members.map(id=>[id,e])));
  let listening=null,heard=null,live=0;
  const lines=new Map();
  let lastWord=null;
  const byName=Object.fromEntries(shots.map(row=>[row.slug,row]));
  const heading=["一","二","三","四","五","六"];
  const shortNotes=[
    "野水上一座小桥，驴队从树后露了头。沿着村路往前，轿夫抬着一乘插柳的小轿走来。",
    "脚夫把一包货放上岸，回头又奔船上去。循着长纤望去，岸上四个人应声使劲。" ,
    "长篙伸向梁端，绳圈从桥栏放下。看船工怎样降桅、转舵，带着一船货物穿过桥孔。",
    "独轮车旁，一个过客险些擦着车轴。街角的茶棚里，两桌客人还在打趣。",
    "两辆车在街口错开。平桥上有人探身看水，前方城门里，一队骆驼正往外走。",
    "店家收住壶嘴，把杯盏推到客人手边。再往前，井边有人招呼着要搭把手。"];
  const films = [];
  let current=shots[0], no=1, poster=true, loop=null, desired=null, all=false, group=1;
  const sectionName=i=>"第"+heading[i-1]+"章";
  const active=(el,on)=>{
    if(on)el.setAttribute("aria-current","true");
    else el.removeAttribute("aria-current");
  };
  const node=(tag,cls,text)=>{
    const x=document.createElement(tag);
    if(cls)x.className=cls;
    if(text!==undefined)x.textContent=text;
    return x;
  };
  function timeline(){
    for(const a of acts){
      const b=node("button");
      b.dataset.slug=a.first;
      b.setAttribute("aria-label",sectionName(a.no)+"，"+a.name+"，"+time(a.a));
      b.append(node("time",null,time(a.a)),node("b",null,a.name));
      b.onclick=()=>jump(byName[a.first].first,true);
      q("acts").append(b);
      q("chapter").add(new Option(pad(a.no)+"　"+a.name,String(a.no)));
    }
  }
  function catalogue(index){
    group=index;
    const rows=shots.filter(s=>all||s.chapter===index);
    q("range").textContent=pad(rows[0].n)+" — "+pad(rows.at(-1).n);
    q("all").textContent=all?"分章看":"看全部 54 镜";
    q("all").setAttribute("aria-pressed",String(all));
    q("chapter").value=String(index);
    q("comparison").href=(SHOW.preview?"work/web/":"review/")+(all?"story.jpg":"sequence/"+pad(index)+".jpg");
    q("comparison").textContent=all?"六章选帧　↗":"本章原卷与分镜　↗";
    q("headings").textContent=all?"全卷分镜":acts[index-1].name;
    q("summary").textContent=all?"选择一镜，回到正片对应的时间。点开画卷局部，可对照宋本细看。":shortNotes[index-1];
    const sheet=document.createDocumentFragment();
    films.splice(0);
    for(const s of rows){
      if(all&&s.slug===acts[s.chapter-1].first)sheet.append(node("h3",null,sectionName(s.chapter)+"　"+acts[s.chapter-1].name));
      const a=node("a"), frame=node("span","thumbFrame"), pic=new Image();
      a.href="#shot-"+s.slug;
      a.dataset.watch=s.slug;
      a.title=s.note;
      a.setAttribute("aria-label",time(s.a)+"，镜 "+pad(s.n)+"，"+s.title);
      pic.alt=""; pic.width=768;pic.height=384;pic.loading="lazy";pic.decoding="async";pic.src=s.image;
      frame.append(pic,node("small",null,time(s.a)));
      const label=node("span","thumbLabel");
      label.append(node("span",null,pad(s.n)),node("strong",null,s.title));
      a.append(frame,label);sheet.append(a);films.push(a);
      active(a,!poster&&s===current);
    }
    q("thumbs").replaceChildren(sheet);
  }
  function sight(s,cover=false){
    const [x,y,w]=s.box;
    q("position").style.left=(x-extent[0])/(extent[1]-extent[0])*100+"%";
    q("position").style.width=w/(extent[1]-extent[0])*100+"%";
    q("fragment").src=s.original;
    q("fragment").alt="张择端《清明上河图》卷 · "+s.title;
    q("zoom").href="research/index.html#shot-"+s.slug;
    q("zoom").title="在宋本中看「"+s.title+"」";
    if(cover)return;
    q("act").textContent=sectionName(s.chapter)+"　"+acts[s.chapter-1].name;
    q("stamp").textContent="镜 "+pad(s.n)+" / "+shots.length;
    q("scene").textContent=s.title;
    q("seen").querySelector("span").textContent=s.seen;
    q("move").querySelector("b").textContent="推演";
    q("move").querySelector("span").textContent=s.move;
    q("sourceID").textContent="宋本局部";
    for(const a of q("acts").children)active(a,a.dataset.slug===acts[s.chapter-1].first);
    if(!all&&group!==s.chapter)catalogue(s.chapter);
    else for(const a of films)active(a,a.dataset.watch===s.slug);
  }
  function display(n,force=false){
    no=clamp(Math.floor(n),1,last);
    const i=no-1;
    highlightWord(i);
    q("frame").textContent=time(i/fps)+":"+pad(i%fps);
    q("frame").title="第 "+no+" 帧 / "+last+" 帧";
    q("back").disabled=no<=1;
    q("advance").disabled=no>=last;
    if(force||no<current.first||no>current.last){
      current=shots.find(s=>no>=s.first&&no<=s.last);
      q("prev").disabled=current.n===1;
      q("forward").disabled=current.n===shots.length;
      if(!poster)sight(current);
    }
  }
  function ready(){
    if(poster){
      poster=false;
      video.controls=true;
      q("begin").hidden=true;
      display(no,true);
    }
  }
  function play(){
    ready();
    if(video.ended)jump(loop?loop.first:1,false,false);
    const result=video.play();
    if(result)result.catch(e=>{if(e.name!=="AbortError")video.controls=true;});
  }
  function marker(next){
    try{history.replaceState(null,"","#"+next);}catch(e){}
  }
  function markLoop(s){
    loop=s;
    q("repeat").setAttribute("aria-pressed",String(!!s));
    q("repeat").title=s?("停止循环「"+s.title+"」　L"):"循环本镜　L";
  }
  function jump(n,scroll=false,mark=true,stop=true){
    stopSolo();
    preview.pause();
    if(stop)video.pause();
    ready();
    const target=clamp(Math.round(n),1,last);
    desired=target;
    display(target,true);
    if(loop&&loop!==current)markLoop(current);
    if(video.readyState>=1)seekTo(target);
    if(mark)marker(target===current.first?"shot-"+current.slug:"frame-"+target);
    if(scroll){
      const r=q("film").getBoundingClientRect();
      if(r.top< -4||r.top>innerHeight*.23)q("film").scrollIntoView({block:"start"});
    }
  }
  function seekTo(target){
    const t=(target-1+.04)/fps;
    video.currentTime=t;
    if(!video.seeking)desired=null;
  }
  const fromTime=t=>clamp(Math.floor(t*fps+.0005)+1,1,last);
  function update(t){
    if(poster||desired!==null||video.seeking)return;
    if(loop&&!video.paused&&t>=loop.z-.00001){
      const home=loop.first;
      jump(home,false,false,false);
      return;
    }
    display(fromTime(t));
  }
  function videoCallback(_,data){
    if(!video.paused && data.mediaTime>=video.currentTime-.14 && data.mediaTime<video.currentTime+.14)update(data.mediaTime);
    video.requestVideoFrameCallback(videoCallback);
  }
  function route(){
    const hash=location.hash.slice(1);
    if(/^oar-\d+$/.test(hash)){
      study.open(Number(hash.slice(4)));
      return;
    }
    if(q("study").open)q("study").close();
    if(hash.startsWith("line-")){
      const c=cues.find(item=>item.id===hash.slice(5));
      if(c)gotoCue(c,false);
    }else if(hash.startsWith("shot-")){
      const s=byName[hash.slice(5)];
      if(s)jump(s.first,true,false);
    }else if(/^frame-\d+$/.test(hash))jump(Number(hash.slice(6)),true,false);
  }
  function highlightWord(index){
    const c=cues.find(c=>c.in<=index && index<c.out);
    if(c===lastWord)return;
    if(lastWord && lines.has(lastWord))active(lines.get(lastWord),false);
    lastWord=c;
    if(c && lines.has(c) && !listening)active(lines.get(c),true);
  }
  function gotoCue(c,autoplay){
    preview.pause();
    markLoop(null);
    jump(c.in-9,true,false);
    marker("line-"+c.id);
    if(autoplay)play();
  }
  function light(c){
    if(c===heard)return;
    if(heard){
      const previous=lines.get(heard);
      if(previous){
        previous.removeAttribute("data-spoken");
        const tap=previous.nextElementSibling;
        if(tap!==listening?.tap){
          tap.removeAttribute("data-stop");
          tap.querySelector("use").setAttribute("href","#hear");
          tap.title=tap.getAttribute("aria-label");
        }
      }
    }
    heard=c;
    const line=lines.get(c);
    if(!line)return;
    line.dataset.spoken="true";
    const tap=line.nextElementSibling;
    if(tap!==listening?.tap){
      tap.dataset.stop="true";
      tap.querySelector("use").setAttribute("href","#stopHear");
      tap.title="停止「"+listening.e.name+"」";
    }
    const area=q("lines");
    const rr=line.getBoundingClientRect(),box=area.getBoundingClientRect();
    if(rr.top<box.top||rr.bottom>box.bottom)
      area.scrollTop+=rr.top-box.top-Math.min(rr.height,box.height*.23);
  }
  function stopSolo(){
    if(!listening)return;
    const tap=listening.tap;
    listening=null;
    cancelAnimationFrame(live);
    solo.pause();
    light(null);
    tap.setAttribute("aria-pressed","false");
    tap.title=tap.getAttribute("aria-label");
    tap.querySelector("use").setAttribute("href","#hear");
    q("soloStatus").textContent="";
    if(lastWord&&lines.has(lastWord))active(lines.get(lastWord),true);
  }
  function audition(e,tap){
    if(listening?.e===e){stopSolo();return;}
    stopSolo();
    video.pause();
    preview.pause();
    if(lastWord&&lines.has(lastWord))active(lines.get(lastWord),false);
    const play={e,tap};
    listening=play;
    tap.setAttribute("aria-pressed","true");
    tap.querySelector("use").setAttribute("href","#stopHear");
    tap.title="停止「"+e.name+"」";
    q("soloStatus").textContent="单听人声　"+e.name;
    solo.src=e.file;
    const fail=()=>{
      if(listening!==play)return;
      stopSolo();
      q("soloStatus").textContent="无法播放这段人声，请打开完整对白音轨。";
    };
    const follow=()=>{
      if(listening!==play)return;
      const t=solo.currentTime;
      const entry=e.entries.find((row,i)=>i===e.entries.length-1||t<e.entries[i+1][1]);
      light(byLine.get(entry[0]));
      live=requestAnimationFrame(follow);
    };
    const p=solo.play();
    if(p)p.catch(fail);
    follow();
  }
  function renderCues(){
    stopSolo();
    const choice=Number(q("voiceAct").value);
    const frag=document.createDocumentFragment();
    lines.clear();
    for(const c of cues){
      if(choice && choice!==c.chapter)continue;
      const row=node("div","speechRow");
      row.setAttribute("role","listitem");
      const line=node("a","phrase");
      line.href="#line-"+c.id;
      line.title="从「"+byName[c.shot].title+"」看起";
      line.append(node("time",null,time(c.at)),node("b",null,c.role),node("span",null,c.zh));
      const take=exchange.get(c.id);
      const tap=node("button","audition");
      tap.type="button";
      tap.title="单听「"+take.name+"」　"+take.members.length+" 句";
      tap.setAttribute("aria-label",tap.title);
      tap.setAttribute("aria-pressed","false");
      tap.dataset.take=take.n;
      tap.innerHTML='<svg class="i" aria-hidden="true"><use href="#hear"/></svg>';
      tap.onclick=()=>audition(take,tap);
      line.addEventListener("click",e=>{
        if(e.altKey||e.metaKey||e.ctrlKey||e.shiftKey||e.button!==0)return;
        e.preventDefault();
        gotoCue(c,true);
      });
      active(line,lastWord===c);
      lines.set(c,line);
      row.append(line,tap);
      frag.append(row);
    }
    q("lines").replaceChildren(frag);
    q("lines").scrollTop=0;
    q("voiceName").parentElement.nextElementSibling.querySelector("small").textContent=lines.size+" 句";
  }
  function spoken(){
    for(const a of acts)q("voiceAct").add(new Option(pad(a.no)+"　"+a.name,String(a.no)));
    q("voiceAct").onchange=renderCues;
    renderCues();
    const toggle=q("playEx");
    toggle.onclick=()=>{
      if(preview.paused){
        video.pause();
        const started=preview.play();
        if(started)started.catch(()=>{preview.controls=true;});
      }else preview.pause();
    };
    preview.addEventListener("play",()=>{
      stopSolo();
      video.pause();
      toggle.querySelector("span").textContent="暂停选段";
    });
    preview.addEventListener("pause",()=>toggle.querySelector("span").textContent="播放选段");
    video.addEventListener("play",()=>{stopSolo();preview.pause();});
    solo.addEventListener("ended",()=>{if(solo.ended)stopSolo();});
    solo.addEventListener("pause",()=>{if(solo.paused)stopSolo();});
    addEventListener("pagehide",stopSolo);
  }
  function subtitleOptions(){
    const langs={"zh-Hans":["普通话对白","zh-Hans"],"zh-Hans.cc":["人物与对白","zh-Hans"],en:["English dialogue","en"]};
    if(!window.VTTCue||!video.addTextTrack){q("caption").parentElement.hidden=true;return;}
    let pool={};
    for(const key of Object.keys(langs)){
      const [title,lang]=langs[key];
      const track=video.addTextTrack(key.endsWith(".cc")?"captions":"subtitles",title,lang);
      track.mode="hidden";
      for(const [a,b,text] of tracks[key]){
        const cue=new VTTCue(a/fps,b/fps,text);
        cue.align="center";
        cue.size=94;
        track.addCue(cue);
      }
      track.mode="disabled";
      pool[key]=track;
    }
    const select=q("caption");
    select.onchange=()=>{
      for(const t of Array.from(video.textTracks)){
        if(!Object.values(pool).includes(t)&&t.mode==="showing")t.mode="disabled";
      }
      for(const key of Object.keys(pool))pool[key].mode=select.value===key?"showing":"disabled";
      select.parentElement.dataset.on=String(select.value!=="off");
    };
    video.textTracks.addEventListener("change",()=>{
      select.value=Object.keys(pool).find(key=>pool[key].mode==="showing")||"off";
      select.parentElement.dataset.on=String(select.value!=="off");
    });
  }
  timeline();spoken();catalogue(1);sight(byName.look,true);display(1,true);
  q("all").onclick=()=>{all=!all;catalogue(current.chapter);};
  q("chapter").onchange=e=>{all=false;catalogue(Number(e.target.value));};
  q("begin").hidden=false;
  video.controls=false;
  q("begin").onclick=play;
  video.addEventListener("click",()=>{if(poster)play();});
  video.addEventListener("play",ready);
  video.addEventListener("error",()=>{q("begin").hidden=true;q("error").hidden=false;});
  video.addEventListener("timeupdate",()=>{if(!video.requestVideoFrameCallback||video.paused)update(video.currentTime);});
  video.addEventListener("loadedmetadata",()=>{if(desired!==null)seekTo(desired);});
  video.addEventListener("seeking",()=>{if(!poster&&desired===null)display(fromTime(video.currentTime));});
  video.addEventListener("seeked",()=>{
    desired=null;
    if(loop&&(video.currentTime<loop.a||video.currentTime>=loop.z))markLoop(null);
    update(video.currentTime);
  });
  video.addEventListener("ended",()=>{
    if(loop){jump(loop.first,false,false,false);play();}
    else display(last);
  });
  if(video.requestVideoFrameCallback)video.requestVideoFrameCallback(videoCallback);
  q("prev").onclick=()=>jump(shots[Math.max(0,current.n-2)].first);
  q("forward").onclick=()=>jump(shots[Math.min(current.n,shots.length-1)].first);
  q("back").onclick=()=>jump(no-1);
  q("advance").onclick=()=>jump(no+1);
  q("repeat").onclick=()=>{
    ready();
    markLoop(loop?null:current);
    if(loop&&(video.ended||no>=loop.last))jump(loop.first);
  };
  q("theatre").onclick=()=>{
    const on=document.body.classList.toggle("expanded");
    q("theatre").setAttribute("aria-pressed",String(on));
    q("theatre").querySelector("span").textContent=on?"对读":"宽屏";
  };
  document.addEventListener("click",e=>{
    const el=e.target.closest("[data-watch]");
    if(!el||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||e.button!==0)return;
    e.preventDefault();
    jump(byName[el.dataset.watch].first,true);
  });
  document.addEventListener("keydown",e=>{
    if(q("study").open||e.target===preview||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||/^(SELECT|INPUT|TEXTAREA)$/.test(e.target.tagName))return;
    const key=e.key.toLowerCase();
    if(key==="escape"&&listening){stopSolo();return;}
    if(key==="arrowleft"||key==="arrowright"){
      e.preventDefault();
      e.stopPropagation();
      const direction=key==="arrowleft"?-1:1;
      if(e.shiftKey)jump(shots[clamp(current.n-1+direction,0,shots.length-1)].first);
      else jump(no+direction);
    }else if(key==="l"&&!e.repeat){e.preventDefault();q("repeat").click();}
    else if(key==="c"&&!e.repeat){
      e.preventDefault();
      const s=q("caption");
      s.selectedIndex=(s.selectedIndex+1)%s.options.length;
      s.onchange();
    }else if(key===" "&&!e.repeat&&!/^(BUTTON|A|VIDEO)$/.test(e.target.tagName)){
      e.preventDefault();
      if(video.paused)play();else video.pause();
    }
  },true);
  const study=oarViewer(video,byName.hull,jump);
  subtitleOptions();
  addEventListener("hashchange",route);
  route();
})();

