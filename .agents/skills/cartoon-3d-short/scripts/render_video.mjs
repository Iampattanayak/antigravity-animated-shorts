#!/usr/bin/env node
/**
 * Cross-platform Remotion video renderer + duration-verified FFmpeg muxer for cartoon-3d-short.
 * Supports draft/balanced/final profiles, resumable frame ranges (--frames a-b), REMOTION_TMP checks, and muxing.
 *
 * Usage:
 *   node render_video.mjs --entry src/index.ts --comp ShortComposition --out out/renders/video.mp4 --profile final --mux audio/mix.wav --final final/final.mp4
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";

function parseArgs(argv) {
  const out = {
    entry: process.env.SHORT_ENTRY || "src/index.ts",
    comp: process.env.COMP_ID || "ShortComposition",
    output: "out/renders/video.mp4",
    profile: "final",
    scale: null,
    crf: null,
    frames: null,
    concurrency: null,
    publicDir: "public",
    browser: process.env.CHROME_PATH || null,
    mux: null,
    finalOut: null,
    project: process.cwd(),
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--entry") out.entry = argv[++i];
    else if (a === "--comp") out.comp = argv[++i];
    else if (a === "--out") out.output = argv[++i];
    else if (a === "--profile") out.profile = argv[++i];
    else if (a === "--scale") out.scale = Number(argv[++i]);
    else if (a === "--crf") out.crf = Number(argv[++i]);
    else if (a === "--frames") out.frames = argv[++i];
    else if (a === "--concurrency") out.concurrency = Number(argv[++i]);
    else if (a === "--public") out.publicDir = argv[++i];
    else if (a === "--browser") out.browser = argv[++i];
    else if (a === "--mux") out.mux = argv[++i];
    else if (a === "--final") out.finalOut = argv[++i];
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
    if (freeGb < 5.0) {
      console.warn("[warn] Less than 5.0 GB free in temp dir. Set REMOTION_TMP to a drive with more space.");
    }
  } catch {
    console.log(`[tmp] ${tmp}`);
  }
}

function probeDuration(filePath) {
  const out = execFileSync("ffprobe", [
    "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", filePath,
  ], { encoding: "utf-8" });
  return Number(out.trim());
}

const PROFILES = {
  draft: { scale: 0.5, crf: 24, dpr: 0.5 },
  balanced: { scale: 1.0, crf: 20, dpr: 1.0 },
  final: { scale: 1.3333, crf: 16, dpr: 1.0 },
};

const args = parseArgs(process.argv.slice(2));
const prof = PROFILES[args.profile] || PROFILES.final;
const scale = args.scale ?? prof.scale;
const crf = args.crf ?? prof.crf;

checkTempDisk();

const req = createRequire(path.join(args.project, "package.json"));
const { bundle } = req("@remotion/bundler");
const { renderMedia, selectComposition } = req("@remotion/renderer");

const entryPoint = path.resolve(args.project, args.entry);
const publicDir = path.resolve(args.project, args.publicDir);
const outputLocation = path.resolve(args.project, args.output);
fs.mkdirSync(path.dirname(outputLocation), { recursive: true });

const browserExecutable = findChrome(args.browser);
const chromiumOptions = { gl: "angle" };

console.log(`[bundle] entry=${entryPoint} comp=${args.comp} profile=${args.profile} scale=${scale} crf=${crf}`);
const serveUrl = await bundle({
  entryPoint,
  ...(fs.existsSync(publicDir) ? { publicDir } : {}),
});

const inputProps = prof.dpr !== 1.0 ? { post: { dpr: prof.dpr } } : {};
const composition = await selectComposition({
  serveUrl,
  id: args.comp,
  inputProps,
  ...(browserExecutable ? { browserExecutable } : {}),
  chromiumOptions,
});

let frameRange = null;
if (args.frames) {
  const [a, b] = args.frames.split("-").map((s) => Number(s.trim()));
  if (!Number.isNaN(a) && !Number.isNaN(b)) frameRange = [a, b];
}

const t0 = Date.now();
await renderMedia({
  composition,
  serveUrl,
  codec: "h264",
  crf,
  scale,
  outputLocation,
  inputProps,
  ...(frameRange ? { frameRange } : {}),
  ...(args.concurrency ? { concurrency: args.concurrency } : {}),
  ...(browserExecutable ? { browserExecutable } : {}),
  chromiumOptions,
  timeoutInMilliseconds: 180000,
});
console.log(`[render] wrote ${outputLocation} in ${((Date.now() - t0) / 1000).toFixed(1)}s`);

if (args.mux) {
  const wavPath = path.resolve(args.project, args.mux);
  const finalPath = path.resolve(args.project, args.finalOut || "final/final.mp4");
  fs.mkdirSync(path.dirname(finalPath), { recursive: true });
  const vDur = probeDuration(outputLocation);
  const aDur = probeDuration(wavPath);
  const diff = Math.abs(vDur - aDur);
  console.log(`[mux] video=${vDur.toFixed(3)}s audio=${aDur.toFixed(3)}s diff=${diff.toFixed(3)}s`);
  if (diff > 0.1) {
    console.warn(`[warn] Video/audio duration mismatch (${diff.toFixed(3)}s). Check TOTAL frames vs mix.wav length.`);
  }
  execFileSync("ffmpeg", [
    "-y", "-i", outputLocation, "-i", wavPath,
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
    "-shortest", finalPath,
  ], { stdio: "inherit" });
  console.log(`[mux] wrote ${finalPath}`);
}

