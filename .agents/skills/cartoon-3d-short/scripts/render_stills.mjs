#!/usr/bin/env node
/**
 * Cross-platform Remotion still renderer for cartoon-3d-short.
 * Supports draft/balanced/final profiles, REMOTION_TMP disk safety, reusable single bundle, and Chrome auto-detection.
 *
 * Usage:
 *   node render_stills.mjs --entry src/index.ts --comp BridgeShort --out out/previews/x_ --frames 0,130,450 --profile draft
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";

function parseArgs(argv) {
  const out = {
    entry: process.env.SHORT_ENTRY || process.env.BRIDGE_ENTRY || "src/index.ts",
    comp: process.env.COMP_ID || "BridgeShort",
    outPrefix: "out/previews/still_",
    frames: "0",
    profile: "draft",
    scale: null,
    dpr: null,
    publicDir: "public",
    browser: process.env.CHROME_PATH || null,
    project: process.cwd(),
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--entry") out.entry = argv[++i];
    else if (a === "--comp") out.comp = argv[++i];
    else if (a === "--out") out.outPrefix = argv[++i];
    else if (a === "--frames") out.frames = argv[++i];
    else if (a === "--profile") out.profile = argv[++i];
    else if (a === "--scale") out.scale = Number(argv[++i]);
    else if (a === "--dpr") out.dpr = Number(argv[++i]);
    else if (a === "--public") out.publicDir = argv[++i];
    else if (a === "--browser") out.browser = argv[++i];
    else if (a === "--project") out.project = path.resolve(argv[++i]);
  }
  return out;
}

function findChrome(overridePath) {
  if (overridePath && fs.existsSync(overridePath)) return overridePath;
  const plat = process.platform;
  const candidates = plat === "win32"
    ? [
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
        path.join(process.env.LOCALAPPDATA || "", "Google/Chrome/Application/chrome.exe"),
      ]
    : plat === "darwin"
      ? ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium"]
      : ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"];
  return candidates.find((p) => p && fs.existsSync(p)) || undefined;
}

function checkTempDisk() {
  const tmp = process.env.REMOTION_TMP || process.env.TEMP || process.env.TMP || os.tmpdir();
  fs.mkdirSync(tmp, { recursive: true });
  if (process.env.REMOTION_TMP) {
    process.env.TEMP = process.env.TMP = process.env.REMOTION_TMP;
  }
  try {
    const st = fs.statfsSync(tmp);
    const freeGb = (st.bavail * st.bsize) / (1024 ** 3);
    console.log(`[tmp] ${tmp} (${freeGb.toFixed(1)} GB free)`);
    if (freeGb < 4.0) {
      console.warn("[warn] Less than 4.0 GB free in temp dir. Consider setting REMOTION_TMP to a larger drive.");
    }
  } catch {
    console.log(`[tmp] ${tmp}`);
  }
}

const PROFILES = {
  draft: { scale: 0.5, dpr: 0.5, quality: 84 },
  balanced: { scale: 1.0, dpr: 1.0, quality: 90 },
  final: { scale: 1.3333, dpr: 1.0, quality: 95 },
};

const args = parseArgs(process.argv.slice(2));
const prof = PROFILES[args.profile] || PROFILES.draft;
const scale = args.scale ?? prof.scale;
const dpr = args.dpr ?? prof.dpr;

checkTempDisk();

const req = createRequire(path.join(args.project, "package.json"));
const { bundle } = req("@remotion/bundler");
const { renderStill, selectComposition } = req("@remotion/renderer");

const entryPoint = path.resolve(args.project, args.entry);
const publicDir = path.resolve(args.project, args.publicDir);
const outPrefixAbs = path.resolve(args.project, args.outPrefix);
fs.mkdirSync(path.dirname(outPrefixAbs), { recursive: true });

const browserExecutable = findChrome(args.browser);
const chromiumOptions = { gl: "angle" };

console.log(`[bundle] entry=${entryPoint} comp=${args.comp} profile=${args.profile} scale=${scale}`);
const serveUrl = await bundle({
  entryPoint,
  ...(fs.existsSync(publicDir) ? { publicDir } : {}),
});

const inputProps = dpr !== 1.0 ? { post: { dpr } } : {};
const composition = await selectComposition({
  serveUrl,
  id: args.comp,
  inputProps,
  ...(browserExecutable ? { browserExecutable } : {}),
  chromiumOptions,
});

const onBrowserLog = (l) => {
  if (l.type === "error" || l.type === "warning") {
    console.log(`[${l.type}]`, l.text.slice(0, 300));
  }
};

for (const f of args.frames.split(",").map((s) => Number(s.trim())).filter((n) => !Number.isNaN(n))) {
  const t0 = Date.now();
  const output = `${outPrefixAbs}${f}.jpg`;
  await renderStill({
    composition,
    serveUrl,
    frame: f,
    output,
    imageFormat: "jpeg",
    jpegQuality: prof.quality,
    scale,
    inputProps,
    ...(browserExecutable ? { browserExecutable } : {}),
    chromiumOptions,
    timeoutInMilliseconds: 180000,
    onBrowserLog,
  });
  console.log(`still ${f} -> ${output} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
}

