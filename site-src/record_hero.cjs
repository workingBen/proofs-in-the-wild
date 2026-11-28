#!/usr/bin/env node
// Record the README's hero GIFs from the built site's phone hero (the sweeping before/after slider).
//
//   python3 site-src/build.py && node site-src/record_hero.cjs [--keep DIR]
//
// Writes docs/assets/hero.gif (light) and docs/assets/hero-dark.gif. The stage is the .mhero block
// copied out of the built docs/index.html, laid out landscape (slider left, "Proofs wrote" right)
// and styled by docs/site.css, so the GIF is the site's own slider and never drifts from it.
// Frames are exact, as in Host Headroom's record_hero.cjs: each one calls the slider's seek(t)
// (docs/site.js) and screenshots, so the result does not depend on how fast this machine renders.
// Encodes with ffmpeg at the first rung of LADDER that keeps each GIF under MAX_GIF.
// Needs node, ffmpeg and Playwright (PLAYWRIGHT_DIR, ~/.cache/proofs-playwright, or a global install).
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");

const ROOT = path.resolve(__dirname, "..");
const DOCS = path.join(ROOT, "docs");
const OUT = path.join(DOCS, "assets");
const W = 960, H = 540;
const CYCLE = 6000;               // ms: site.js holds Before 1.1 s, sweeps 1.7 s, holds After 1.5 s, sweeps back
const FPS = 15;                   // frames captured; the GIF may use fewer
const MAX_GIF = 390 * 1024;       // the site test allows 400 KB per image
// (frames per second, width px): sharpness first, then smoothness.
const LADDER = [[15, 960], [12, 960], [12, 880], [10, 800], [10, 720], [8, 640]];

function loadPlaywright() {
  const tries = [process.env.PLAYWRIGHT_DIR,
    path.join(os.homedir(), ".cache", "proofs-playwright", "node_modules", "playwright"), "playwright"].filter(Boolean);
  for (const t of tries) { try { return require(t); } catch (e) { /* next */ } }
  throw new Error("Playwright not found; npm install --prefix ~/.cache/proofs-playwright playwright@1.61.1");
}

function arg(name) { const i = process.argv.indexOf("--" + name); return i > 0 ? process.argv[i + 1] : null; }

function stageHtml(theme) {
  const index = fs.readFileSync(path.join(DOCS, "index.html"), "utf8");
  const start = index.indexOf('<div class="mhero">');
  const end = index.indexOf("</p></div>", start);
  if (start < 0 || end < 0) throw new Error("no .mhero block in docs/index.html; run site-src/build.py first");
  const hero = index.slice(start, end + "</p></div>".length).replace(/ loading="lazy"/g, "");
  const light = theme === "light";
  return `<!doctype html><html lang="en"><head><meta charset="utf-8">
<base href="file://${DOCS}/">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="site.css">
<style>
html, body { margin:0; width:${W}px; height:${H}px; overflow:hidden; }
body { display:grid; place-items:center; ${light ? "background:#f4efe6;" : "background:radial-gradient(110% 130% at 88% 0%, #2f2719 0%, #231e15 42%, #18150f 75%, #121009 100%);"} }
.mhero { display:grid !important; grid-template-columns:330px 470px; gap:56px; align-items:center; }
.ba { box-shadow:0 20px 48px rgba(0,0,0,${light ? ".18" : ".4"}); }
.baq { margin:0; font-size:21px; ${light ? "color:#5f594e;" : ""} }
.baq b { font-size:18px; margin-bottom:10px; ${light ? "color:#b23c0b;" : ""} }
.baq q { font-size:40px; line-height:1.15; margin-bottom:16px; ${light ? "color:#1d1b17;" : ""} }
</style></head><body>${hero}</body></html>`;
}

function ffmpeg(args) {
  const r = spawnSync("ffmpeg", ["-y", "-loglevel", "error"].concat(args), { encoding: "utf8" });
  if (r.status !== 0) throw new Error("ffmpeg failed: " + r.stderr);
}

function gif(framesDir, out) {
  for (const [fps, width] of LADDER) {
    const graph = `fps=${fps},scale=${width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];` +
      "[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle";
    ffmpeg(["-framerate", String(FPS), "-i", path.join(framesDir, "f%04d.png"), "-filter_complex", graph, "-loop", "0", out]);
    const size = fs.statSync(out).size;
    if (size <= MAX_GIF) { console.log(`${path.basename(out)}: ${fps} fps, ${width} px wide, ${size} bytes`); return; }
  }
  throw new Error(`${out} is still over ${MAX_GIF} bytes at the last rung`);
}

process.on("unhandledRejection", (e) => { console.error(String(e)); process.exit(1); });

(async () => {
  const { chromium } = loadPlaywright();
  const keep = arg("keep") && path.resolve(arg("keep"));
  const work = keep || fs.mkdtempSync(path.join(os.tmpdir(), "piw-hero-"));
  fs.mkdirSync(work, { recursive: true });
  const browser = await chromium.launch({ args: ["--disable-features=MacAppCodeSignClone"] });
  try {
    for (const theme of ["light", "dark"]) {
      const stage = path.join(work, `stage-${theme}.html`);
      fs.writeFileSync(stage, stageHtml(theme));
      const frames = path.join(work, `frames-${theme}`);
      fs.rmSync(frames, { recursive: true, force: true });
      fs.mkdirSync(frames);
      const page = await browser.newPage({ viewport: { width: W, height: H }, colorScheme: theme });
      const errors = [];
      page.on("pageerror", (e) => errors.push(String(e)));
      await page.goto("file://" + stage);
      await page.addScriptTag({ path: path.join(DOCS, "site.js") });
      await page.waitForLoadState("networkidle");
      await page.evaluate(() => Promise.all([document.fonts.ready].concat([...document.images].map((i) =>
        i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; })))));
      const n = Math.round(CYCLE / 1000 * FPS);
      for (let i = 0; i < n; i++) {
        await page.evaluate((t) => document.querySelector("[data-ba]").seek(t), i * 1000 / FPS);
        await page.screenshot({ path: path.join(frames, `f${String(i).padStart(4, "0")}.png`) });
      }
      await page.close();
      if (errors.length) throw new Error(errors.join("\n"));
      gif(frames, path.join(OUT, theme === "light" ? "hero.gif" : "hero-dark.gif"));
    }
  } finally {
    await browser.close();
    if (!keep) fs.rmSync(work, { recursive: true, force: true });
  }
})();
