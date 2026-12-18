// Observe the media times actually submitted by the decoder to the compositor.
// No assumptions about the time readout on the native playback controls.
const { run } = require("./browser.cjs");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { createHash } = require("node:crypto");

async function signature(file) {
  const hash = createHash("sha256");
  for await (const bytes of fs.createReadStream(file)) hash.update(bytes);
  return hash.digest("hex");
}

run(async ({ open, kind, dir }) => {
  const mobile = kind === "webkit";
  const p = await open("index.html", mobile ? 390 : 1360, mobile ? 844 : 890);
  await p.waitForFunction(() => document.querySelector("#player").readyState >= 1);
  const cuts = await p.evaluate(() => SHOW.shots.map(
    s => ({ n: s.first, name: s.slug, image: s.original, last: s.last })
  ));
  const targets = [];
  assert.equal(cuts.length, 54);
  for (const c of [...cuts.slice(1), cuts[0]]) {
    targets.push({ ...c, step: false });
    if (c.name === "hull") {
      for (let n = c.n + 1; n <= c.last; ++n) targets.push({ ...c, n, step: true });
    }
    if (c.name === "avenue") targets.push({ ...c, n: c.last, step: false });
  }

  const trace = [];
  for (const { n, step, name, image } of targets) {
    const observation = await p.evaluate(async ({ n, step }) => {
      const video = document.getElementById("player");
      const presented = new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error("No video frame " + n)), 8000);
        video.requestVideoFrameCallback((_, m) => {
          clearTimeout(timer);
          resolve(m.mediaTime);
        });
      });
      const seeked = new Promise(resolve => video.addEventListener("seeked",
        () => resolve(video.currentTime), { once: true }));
      if (step) document.getElementById("advance").click();
      else location.hash = "frame-" + n;
      const time = await presented;
      const playhead = await seeked;
      const art = document.getElementById("fragment");
      await art.decode();
      return {
        time, playhead, source: art.getAttribute("src"), width: art.naturalWidth,
        label: document.getElementById("frame").title
      };
    }, { n, step });
    const { time, playhead, source, label, width } = observation;
    assert(Math.abs(time * 24 - (n - 1)) < 0.001, JSON.stringify([n, observation]));
    assert(Math.abs(playhead * 24 - (n - 1)) < 0.25, n);
    assert.equal(source, image);
    assert(width > 0 && label.startsWith("第 " + n + " 帧 "), JSON.stringify(observation));
    trace.push({ frame: n, shot: name, time, source });
  }
  assert.equal(trace.length, 150);
  assert.deepEqual(trace.filter(c => c.shot === "hull").map(c => c.frame),
    Array.from({length: 96}, (_, i) => 2881 + i));
  await p.close();
  const result = { kind, screen: await signature("index.html"),
    movie: await signature("output/Qingming.mp4"), trace };
  fs.writeFileSync(path.join(dir, kind + "-presented.json"), JSON.stringify(result, null, 2));
  console.log(kind, "54 shot starts with source images, 96 oar frames and last frame presented exactly");
});

