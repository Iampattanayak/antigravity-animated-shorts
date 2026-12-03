#!/usr/bin/env node
/**
 * Structural, licensing, link-integrity, and runtime verification suite for cartoon-3d-short.
 * Runs cleanly with Node.js (zero external npm packages required).
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(import.meta.dirname, "..");
const SKILL = path.join(ROOT, ".agents", "skills", "cartoon-3d-short");

let passed = 0;
let failed = 0;

function check(label, cond, detail = "") {
  if (cond) {
    passed++;
    console.log(`[PASS] ${label}${detail ? ` (${detail})` : ""}`);
  } else {
    failed++;
    console.error(`[FAIL] ${label}${detail ? ` (${detail})` : ""}`);
  }
}

// 1. Structural & Manifest Checks
const skillMdPath = path.join(SKILL, "SKILL.md");
check("SKILL.md exists", fs.existsSync(skillMdPath));
const skillMd = fs.readFileSync(skillMdPath, "utf-8");
const fmMatch = skillMd.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/);
check("SKILL.md has YAML frontmatter", Boolean(fmMatch));
if (fmMatch) {
  check("Frontmatter name is cartoon-3d-short", /^name:\s*cartoon-3d-short\s*$/m.test(fmMatch[1]));
  check("Frontmatter description present", /^description:\s*.{20,}/m.test(fmMatch[1]));
}

// Check relative links inside SKILL.md
const linkMatches = [...skillMd.matchAll(/\[[^\]]+\]\((\.\/[^)#]+)\)/g)];
for (const m of linkMatches) {
  const target = path.resolve(SKILL, m[1]);
  check(`Relative link resolves: ${m[1]}`, fs.existsSync(target));
}

// 2. Preserved templates
const bridgeExpected = [
  "Bridge.tsx", "build.ts", "cardshade.ts", "cast.ts", "grade.ts", "ink.ts",
  "lensblur.ts", "lights.ts", "paint.ts", "shade.ts", "story.ts", "toon.ts", "world.ts",
];
for (const f of bridgeExpected) {
  check(`Preserved templates/bridge/${f}`, fs.existsSync(path.join(SKILL, "templates", "bridge", f)));
}

const audioExpected = [
  "cues.md", "dsp.py", "instruments.py", "mix.py", "music.py", "sfx.py", "sfx_gen.py", "timeline.py",
];
for (const f of audioExpected) {
  check(`Preserved templates/audio/${f}`, fs.existsSync(path.join(SKILL, "templates", "audio", f)));
}

const reportExpected = [
  "CONTEXT.md", "characters.md", "depth.md", "grade.md", "lighting.md", "motion.md", "outlines.md", "textures.md",
];
for (const f of reportExpected) {
  check(`Preserved references/reports/${f}`, fs.existsSync(path.join(SKILL, "references", "reports", f)));
}
check("Preserved references/STYLE_BIBLE.md", fs.existsSync(path.join(SKILL, "references", "STYLE_BIBLE.md")));

// 3. No Claude-specific mandatory tools in Antigravity SKILL.md / docs / scripts
const claudeLeakTerms = ["SendMessage", "SendUserFile", "Opus max", "~/.claude/skills"];
const filesToScan = [
  skillMdPath,
  ...fs.readdirSync(path.join(SKILL, "docs")).map((f) => path.join(SKILL, "docs", f)),
  ...fs.readdirSync(path.join(SKILL, "scripts")).map((f) => path.join(SKILL, "scripts", f)),
  path.join(ROOT, "install.py"),
];
for (const fp of filesToScan) {
  const txt = fs.readFileSync(fp, "utf-8");
  const hits = claudeLeakTerms.filter((t) => txt.includes(t));
  check(`No Claude-only refs in ${path.relative(ROOT, fp)}`, hits.length === 0, hits.join(", "));
}

// 4. Privacy & License Checks
check("Private frames/ excluded from skill", !fs.existsSync(path.join(SKILL, "references", "frames")));
check("Private sheets/ excluded from skill", !fs.existsSync(path.join(SKILL, "references", "sheets")));
const licensePath = path.join(ROOT, "LICENSE");
check("LICENSE exists", fs.existsSync(licensePath));
if (fs.existsSync(licensePath)) {
  const lic = fs.readFileSync(licensePath, "utf-8");
  check("LICENSE preserves Mr omi copyright", lic.includes("Copyright (c) 2026 Mr omi"));
  check("LICENSE preserves MIT text", lic.includes("Permission is hereby granted, free of charge"));
}

// 5. Documentation completeness
for (const doc of [
  "SOURCE_ANALYSIS.md", "ARCHITECTURE.md", "INSTALLATION.md", "MIGRATION.md",
  "PERFORMANCE.md", "QUALITY_ASSURANCE.md", "TROUBLESHOOTING.md",
]) {
  check(`docs/${doc} exists`, fs.existsSync(path.join(ROOT, "docs", doc)));
}

// 6. JS syntax checks
for (const js of ["render_stills.mjs", "render_video.mjs"]) {
  const p = path.join(SKILL, "scripts", js);
  try {
    execFileSync(process.execPath, ["--check", p], { stdio: "pipe" });
    check(`Node syntax check: ${js}`, true);
  } catch (err) {
    check(`Node syntax check: ${js}`, false, err.message);
  }
}

console.log(`\nSummary: ${passed} passed, ${failed} failed`);
process.exit(failed > 0 ? 1 : 0);

