"use strict";
(() => {
  const $ = (q) => document.querySelector(q),
    cv = $("#model"),
    { get, clamp, pose } = Data3;
  const { sum } = Scene3;
  function press(el, on) {
    el.setAttribute("aria-pressed", String(on));
  }
  function tag(type, name = "") {
    const el = document.createElement(type);
    el.textContent = name;
    return el;
  }
  function button(parent, name, fn) {
    const b = tag("button", name);
    b.onclick = () => fn(b);
    parent.append(b);
    return b;
  }
  function number(s) {
    return String(s).padStart(2, "0");
  }
  function drawing() {
    const root = $("#construction"),
      { four, three, keys } = STUDY.structure;
    const A = (x) => (435 + 35.5 * x).toFixed(3),
      Z = (y) => (267 - 35.5 * y).toFixed(3);
    const paint = (xy, c) => {
      let d = "";
      for (let k = 0; k < xy.length; k += 2) d += (k ? " L" : "M") + A(xy[k]) + " " + Z(xy[k + 1]);
      return (
        '<path d="' + d + '" fill="none" stroke-width="12.78" stroke="' + c + '" stroke-linejoin="round"/>'
      );
    };
    const nodes = keys
      .map(
        ([x, y]) =>
          '<circle cx="' +
          A(x) +
          '" cy="' +
          Z(y) +
          '" r="5.325" stroke="#715425" stroke-width="1.25" fill="#eab551"/>',
      )
      .join("");
    const ticks = keys
      .map(
        ([x, y], i) =>
          '<path d="M' +
          A(x) +
          " " +
          Z(y - 0.3) +
          'V250" stroke="#756548" stroke-dasharray="2 4"/><text x="' +
          A(x) +
          '" y="268" font-size="13" fill="#685737">' +
          number(i + 1) +
          "</text>",
      )
      .join("");
    root.innerHTML =
      '<svg viewBox="0 0 870 321" role="img" aria-label="虹桥纵向折梁在同一侧面上的投影，跨径十九点二米。两组相邻拱架用不同颜色表示，五个圆点为贯木截面。" xmlns="http://www.w3.org/2000/svg" text-anchor="middle" font-family="monospace" font-size="16">' +
      '<g stroke="#6b644e" stroke-width=".8" fill="none"><path d="M24 267H846M94.2 228V304M775.8 228V304M94.2 297H387M483 297H775.8M94.2 297l11 -4m-11 4l11 4M775.8 297l-11 -4m11 4l-11 4"/></g>' +
      '<path d="M53 267V245H110V267M760 267V245H817V267" fill="#928369"/>' +
      paint(three, "#396d66") +
      paint(four, "#a3492f") +
      nodes +
      ticks +
      '<text x="435" y="303" fill="#554633">19.2 m</text></svg>' +
      '<div class="notes"><span><i style="background:#a3492f"></i>四折 11 道</span><span><i style="background:#396d66"></i>三折 10 道</span><span><i style="background:#c1973d"></i>贯木 5 根</span></div>';
  }
  drawing();
  $("#gsize").textContent = (STUDY.bridge.bytes / 1e6).toFixed(1) + " MB";
  $("#ssize").textContent = (STUDY.boat.bytes / 1e6).toFixed(1) + " MB";

  const groups = {
    four: ["四折拱", "11 道", "#cb5734"],
    three: ["三折拱", "10 道", "#5aaea9"],
    keys: ["横向贯木", "5 根", "#efc345"],
    base: ["石座与纤道", "两岸", "#968e7e"],
    land: ["岸堤断面", "展示补件", "#997856"],
    bearers: ["支木与楞木", "桥下", "#cc8851"],
    boards: ["横铺木板", "146 块", "#deb473"],
    earth: ["覆土", "路面", "#c6ab83"],
    rails: ["朱栏", "两侧", "#963920"],
    hull: ["船体与舱篷", "含橹架", "#b57545"],
    mast: ["活桅", "9.54 m", "#e77939"],
    lines: ["桅索", "13 根", "#f1df89"],
    oar: ["木橹", "4 柄", "#71b6b7"],
    rudder: ["桨舵", "船尾", "#bd553c"],
  };
  const schemes = {
    bridge: {
      label: "贯木成拱",
      duration: 18,
      initial: 0,
      normal: "桥身",
      sets: [
        ["four"],
        ["three"],
        ["keys"],
        ["bearers"],
        ["boards"],
        ["earth"],
        ["rails"],
        ["base"],
        ["land"],
      ],
      marks: [
        ["合拢", 0],
        ["铺面抬升", 2.4],
        ["贯木抽出", 3.9],
        ["分层", 8],
        ["复位", 18],
      ],
      intro: "点选构件可高亮单件。按下播放，先抬起桥面，再抽出横木，最后分开交错的两组拱架。",
      refs: ["S02", "R07", "R22", "V07"],
    },
    ship: {
      label: "漕舟落桅",
      duration: 70,
      initial: 28,
      normal: "漕船",
      sets: [["hull"], ["mast"], ["lines"], ["oar"], ["rudder"]],
      marks: [
        ["立桅", 4],
        ["初落", 23],
        ["转轴", 34],
        ["落承", 42.05],
        ["过梁", 50],
      ],
      intro: "转到船侧，拖动时间轴，留意桅脚。甲板上的转轴固定，桅梢走一段弧线，桅索在两舷慢慢松下来。",
      refs: ["S05", "R10", "R11", "V10"],
    },
    pass: {
      label: "斜船入拱",
      duration: 70,
      initial: 31,
      normal: "过桥",
      sets: [
        ["four", "three", "keys", "base", "land", "bearers"],
        ["boards", "earth", "rails"],
        ["hull", "oar", "rudder"],
        ["lines", "mast"],
      ],
      names: [
        ["梁架与桥基", ""],
        ["桥面与朱栏", ""],
        ["船体与桨橹", ""],
        ["桅与索", ""],
      ],
      marks: [
        ["将近", 20],
        ["斜交", 31.7],
        ["摆正", 43],
        ["入拱", 50.3],
        ["驶离", 59.8],
      ],
      intro: "追随漕船由近岸转向桥心。图中竖框是桥，圆点是船身中心。试着隐藏桥面，观察篷顶与拱架之间的距离。",
      refs: ["S02", "R04", "R05", "V01"],
    },
  };
  const modes = Object.keys(schemes),
    loading = $("#loading"),
    slider = $("#moment"),
    play = $("#play");
  const colors = Object.fromEntries(
    Object.entries(groups).map(([g, a]) => [
      g,
      a[2]
        .slice(1)
        .match(/../g)
        .map((h) => Math.pow((parseInt(h, 16) / 255 + 0.055) / 1.055, 2.4)),
    ]),
  );
  const state = {
    mode: "bridge",
    pose: null,
    t: 0,
    grid: true,
    colors: false,
    tint: colors,
    choice: null,
    ortho: false,
  };
  const sets = { bridge: new Set(), ship: new Set(), pass: new Set() };
  let engine,
    models = [],
    mode,
    cfg,
    ready = false,
    serial = 0,
    updateId = 0,
    metrics;
  let playing = false,
    last = 0,
    speed = 1;
  let pan = [0, 0, 0],
    zoom = 1,
    angleOff = 0,
    pitchOff = 0,
    view = "斜览";
  const isBridge = () => mode === "bridge";

  function camera(t, pose) {
    let pt, theta, phi, d;
    const near = Math.max(0, 1 - Math.abs(pose.pos[2]) / 36);
    const apart = clamp(Math.min((t - 0.72) / 6.32, (17.28 - t) / 6.32), 0, 1);
    const lifted = clamp(apart * 1.6, 0, 1);
    const eased = lifted * lifted * (3 - 2 * lifted);
    if (mode === "bridge") {
      pt = [-0.7, 3 + 4.7 * eased, -1.31 * apart];
      theta = -0.488;
      phi = 0.387;
      d = 50 + 2.81 * apart;
      if (view === "正视") {
        pt = [0, 3.2 + 4.4 * eased, 0];
        theta = 0;
        phi = 0;
        d = 47;
      }
      if (view === "桥腹") {
        pt = [0, 3.16 + eased, -1.55];
        theta = -0.339;
        phi = -0.59;
        d = 36;
      }
      if (view === "俯视") {
        pt = [0, 4.2, -3.56 * apart];
        theta = 0;
        phi = 1.568;
        d = 47;
      }
    } else if (mode === "ship") {
      const drop = 1 - Math.cos((Math.PI * pose.tilt) / 180);
      pt = [0, 5.16 - 3.37 * drop, 0.35];
      theta = -1.958;
      phi = 0.31;
      d = 33.4 - 5.32 * drop;
      if (view === "船侧") {
        theta = -1.57;
        phi = 0.04;
        d = 30.8 - 4.6 * drop;
      }
      if (view === "桅脚") {
        pt = [0, 2.51, -1.74];
        theta = -2.048;
        phi = 0.19;
        d = 7.5;
      }
      if (view === "船尾") {
        pt = [0, 1.47, 6.87];
        theta = -0.532;
        phi = 0.205;
        d = 15.43;
      }
    } else {
      pt = [pose.pos[0] * 0.65, 3.21 + 0.56 * (1 - near), pose.pos[2] * (1 - near * 0.244)];
      theta = -0.514;
      phi = 0.624;
      d = 45.6 + 9.48 * near;
      if (view === "俯视") {
        theta = 0;
        phi = 1.568;
        d = 51.5;
      }
      if (view === "沿河") {
        theta = 0.1;
        phi = 0.244;
        d = 43.1;
      }
      if (view === "随船") {
        theta = 0.32 + 2 * Math.atan2(pose.rot[1], pose.rot[3]);
        phi = 0.24;
        pt = [pose.pos[0], 2.4, pose.pos[2]];
        d = 26.45;
      }
    }
    state.focus = sum(pt, pan);
    state.angle = theta + angleOff;
    state.pitch = clamp(phi + pitchOff, -1.567, 1.569);
    state.distance = clamp(d * zoom, 1.38, 139);
    state.ortho =
      (view === "正视" || view === "俯视" || view === "船侧") &&
      Math.abs(angleOff) + Math.abs(pitchOff) < 0.001;
  }

  function chart() {
    const box = $("#charts");
    box.replaceChildren();
    if (mode === "pass") {
      let trace = STUDY.poses
        .filter((v, i) => i % 6 === 0)
        .map((p) => [140 - p[2] * 2.75, 65 - p[0] * 3.1].join(","))
        .join(" ");
      box.innerHTML =
        '<svg id="path" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 110" role="img" aria-label="俯看航迹，船从左向右行进"><rect x="127.6" y="14" width="24.8" height="82" fill="#b6996236" stroke="#e3bc76"/><path d="M5 65 H236" stroke="#fcf2cf51" stroke-dasharray="3 5"/><polyline points="' +
        trace +
        '" fill="none" stroke="#9ab3a5" stroke-width="1.45"/><g id="pointer"><path d="M-25 0Q-25 -6 -17 -6 L18 -6Q30 -4 28 0Q30 4 18 6 L-17 6Q-25 6 -25 0" fill="#e5bd6f72" stroke="#edce95"/><circle r="2.6" fill="#ffd26c"/><path d="M18 -3L23 0L18 3" fill="none" stroke="#edce95" stroke-width="1.5"/></g></svg>';
    } else if (mode === "ship") {
      box.innerHTML =
        '<svg id="spar" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 117" role="img" aria-label="桅梢弧线与长桅倾角"><path fill="none" stroke="#a6b9a6" stroke-dasharray="3 4" d="M80 20 A78 78 0 0 1 158 98 H80 V15"/><path d="M12 104 H226" stroke="#e0c79885"/><path d="M80 22 V99" id="lean" stroke-linecap="round" stroke-width="4" stroke="#eac580"/><circle cx="80" cy="98" r="4" fill="#e9d9bb"/><text x="166" y="56" font-family="monospace" font-size="15" fill="#edce9b" id="degrees"></text></svg>';
    }
  }
  function indicators() {
    const t = state.t,
      p = state.pose;
    if (mode === "ship") {
      $("#lean").setAttribute("transform", "rotate(" + p.tilt + " 80 98)");
      $("#degrees").textContent = p.tilt.toFixed(1) + "°";
    } else if (mode === "pass") {
      $("#pointer").setAttribute(
        "transform",
        "translate(" +
          (140 - p.pos[2] * 2.75) +
          " " +
          (65 - p.pos[0] * 3.1) +
          ") rotate(" +
          (-360 / Math.PI) * Math.atan2(p.rot[1], p.rot[3]) +
          ")",
      );
    }
    const cut = STUDY.timing.find((row) => row.end > t) || STUDY.timing.at(-1);
    const local = Math.min(
      Math.round((cut.end - cut.start) * cut.fps) - 1,
      Math.max(0, Math.floor((t - cut.start) * cut.fps + 0.001)),
    );
    const watch = $("#watch-in-film");
    watch.href = "../index.html#" + (mode === "bridge" ? "shot-scroll" : "frame-" + (cut.filmFrame + local));
    watch.textContent = mode === "bridge" ? "看过桥一镜 ↗" : "回正片看这一帧 ↗";
    $("#viewName").textContent =
      mode === "bridge" ? "I　/　虹桥" : (mode === "ship" ? "II　/　" : "III　/　") + cut.label;
    $("#meter").textContent = isBridge()
      ? "跨径 19.2 m"
      : mode === "pass"
        ? "距桥心 " + Math.hypot(p.pos[0], p.pos[2]).toFixed(1) + " m"
        : "桅斜 " + p.tilt.toFixed(1) + "°";
    $("#tc").textContent = t.toFixed(1).padStart(4, "0") + "s";
    slider.value = t;
    const span = metrics?.units || 0.05;
    let m = 10;
    while (m / span > Math.min(cv.clientWidth * 0.28, 117)) m = m === 10 ? 5 : m === 5 ? 2 : m / 2;
    $("#ruler").style.width = m / span + "px";
    $("#measure small").textContent = m + " m";
    $("#measure").hidden = !state.grid || state.choice;
    for (const [i, b] of [...$("#keys").children].entries()) press(b, Math.abs(cfg.marks[i][1] - t) < 0.1);
  }
  function choose(m) {
    state.choice = m?.id || null;
    $("#picked").hidden = !m;
    $("#pickedText").textContent = m ? m.name.split("•")[0].trim() : "";
    if (m && ["four", "three"].includes(m.group))
      $("#pickedText").textContent = groups[m.group][0] + " · 第 " + m.part + " 道";
    request();
  }
  function reset(name) {
    if (!cfg) return;
    pan = [0, 0, 0];
    angleOff = pitchOff = 0;
    zoom = 1;
    view = name || (mode === "ship" ? "斜览" : mode === "bridge" ? "斜览" : "桥侧");
    for (const b of $("#presets").children) press(b, b.textContent === view);
    choose(null);
  }
  function hidden(m) {
    return sets[mode].has(m.group);
  }
  function showAll() {
    sets[mode].clear();
    for (const b of $("#parts").children) press(b, true);
    choose(null);
  }
  function buildUI() {
    state.mode = mode;
    cfg = schemes[mode];
    slider.max = cfg.duration;
    $("#caption").textContent = cfg.intro;
    $("#title").textContent = cfg.label;
    $("#pageNum").textContent = number(modes.indexOf(mode) + 1) + "　/　03";
    const views =
      mode === "bridge"
        ? ["斜览", "正视", "俯视", "桥腹"]
        : mode === "ship"
          ? ["斜览", "船侧", "桅脚", "船尾"]
          : ["桥侧", "俯视", "沿河", "随船"];
    for (const b of $("#tabs").children) press(b, b.dataset.mode === mode);
    const list = $("#presets");
    list.replaceChildren();
    for (const name of views) button(list, name, () => reset(name));
    const parts = $("#parts");
    parts.replaceChildren();
    for (const [i, items] of cfg.sets.entries()) {
      const g = items[0],
        [title, no] = cfg.names?.[i] || groups[g],
        chip = tag("i");
      const b = button(parts, "", () => {
        if (sets[mode].has(g)) items.forEach((k) => sets[mode].delete(k));
        else items.forEach((k) => sets[mode].add(k));
        press(b, !sets[mode].has(g));
        choose(null);
      });
      const clr = groups[g][2];
      chip.className = "swatch";
      chip.style.backgroundColor = clr;
      b.append(chip, tag("span", title), tag("small", no));
      b.title = "显示或隐藏" + title;
      press(b, !sets[mode].has(g));
    }
    const keys = $("#keys");
    keys.replaceChildren();
    for (const [name, t] of cfg.marks)
      button(keys, name, () => {
        pause();
        state.t = t;
        request();
      });
    const refs = $("#links");
    refs.replaceChildren();
    for (const id of cfg.refs) {
      const a = tag("a", id);
      a.className = "ref";
      a.href = "../research/index.html#" + id;
      a.title = "在读卷页查看 " + id;
      refs.append(a);
    }
    chart();
    press($("#grid"), state.grid);
    press($("#tint"), state.colors);
    reset();
  }
  function problem(e) {
    ready = false;
    loading.hidden = true;
    $("#problem").hidden = false;
    $("#problem p").textContent = "模型显示暂不可用。" + e.message;
    console.error(e);
  }
  function request() {
    if (!updateId && ready) updateId = requestAnimationFrame(render);
  }
  function render(ms) {
    updateId = 0;
    if (!ready) return;
    if (playing) {
      if (!last) last = ms;
      state.t = clamp(state.t + Math.min(0.27, Math.max(0, (ms - last) / 1000)) * speed, 0, cfg.duration);
      last = ms;
      if (state.t >= cfg.duration) pause();
    }
    state.pose = pose(state.t);
    camera(state.t, state.pose);
    const active = models.filter((m) => !hidden(m));
    $("#none").hidden = active.length > 0;
    metrics = engine.paint(active, state);
    indicators();
    cv.dataset.ready = mode;
    if (playing) request();
  }
  function resize() {
    const w = cv.clientWidth,
      h = cv.clientHeight;
    const r = Math.min(devicePixelRatio || 1, 1.8, 2304 / w, 1640 / h);
    const x = Math.max(1, Math.round(w * r)),
      y = Math.max(1, Math.round(h * r));
    if (cv.width !== x || cv.height !== y) {
      cv.width = x;
      cv.height = y;
    }
    request();
  }
  function pause() {
    playing = false;
    play.setAttribute("aria-label", "播放动作");
    play.querySelector("path").setAttribute("d", "M6 3L22 12L6 21Z");
    last = 0;
  }
  function toggle() {
    if (!ready) return;
    if (playing) return pause();
    if (state.t >= cfg.duration - 0.01) state.t = 0;
    playing = true;
    play.setAttribute("aria-label", "暂停动作");
    play.querySelector("path").setAttribute("d", "M5 4H10V20H5ZM14 4H19V20H14Z");
    request();
  }
  async function open(key, at) {
    const k = ++serial;
    pause();
    ready = false;
    cv.dataset.ready = "";
    loading.hidden = false;
    mode = modes.includes(key) ? key : "bridge";
    buildUI();
    state.t = Number.isFinite(at) ? clamp(at, 0, cfg.duration) : cfg.initial;
    try {
      engine ||= Scene3.renderer(cv);
      const files = isBridge() ? ["Weave"] : mode === "ship" ? ["Barge"] : ["Weave", "Barge"];
      const groups = await Promise.all(files.map(get));
      if (k !== serial) return;
      models = groups.flat();
      loading.hidden = true;
      ready = true;
      resize();
      request();
    } catch (e) {
      if (k === serial) problem(e);
    }
  }
  function nav() {
    const [kind, t] = location.hash.slice(1).split("-");
    if (!kind || modes.includes(kind)) open(kind, Number(t));
    else if (!mode) open("bridge");
  }
  for (const b of $("#tabs").children)
    b.onclick = () => {
      const key = b.dataset.mode;
      if (location.hash === "#" + key) open(key);
      else location.hash = key;
    };
  window.addEventListener("hashchange", nav);
  $("#grid").onclick = (e) => {
    state.grid = !state.grid;
    press(e.target, state.grid);
    request();
  };
  $("#tint").onclick = (e) => {
    state.colors = !state.colors;
    press(e.target, state.colors);
    request();
  };
  $("#none").onclick = $("#all").onclick = showAll;
  $("#reset").onclick = () => reset();
  $("#clear").onclick = () => choose(null);
  function enlarge() {
    const show = document.body.classList.toggle("large");
    $("#expand").textContent = show ? "收起" : "大图";
    resize();
  }
  $("#expand").onclick = enlarge;
  new ResizeObserver(resize).observe(cv.parentElement);
  window.addEventListener("resize", resize);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) pause();
  });
  cv.onwebglcontextlost = (e) => {
    e.preventDefault();
    pause();
    loading.textContent = "正在恢复画面…";
    loading.hidden = false;
    ready = false;
  };
  cv.onwebglcontextrestored = () => {
    engine = null;
    open(mode, state.t);
  };
  play.onclick = toggle;
  slider.oninput = () => {
    pause();
    state.t = Number(slider.value);
    request();
  };
  $("#speed").onclick = () => {
    speed = { 1: 2, 2: 4, 4: 0.5, 0.5: 1 }[speed];
    $("#speed").textContent = speed + "×";
  };
  function scale(q) {
    zoom = clamp(q, 0.126, 3.3);
    request();
  }
  $("#closer").onclick = () => scale(zoom / 1.23);
  $("#farther").onclick = () => scale(zoom * 1.23);
  cv.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      scale(zoom * Math.exp(clamp(e.deltaY * (e.deltaMode ? 15 : 1) * 0.0015, -0.24, 0.24)));
    },
    { passive: false },
  );
  cv.oncontextmenu = (e) => e.preventDefault();

  const drag = new Map();
  let old, tap;
  function center() {
    const [p, q] = [...drag.values()];
    if (!p || !q) return p;
    return [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, Math.max(1, Math.hypot(p[0] - q[0], p[1] - q[1]))];
  }
  cv.onpointerdown = (e) => {
    if (!ready) return;
    cv.setPointerCapture(e.pointerId);
    drag.set(e.pointerId, [e.clientX, e.clientY, 0]);
    tap = drag.size === 1 && e.button === 0 ? [e.clientX, e.clientY] : null;
    old = center();
  };
  cv.onpointermove = (e) => {
    if (!drag.has(e.pointerId) || !metrics) return;
    drag.set(e.pointerId, [e.clientX, e.clientY, 0]);
    const now = center(),
      dx = now[0] - old[0],
      dy = now[1] - old[1];
    if (e.shiftKey || now[2] || e.buttons === 2) {
      pan = sum(sum(pan, metrics.right, -dx * metrics.units), metrics.up, dy * metrics.units);
      if (now[2] && old[2]) scale((zoom * old[2]) / now[2]);
    } else {
      angleOff -= dx * 0.0061;
      pitchOff = clamp(state.pitch + dy * 0.0059, -1.54, 1.565) - state.pitch + pitchOff;
    }
    if (tap && Math.hypot(e.clientX - tap[0], e.clientY - tap[1]) > 6) tap = null;
    old = now;
    request();
  };
  function release(e) {
    if (!drag.delete(e.pointerId)) return;
    if (tap && e.type === "pointerup") {
      const r = cv.getBoundingClientRect(),
        m = engine.pick(e.clientX - r.left, e.clientY - r.top);
      choose(m?.id === state.choice ? null : m);
    }
    tap = null;
    old = center();
    request();
  }
  cv.onpointerup = cv.onpointercancel = cv.onlostpointercapture = release;
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (document.body.classList.contains("large")) enlarge();
      else choose(null);
    }
  });
  cv.onkeydown = (e) => {
    if (e.key === "ArrowRight") angleOff += 0.11;
    else if (e.key === "ArrowLeft") angleOff -= 0.11;
    else if (e.key === "ArrowDown") pitchOff -= 0.094;
    else if (e.key === "ArrowUp") pitchOff += 0.094;
    else if (e.key === "+" || e.key === "=") scale(zoom / 1.15);
    else if (e.key === "-") scale(zoom * 1.15);
    else if (e.key === " ") toggle();
    else if (e.key === "0") reset();
    else return;
    e.preventDefault();
    request();
  };
  nav();
})();
