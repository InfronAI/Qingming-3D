"use strict";
(() => {
  const $ = (s) => document.querySelector(s),
    byId = (id) => document.getElementById(id);
  const { images, films, reading, counts, stops, rolls, shots, span } = BOOK;
  const pad = (n) => String(n).padStart(2, "0");
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const meta = Object.fromEntries(images.map((r) => [r.id, r]));
  const ele = (tag, cls = "", txt = "") => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    node.textContent = txt;
    return node;
  };
  const act = (label, fn, parent, check) => {
    const b = ele("button", "", label);
    b.onclick = fn;
    parent.append(b);
    if (check !== undefined) pressed(b, check);
    return b;
  };
  function pressed(b, on) {
    b.setAttribute("aria-pressed", String(on));
  }
  function link(name, url, away = false, style = "") {
    const a = ele("a", style, name);
    a.href = url;
    if (away) {
      a.rel = "noreferrer";
      a.target = "_blank";
    }
    return a;
  }
  function shotLinks(rid, container, local = false) {
    const ref = shots.filter((row) => (local ? row.stop === pos : row.refs.includes(rid)));
    for (const row of ref) {
      const a = link("镜 " + row.number + "　" + row.name + "  ↗", "../index.html#shot-" + row.slug);
      container.append(a);
    }
  }
  const cv = $("#scroll"),
    map = $("#map"),
    scope = $("#scope"),
    stage = $("#stage");
  const hctx = cv.getContext("2d"),
    mctx = map.getContext("2d");
  let width = 0,
    height = 0,
    dpr = 1,
    K = 1,
    x = 0,
    y = 0,
    zoom = 1,
    pos = 8;
  let rid = "",
    base = null,
    roll = false,
    groups = [],
    timeline = [];
  let queued = false,
    gesture = false,
    loadTimer,
    failed = false,
    dirty = true,
    follow = false;
  const cache = new Map(),
    maxTiles = 14;
  function request() {
    if (!queued) {
      queued = true;
      requestAnimationFrame(paint);
    }
  }
  function tile(file) {
    if (cache.has(file)) {
      const saved = cache.get(file);
      cache.delete(file);
      cache.set(file, saved);
      return saved.complete && saved.naturalWidth ? saved : null;
    }
    const img = new Image();
    img.decoding = "sync";
    img.onload = () => {
      img
        .decode()
        .catch(() => {})
        .finally(request);
      request();
    };
    img.onerror = () => {
      failed = true;
      request();
    };
    cache.set(file, img);
    img.src = file;
    while (cache.size > maxTiles) cache.delete(cache.keys().next().value);
    return null;
  }
  function meters() {
    const [w, h] = base.size;
    const min = roll ? height / h : Math.min(height / h, width / w);
    K = zoom * min;
    x = clamp(x, Math.min(w / 2, width / (K * 2)), Math.max(w / 2, w - width / (K * 2)));
    y = clamp(y, Math.min(h / 2, height / (K * 2)), Math.max(h / 2, h - height / (K * 2)));
  }
  function resize() {
    if (!base) return;
    const b = stage.getBoundingClientRect();
    width = Math.round(b.width);
    height = Math.round(b.height);
    dpr = Math.min(2, devicePixelRatio || 1, 4050 / Math.max(width, height));
    const W = Math.round(width * dpr),
      H = Math.round(height * dpr);
    if (cv.width !== W || cv.height !== H) {
      cv.width = W;
      cv.height = H;
    }
    const box = map.getBoundingClientRect();
    map.width = Math.round(box.width * dpr);
    map.height = Math.round(box.height * dpr);
    dirty = true;
    request();
  }
  function mini(img) {
    if (!dirty || !roll) return;
    mctx.clearRect(0, 0, map.width, map.height);
    if (img) {
      mctx.drawImage(img, 0, 0, map.width, map.height);
      dirty = false;
    }
  }
  function running(active) {
    const hint = $("#loading");
    if (failed) {
      hint.hidden = false;
      hint.textContent = "局部图像载入失败，请查看下方原图";
      return;
    }
    if (!active) {
      clearTimeout(loadTimer);
      loadTimer = null;
      hint.hidden = true;
      return;
    }
    if (!loadTimer)
      loadTimer = setTimeout(() => {
        hint.textContent = "载入中";
        hint.hidden = false;
      }, 375);
  }
  function paint() {
    queued = false;
    if (!width || !height || !base) return;
    meters();
    const ctx = hctx,
      [w, h] = base.size;
    const tx = width / 2 - x * K,
      ty = height / 2 - y * K;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = gesture ? "low" : "high";
    const thumb = tile("plates/" + rid + (roll ? "-map" : "") + ".jpg");
    mini(thumb);
    const left = (start) => Math.round((tx + K * start) * dpr) / dpr;
    function put(im, a, z) {
      if (im) ctx.drawImage(im, left(a), ty, left(z) - left(a), h * K);
    }
    if (thumb) put(thumb, 0, w);
    let missing = false;
    if (roll) {
      const lo = clamp(x - width / (K * 2), 0, w),
        hi = clamp(x + width / (K * 2), 0, w);
      const start = Math.floor(lo / span),
        end = Math.min(Math.floor(hi / span), Math.ceil(w / span) - 1);
      if (end - start < maxTiles - 3) {
        for (let i = start; i <= end; i++) {
          const img = tile("plates/" + rid + "-" + i + ".jpg");
          if (!img) {
            missing = true;
            continue;
          }
          put(img, i * span, Math.min(w, (i + 1) * span + 2));
        }
      }
      scope.style.left = (100 * lo) / w + "%";
      scope.style.width = (100 * (hi - lo)) / w + "%";
    } else {
      const img = tile(base.file);
      missing = !img;
      if (img) put(img, 0, w);
    }
    running(missing || !thumb);
    cv.dataset.ready = missing || !thumb ? "" : rid;
    $("#less").disabled = zoom <= 1.001;
    $("#more").disabled = zoom >= 7.999;
    $("#reset").title = "复位 · " + Math.round(zoom * 100) + "%";
    if (roll && follow) {
      const hit = groups.reduce((a, b) => (Math.abs(b.x - x) < Math.abs(a.x - x) ? b : a));
      const idx = stops.indexOf(hit);
      if (idx !== pos) {
        pos = idx;
        describe();
        setMarker();
      }
    }
  }
  function coordinate(event) {
    const box = cv.getBoundingClientRect();
    return [event.clientX - box.left - width / 2, event.clientY - box.top - height / 2];
  }
  function scale(next, ax = 0, ay = 0) {
    meters();
    const x0 = x + ax / K,
      y0 = y + ay / K;
    zoom = clamp(next, 1, 8);
    meters();
    x = x0 - ax / K;
    y = y0 - ay / K;
    meters();
    request();
  }
  function pick(id, idx, hash = true) {
    failed = false;
    dirty = true;
    follow = false;
    cv.dataset.ready = "";
    rid = id;
    base = meta[rid];
    roll = rolls.includes(id);
    groups = stops.filter((r) => r.image === id);
    const valid =
      stops[idx]?.image === id
        ? idx
        : stops.findIndex((r) => r.image === id && r.title === (id === "S01" ? "虹桥" : "拱桥"));
    pos = roll ? valid : -1;
    const s = stops[pos];
    x = roll ? s.x : base.size[0] / 2;
    y = roll ? s.y : base.size[1] / 2;
    zoom = roll ? s.zoom : 1;
    $("#navigator").hidden = !roll;
    if (roll) timeline = groups.map((s) => ({ label: s.title, idx: stops.indexOf(s), id }));
    else
      timeline = images
        .filter((r) => r.id[0] === rid[0] && !rolls.includes(r.id))
        .map((r) => ({
          label: rid[0] === "S" ? r.title.split(" · ")[0] : r.id.slice(1),
          id: r.id,
          idx: -1,
        }));
    const nav = $("#stops");
    nav.replaceChildren();
    timeline.forEach((t) => act(t.label, () => pick(t.id, t.idx), nav, false));
    for (const b of $("#rolls").children) pressed(b, b.dataset.roll[0] === rid[0]);
    for (const b of $("#grid").children) pressed(b, b.dataset.key === id);
    resize();
    describe();
    request();
    if (hash) setMarker();
  }
  function setMarker() {
    const v = roll ? rid + "-" + pos : rid;
    try {
      history.replaceState(null, "", "#" + v);
    } catch (e) {}
  }
  function describe() {
    const n = timeline.findIndex((t) => t.id === rid && t.idx === pos);
    const s = stops[pos],
      nav = $("#stops");
    $("#counter").textContent = rid + (roll ? " · " + pad(n + 1) : "");
    $("#place").textContent = roll ? s.title : base.title.split(" · ").at(-1);
    $("#work").textContent = roll ? s.title : base.title;
    $("#code").textContent =
      rid +
      "　" +
      (roll
        ? base.title + "　" + pad(n + 1) + " / " + timeline.length
        : "图像　" + base.size.join(" × "));
    $("#byline").textContent = base.author + "　" + (base.accession || base.mark);
    $("#file").href = base.file;
    $("#source").href = base.source;
    $("#words").textContent = roll ? s.note : base.note;
    const links = $("#edits");
    links.replaceChildren();
    shotLinks(rid, links, roll);
    $("#onward").disabled = n === timeline.length - 1;
    $("#backward").disabled = n === 0;
    for (let i = 0; i < nav.children.length; ++i) pressed(nav.children[i], i === n);
    const now = nav.children[n];
    if (!now) return;
    const b = now.getBoundingClientRect(),
      bounds = nav.getBoundingClientRect();
    if (b.left < bounds.left || b.right > bounds.right) {
      nav.scrollLeft += b.left + b.width / 2 - bounds.left - bounds.width / 2;
    }
  }
  function step(n) {
    const i = timeline.findIndex((t) => t.id === rid && t.idx === pos),
      to = timeline[i + n];
    if (to) pick(to.id, to.idx);
  }
  $("#onward").onclick = () => step(1);
  $("#backward").onclick = () => step(-1);
  $("#less").onclick = () => scale(zoom / 1.46);
  $("#more").onclick = () => scale(zoom * 1.46);
  $("#reset").onclick = () => {
    if (roll) pick(rid, pos);
    else pick(rid);
    scale(1);
  };
  function wide() {
    const v = document.body.classList.toggle("spread");
    $("#wide").textContent = v ? "收起" : "展卷";
    $("#wide").setAttribute("aria-label", v ? "退出大图" : "切换大图");
    resize();
    cv.focus({ preventScroll: true });
  }
  $("#wide").onclick = wide;
  for (const b of $("#rolls").children) b.onclick = () => pick(b.dataset.roll);
  new ResizeObserver(resize).observe(stage);
  window.addEventListener("resize", resize);
  const pointers = new Map();
  function fingers() {
    const [a, b] = [...pointers.values()];
    if (!a) return;
    if (!b) return { a: a[0], b: a[1], d: 0 };
    return {
      a: (a[0] + b[0]) / 2,
      b: (a[1] + b[1]) / 2,
      d: Math.max(1, Math.hypot(a[0] - b[0], a[1] - b[1])),
    };
  }
  let prior = null,
    start = null,
    lastTap = null;
  cv.onpointerdown = (e) => {
    if (e.button !== 0 && e.pointerType === "mouse") return;
    gesture = true;
    cv.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, coordinate(e));
    prior = fingers();
    start = pointers.size === 1 ? [e.clientX, e.clientY, performance.now()] : null;
  };
  cv.onpointermove = (e) => {
    if (!pointers.has(e.pointerId)) return;
    follow = true;
    pointers.set(e.pointerId, coordinate(e));
    const f = fingers();
    meters();
    if (prior.d && f.d) scale((zoom * f.d) / prior.d, prior.a, prior.b);
    x -= (f.a - prior.a) / K;
    y -= (f.b - prior.b) / K;
    prior = f;
    meters();
    request();
  };
  function end(e) {
    if (!pointers.delete(e.pointerId)) return;
    prior = fingers();
    if (pointers.size === 0) {
      gesture = false;
      request();
      setMarker();
      if (
        e.type === "pointerup" &&
        start &&
        performance.now() - start[2] < 305 &&
        Math.hypot(start[0] - e.clientX, start[1] - e.clientY) < 9
      ) {
        const t = performance.now();
        if (
          lastTap &&
          t - lastTap[2] < 340 &&
          Math.hypot(e.clientX - lastTap[0], e.clientY - lastTap[1]) < 22
        ) {
          scale(zoom > 3 ? 1 : zoom * 2, ...coordinate(e));
          lastTap = null;
        } else lastTap = [e.clientX, e.clientY, t];
      }
    }
  }
  cv.onpointerup = cv.onpointercancel = cv.onlostpointercapture = end;
  cv.addEventListener(
    "wheel",
    (e) => {
      if (
        e.ctrlKey ||
        e.metaKey ||
        document.body.classList.contains("spread") ||
        document.activeElement === cv
      ) {
        e.preventDefault();
        if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
          follow = true;
          x += e.deltaX / K;
        } else scale(zoom * Math.exp(-e.deltaY * 0.004 * (e.deltaMode ? 12 : 1)), ...coordinate(e));
        request();
      } else if (Math.abs(e.deltaX) > Math.abs(e.deltaY) || e.shiftKey) {
        e.preventDefault();
        follow = true;
        x += (e.deltaX || e.deltaY) / K;
        request();
      }
    },
    { passive: false },
  );
  cv.onkeydown = (e) => {
    const amount = Math.max(18, Math.min(width, height) * 0.14) / K;
    if (e.key.startsWith("Arrow")) follow = true;
    if (e.key === "ArrowLeft") x -= amount;
    else if (e.key === "ArrowRight") x += amount;
    else if (e.key === "ArrowUp") y -= amount;
    else if (e.key === "ArrowDown") y += amount;
    else if (["=", "+"].includes(e.key)) scale(zoom * 1.36);
    else if (e.key === "-") scale(zoom / 1.36);
    else if (e.key === "0") scale(1);
    else if (e.key === "PageDown") step(1);
    else if (e.key === "PageUp") step(-1);
    else return;
    e.preventDefault();
    request();
  };
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && document.body.classList.contains("spread")) wide();
  });
  function around(e) {
    follow = true;
    const rect = map.getBoundingClientRect();
    x = (base.size[0] * (e.clientX - rect.left)) / rect.width;
    request();
  }
  map.onpointerdown = (e) => {
    map.setPointerCapture(e.pointerId);
    around(e);
  };
  map.onpointermove = (e) => {
    if (map.hasPointerCapture(e.pointerId)) around(e);
  };
  map.onpointerup = (e) => {
    if (map.hasPointerCapture(e.pointerId)) map.releasePointerCapture(e.pointerId);
    requestAnimationFrame(setMarker);
  };

  function tape(s) {
    const n = Math.floor(s);
    return pad(Math.floor(n / 60)) + ":" + pad(n % 60);
  }
  function filters(target, data, fn) {
    const nav = byId(target);
    function select(i) {
      [...nav.children].forEach((b, j) => pressed(b, j === i));
      fn(data[i][1]);
    }
    data.forEach(([title, m], i) => act(title + "　" + m.length, () => select(i), nav, i === 0));
    select(0);
    return select;
  }
  const selectPic = filters(
    "types",
    [
      ["宋本与局部", images.filter((r) => r.id[0] === "S")],
      ["明清长卷", images.filter((r) => ["M", "Q"].includes(r.id[0]))],
      ["大都会藏一", images.filter((r) => r.id[0] === "A")],
      ["大都会藏二", images.filter((r) => r.id[0] === "B")],
      ["全部", images],
    ],
    (arr) => {
      const list = $("#grid");
      list.replaceChildren();
      for (const r of arr) {
        const b = act(
          "",
          () => {
            pick(r.id);
            $("#pictures").scrollIntoView();
          },
          list,
          rid === r.id,
        );
        b.dataset.key = r.id;
        const img = new Image();
        img.alt = "";
        img.loading = "lazy";
        img.src = "plates/" + r.id + ".jpg";
        if (rolls.includes(r.id)) {
          img.className = "ribbon";
          img.src = "plates/" + r.id + "-map.jpg";
          img.style.objectPosition = (r.id === "M01" ? 53 : r.id === "Q01" ? 66 : 50) + "% center";
        }
        b.append(img, ele("small", "", r.id), ele("span", "", r.title));
      }
      const name = arr[0].accession;
      $("#imagecredit").textContent =
        name && arr.every((r) => r.accession === name)
          ? arr[0].publisher + "　" + name + "　·　" + arr[0].credit + "　·　Public Domain"
          : "图像文件含三卷通览、宋本局部和两组清代馆藏分拍。点图即可进入大图浏览。";
    },
  );
  $("#imagecount").textContent = "01　 /　" + counts.images + " 幅图像　·　" + counts.stops + " 处读图点";
  $("#filmcount").textContent =
    "02　 /　" + counts.films + " 部节目　·　" + counts.samples + " 个取样时点";
  $("#textcount").textContent = "03　 /　" + counts.reading + " 项资料";
  const selectFilm = filters(
    "kinds",
    [
      ["全部", films],
      ["本画与展览", films.filter((r) => r.kind === "核心")],
      ["木构与船工", films.filter((r) => r.kind !== "核心")],
    ],
    (arr) => {
      const list = $("#movies");
      list.replaceChildren();
      for (const r of arr) {
        const node = ele("article", "movie"),
          id = ele("div"),
          head = ele("header"),
          info = ele("div", "info");
        node.id = r.id;
        id.append(ele("span", "ref", r.id), ele("p", "kind", r.kind === "核心" ? "画卷" : "参照"));
        const h = ele("h3");
        h.append(link(r.title + " ↗", r.url, true));
        head.append(h, ele("p", "date", r.publisher + " · " + r.program + "　" + r.date));
        const time = ele("div", "filmline");
        time.setAttribute("aria-hidden", true);
        for (const s of r.samples_s) {
          const tick = ele("i");
          tick.style.left = (100 * s) / r.duration + "%";
          tick.title = tape(s);
          time.append(tick);
        }
        const when = ele("div", "where mono");
        when.append(
          ele("span", "", "复看 " + r.at),
          ele("span", "", r.samples_s.length + " 处 · 全长 " + tape(r.duration)),
        );
        const ln = ele("aside");
        shotLinks(r.id, ln);
        head.append(time, when);
        info.append(ele("p", "", r.observed), ele("p", "", r.design), ln);
        node.append(id, head, info);
        list.append(node);
      }
    },
  );
  const sel = (keys) => reading.filter((r) => keys.includes(Number(r.id.slice(1))));
  const selectText = filters(
    "topics",
    [
      ["全部", reading],
      ["本卷与细读", sel([1, 2, 3, 4, 5, 12, 13, 17, 19, 20, 21])],
      ["桥与船", sel([6, 7, 8, 9, 10, 11, 15, 16, 22])],
      ["诸本与展览", sel([14, 18, 23, 24, 25])],
    ],
    (arr) => {
      const list = $("#books");
      list.replaceChildren();
      for (const r of arr) {
        const node = ele("article", "book"),
          id = ele("p", "meta"),
          h = ele("h3");
        node.id = r.id;
        id.append(ele("span", "ref", r.id), r.by);
        h.append(link(r.title + " ↗", r.url, true));
        node.append(id, h, ele("p", "location", r.at), ele("p", "note", r.note));
        list.append(node);
      }
    },
  );
  function route(initial = false) {
    const hash = location.hash.slice(1);
    const [id, index] = hash.split("-");
    if (id === "shot") {
      const row = shots.find(r=> r.slug === index);
      if(row) {
        selectPic(0);
        pick("S01",row.stop,false);
        zoom=clamp(Math.min(width/height,2.1)*base.size[1]/row.width,1,6);
        x=row.x; y=row.y;
        meters();
        $("#counter").textContent = "S01　·　镜 " + row.number;
        $("#place").textContent = row.name;
        $("#work").textContent = row.name;
        const detail=(name,txt)=>{
          const ln=ele("span","marginal");
          ln.append(ele("strong","",name),ele("span","",txt));
          return ln;
        };
        $("#words").replaceChildren(detail("原卷",row.view), detail("推演",row.added));
        const links = $("#edits");
        links.replaceChildren(link("回到镜 " + row.number + "　" + row.name + "  ↗","../index.html#shot-"+row.slug));
        const ref = row.refs.includes("R04") ? "R04" : row.refs.includes("R01") ? "R01" : null;
        if(ref) {
          const book=reading.find(e=>e.id===ref);
          const anchor=link((ref==="R04" ? "故宫图解" : "故宫藏品说明") + "  ↗",book.url,true);
          anchor.title=book.title;
          links.append(anchor);
        }
        request();
        if(!initial) $("#pictures").scrollIntoView();
        return;
      }
    }
    if (Object.hasOwn(meta, id)) {
      const group = { S: 0, M: 1, Q: 1, A: 2, B: 3 }[id[0]];
      selectPic(group);
      pick(id, index === undefined ? undefined : Number(index), false);
      if (!initial) $("#pictures").scrollIntoView();
      return;
    }
    if (initial) pick("S01", undefined, false);
    if (/^[VR]\d\d$/.test(id)) {
      if (!byId(id)) (id[0] === "V" ? selectFilm : selectText)(0);
      requestAnimationFrame(() => byId(id)?.scrollIntoView());
    }
  }
  addEventListener("hashchange", () => route(false));
  route(true);

  // Each comparison window samples the cited file at native resolution.
  // A narrow centre crop of a full-scroll thumbnail would hide the structure.
  const samples = [
    ["S01", "宋本", "直木露在拱腹", 19385, 464, 1470],
    ["M01", "明人本", "长坡与拱弧", 11740, 524, 1130],
    ["Q01", "清院本", "桥面越过水湾", 19625, 407, 1000],
    ["A05", "大都会藏一", "桥外并泊的船只", 579, 1203, 1158],
    ["B10", "大都会藏二", "船从拱下穿过", 2890, 1020, 1760],
  ];
  function compare(box) {
    const [id, , , x0, y0, w0] = samples[Number(box.dataset.sample)];
    const [w, h] = meta[id].size,
      ctx = box.getContext("2d");
    const z = box.width / w0;
    const off = box.width / 2 - x0 * z,
      top = box.height / 2 - y0 * z;
    const parts = rolls.includes(id);
    const lo = parts ? Math.max(0, Math.floor((x0 - w0 / 2) / span)) : 0;
    const hi = parts ? Math.min(Math.floor((x0 + w0 / 2) / span), Math.ceil(w / span) - 1) : 0;
    for (let i = lo; i <= hi; i++) {
      const img = new Image();
      img.onload = () => ctx.drawImage(img, off + i * span * z, top, img.naturalWidth * z, h * z);
      img.src = parts ? "plates/" + id + "-" + i + ".jpg" : meta[id].file;
    }
  }
  const obs = new IntersectionObserver(
    (rows) => {
      rows
        .filter((v) => v.isIntersecting)
        .forEach(({ target }) => {
          obs.unobserve(target);
          compare(target);
        });
    },
    { rootMargin: "220px" },
  );
  samples.forEach(([id, title, sub], i) => {
    const b = act(
      "",
      () => {
        pick(id);
        $("#pictures").scrollIntoView();
      },
      $("#compare"),
    );
    const box = ele("canvas");
    box.dataset.sample = i;
    box.width = 585;
    box.height = 380;
    box.setAttribute("aria-hidden", "true");
    b.append(box, ele("span", "", title), ele("small", "", sub));
    obs.observe(box);
  });
})();
