// Local, offline playback tests. Run from the version folder.
const path = require("node:path"),
  fs = require("node:fs"),
  { pathToFileURL } = require("node:url");
const root = path.resolve(__dirname, ".."),
  local = path.join(root, ".tools", "browser");
if (fs.existsSync(path.join(local, "engine")))
  process.env.PLAYWRIGHT_BROWSERS_PATH ||= path.join(local, "engine");
const pw = require(require.resolve("playwright-core", { paths: [process.cwd(), local] }));
const dir = path.join(root, "work", "ui");
fs.mkdirSync(dir, { recursive: true });
async function run(suite) {
  const kind = process.env.BROWSER || "chromium";
  const opts = { headless: true };
  if (kind === "chromium") {
    const mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
    if (fs.existsSync(mac)) opts.executablePath = mac;
    opts.args = [
      "--disable-background-networking",
      "--no-first-run",
      "--disable-sync",
      "--enable-unsafe-swiftshader",
    ];
  }
  const engine = await pw[kind].launch(opts);
  const errors = [];
  async function open(file, w = 1360, h = 840) {
    const p = await engine.newPage({
      locale: "zh-CN",
      viewport: { width: w, height: h },
      hasTouch: w < 600,
    });
    p.setDefaultTimeout(45000);
    p.on("pageerror", (e) => errors.push(String(e)));
    p.on("requestfailed", (req) => {
      if (!/cancel|aborted|interrupted/i.test(req.failure()?.errorText))
        errors.push("missing " + req.url().split("/").slice(-2).join("/"));
    });
    p.on("console", (msg) => {
      if (msg.type() === "error") errors.push(msg.text().slice(0, 158));
    });
    const [localFile, fragment] = file.split("#");
    await p.goto(pathToFileURL(path.resolve(root, localFile)).href + (fragment ? "#" + fragment : ""), {
      timeout: 60000,
    });
    return p;
  }
  async function snap(p, name) {
    await p.screenshot({ path: path.join(dir, kind + "-" + name + ".jpg"), quality: 90 });
  }
  try {
    await suite({ open, snap, dir, kind, errors });
  } finally {
    await engine.close();
    if (errors.length) {
      console.error(errors.slice(0, 6));
      process.exitCode = 1;
    }
  }
}
module.exports = { run };
if (require.main === module) {
  const [file = "research/index.html", name = "atlas", w = 1360, h = 840, y = 0] = process.argv.slice(2);
  run(async ({ open, snap }) => {
    const p = await open(file, +w, +h);
    if (+y) await p.evaluate((y) => scrollTo(0, y), +y);
    await p.waitForTimeout(570);
    await snap(p, name);
    console.log(
      await p.evaluate(() => [
        document.body.scrollWidth,
        document.body.scrollHeight,
        document.querySelector("h1")?.textContent,
      ]),
    );
  });
}
