"use strict";
(() => {
  const $ = (s) => document.querySelector(s);
  const { shots, fps, length, cues } = REEL;
  const film = $("#film"),
    sound = $("audio"),
    lang = $("#lang"),
    loop = $("#loop");
  const pad = (n) => String(n).padStart(2, "0");
  const clock = (t) => pad(Math.floor(t / 60)) + ":" + pad(Math.floor(t % 60));
  const last = length * fps - 1;
  const frame = () => Math.max(0, Math.min(last, Math.floor(film.currentTime * fps + 0.0001)));
  const link = (text, url, cls = "") => {
    const a = document.createElement("a");
    a.className = cls;
    a.textContent = text;
    a.href = url;
    return a;
  };
  if (/\/current\/(index\.html)?$/.test(location.pathname)) $("#foyer").href = "../index.html";
  const cards = shots.map((row, i) => {
    const card = link("", "#shot-" + row.slug, "shot");
    const pic = document.createElement("img");
    pic.src = row.picture;
    pic.alt = "";
    pic.loading = "lazy";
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
    card.addEventListener("click", (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      try {
        history.replaceState(null, "", card.hash);
      } catch {}
      go(i, true);
    });
    $("#contact").append(card);
    return card;
  });
  let current = -1,
    repeat = -1,
    ticker = 0;
  function display(i) {
    if (i === current) return;
    if (current >= 0) cards[current].removeAttribute("aria-current");
    current = i;
    const row = shots[i];
    cards[i].setAttribute("aria-current", "true");
    $("#where").textContent =
      "镜 " + row.number + "　" + row.name + "　/　" + clock(row.start) + " – " + clock(row.end);
    $("#name").textContent = row.title;
    $("#description").textContent = row.note;
    $("#origin").textContent = "宋本 · " + row.place + " ↗";
    $("#origin").href = "research/index.html#S01-" + row.stop;
    $("#source-title").textContent = "镜 " + row.number + "　" + row.name + " · 参考资料";
    const category = { V: "影像", R: "文献" };
    $("#refs").replaceChildren(
      ...row.refs.map((r) => link((category[r[0]] || "图") + " " + r, "research/index.html#" + r, "ref")),
    );
  }
  function sync() {
    const n = frame(),
      i = shots.findIndex((r) => n < r.last);
    display(i);
    $("#model").href = "studio/index.html#pass-" + (n / fps).toFixed(3);
    $("#clock").textContent = clock(n / fps) + ":" + pad(n % fps);
  }
  function setLoop(i) {
    repeat = i;
    loop.setAttribute("aria-pressed", String(i >= 0));
  }
  function seek(n) {
    const target = Math.max(0, Math.min(n, last));
    if (repeat >= 0 && (target < shots[repeat].first - 1 || target >= shots[repeat].last)) setLoop(-1);
    // Stay inside the requested frame, including at exact cuts in WebKit.
    film.currentTime = (target + 0.2) / fps;
    sync();
  }
  function go(i, scroll) {
    if (i < 0) return;
    film.pause();
    if (repeat >= 0) setLoop(i);
    const jump = () => seek(shots[i].first - 1);
    if (film.readyState) jump();
    else film.addEventListener("loadedmetadata", jump, { once: true });
    if (scroll) {
      $("#theatre").scrollIntoView({ block: "start" });
      film.focus({ preventScroll: true });
    }
  }
  function route(scroll) {
    const i = shots.findIndex((r) => location.hash === "#shot-" + r.slug);
    if (i >= 0) go(i, scroll);
  }
  function step(delta) {
    film.pause();
    seek(frame() + delta);
  }
  function tick() {
    if (repeat >= 0 && !film.seeking && film.currentTime >= shots[repeat].end)
      seek(shots[repeat].first - 1);
    sync();
    if (!film.paused) ticker = requestAnimationFrame(tick);
  }
  film.addEventListener("play", () => {
    sound.pause();
    cancelAnimationFrame(ticker);
    tick();
  });
  sound.addEventListener("play", () => film.pause());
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
  // Embed the cues to avoid file:// cross-origin restrictions on VTT.
  const tracks = {};
  if (window.VTTCue && film.addTextTrack) {
    for (const [value, label, code, col] of [
      ["zh", "中文", "zh-Hans", 2],
      ["en", "English", "en", 3],
    ]) {
      const track = film.addTextTrack("subtitles", label, code);
      track.mode = "hidden";
      for (const row of cues) track.addCue(new VTTCue(row[0], row[1], row[col]));
      track.mode = "disabled";
      tracks[value] = track;
    }
    lang.onchange = () => {
      for (const [key, t] of Object.entries(tracks)) t.mode = lang.value === key ? "showing" : "disabled";
    };
    film.textTracks.addEventListener("change", () => {
      lang.value = Object.keys(tracks).find((k) => tracks[k].mode === "showing") || "off";
    });
  } else lang.hidden = true;
  document.addEventListener(
    "keydown",
    (e) => {
      if (
        e.altKey ||
        e.ctrlKey ||
        e.metaKey ||
        e.shiftKey ||
        e.target.closest("select,input,audio,summary,a") ||
        !sound.paused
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
