"use strict";
(() => {
  const $ = (selector) => document.querySelector(selector);
  const { shots, fps, length, cues, chapters } = REEL;
  const film = $("#film"),
    sound = $("audio"),
    comparison = $("#comparison"),
    short = $("#short");
  const loop = $("#loop"),
    rate = $("#rate"),
    lang = $("#lang");
  const loupe = $("#loupe"),
    fine = $("#fine");
  const media = [film, sound, comparison, short, fine];
  const pad = (n) => String(n).padStart(2, "0");
  const clock = (t) => pad(Math.floor(t / 60)) + ":" + pad(Math.floor(t % 60));
  const last = length * fps - 1;
  const clamp = (n) => Math.max(0, Math.min(last, n));
  const frame = () => clamp(Math.floor(film.currentTime * fps + 0.0001));
  const link = (text, url, cls = "") => {
    const a = document.createElement("a");
    a.className = cls;
    a.textContent = text;
    a.href = url;
    return a;
  };
  if (/\/current\/(index\.html)?$/.test(location.pathname)) $("#foyer").href = "../index.html";
  const unmodified = (e) => !(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey);
  function visit(node, action) {
    node.addEventListener("click", (e) => {
      if (!unmodified(e)) return;
      e.preventDefault();
      try {
        history.replaceState(null, "", node.hash);
      } catch {
        location.hash = node.hash;
      }
      action();
    });
  }
  const acts = chapters.map((ch) => {
    const at = shots.findIndex((s) => s.chapter === ch.n);
    const card = link("", "#chapter-" + ch.n, "chapter");
    const num = document.createElement("span"),
      name = document.createElement("strong"),
      tag = document.createElement("time");
    num.className = "num";
    num.textContent = pad(ch.n);
    name.textContent = ch.name;
    tag.textContent = clock(ch.start);
    tag.dateTime = "PT" + ch.start + "S";
    card.append(num, name, tag);
    visit(card, () => go(at, false));
    $("#chapters").append(card);
    return card;
  });
  const cards = shots.map((row, i) => {
    const card = link("", "#shot-" + row.slug, "shot");
    const pic = document.createElement("img");
    pic.src = row.picture;
    pic.alt = "";
    pic.loading = "lazy";
    pic.decoding = "async";
    const name = document.createElement("strong"),
      num = document.createElement("span");
    const at = document.createElement("time"),
      legend = document.createElement("span");
    name.textContent = row.name;
    num.className = "num";
    num.textContent = row.number;
    at.textContent = clock(row.start);
    at.dateTime = "PT" + row.start + "S";
    legend.className = "legend";
    legend.append(num, name, at);
    card.append(pic, legend);
    card.title = row.line;
    visit(card, () => go(i, true));
    $("#contact").append(card);
    return card;
  });
  let current = -1,
    repeat = -1,
    ticker = 0,
    activeChapter = 0,
    afterLoad;
  function display(i) {
    if (i === current) return;
    if (current >= 0) cards[current].removeAttribute("aria-current");
    current = i;
    const row = shots[i];
    if (activeChapter !== row.chapter) {
      activeChapter = row.chapter;
      for (const [index, item] of acts.entries()) {
        if (index + 1 === activeChapter) item.setAttribute("aria-current", "true");
        else item.removeAttribute("aria-current");
      }
      cards.forEach((card, index) => {
        card.hidden = shots[index].chapter !== activeChapter;
      });
    }
    cards[i].setAttribute("aria-current", "true");
    $("#where").textContent =
      chapters[row.chapter - 1].name +
      "　/　镜 " +
      row.number +
      "　" +
      clock(row.start) +
      " – " +
      clock(row.end);
    $("#name").textContent = row.title;
    $("#description").textContent = row.note;
    $("#scene").href = row.src;
    $("#origin").hidden = $("#sources").hidden = !row.refs;
    $("#model").hidden = row.sourceStart == null;
    if (row.refs) {
      $("#origin").textContent = "宋本 · " + row.place + " ↗";
      $("#origin").href = "research/index.html#S01-" + row.stop;
      $("#source-title").textContent = "镜 " + row.number + "　" + row.name + " · 参考资料";
      const category = { V: "影像", R: "文献" };
      $("#refs").replaceChildren(
        ...row.refs.map((r) => link((category[r[0]] || "图") + " " + r, "research/index.html#" + r, "ref")),
      );
    } else {
      $("#origin").removeAttribute("href");
      $("#refs").replaceChildren();
    }
  }
  function sync() {
    const n = frame(),
      i = shots.findIndex((r) => n < r.last);
    display(i);
    const r = shots[i];
    if (r.sourceStart != null) {
      $("#model").href = "studio/index.html#pass-" + (r.sourceStart + n / fps - r.start).toFixed(5);
    } else $("#model").removeAttribute("href");
    const stamp = clock(n / fps) + ":" + pad(n % fps);
    if ($("#clock").textContent !== stamp) $("#clock").textContent = stamp;
  }
  function setLoop(i) {
    repeat = i;
    loop.setAttribute("aria-pressed", String(i >= 0));
  }
  function seek(n) {
    const target = clamp(n);
    if (repeat >= 0 && (target < shots[repeat].first - 1 || target >= shots[repeat].last)) setLoop(-1);
    // Stay inside the requested frame at exact cuts, including WebKit.
    film.currentTime = (target + 0.2) / fps;
    sync();
  }
  function go(i, scroll, n = null) {
    if (i < 0) return;
    for (const m of media) m.pause();
    if (repeat >= 0) setLoop(i);
    const jump = () => seek(n == null ? shots[i].first - 1 : n);
    if (afterLoad) film.removeEventListener("loadedmetadata", afterLoad);
    if (film.readyState) jump();
    else {
      afterLoad = jump;
      film.addEventListener("loadedmetadata", jump, { once: true });
      if (film.networkState === 0) film.load();
    }
    if (scroll) {
      $("#theatre").scrollIntoView({ block: "start" });
      film.focus({ preventScroll: true });
    }
  }
  function route(scroll) {
    const hash = location.hash;
    const n = /^#frame-(\d+)$/.exec(hash);
    if (n && +n[1] >= 1 && +n[1] <= last + 1) {
      const target = Number(n[1]) - 1;
      return go(
        shots.findIndex((s) => target < s.last),
        scroll,
        target,
      );
    }
    const i = shots.findIndex((r) => hash === "#shot-" + r.slug || hash === "#chapter-" + r.chapter);
    go(i, scroll);
  }
  function step(delta) {
    film.pause();
    seek(frame() + delta);
  }
  function tick() {
    if (repeat >= 0 && !film.seeking && film.currentTime >= shots[repeat].end) seek(shots[repeat].first - 1);
    sync();
    if (!film.paused) ticker = requestAnimationFrame(tick);
  }
  for (const m of media)
    m.addEventListener("play", () => {
      for (const other of media) if (other !== m) other.pause();
    });
  film.addEventListener("play", () => {
    cancelAnimationFrame(ticker);
    tick();
  });
  film.addEventListener("pause", () => {
    cancelAnimationFrame(ticker);
    sync();
  });
  film.addEventListener("seeked", () => {
    sync();
    if (repeat >= 0 && current !== repeat) setLoop(-1);
  });
  film.addEventListener("ended", () => {
    if (repeat === shots.length - 1) {
      seek(shots[repeat].first - 1);
      film.play().catch(() => setLoop(-1));
    }
  });
  film.addEventListener("error", () => ($("#fallback").hidden = false));
  if (film.error) $("#fallback").hidden = false;
  $("#prev").onclick = () => step(-1);
  $("#next").onclick = () => step(1);
  loop.onclick = () => setLoop(repeat < 0 ? current : -1);
  rate.onchange = () => {
    film.playbackRate = Number(rate.value);
  };
  film.addEventListener("ratechange", () => {
    if (Array.from(rate.options).some((o) => Number(o.value) === film.playbackRate))
      rate.value = String(film.playbackRate);
  });
  visit($("#in-feature"), () => route(true));
  visit($("#frame-link"), () => route(true));
  const showOars = $("#in-short");
  showOars.hidden = false;
  let slow = false;
  function watchShort() {
    notePose(0);
    slow = true;
    short.currentTime = 10;
    short.playbackRate = 0.25;
    short.play().catch(() => {
      slow = false;
      short.playbackRate = 1;
    });
  }
  showOars.onclick = () => {
    if (short.readyState) watchShort();
    else {
      short.addEventListener("loadedmetadata", watchShort, { once: true });
      short.load();
    }
  };
  short.addEventListener("timeupdate", () => {
    if (slow && (short.currentTime < 9.98 || short.currentTime >= 14)) {
      slow = false;
      short.playbackRate = 1;
      if (short.currentTime >= 14 && short.currentTime < 14.5) short.pause();
    }
  });
  // One frame of the high-speed reel represents 1/96 s on the river.
  // Show the exact offset within the 24 fps study, and return to the
  // corresponding exposure of the feature, even after a native scrub.
  const hull = shots.find((s) => s.slug === "hull");
  const firstPlate = hull.sourceStart * fps + 1;
  // A printed frame number is one-based. Both local players and the
  // link into the feature must resolve to precisely this same exposure.
  const holds = $("#holds"),
    frameLink = $("#frame-link");
  let held = 0;
  const poseButtons = REEL.oars.map(([number, rod]) => {
    const button = document.createElement("button");
    button.textContent = number;
    button.className = "mono";
    button.title = "第 " + number + " 帧 · " + (rod === 1 ? "青衣船工" : "白衣船工");
    button.setAttribute("aria-label", button.title);
    button.onclick = () => freezePair(number);
    holds.append(button);
    return button;
  });
  if (poseButtons.length) holds.hidden = false;
  function notePose(n) {
    held = n;
    poseButtons.forEach((b, i) => b.setAttribute("aria-pressed", String(REEL.oars[i][0] === held)));
    const at = hull.first + (n || 298) - firstPlate;
    frameLink.href = "#frame-" + at;
    frameLink.textContent = "正片第 " + at + " 帧 ↗";
  }
  notePose(0);
  function onMetadata(v, action) {
    if (v.readyState >= 1) action();
    else {
      v.addEventListener("loadedmetadata", action, { once: true });
      if (!v.dataset.requested) {
        v.dataset.requested = "yes";
        v.preload = "auto";
        v.load();
      }
    }
  }
  function freezePair(n) {
    for (const m of media) m.pause();
    slow = false;
    short.playbackRate = 1;
    notePose(n);
    for (const [v, origin] of [
      [comparison, firstPlate],
      [short, 1],
    ]) {
      onMetadata(v, () => {
        if (held === n) v.currentTime = (n - origin + 0.3) / fps;
      });
    }
  }
  for (const [v, origin] of [
    [comparison, firstPlate],
    [short, 1],
  ]) {
    v.addEventListener("play", () => notePose(0));
    v.addEventListener("seeked", () => {
      if (held && Math.floor(v.currentTime * fps + 0.0001) !== held - origin) notePose(0);
    });
  }

  const lastSample = (hull.last - hull.first + 1) * 4 - 1;
  const boundSample = (n) => Math.min(lastSample, Math.max(0, n));
  const sample = () => boundSample(Math.floor(fine.currentTime * fps + 0.0001));
  const fineBack = $("#fine-back"),
    meter = $("#fine-clock");
  let stripTimer = 0;
  function showSample() {
    const q = sample(),
      base = Math.floor(q / 4);
    const sub = ["", "¼", "½", "¾"][q % 4];
    const label = "短片 " + (firstPlate + base) + sub + " 帧";
    if (meter.textContent !== label) {
      meter.textContent = label;
      fineBack.href = "#frame-" + (hull.first + base);
      fineBack.textContent = "回到正片第 " + (hull.first + base) + " 帧 ↗";
    }
    $("#fine-prev").disabled = !q;
    $("#fine-next").disabled = q === lastSample;
  }
  function watchSample() {
    showSample();
    if (!fine.paused && loupe.open) stripTimer = requestAnimationFrame(watchSample);
  }
  function chooseSample(target) {
    fine.pause();
    fine.currentTime = (boundSample(target) + 0.2) / fps;
    showSample();
  }
  if (typeof loupe.showModal === "function") {
    $("#detail").setAttribute("aria-haspopup", "dialog");
    $("#detail").addEventListener("click", (e) => {
      if (!unmodified(e)) return;
      e.preventDefault();
      for (const m of media) m.pause();
      loupe.showModal();
      meter.textContent = "";
      if (held) {
        const n = held;
        onMetadata(fine, () => {
          if (loupe.open && n === held) chooseSample((n - firstPlate) * 4);
        });
      } else {
        fine.currentTime = 0;
        showSample();
        fine.play().catch(showSample);
      }
    });
    fine.addEventListener("play", () => {
      cancelAnimationFrame(stripTimer);
      watchSample();
    });
    fine.addEventListener("pause", () => {
      cancelAnimationFrame(stripTimer);
      showSample();
    });
    for (const name of ["seeked", "timeupdate", "loadedmetadata"]) fine.addEventListener(name, showSample);
    $("#fine-prev").onclick = () => chooseSample(sample() - 1);
    $("#fine-next").onclick = () => chooseSample(sample() + 1);
    $("#fine-cue").onclick = () => chooseSample((298 - firstPlate) * 4);
    $("#loupe-close").onclick = () => loupe.close();
    loupe.addEventListener("close", () => fine.pause());
    visit(fineBack, () => {
      loupe.close();
      route(true);
    });
  }
  // Store cues with the cut list. External WebVTT lacks local-file access
  // in several desktop browsers, even on an entirely offline page.
  const tracks = {};
  if (window.VTTCue && film.addTextTrack) {
    for (const [value, label, code, col, rows, kind] of [
      ["zh", "中文", "zh-Hans", 2, cues, "subtitles"],
      ["en", "English", "en", 3, cues, "subtitles"],
      ["cc", "中文含音效", "zh-Hans", 2, REEL.sounds, "captions"],
    ]) {
      const track = film.addTextTrack(kind, label, code);
      track.mode = "hidden";
      for (const row of rows) track.addCue(new VTTCue(row[0], row[1], row[col]));
      track.mode = "disabled";
      tracks[value] = track;
    }
    lang.onchange = () => {
      for (const [key, t] of Object.entries(tracks)) t.mode = lang.value === key ? "showing" : "disabled";
    };
    film.textTracks.addEventListener("change", () => {
      lang.value = Object.keys(tracks).find((k) => tracks[k].mode === "showing") || "off";
    });
    lang.value = "zh";
    lang.onchange();
  } else lang.hidden = true;
  document.addEventListener(
    "keydown",
    (e) => {
      if (loupe.open) {
        if (unmodified(e) && (e.key === "ArrowLeft" || e.key === "ArrowRight")) {
          e.preventDefault();
          chooseSample(sample() + (e.key === "ArrowLeft" ? -1 : 1));
        }
        return;
      }
      if (
        !unmodified(e) ||
        e.target.closest("select,input,audio,summary,a,#short,#comparison,#in-short,#holds") ||
        media.slice(1).some((m) => !m.paused)
      )
        return;
      if (e.key === "ArrowLeft" || e.key === "ArrowRight") step(e.key === "ArrowLeft" ? -1 : 1);
      else if (e.key.toLowerCase() === "l") loop.click();
      else if (e.key.toLowerCase() === "c" && !lang.hidden) {
        lang.selectedIndex = (lang.selectedIndex + 1) % lang.length;
        lang.onchange();
      } else return;
      e.preventDefault();
    },
    true,
  );
  for (const node of [$("#deck"), $("#shots"), $("#shot-note")]) node.hidden = false;
  sync();
  route(false);
  window.addEventListener("hashchange", () => route(true));
})();
