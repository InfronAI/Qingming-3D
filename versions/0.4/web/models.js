"use strict";
// Tiny reader for the two local assets produced by glb_writer.py.
// No remote resources, textures, hierarchy, or external glTF extensions.
const PROGRAMS = {};
const Data3 = (() => {
  const loaded = new Map(),
    clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const normalize = (v) => {
    const k = Math.hypot(...v) || 1;
    return Array.from(v, (x) => x / k);
  };
  const qmix = (q, r, t) => {
    const k = q[0] * r[0] + q[1] * r[1] + q[2] * r[2] + q[3] * r[3] < 0 ? -t : t;
    return normalize([
      q[0] * (1 - t) + r[0] * k,
      q[1] * (1 - t) + r[1] * k,
      q[2] * (1 - t) + r[2] * k,
      q[3] * (1 - t) + r[3] * k,
    ]);
  };
  function parse(bytes, tag) {
    const header = new DataView(bytes),
      le = (i) => header.getUint32(i, true);
    if (le(0) !== 0x46546c67 || le(4) !== 2 || le(8) !== bytes.byteLength)
      throw Error(tag + " · GLB 不完整");
    const gltf = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 20, le(12))));
    const start = 28 + le(12);
    if (gltf.scenes[0].extras.source !== STUDY.source) throw Error("场景版本不同");
    function view(i) {
      const a = gltf.accessors[i],
        v = gltf.bufferViews[a.bufferView];
      const T = { 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }[a.componentType];
      return new T(
        bytes,
        start + (v.byteOffset || 0) + (a.byteOffset || 0),
        a.count * { SCALAR: 1, VEC3: 3, VEC4: 4 }[a.type],
      );
    }
    const models = gltf.nodes.map((n, i) => {
      const m = gltf.meshes[n.mesh].primitives[0],
        attrs = m.attributes;
      const xyz = view(attrs.POSITION),
        norm = view(attrs.NORMAL);
      const morph = m.targets ? m.targets.map((t) => [view(t.POSITION), view(t.NORMAL)]) : null;
      return {
        tag,
        name: n.name,
        group: n.extras.group,
        part: n.extras.no || 0,
        extra: n.extras,
        indices: view(m.indices),
        color: view(attrs.COLOR_0),
        base: [xyz, norm],
        morph,
        current: morph ? [xyz.slice(), norm.slice()] : [xyz, norm],
        pos: n.translation || [0, 0, 0],
        rot: n.rotation || [0, 0, 0, 1],
        id: i + (tag === "Weave" ? 1 : 65),
      };
    });
    for (const a of gltf.animations) {
      for (const c of a.channels) {
        const sampler = a.samplers[c.sampler],
          times = view(sampler.input);
        const values = view(sampler.output),
          dim = values.length / times.length;
        models[c.target.node].animation = { times, values, dim, attr: c.target.path };
      }
    }
    return models;
  }
  async function read(tag) {
    if (!PROGRAMS[tag]) {
      await new Promise((res, rej) => {
        const s = document.createElement("script");
        s.src = tag + ".js";
        s.onload = res;
        s.onerror = () => rej(Error("未找到 " + tag + ".js"));
        document.head.append(s);
      });
    }
    let buffer;
    if (Uint8Array.fromBase64) buffer = Uint8Array.fromBase64(PROGRAMS[tag]);
    else {
      const decoded = atob(PROGRAMS[tag]);
      buffer = new Uint8Array(decoded.length);
      for (let i = 0; i < decoded.length; ++i) buffer[i] = decoded.charCodeAt(i);
    }
    delete PROGRAMS[tag];
    const data = new Blob([buffer]).stream().pipeThrough(new DecompressionStream("gzip"));
    return parse(await new Response(data).arrayBuffer(), tag);
  }
  function get(tag) {
    if (!loaded.has(tag)) loaded.set(tag, read(tag));
    return loaded.get(tag);
  }
  function update(m, t) {
    const a = m.animation;
    if (!a) return;
    const { times, values, attr, dim } = a;
    const T = clamp(t, times[0], times.at(-1));
    if (m.last === T) return;
    m.last = T;
    let p = 0,
      q = times.length - 1;
    while (q - p > 1) {
      const k = (p + q) >> 1;
      if (times[k] > T) q = k;
      else p = k;
    }
    const f = (T - times[p]) / (times[q] - times[p]);
    if (attr === "weights") {
      for (let j = 0; j < 2; j++) {
        const base = m.base[j],
          out = m.current[j];
        out.set(base);
        for (let k = 0; k < dim; k++) {
          const r = values[dim * p + k] * (1 - f) + values[dim * q + k] * f;
          if (r === 0) continue;
          const a = m.morph[k][j];
          for (let i = 0; i < out.length; i++) out[i] += a[i] * r;
        }
      }
      m.dirty = true;
    } else {
      const p0 = values.subarray(dim * p, dim * p + dim),
        p1 = values.subarray(dim * q, dim * q + dim);
      if (attr === "rotation") m.rot = qmix(p0, p1, f);
      if (attr === "translation") m.pos = Array.from(p0, (s, i) => s * (1 - f) + p1[i] * f);
    }
  }
  function pose(t) {
    const n = clamp(t * STUDY.fps, 0, STUDY.poses.length - 1);
    const i = Math.floor(n),
      w = n - i,
      a = STUDY.poses[i],
      b = STUDY.poses[i + 1] || a;
    const lerp = (k) => a[k] * (1 - w) + b[k] * w;
    return {
      pos: [lerp(0), lerp(1), lerp(2)],
      rot: qmix(a.slice(3, 7), b.slice(3, 7), w),
      tilt: lerp(7),
    };
  }
  return { get, pose, update, clamp, normalize };
})();
