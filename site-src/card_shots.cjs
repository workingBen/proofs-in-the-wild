#!/usr/bin/env node
// Screenshot the card (design-review item or pr-qa finding row) that holds each catch's quote,
// plus the app's before/after shots for each run and viewport the catches use.
//
//   node site-src/card_shots.cjs site-src/catches.json OUT_DIR
//
// Writes <id>-card.jpg and <run_id>-<vp>-before.jpg / -after.jpg. Needs Playwright (found the way
// proofs' review_page/launch.cjs finds it) and ImageMagick's `magick`.
// Exit 1 and a list when a quote cannot be located.
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");

const ROOT = path.resolve(__dirname, "..");
const CHROME_ARGS = ["--disable-features=MacAppCodeSignClone"];
const MAX_CARD_HEIGHT = 1800;

function loadPlaywright() {
  const tries = [
    process.env.PLAYWRIGHT_DIR,
    path.join(os.homedir(), ".cache", "proofs-playwright", "node_modules", "playwright"),
    "playwright",
  ].filter(Boolean);
  for (const t of tries) {
    try { return require(t); } catch (e) { /* next */ }
  }
  throw new Error("Playwright not found; npm install --prefix ~/.cache/proofs-playwright playwright@1.61.1");
}

async function launch(chromium) {
  try {
    return await chromium.launch({ args: CHROME_ARGS });
  } catch (e) {
    if (!/Executable doesn't exist/.test(String(e && e.message))) throw e;
    return chromium.launch({ channel: "chrome", args: CHROME_ARGS });
  }
}

function magick(src, dest, resize, quality) {
  const r = spawnSync("magick", [src, "-background", "white", "-flatten", "-resize", resize,
    "-strip", "-quality", String(quality), dest]);
  if (r.status !== 0) throw new Error("magick failed: " + String(r.stderr));
}

// Runs in the page: returns the box (page coordinates) of the card holding the quote, or null.
function locate(quote) {
  const fold = (s) => s.replace(/[“”]/g, '"').replace(/[‘’]/g, "'").replace(/\s+/g, " ").trim();
  const want = fold(quote);
  document.querySelectorAll("details").forEach((d) => { d.open = true; });
  // Prefer the deepest element whose text holds the whole quote.
  let best = null;
  const all = document.body.querySelectorAll("*");
  for (const el of all) {
    if (["SCRIPT", "STYLE", "NOSCRIPT"].includes(el.tagName)) continue;
    if (!fold(el.textContent || "").includes(want)) continue;
    if (!best || best.contains(el)) best = el;
  }
  if (!best) return null;
  let card = null;
  for (const sel of [".rp-item", "ol.findings > li", "li.finding", ".finding-row", "article.finding"]) {
    card = best.closest(sel);
    if (card) break;
  }
  if (!card) {
    // Fall back to the nearest ancestor that is a list item, article or section card.
    card = best.closest("li, article, section, .card, tr") || best;
  }
  // Sticky bars would be painted over the card in a full-page capture.
  for (const el of document.querySelectorAll("*")) {
    const pos = getComputedStyle(el).position;
    if ((pos === "fixed" || pos === "sticky") && !card.contains(el)) el.style.visibility = "hidden";
  }
  card.scrollIntoView({ block: "start" });
  const r = card.getBoundingClientRect();
  const q = best.getBoundingClientRect();
  return {
    quoteBottom: q.bottom - r.top,
    x: r.left + window.scrollX, y: r.top + window.scrollY, w: r.width, h: r.height,
    cls: card.className || card.tagName, hidden: r.width === 0 || r.height === 0,
  };
}

async function main() {
  const [catchesPath, outDir] = process.argv.slice(2);
  if (!catchesPath || !outDir) {
    console.error("usage: card_shots.cjs CATCHES OUT_DIR");
    return 2;
  }
  fs.mkdirSync(outDir, { recursive: true });
  let catches = JSON.parse(fs.readFileSync(catchesPath, "utf8"));
  const only = (process.env.CARD_IDS || "").split(",").filter(Boolean);
  const all = catches;
  if (only.length) catches = catches.filter((c) => only.includes(c.id));
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "cardshots-"));
  const { chromium } = loadPlaywright();
  const browser = await launch(chromium);
  const missing = [];
  let located = 0;
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  for (const c of catches) {
    const page = await context.newPage();
    try {
      await page.goto("file://" + path.join(ROOT, c.page), { waitUntil: "load" });
      await page.evaluate(() => document.fonts && document.fonts.ready);
      await page.waitForTimeout(300);
      const box = await page.evaluate(locate, c.quote);
      if (!box || box.hidden) {
        missing.push(c.id);
        console.log("MISSING " + c.id);
        continue;
      }
      // A tall card is clipped to its first 1800 px, unless the quote sits lower: then the
      // window slides down far enough to include it.
      const offset = box.quoteBottom > MAX_CARD_HEIGHT
        ? Math.min(box.h - MAX_CARD_HEIGHT, box.quoteBottom - MAX_CARD_HEIGHT + 150) : 0;
      const h = Math.min(box.h - offset, MAX_CARD_HEIGHT);
      const png = path.join(tmp, c.id + ".png");
      await page.screenshot({
        path: png, fullPage: true,
        clip: { x: Math.max(0, box.x), y: box.y + offset, width: Math.max(1, Math.min(box.w, 1280)), height: h },
      });
      magick(png, path.join(outDir, c.id + "-card.jpg"), "1000x>", 70);
      located++;
      console.log("ok " + c.id + " [" + box.cls + "] " + Math.round(box.w) + "x" + Math.round(box.h) +
        (box.h > MAX_CARD_HEIGHT ? " (clipped)" : "") +
        (offset ? " (window moved down " + Math.round(offset) + " px to keep the quote)" : ""));
    } catch (e) {
      missing.push(c.id);
      console.log("ERROR " + c.id + ": " + e.message);
    } finally {
      await page.close();
    }
  }
  await browser.close();

  // App shots, one pair per run and viewport.
  const pairs = new Map();
  for (const c of all) {
    const vp = (c.viewports || []).includes(390) ? 390 : 1440;
    pairs.set(c.run_id + "|" + vp, { stack: c.stack, run: c.run_id, vp });
  }
  for (const { stack, run, vp } of only.length ? [] : pairs.values()) {
    const dir = path.join(ROOT, stack, "runs", run, "screens");
    for (const which of ["before", "after"]) {
      const src = firstExisting(dir, vp, which);
      if (!src) {
        console.log("NO APP SHOT " + run + " " + vp + " " + which);
        continue;
      }
      magick(src, path.join(outDir, run + "-" + vp + "-" + which + ".jpg"), (vp === 390 ? 420 : 640) + "x>", 60);
      console.log("app " + run + " " + vp + " " + which + " <- " + path.basename(src));
    }
  }
  if (missing.length) {
    console.log("\nCould not locate " + missing.length + " quote(s):\n  " + missing.join("\n  "));
    return 1;
  }
  console.log("\ncard shots: " + located + "/" + catches.length);
  return 0;
}

// app-<which>-<vp>.png, else the closest equivalents some early runs have.
function firstExisting(dir, vp, which) {
  const phone = vp === 390;
  const names = [
    "app-" + which + "-" + vp + ".png",
    which + "-" + (phone ? "390" : "1280") + ".png",
    "pr-qa-evidence-" + which + "-" + (phone ? "phone" : "desktop") + ".png",
  ];
  for (const n of names) {
    const p = path.join(dir, n);
    if (fs.existsSync(p)) return p;
  }
  return null;
}

main().then((code) => process.exit(code), (e) => { console.error(e); process.exit(1); });
