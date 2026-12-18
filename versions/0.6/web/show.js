(() => {
  "use strict";
  const data = window.SHOW;
  const fps = data.fps;
  const $ = selector => document.querySelector(selector);
  const $$ = selector => [...document.querySelectorAll(selector)];
  const movie = $("#movie"), word = $("#words"), rail = $("#list"), player = $("#player");
  const seek = $("#seek"), language = $("#captions"), role = $("#role");
  const headphones = new Audio();
  const padded = n => String(n).padStart(2, "0");
  const clock = n => padded(Math.floor(n/60)) + ":" + padded(Math.floor(n%60));
  const button = (b, on) => b.setAttribute("aria-pressed", String(!!on));
  const SVG = "http://www.w3.org/2000/svg";
  const node = (tag, css, label) => {
    const el = document.createElement(tag);
    if (css) el.className = css;
    if (label !== undefined) el.textContent = label;
    return el;
  };
  const symbol = name => {
    const svg = document.createElementNS(SVG, "svg");
    const use = document.createElementNS(SVG, "use");
    use.setAttribute("href", "#i-" + name);
    svg.append(use);
    return svg;
  };
  const icon = (el, name, label) => {
    el.querySelector("use").setAttribute("href", "#i-" + name);
    el.setAttribute("aria-label", label);
  };

  let cut = "story", film = data.story, panel = "new", person = "";
  let started = false, frame = 0, pending = null, loop = null;
  let shot, active, phrase, solo, toastTimer, anim = 0, lastBrowse = 0;
  const onScreen = (entries, f) => entries.find(e => f >= e.in && f < e.out);
  const locate = (program, f) => program.shots.find(s => f >= s.first-1 && f < s.last) || program.shots.at(-1);
  const limit = f => Math.min(film.seconds*fps-1, Math.max(0, Math.floor(f)));
  const offset = f => f === 0 ? 0 : (f+.18)/fps;
  const audioInfo = () => icon($("#mute"), movie.muted ? "muted" : "volume", movie.muted ? "取消静音" : "静音");
  function quietTracks() {
    for (const t of movie.textTracks) if (t.mode !== "disabled") t.mode = "disabled";
  }
  function toast(message) {
    const el = $("#toast");
    clearTimeout(toastTimer);
    el.textContent = message;
    el.hidden = false;
    toastTimer = setTimeout(() => el.hidden = true, 1800);
  }
  function reveal() {
    if (started) return;
    started = true;
    $("#start").hidden = true;
    movie.removeAttribute("poster");
    player.classList.remove("waiting");
  }
  function seePlayer() {
    const rect = player.getBoundingClientRect();
    if (rect.top < -5 || rect.bottom > innerHeight + 5) player.scrollIntoView({block:"start"});
  }
  function setAddress(fragment) {
    try { history.replaceState(null, "", "#" + fragment); } catch { /* Some private file contexts disallow History. */ }
  }
  function selectRow(force = false) {
    const target = panel === "lines" ? phrase?.id : shot?.id;
    if (!force && active?.dataset.key === target) return;
    if (active) {
      active.classList.remove("selected");
      active.removeAttribute("aria-current");
    }
    active = target ? rail.querySelector('[data-key="' + target + '"]') : null;
    if (active) {
      active.classList.add("selected");
      active.setAttribute("aria-current", "true");
      if (force || performance.now() - lastBrowse > 2500) {
        const r = rail.getBoundingClientRect(), a = active.getBoundingClientRect();
        if (a.top < r.top || a.bottom > r.bottom)
          rail.scrollTop += a.top - r.top - (r.height - a.height)*.4;
      }
    }
  }
  function sync(f, force = false) {
    f = limit(f);
    if (f === frame && !force) return;
    frame = f;
    const next = locate(film,frame);
    const t = frame/fps;
    seek.value = String(f);
    seek.setAttribute("aria-valuetext", clock(t) + " / " + film.time);
    $("#fill").style.width = (100*frame/(film.seconds*fps-1)) + "%";
    $("#timecode").textContent = clock(t) + ":" + padded(frame%fps);
    $("#elapsed").textContent = movie.ended ? film.time : clock(t);
    if (force || shot !== next) {
      shot = next;
      const chapter = film.chapters[shot.chapter-1];
      $("#act").textContent = chapter.name === shot.name ? "第 " + padded(shot.chapter) + " 章" : padded(shot.chapter) + "　" + chapter.name;
      $("#current").textContent = shot.name;
      $("#prev").disabled = shot.n === 1;
      $("#next").disabled = shot.n === film.shots.length;
    }
    const line = onScreen(film.lines, f);
    const mode = language.value;
    if (force || phrase !== line || mode === "cc") {
      phrase = line;
      let caption = "";
      if (mode === "cc") caption = onScreen(film.cc, f)?.cc || "";
      else if (mode !== "off") caption = line?.[mode] || "";
      if (word.textContent !== caption) word.textContent = caption;
      word.hidden = !caption;
      word.dataset.lang = mode;
    }
    selectRow(force);
  }
  function readPosition() {
    if (pending !== null || movie.seeking || !started) return;
    const f = Math.floor(movie.currentTime * fps + .0001);
    if (loop && f >= loop.last && (!movie.paused || movie.ended)) {
      jump(loop.first-1, true);
    } else sync(f);
  }
  function watch() {
    cancelAnimationFrame(anim);
    readPosition();
    if (!movie.paused) anim = requestAnimationFrame(watch);
  }
  function clearSolo() {
    if (solo) {
      solo.classList.remove("active");
      const b = solo.querySelector("button");
      icon(b, "listen", b.title);
      button(b,false);
      solo = null;
    }
    headphones.pause();
  }
  function hear(row, line) {
    const last = solo;
    clearSolo();
    if (last === row) return;
    movie.pause();
    solo = row;
    row.classList.add("active");
    const b = row.querySelector("button");
    icon(b, "pause", "停止试听");
    button(b, true);
    headphones.src = "assets/actors/" + line.id + ".wav";
    headphones.volume = movie.volume;
    // Headphone buttons explicitly audition one line. Preserve the film's mute setting.
    headphones.muted = false;
    headphones.play().catch(e => {
      if (e.name !== "AbortError") {clearSolo();toast("这句录音暂时无法播放");}
    });
  }
  function play() {
    clearSolo();
    reveal();
    if (movie.ended) movie.currentTime = 0;
    movie.play().catch(err => {
      if (err.name !== "AbortError") toast("请点播放键继续");
    });
  }
  function toggle() {
    if (movie.paused) play();
    else movie.pause();
  }
  function repeat(s) {
    loop = s;
    button($("#repeat"), !!s);
  }
  function jump(at, run = !movie.paused) {
    clearSolo();
    reveal();
    const f = limit(at), dest = locate(film,f);
    if (loop && dest.id !== loop.id) repeat(null);
    if (!run) movie.pause();
    if (movie.readyState >= 1) {
      pending = null;
      movie.currentTime = offset(f);
    } else pending = f;
    sync(f,true);
    if (run && movie.paused) play();
  }
  function choose(el, shotId, f, line) {
    el.href = "#" + cut + "-" + (line ? "line-" + line : shotId);
    el.addEventListener("click", event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      setAddress(el.hash.slice(1));
      jump(f,true);
      seePlayer();
    });
  }
  function showList() {
    clearSolo();
    rail.replaceChildren();
    active = null;
    rail.scrollTop = 0;
    $(".shelf").dataset.panel = panel;
    $(".filter").hidden = panel !== "lines";
    for (const b of $$("button[data-panel]")) button(b, b.dataset.panel === panel);
    for (const b of $$(".person")) button(b, panel === "lines" && b.dataset.actor === person);
    if (panel === "lines") {
      rail.setAttribute("aria-label", "按对白播放");
      const names = [...new Map([...data.cast.map(c => [c.id,c.name]), ...film.lines.map(l => [l.person,l.role])])];
      role.replaceChildren(new Option("全部人物", ""));
      for (const [id,who] of names)
        if (film.lines.some(l => l.person===id)) role.add(new Option(who,String(id)));
      if (![...role.options].some(o => o.value === person)) person = "";
      role.value = person;
      const lines = film.lines.filter(l => !person || String(l.person) === person);
      $("#count").textContent = lines.length + " 句";
      for (const l of lines) {
        const row = node("div","line");
        row.dataset.key = l.id;
        const a = node("a");
        choose(a,l.shot,Math.max(0,l.in-5),l.id);
        a.append(node("b","",l.role), node("time","",clock(l.start)), node("span","",l.zh));
        const listen = node("button");
        listen.title = "只听这句 · " + l.role + " · " + l.zh;
        listen.setAttribute("aria-label", listen.title);
        button(listen,false);
        listen.append(symbol("listen"));
        listen.addEventListener("click", () => hear(row,l));
        row.append(a,listen);
        rail.append(row);
      }
    } else {
      rail.setAttribute("aria-label", panel==="all" ? "按章节播放" : "按场播放");
      for (const s of film.shots) {
        if (panel === "new" && s.version !== "0.6") continue;
        const chapter = film.chapters[s.chapter-1];
        if (panel === "all" && chapter.id === s.id)
          rail.append(node("h3","group",padded(s.chapter) + "　" + chapter.name));
        const a = node("a","entry" + (panel === "all" ? " compact" : ""));
        if (panel === "new") {
          const img = node("img");
          img.alt = "";
          img.width = 90;
          img.src = data.gallery+"/stills/"+s.id+".jpg";
          a.append(img);
        } else a.append(node("span","",padded(s.n)));
        a.append(node("strong","",s.name), node("time","",clock(s.start)));
        a.dataset.key = s.id;
        choose(a,s.id,s.first-1);
        rail.append(a);
      }
    }
    selectRow(true);
  }
  function cast() {
    for (const c of data.cast) {
      const b = node("button","person");
      b.dataset.actor = String(c.id);
      b.title = "查看" + c.name + "的台词";
      b.setAttribute("aria-controls","list");
      const img = node("img"), desc = node("span");
      img.src = data.gallery + "/stills/" + c.id + ".jpg";
      img.alt = "";
      desc.append(node("b","",c.name),node("small","",c.note));
      b.append(img,desc);
      b.addEventListener("click",() => {
        person = panel === "lines" && person === b.dataset.actor ? "" : b.dataset.actor;
        panel = "lines";
        showList();
        const r = rail.getBoundingClientRect();
        if (r.top < 0 || r.bottom > innerHeight) $(".shelf").scrollIntoView({block:"center"});
        rail.focus({preventScroll:true});
      });
      $("#people").append(b);
    }
  }
  function loadFilm(name, f, start, run) {
    const selected = data[name];
    clearSolo();
    const changed = cut !== name;
    if (changed) movie.pause();
    cut = name;
    film = selected;
    const index = limit(f);
    seek.max = String(film.seconds*fps-1);
    $("#length").textContent = film.time;
    $("#failure a").href = film.src;
    $("#failure").hidden = true;
    for (const b of $$("[data-cut]")) button(b, b.dataset.cut === name);
    $("#points").replaceChildren();
    film.chapters.slice(1).forEach(c => {
      const marker = node("b");
      marker.style.left = (c.start / film.seconds * 100) + "%";
      $("#points").append(marker);
    });
    movie.setAttribute("aria-label","第三声 · " + film.label);
    if (changed) {
      pending = start ? index : null;
      movie.src = film.src;
      movie.load();
    }
    repeat(null);
    shot = locate(film, index);
    phrase = onScreen(film.lines,index);
    showList();
    sync(index, true);
    if (start) {
      if (!changed) jump(index,run);
      else {
        reveal();
        if (run) play();
      }
    }
  }
  function switchTo(name) {
    if (name === cut) return;
    const target = data[name];
    const same = target.shots.find(s => s.id === shot.id);
    const next = same || target.shots.find(s => s.master > shot.master) || target.shots.at(-1);
    const position = next.first-1 + (same ? frame-shot.first+1 : 0);
    loadFilm(name, position, started, !movie.paused);
    setAddress(name + (started ? "-"+next.id : ""));
    if (!same) toast("故事版从「" + next.name + "」接着放");
  }
  function route(initial = false) {
    let path = location.hash.slice(1);
    let name = path.startsWith("scroll") ? "scroll" : (path.startsWith("story") ? "story" : cut);
    path = path.replace(/^(story|scroll)(-|$)/,"").replace(/^shot-/,"");
    if (path === "resources") return;
    const lineMode = path.startsWith("line-");
    const find = key => lineMode ? data[key].lines.find(l => l.id === path.slice(5)) : data[key].shots.find(s => s.id === path);
    if (path && !find(name) && find("scroll")) name = "scroll";
    const target = find(name);
    if (target) {
      if (lineMode) {panel = "lines"; person = "";}
      else panel = target.version === "0.6" ? "new" : "all";
      loadFilm(name, lineMode ? target.in : target.first-1, true, false);
      if (!initial) seePlayer();
    } else if (!path && name !== cut) switchTo(name);
  }
  function downloads(key) {
    const host = $("#" + key + "Links"), program = data[key];
    host.className = "more";
    const add = (path, text, size) => {
      const a = node("a","",text);
      a.href = path;
      a.download = path.split("/").at(-1);
      if (size) a.append(node("small","",size + " MB"));
      host.append(a);
    };
    add(program.src,data.draft ? "试映样片" : "高清 MP4",program.size);
    if (!data.draft) add(program.share,"中文内嵌版",program.small);
    const base = "output/" + program.src.split("/").at(-1).replace(/\.mp4$/,".");
    for (const [id,language] of [["zh","中文"],["en","English"],["cc","人物与音效"]])
      add(base+id+".srt",language + " SRT");
    if (!data.draft) {
      const stem = "output/stems/" + (key === "story" ? "Story-" : "");
      add(base+"wav","电影原声");
      add(stem+"Dialogue.wav","对白分轨");
      add(stem+"Music-Effects.wav","音乐与环境声");
      add(base.slice(0,-1)+"-Edit.blend","剪辑工程");
    }
  }
  function caption() {
    $("#lang").textContent = {zh:"中文",en:"English",cc:"人物与音效",off:"无字幕"}[language.value];
    quietTracks();
    sync(frame, true);
  }
  function fullscreen() {
    return document.fullscreenElement === player || player.classList.contains("enlarged");
  }
  function fullState() {
    icon($("#full"),fullscreen() ? "restore" : "full",fullscreen() ? "退出全屏" : "全屏");
    document.body.style.overflow = fullscreen() ? "hidden" : "";
  }
  async function expand() {
    if (player.classList.contains("enlarged")) player.classList.remove("enlarged");
    else if (document.fullscreenElement) await document.exitFullscreen();
    else {
      try {await player.requestFullscreen();}
      catch {player.classList.add("enlarged");}
    }
    fullState();
  }
  function keyboard(e) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.isComposing) return;
    if (e.key === "Escape" && player.classList.contains("enlarged")) {expand();return;}
    if (e.target.matches("select")) return;
    if (e.key === " " && e.target.matches("button,summary")) return;
    if (e.target === seek && e.key.startsWith("Arrow")) return;
    switch (e.key.toLowerCase()) {
      case " ":
      case "k":toggle();break;
      case "arrowleft":
      case "arrowright":jump(frame + (e.key === "ArrowLeft"?-1:1)*(e.shiftKey?fps:1),false);break;
      case "l":$("#repeat").click();break;
      case "m":$("#mute").click();break;
      case "c":
        language.selectedIndex = (language.selectedIndex+1)%language.length;
        caption();
        toast($("#lang").textContent);
        break;
      case "f":expand();break;
      default:return;
    }
    e.preventDefault();
  }

  headphones.onended = clearSolo;
  movie.textTracks.addEventListener("addtrack",quietTracks);
  movie.textTracks.addEventListener("change",quietTracks);
  movie.addEventListener("loadedmetadata", () => {
    quietTracks();
    if (pending !== null) {
      const target = pending;
      pending = null;
      movie.currentTime = offset(target);
      sync(target,true);
    }
  });
  movie.addEventListener("play", () => {
    clearSolo();reveal();quietTracks();icon($("#play"),"pause","暂停");watch();
  });
  movie.addEventListener("pause", () => {icon($("#play"),"play","播放");readPosition();});
  movie.addEventListener("ended", () => {if (loop) jump(loop.first-1,true); else sync(film.seconds*fps-1,true);});
  movie.addEventListener("timeupdate", readPosition);
  movie.addEventListener("seeked", readPosition);
  movie.addEventListener("volumechange", audioInfo);
  movie.addEventListener("error", () => {if (movie.error?.code !== 1) $("#failure").hidden = false;});
  movie.addEventListener("click", toggle);
  for (const b of $$("[data-cut]")) b.addEventListener("click",() => switchTo(b.dataset.cut));
  for (const b of $$("button[data-panel]")) b.addEventListener("click",() => {
    panel = b.dataset.panel;
    if (panel === "lines") person = "";
    showList();
  });
  for (const event of ["wheel","touchstart","pointerdown"]) rail.addEventListener(event,() => lastBrowse=performance.now(),{passive:true});
  role.addEventListener("change", () => {person = role.value;showList();});
  $("#play").addEventListener("click",toggle);
  $("#start").addEventListener("click",play);
  $("#prev").addEventListener("click",() => jump(film.shots[Math.max(0,shot.n-2)].first-1));
  $("#next").addEventListener("click",() => jump(film.shots[Math.min(film.shots.length-1,shot.n)].first-1));
  seek.addEventListener("input",() => jump(+seek.value));
  $("#mute").addEventListener("click",() => {movie.muted = !movie.muted;headphones.muted = movie.muted;});
  $("#repeat").addEventListener("click",() => {repeat(loop ? null : shot);toast(loop ? "循环「"+shot.name+"」" : "已关闭循环");});
  $("#full").addEventListener("click", expand);
  document.addEventListener("fullscreenchange",fullState);
  language.addEventListener("change",caption);
  document.addEventListener("keydown",keyboard);
  window.addEventListener("hashchange",() => route());
  movie.controls = false;
  $("#controls").hidden = false;
  $("#start").hidden = false;
  cast();
  downloads("story");
  downloads("scroll");
  loadFilm("story",0,false,false);
  quietTracks();
  route(true);
})();
