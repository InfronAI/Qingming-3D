"use strict";
// 96 theatrical exposures versus 384 native subframes from the same set.
// The paired reel contains a repeat and a hold for standalone viewing.
// Its first four seconds are the part that runs on the 24 fps clock here.
function oarViewer(movie,shot,jumpMain){
  const get=id=>document.getElementById(id);
  const dlg=get("study"), clip=get("sample"), range=get("still");
  const fps=24, first=shot.localFrame, n=(shot.z-shot.a)*fps;
  const pair="review/oars-in-motion.mp4", slow="review/oar-detail.mp4";
  const marks=[244,250,292,298,310,316];
  let fine=false, frame=0, need=null, back="";
  const stride=()=>fine?4:1;
  const limit=()=>n*stride()-1;
  const original=()=>first+Math.floor(frame/stride());
  const feature=()=>shot.first+original()-first;
  const clamp=x=>Math.max(0,Math.min(limit(),Math.round(x)));
  const poses=[];
  for(const [i,f] of marks.entries()){
    const b=document.createElement("button");
    b.textContent=f;
    b.setAttribute("aria-label","短片第 "+f+" 帧，"+(i%2?"白衣":"青衣")+"船工");
    b.addEventListener("click",()=>go((f-first)*stride()));
    get("poses").append(b);
    poses.push(b);
  }
  function readout(){
    const plate=original(), long=feature(), i=marks.indexOf(plate);
    range.value=String(frame);
    range.setAttribute("aria-valuetext","第 "+(frame+1)+" 格，共 "+(limit()+1)+" 格");
    get("reading").textContent=(frame+1)+" / "+(limit()+1);
    get("minus").disabled=frame===0;
    get("plus").disabled=frame===limit();
    get("correspond").href="#frame-"+long;
    get("correspond").textContent=(fine&&frame%4?"看正片相邻帧 ":"看正片第 ")+long+(fine&&frame%4?"　↗":" 帧　↗");
    for(let j=0;j<poses.length;j++)poses[j].setAttribute("aria-pressed",String(i===j));
    let note=i<0?"沿两只手看向桨柄，再看桨叶入水的位置。":
      "看"+(i%2?"白衣":"青衣")+"船工握桨的手。";
    if(fine){
      note="短片第 "+plate+" 帧"+(frame%4?"之后 "+(frame%4)+"/96 秒":"")+"。每格相隔 1/96 秒。";
    }else note="左侧为原片，右侧为修复版。"+note;
    get("explain").textContent=note;
  }
  function seek(){
    if(need===null||clip.readyState<1)return;
    const at=(need+.04)/fps;
    need=null;
    clip.currentTime=at;
  }
  function go(x){
    clip.pause();
    need=frame=clamp(x);
    readout();
    seek();
  }
  function mode(next,base){
    const prior=base===undefined?original():base;
    fine=next;
    get("paired").setAttribute("aria-pressed",String(!fine));
    get("fine").setAttribute("aria-pressed",String(fine));
    range.max=String(limit());
    const target=fine?slow:pair;
    clip.pause();
    if(clip.getAttribute("src")!==target){
      get("sampleError").hidden=true;
      clip.setAttribute("src",target);
      clip.preload="auto";
      clip.load();
    }
    go((prior-first)*stride());
  }
  function play(){
    if(!clip.paused){clip.pause();return;}
    if(frame>=limit())go(0);
    clip.play().catch(e=>{if(e.name!=="AbortError")get("sampleError").hidden=false;});
  }
  function tick(t){
    if(!dlg.open||need!==null||clip.paused||clip.seeking)return;
    if(t*fps>=limit()+.999){go(limit());return;}
    const value=clamp(Math.floor(t*fps+.0005));
    if(value!==frame){frame=value;readout();}
  }
  const anim=()=>{
    if(!dlg.open||clip.paused)return;
    tick(clip.currentTime);
    requestAnimationFrame(anim);
  };
  function show(){
    get("demo").textContent=clip.paused?"播放":"暂停";
    get("demo").setAttribute("aria-label",clip.paused?"播放动作":"暂停动作");
  }
  clip.addEventListener("loadedmetadata",seek);
  clip.addEventListener("play",()=>{show();requestAnimationFrame(anim);});
  clip.addEventListener("pause",show);
  clip.addEventListener("ended",()=>go(limit()));
  clip.addEventListener("error",()=>get("sampleError").hidden=false);
  clip.addEventListener("click",play);
  get("demo").onclick=play;
  get("minus").onclick=()=>go(frame-1);
  get("plus").onclick=()=>go(frame+1);
  get("fine").onclick=()=>mode(true);
  get("paired").onclick=()=>mode(false);
  range.addEventListener("input",()=>go(+range.value));
  get("shut").onclick=()=>dlg.close();
  dlg.addEventListener("keydown",e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    if(["ArrowLeft","ArrowRight"].includes(e.key)){
      e.preventDefault();go(frame+(e.key==="ArrowLeft"?-1:1));
    }else if(e.key===" "&&e.target.tagName!=="BUTTON"){
      e.preventDefault();play();
    }
  });
  dlg.addEventListener("close",()=>{
    clip.pause();
    if(/^#oar-\d+$/.test(location.hash)){
      try{history.replaceState(null,"",back||location.pathname);}catch(e){}
    }
  });
  get("correspond").onclick=e=>{
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();
    const at=feature();
    dlg.close();
    jumpMain(at,true);
    movie.focus({preventScroll:true});
  };
  function open(plate=298){
    movie.pause();
    if(!dlg.open){
      back=/^#oar-/.test(location.hash)?"":location.hash;
      dlg.showModal();
      dlg.scrollTop=0;
    }
    mode(false,plate);
  }
  get("inspectOar").onclick=()=>open();
  return {open};
}

