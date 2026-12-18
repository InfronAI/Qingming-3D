"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const { chapters, mainCount, movies, captions, route, stops } = JSON.parse($("data").textContent);
  const main = chapters.slice(0, mainCount);
  const editions = ["master", "old", "pair"];
  const v = $("film"),
    range = $("scrub"),
    player = $("player");
  const entries = Array.from($("entries").children);
  const toggles = [...document.querySelectorAll("button[data-mode]")];
  const pad = (n, length = 2) => String(n).padStart(length, "0");
  const code = (n) =>
    [Math.floor(n / 1440), Math.floor(n / 24) % 60, n % 24].map((x) => pad(x)).join(":");
  const clamp = (n, hi) => Math.min(hi, Math.max(0, n));
  const pressed = (id, on) => $(id).setAttribute("aria-pressed", String(on));
  const icon = (id, ref, name, key) => {
    $(id)
      .querySelector("use")
      .setAttribute("href", "#i-" + ref);
    $(id).setAttribute("aria-label", name);
    $(id).title = name + "（" + key + "）";
  };
  const bridge = (id) => ["gray", "environment", "city"].includes(id);
  const subject = (id) => (bridge(id) ? "city" : id === "slowcoin" ? "coin" : id);
  const coinTake = (id) => subject(id) === "coin";
  const clipTitles = {
    gray: "虹桥灰模",
    environment: "虹桥空景",
    city: "舟过虹桥",
    coin: "掌中钱",
    slowcoin: "铜钱慢镜",
    ducks: "双鸭戏水",
  };
  const nameOf = (mode) =>
    clipTitles[mode] || toggles.find((b) => b.dataset.mode === mode).textContent.trim();
  let mode = "master",
    frame = 0,
    length = 1440,
    shot = null;
  let loop = null,
    pending = null,
    settling = 0,
    follow = 0,
    version = 0,
    dragging = false,
    resume = false;
  let cc = false,
    speed = 1,
    armed = false,
    savedFrame = 0,
    savedMode = "master";
  const minute = () => editions.includes(mode);
  const current = (i) =>
    minute()
      ? main.find((q) => i < q.start + q.length)
      : chapters.find((q) => q.id === (bridge(mode) ? "city" : mode));
  const base = (q) => (minute() ? q.start : 0);
  const full = () =>
    Boolean(
      document.fullscreenElement ||
      document.webkitFullscreenElement ||
      player.classList.contains("theater"),
    );
  const captionTrack =
    typeof VTTCue === "function" ? v.addTextTrack("captions", "画面与声音说明", "zh-Hans") : null;

  function loadCaptions() {
    const cues = captions[mode];
    $("cc").disabled = !captionTrack || !cues;
    $("cc").title = !cues ? "字幕随精修版和独立短镜提供" : "画面与声音说明（C）";
    pressed("cc", cc && !$("cc").disabled);
    if (!captionTrack) return;
    captionTrack.mode = "hidden";
    for (const cue of Array.from(captionTrack.cues || [])) captionTrack.removeCue(cue);
    for (const [a, b, text] of cues || []) captionTrack.addCue(new VTTCue(a / 24, b / 24, text));
    captionTrack.mode = cc && cues ? "showing" : "hidden";
  }

  function reveal(el) {
    const list = el.parentElement;
    const b = el.getBoundingClientRect(),
      area = list.getBoundingClientRect();
    if (b.bottom > area.bottom + 1) list.scrollTop += b.bottom - area.bottom;
    else if (b.top < area.top - 1) list.scrollTop -= area.top - b.top;
    if (b.right > area.right + 1) list.scrollLeft += b.right - area.right;
    else if (b.left < area.left - 1) list.scrollLeft -= area.left - b.left;
  }
  // A vertical list becomes a horizontal rail when the display rotates.
  // Move only the rail, leaving the viewer's scroll position untouched.
  let reflow;
  window.addEventListener("resize", () => {
    cancelAnimationFrame(reflow);
    reflow = requestAnimationFrame(() => {
      const selected = document.querySelector(
        '#entries:not([hidden]) [aria-current="true"], #beats:not([hidden]) [aria-current="true"]',
      );
      if (selected) reveal(selected);
    });
  });
  function revealPicture() {
    const rect = player.getBoundingClientRect();
    if (rect.top < -1 || rect.bottom > innerHeight + 1) player.scrollIntoView({ block: "nearest" });
  }
  function goto(i) {
    seek(i, true);
    revealPicture();
  }
  // Hold the last decoded picture until the matching view from the new
  // print is ready. The canvas only displays pixels and is never read back.
  let videoFrame = 0,
    fallback = 0;
  function stopWatching() {
    clearTimeout(fallback);
    if (videoFrame) v.cancelVideoFrameCallback(videoFrame);
    videoFrame = 0;
  }
  function freezeView(keep) {
    stopWatching();
    const overlay = $("hold");
    if (!keep) {
      overlay.hidden = true;
      return;
    }
    if (v.readyState < 2 || !armed || !v.videoWidth) return;
    try {
      overlay.width = v.videoWidth;
      overlay.height = v.videoHeight;
      overlay.getContext("2d").drawImage(v, 0, 0);
      overlay.hidden = false;
    } catch {
      overlay.hidden = true;
    }
  }
  // A seeked event can arrive while the compositor is still showing frame 0.
  // Observe the picture submitted for display, not just the playback clock.
  function watchView() {
    if ($("hold").hidden || !v.requestVideoFrameCallback) return;
    const token = version;
    function presented(_, meta) {
      if (token !== version) return;
      const target = v.paused ? frame : Math.floor(v.currentTime * 24);
      const delta = Math.abs(Math.round(meta.mediaTime * 24) - target);
      if (pending === null && !v.seeking && delta <= (v.paused ? 0 : 2)) {
        stopWatching();
        $("hold").hidden = true;
      } else {
        videoFrame = v.requestVideoFrameCallback(presented);
      }
    }
    videoFrame = v.requestVideoFrameCallback(presented);
  }
  function unfreeze() {
    if ($("hold").hidden) return;
    const token = version;
    const revealReady = () => {
      if (token === version && !v.seeking && v.readyState >= 2 && pending === null) {
        stopWatching();
        $("hold").hidden = true;
      }
    };
    if (videoFrame) {
      // Paused or background players may suppress frame callbacks.
      clearTimeout(fallback);
      fallback = setTimeout(revealReady, 800);
    } else requestAnimationFrame(() => requestAnimationFrame(revealReady));
  }

  const path = route.map(([x, y]) => x + "," + y);
  for (const id of ["track", "trackShadow"]) $(id).setAttribute("points", path.join(" "));
  for (const n of stops) {
    const [x, y] = route[n - 1];
    const b = document.createElement("button");
    b.style.left = (x + 63) / 10 + "%";
    b.style.top = y / 15 + "%";
    b.textContent = pad(n, 3);
    b.setAttribute("aria-label", "第 " + n + " 帧");
    b.dataset.frame = n;
    b.onclick = () => goto(n - 1);
    $("stops").append(b);
  }
  function locate(e) {
    const rect = $("riverMap").getBoundingClientRect();
    const y = ((e.clientY - rect.top) / rect.height) * 1500;
    let best = 0;
    for (let i = 1; i < route.length; i++) {
      if (Math.abs(route[i][1] - y) < Math.abs(route[best][1] - y)) best = i;
    }
    seek(best, true);
  }
  const map = $("riverMap");
  map.addEventListener("pointerdown", (e) => {
    if (e.target.closest("button") || !e.isPrimary || e.button !== 0) return;
    map.setPointerCapture(e.pointerId);
    locate(e);
  });
  map.addEventListener("pointermove", (e) => {
    if (map.hasPointerCapture(e.pointerId)) locate(e);
  });
  map.addEventListener("pointerup", (e) => {
    if (map.hasPointerCapture(e.pointerId)) revealPicture();
  });
  function drawRoute(i) {
    const [x, y, z, angle] = route[i];
    $("sensor").setAttribute("transform", "translate(" + x + " " + y + ") rotate(" + angle + ")");
    $("covered").setAttribute("points", path.slice(0, i + 1).join(" "));
    $("position").textContent = "高度 " + z.toFixed(2) + " m";
    for (const el of $("stops").children)
      el.setAttribute("aria-current", String(+el.dataset.frame === i + 1));
  }

  function guide(q) {
    const river = bridge(mode);
    $("entries").hidden = !minute();
    $("modes").hidden = !minute();
    $("takes").hidden = minute();
    $("stageBar").hidden = !river;
    $("coinBar").hidden = !coinTake(mode);
    $("mapView").hidden = !river;
    $("beats").hidden = minute() || river;
    $("sound").disabled = mode === "gray" || mode === "environment" || mode === "slowcoin";
    $("sound").title = $("sound").disabled ? "无声预览" : v.muted ? "开启声音（M）" : "静音（M）";
    $("listTitle").textContent = river ? "摄影机位置" : minute() ? "镜头目录" : "动作分解";
    document
      .querySelectorAll("[data-stage]")
      .forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.stage === mode)));
    document
      .querySelectorAll("[data-take]")
      .forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.take === subject(mode))));
    if ($("beats").hidden) return;
    $("position").textContent = q.length + " 帧";
    const rail = $("beats");
    rail.replaceChildren();
    for (const [n, label] of q.moments) {
      const b = document.createElement("button");
      b.className = "entry";
      b.dataset.frame = n;
      const im = document.createElement("img");
      im.src = "output/gallery/" + q.id + "-" + n + ".jpg";
      im.alt = "";
      const name = document.createElement("span"),
        time = document.createElement("time");
      name.textContent = label;
      time.textContent = pad(n, 3) + " 帧";
      b.append(im, name, time);
      b.onclick = () => goto(n - 1);
      rail.append(b);
    }
    rail.scrollLeft = rail.scrollTop = 0;
  }

  function showShot(q) {
    shot = q;
    const index = main.indexOf(q);
    $("shotNo").textContent = mode === "slowcoin" ? "慢镜" : index < 0 ? "番外" : pad(index + 1);
    $("title").textContent = mode === "slowcoin" ? "掌中钱" : q.name;
    $("position").textContent = index < 0 ? "番外" : pad(index + 1) + " / " + main.length;
    const label = mode === "old" ? "精修版细节　" : "";
    const notes = {
      gray: "灰模只保留体块，方便检查船的位置、过桥高度和运镜节奏。此段无声。",
      environment: "先看桥的结构、店铺和河道，桥上的摊位与人群留到成片。此段无声。",
    };
    $("desc").textContent = notes[mode] || label + q.note;
    guide(q);
    $("photo").title = "精修版 · " + q.name + " · 第 " + q.pick + " 帧";
    entries.forEach((el, i) => {
      if (i === index) el.setAttribute("aria-current", "true");
      else el.removeAttribute("aria-current");
    });
    if (minute() && index >= 0) reveal(entries[index]);
    const group = $("moments");
    group.replaceChildren();
    for (const [n, name] of q.moments) {
      const b = document.createElement("button"),
        c = document.createElement("span");
      b.textContent = name;
      c.textContent = pad(n, 3);
      b.append(c);
      b.dataset.frame = n;
      b.title = "第 " + n + " 帧 · " + code(base(q) + n - 1);
      b.addEventListener("click", () => goto(base(q) + n - 1));
      group.append(b);
    }
    if (minute() && (q.id === "city" || q.id === "coin")) {
      const b = document.createElement("button");
      b.className = "jumpRiver";
      b.textContent = q.id === "coin" ? "慢镜细看" : "搭景对照";
      b.onclick = () => {
        switchTo(q.id === "coin" ? "slowcoin" : "city", frame - q.start, false);
        revealPicture();
      };
      group.append(b);
    }
  }

  function render(i, force = false) {
    i = clamp(i, length - 1);
    if (!force && i === frame && shot) return;
    frame = i;
    const q = current(i);
    if (q !== shot || force) showShot(q);
    const n = i - base(q) + 1;
    if (bridge(mode)) drawRoute(i);
    if (!minute() && !bridge(mode)) {
      const list = Array.from($("beats").children);
      const active = list.filter((b) => Number(b.dataset.frame) <= n).at(-1);
      for (const b of list) {
        const was = b.getAttribute("aria-current") === "true";
        b.setAttribute("aria-current", String(b === active));
        if (b === active && !was) reveal(b);
      }
    }
    $("clock").textContent = code(i);
    range.value = i;
    range.setAttribute("aria-valuetext", q.name + "，第 " + n + " 帧");
    $("filled").style.width = (100 * i) / (length - 1) + "%";
    $("local").textContent = pad(n, 3) + " / " + pad(q.length, 3) + " 帧";
    for (const b of $("moments").children) {
      if (Number(b.dataset.frame) === n) b.setAttribute("aria-current", "true");
      else b.removeAttribute("aria-current");
    }
  }

  function cuts() {
    range.max = length - 1;
    $("end").textContent = code(length);
    $("cuts").replaceChildren();
    if (minute())
      for (const q of main.slice(1)) {
        const mark = document.createElement("i");
        mark.style.left = (100 * q.start) / (length - 1) + "%";
        $("cuts").append(mark);
      }
  }

  function sync() {
    if (pending !== null || v.seeking || dragging || !armed || !v.readyState) return;
    const i = Math.floor(v.currentTime * 24 + 0.00001);
    if (!v.paused && loop && i >= base(loop) + loop.length) {
      seek(base(loop));
      return;
    }
    render(i);
  }
  function tick() {
    sync();
    if (!v.paused) follow = requestAnimationFrame(tick);
  }
  function showMovie() {
    armed = true;
    $("start").hidden = true;
    v.removeAttribute("poster");
  }
  // In WebKit an immediate seek can update currentTime while the decoder
  // presents the last playing frame. Give the pause a paint before seeking.
  // Several key presses during that paint keep just the latest destination.
  function finishPause() {
    cancelAnimationFrame(settling);
    settling = 0;
    applySeek();
  }
  function pauseMovie() {
    if (v.paused) return;
    v.pause();
    cancelAnimationFrame(settling);
    settling = requestAnimationFrame(() => {
      settling = requestAnimationFrame(finishPause);
    });
  }
  function applySeek() {
    if (pending === null || settling || v.readyState < 1) return;
    const i = pending;
    pending = null;
    // A fraction of a frame avoids seeking to the previous picture on
    // decoders whose presentation timestamps are rounded to milliseconds.
    v.currentTime = i === 0 ? 0 : (i + 0.18) / 24;
  }
  function seek(i, pause = false) {
    if (pause) pauseMovie();
    showMovie();
    pending = clamp(i, length - 1);
    if (loop) loop = current(pending);
    render(pending);
    applySeek();
  }
  function play() {
    if (v.ended || (frame === length - 1 && v.paused)) seek(loop ? base(loop) : 0);
    if (settling) finishPause();
    showMovie();
    const token = version;
    v.play().catch((e) => {
      if (token === version && e.name !== "AbortError" && !v.error) $("start").hidden = false;
    });
  }
  function toggle() {
    if (v.paused) play();
    else pauseMovie();
  }
  function switchTo(id, target, run) {
    const wasMovie = minute();
    const newMovie = editions.includes(id);
    if (wasMovie) {
      savedFrame = frame;
      savedMode = mode;
    }
    const next = target ?? (newMovie ? savedFrame : 0);
    const playing = run ?? (!v.paused && !v.ended);
    if (id === mode) {
      if (target !== undefined) seek(next);
      if (playing) play();
      return;
    }
    const sameStudy = (bridge(id) && bridge(mode)) || (coinTake(id) && coinTake(mode));
    freezeView(sameStudy || (newMovie && wasMovie));
    version++;
    cancelAnimationFrame(settling);
    settling = 0;
    v.pause();
    mode = id;
    length = newMovie ? 1440 : current(0).length;
    if ((!newMovie || !wasMovie) && !sameStudy) {
      loop = null;
      pressed("loop", false);
    }
    toggles.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === subject(id))));
    $("save").href = movies[id];
    $("message").hidden = true;
    cuts();
    v.src = movies[id];
    v.setAttribute("aria-label", "汴水一日 · " + nameOf(id));
    v.load();
    watchView();
    v.playbackRate = speed;
    loadCaptions();
    render(next, true);
    seek(next);
    if (playing) play();
  }

  v.addEventListener("loadedmetadata", () => {
    applySeek();
    v.playbackRate = speed;
    loadCaptions();
  });
  v.addEventListener("error", () => {
    if (v.error) {
      stopWatching();
      $("hold").hidden = true;
      $("message").hidden = false;
      $("start").hidden = true;
    }
  });
  v.addEventListener("play", () => {
    showMovie();
    icon("play", "pause", "暂停", "空格");
    cancelAnimationFrame(follow);
    follow = requestAnimationFrame(tick);
  });
  v.addEventListener("pause", () => {
    cancelAnimationFrame(follow);
    icon("play", "play", "播放", "空格");
    sync();
  });
  v.addEventListener("ended", () => {
    if (loop) {
      seek(base(loop));
      play();
    } else {
      render(length - 1);
      $("start").hidden = false;
      $("start").setAttribute("aria-label", "重新播放");
    }
  });
  for (const e of ["timeupdate", "seeked"]) v.addEventListener(e, sync);
  for (const e of ["canplay", "loadeddata", "seeked", "playing"]) v.addEventListener(e, unfreeze);
  for (const b of toggles)
    b.addEventListener("click", () => {
      const id = b.dataset.mode;
      if (editions.includes(id)) switchTo(id);
      else {
        switchTo(id, 0, true);
        document.querySelector("header").scrollIntoView({ block: "start" });
      }
    });
  $("returnFilm").onclick = () => switchTo(savedMode, savedFrame);
  for (const b of document.querySelectorAll("[data-stage]"))
    b.onclick = () => {
      switchTo(b.dataset.stage, frame);
      revealPicture();
    };
  for (const b of document.querySelectorAll("[data-take]"))
    b.onclick = () => {
      if (b.dataset.take !== subject(mode)) switchTo(b.dataset.take, 0);
    };
  entries.forEach((el, i) =>
    el.addEventListener("click", () => {
      const first = main[i].start;
      if (minute()) seek(first);
      else switchTo("master", first);
      revealPicture();
    }),
  );

  $("picture").addEventListener("click", (e) => {
    if (e.target !== $("message")) toggle();
  });
  $("play").onclick = toggle;
  $("prev").onclick = () => seek(frame - 1, true);
  $("next").onclick = () => seek(frame + 1, true);
  $("loop").onclick = () => {
    loop = loop ? null : shot;
    pressed("loop", !!loop);
  };
  $("rate").onclick = () => {
    speed = speed === 1 ? 0.5 : speed === 0.5 ? 0.25 : 1;
    v.playbackRate = speed;
    $("rate").textContent = speed + "×";
    $("rate").setAttribute("aria-label", "播放速度 " + speed + " 倍");
  };
  $("sound").onclick = () => {
    v.muted = !v.muted;
  };
  v.addEventListener("volumechange", () =>
    icon("sound", v.muted ? "mute" : "sound", v.muted ? "开启声音" : "静音", "M"),
  );
  $("cc").onclick = () => {
    cc = !cc;
    loadCaptions();
  };
  range.addEventListener("pointerdown", () => {
    resume = !v.paused;
    dragging = true;
    pauseMovie();
  });
  for (const event of ["pointerup", "pointercancel"])
    window.addEventListener(event, () => {
      if (!dragging) return;
      dragging = false;
      if (resume) play();
    });
  range.addEventListener("input", () => seek(+range.value, !dragging));
  range.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    const rect = $("seek").getBoundingClientRect();
    const x = clamp(e.clientX - rect.left, rect.width);
    const i = Math.round((x / rect.width) * (length - 1));
    const hint = $("hover");
    hint.textContent = current(i).name + "  " + code(i);
    hint.hidden = false;
    hint.style.left =
      Math.max(hint.offsetWidth / 2, Math.min(rect.width - hint.offsetWidth / 2, x)) + "px";
  });
  range.addEventListener("pointerleave", () => {
    $("hover").hidden = true;
  });

  function reflectFull() {
    icon("full", full() ? "contract" : "expand", full() ? "退出全屏" : "全屏", "F");
  }
  $("full").onclick = async () => {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if (document.webkitFullscreenElement) document.webkitExitFullscreen();
    else if (player.classList.contains("theater")) player.classList.remove("theater");
    else {
      try {
        if (player.requestFullscreen) await player.requestFullscreen();
        else if (player.webkitRequestFullscreen) player.webkitRequestFullscreen();
        else player.classList.add("theater");
      } catch {
        player.classList.add("theater");
      }
    }
    reflectFull();
  };
  document.addEventListener("fullscreenchange", reflectFull);
  document.addEventListener("webkitfullscreenchange", reflectFull);

  const box = $("lightbox"),
    pan = $("pan"),
    img = $("large");
  let page = 0,
    drag = null,
    moved = false;
  function zoom(enlarge, pointer) {
    const ratio = img.naturalWidth / img.naturalHeight || 16 / 9;
    const rect = pan.getBoundingClientRect();
    const width = Math.min(rect.width, rect.height * ratio);
    const height = width / ratio;
    const x = pointer ? (pointer.clientX - rect.left - rect.width / 2) / width + 0.5 : 0.5;
    const y = pointer ? (pointer.clientY - rect.top - rect.height / 2) / height + 0.5 : 0.5;
    pan.classList.toggle("enlarged", enlarge);
    pan.scrollLeft = enlarge ? x * img.naturalWidth - pan.clientWidth / 2 : 0;
    pan.scrollTop = enlarge ? y * img.naturalHeight - pan.clientHeight / 2 : 0;
    $("zoom").textContent = enlarge ? "适屏" : "原尺寸";
    pressed("zoom", enlarge);
  }
  function showPhoto(i) {
    pauseMovie();
    page = (i + chapters.length) % chapters.length;
    const q = chapters[page];
    $("stillName").textContent = q.name;
    $("page").textContent = pad(page + 1) + " / " + chapters.length;
    $("stillFrame").textContent = "第 " + q.pick + " 帧　·　3840 × 2160";
    $("stillSave").href = q.file;
    img.alt = q.note;
    img.src = q.file;
    if (!box.open) box.showModal();
    zoom(false);
  }
  $("gallery").onclick = () => showPhoto(0);
  $("photo").onclick = () => showPhoto(chapters.indexOf(shot));
  $("back").onclick = () => showPhoto(page - 1);
  $("forth").onclick = () => showPhoto(page + 1);
  $("zoom").onclick = () => zoom(!pan.classList.contains("enlarged"));
  img.addEventListener("click", (e) => {
    if (!moved) zoom(!pan.classList.contains("enlarged"), e);
  });
  img.addEventListener("pointerdown", (e) => {
    moved = false;
    if (!pan.classList.contains("enlarged") || e.pointerType === "touch") return;
    img.setPointerCapture(e.pointerId);
    drag = { x: e.clientX, y: e.clientY, left: pan.scrollLeft, top: pan.scrollTop };
    pan.classList.add("drag");
  });
  img.addEventListener("pointermove", (e) => {
    if (!drag) return;
    const dx = drag.x - e.clientX,
      dy = drag.y - e.clientY;
    if (Math.hypot(dx, dy) > 3) moved = true;
    pan.scrollLeft = drag.left + dx;
    pan.scrollTop = drag.top + dy;
  });
  img.addEventListener("lostpointercapture", () => {
    drag = null;
    pan.classList.remove("drag");
  });
  $("help").onclick = () => {
    pauseMovie();
    $("guide").showModal();
  };
  document.querySelectorAll(".close").forEach((b) => (b.onclick = () => b.closest("dialog").close()));
  document.addEventListener("keydown", (e) => {
    if (e.shiftKey || e.altKey || e.ctrlKey || e.metaKey || e.isComposing) return;
    const k = e.key.toLowerCase();
    if (box.open) {
      if (k === "arrowleft" || k === "arrowright") {
        e.preventDefault();
        showPhoto(page + (k === "arrowleft" ? -1 : 1));
      }
      return;
    }
    if ($("guide").open) return;
    if (e.target === range && k.startsWith("arrow")) return;
    const keys = {
      arrowleft: "prev",
      arrowright: "next",
      " ": "play",
      m: "sound",
      l: "loop",
      f: "full",
      c: "cc",
    };
    if (k === "escape" && player.classList.contains("theater")) $("full").click();
    if (!Object.hasOwn(keys, k)) return;
    if (k === " " && e.target.matches("button:focus-visible,a:focus-visible")) return;
    e.preventDefault();
    if (!e.repeat || k.startsWith("arrow")) $(keys[k]).click();
  });

  loadCaptions();
  cuts();
  render(0, true);
  v.controls = false;
  document.documentElement.classList.add("interactive");
})();
