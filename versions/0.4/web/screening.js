"use strict";
(() => {
  const q = id => document.getElementById(id);
  const {acts,shots,length,fps,last,tracks,offset,extent} = SHOW;
  const pad = x => String(x).padStart(2,"0");
  const time = x => pad(Math.floor(x/60))+":"+pad(Math.floor(x)%60);
  const clamp = (x,a,b)=>Math.min(b,Math.max(a,x));
  const video=q("player");
  const byName=Object.fromEntries(shots.map(row=>[row.slug,row]));
  const heading=["一","二","三","四","五","六"];
  const shortNotes=[
    "野水上一座小桥，驴队从树后露了头。沿着村路往前，轿夫抬着一乘插柳的小轿走来。",
    "顺着桩上绷紧的缆绳，望见岸上的货包。再循长纤往前，四个身影正在柳下使力。",
    "长篙伸向梁端，绳圈从桥栏放下。看船工怎样降桅、转舵，带着一船货物穿过桥孔。",
    "桥头传来驴蹄声，第二辆独轮车从脚店门前经过。在街边喝一盏茶的工夫，牛车也到了。",
    "两辆车在街口错开。平桥上有人探身看水，前方城门里，一队骆驼正往外走。",
    "正店前的杯盏，轿夫肩上的长杆，井口一桶刚提起的水。街上的人还在往来。"];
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
    if(hash.startsWith("shot-")){
      const s=byName[hash.slice(5)];
      if(s)jump(s.first,true,false);
    }else if(/^frame-\d+$/.test(hash))jump(Number(hash.slice(6)),true,false);
  }
  function subtitleOptions(){
    const langs={"zh-Hans":["中文图说","zh-Hans"],"zh-Hans.cc":["中文及音效","zh-Hans"],en:["English","en"]};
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
      for(const key of Object.keys(pool))pool[key].mode=select.value===key?"showing":"disabled";
      select.parentElement.dataset.on=String(select.value!=="off");
    };
    video.textTracks.addEventListener("change",()=>{
      select.value=Object.keys(pool).find(key=>pool[key].mode==="showing")||"off";
      select.parentElement.dataset.on=String(select.value!=="off");
    });
  }
  timeline();catalogue(1);sight(byName.scroll,true);display(1,true);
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
    if(q("study").open||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||/^(SELECT|INPUT|TEXTAREA)$/.test(e.target.tagName))return;
    const key=e.key.toLowerCase();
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

