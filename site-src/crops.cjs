#!/usr/bin/env node
// Cut the images the site shows for each approved catch.
//
//   node site-src/crops.cjs site-src/catches.json docs/assets/catches
//
// A catch with `box` {vp, x, y, w, h} gets <id>-before.jpg and <id>-after.jpg: the same region of
// the run's app-before-<vp>.png and app-after-<vp>.png. Box coordinates are CSS pixels; a phone
// screenshot saved at 2x (image at least 1.9x the viewport wide) is scaled up to match. Where the
// fix moved the page, `box_after` (same shape, no vp) replaces `box` for the after image. A catch with `page_box` {file, x, y, w, h}
// (no usable before/after, e.g. a process catch) gets <id>-page.jpg cut from that committed Proofs
// page screenshot in the run's screens/ folder. Output is at most
// 1200 px wide, JPEG quality 80. Prints one line per catch; exits 1 if any approved catch has no
// image. Uses ImageMagick (`magick`), as card_shots.cjs does.
const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

function run(args) {
  const r = spawnSync("magick", args, { encoding: "utf8" });
  if (r.status !== 0) throw new Error("magick failed: " + r.stderr);
  return r.stdout;
}

function cut(src, b0, dest, vp) {
  const [iw, ih] = run(["identify", "-format", "%w %h", src]).trim().split(" ").map(Number);
  const k = vp && iw >= vp * 1.9 ? 2 : 1;
  const b = { x: b0.x * k, y: b0.y * k, w: b0.w * k, h: b0.h * k };
  const x = Math.max(0, Math.round(b.x)), y = Math.max(0, Math.round(b.y));
  const w = Math.min(Math.round(b.w), iw - x), h = Math.min(Math.round(b.h), ih - y);
  if (w < 20 || h < 20) throw new Error(`box is outside ${path.basename(src)} (${iw}x${ih})`);
  run([src, "-crop", `${w}x${h}+${x}+${y}`, "+repage", "-background", "white", "-flatten",
    "-resize", "1200x>", "-strip", "-quality", "80", dest]);
}

function main() {
  const [catchesPath, outDir] = process.argv.slice(2);
  if (!catchesPath || !outDir) { console.error("usage: crops.cjs catches.json out_dir"); return 2; }
  const root = path.resolve(path.dirname(catchesPath), "..");
  const catches = JSON.parse(fs.readFileSync(catchesPath, "utf8")).filter((c) => c.approved);
  fs.mkdirSync(outDir, { recursive: true });
  const missing = [];
  for (const c of catches) {
    const screens = path.join(root, c.stack, "runs", c.run_id, "screens");
    try {
      if (c.box) {
        const b = c.box;
        cut(path.join(screens, `app-before-${b.vp}.png`), b, path.join(outDir, `${c.id}-before.jpg`), b.vp);
        cut(path.join(screens, `app-after-${b.vp}.png`), c.box_after || b, path.join(outDir, `${c.id}-after.jpg`), b.vp);
        console.log(`${c.id}: before + after`);
      } else if (c.page_box) {
        cut(path.join(screens, c.page_box.file), c.page_box, path.join(outDir, `${c.id}-page.jpg`));
        console.log(`${c.id}: page`);
      } else {
        throw new Error("no box and no page_box");
      }
    } catch (e) {
      console.log(`${c.id}: NO IMAGE (${e.message.split("\n")[0]})`);
      missing.push(c.id);
    }
  }
  if (missing.length) { console.error("No image for: " + missing.join(", ")); return 1; }
  return 0;
}

process.exitCode = main();
