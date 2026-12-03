#!/usr/bin/env python3
"""Bootstrap and validate word-level timings (`words.json`) from local STT output or a plain transcript.

Supports:
  1. Validating an existing words.json (`--validate voice/words.json`)
  2. Importing Whisper / faster-whisper JSON (`--whisper stt.json --out voice/words.json`)
  3. Estimating syllable-weighted word timings from plain text + audio duration (`--text script.txt --dur 67.5 --out voice/words.json`)
"""
import argparse
import json
import re
import sys
import wave
from pathlib import Path


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def validate_words(words: list[dict]) -> list[str]:
    issues = []
    prev_e = 0.0
    for i, item in enumerate(words):
        if not all(k in item for k in ("w", "s", "e")):
            issues.append(f"Index {i}: missing required keys w/s/e")
            continue
        s, e = float(item["s"]), float(item["e"])
        if e <= s:
            issues.append(f"Index {i} ('{item['w']}'): non-positive duration {s:.3f} -> {e:.3f}")
        if s < prev_e - 1e-4:
            issues.append(f"Index {i} ('{item['w']}'): overlaps previous word ({s:.3f} < {prev_e:.3f})")
        if s - prev_e > 0.35 and i > 0:
            issues.append(f"Index {i} ('{item['w']}'): long pause {s - prev_e:.2f}s (check natural pacing)")
        prev_e = e
    return issues


def from_whisper(data: dict) -> list[dict]:
    out = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            txt = (w.get("word") or w.get("text") or "").strip()
            if txt:
                out.append({"w": txt, "s": round(float(w["start"]), 3), "e": round(float(w["end"]), 3)})
    return out


def estimate_from_text(text: str, dur: float, start_offset: float = 0.08) -> list[dict]:
    tokens = re.findall(r"\S+", text)
    if not tokens:
        return []
    weights = [max(1, len(re.sub(r"[^a-zA-Z0-9]", "", t))) for t in tokens]
    total_w = sum(weights)
    usable = max(0.5, dur - start_offset - 0.15)
    t = start_offset
    out = []
    for tok, w in zip(tokens, weights):
        dt = usable * (w / total_w)
        out.append({"w": tok, "s": round(t, 3), "e": round(t + max(0.05, dt - 0.015), 3)})
        t += dt
    return out


def main():
    ap = argparse.ArgumentParser(description="Create or validate voice/words.json.")
    ap.add_argument("--validate", help="Validate an existing words.json file")
    ap.add_argument("--whisper", help="Convert Whisper/faster-whisper JSON output to words.json")
    ap.add_argument("--text", help="Plain narration text file for fallback timing estimation")
    ap.add_argument("--wav", help="Optional WAV file to read exact duration")
    ap.add_argument("--dur", type=float, help="Audio duration in seconds (if --wav omitted)")
    ap.add_argument("--out", default="voice/words.json", help="Output words.json path")
    args = ap.parse_args()

    if args.validate:
        words = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        issues = validate_words(words)
        dur = words[-1]["e"] if words else 0.0
        wps = len(words) / dur if dur > 0 else 0.0
        print(f"Words: {len(words)}, span: {dur:.2f}s, pace: {wps:.2f} wps")
        for iss in issues:
            print("  WARN:", iss)
        return 0

    if args.whisper:
        words = from_whisper(json.loads(Path(args.whisper).read_text(encoding="utf-8")))
    elif args.text:
        dur = wav_duration(Path(args.wav)) if args.wav else args.dur
        if not dur:
            print("Provide --wav or --dur when estimating from --text.", file=sys.stderr)
            return 1
        words = estimate_from_text(Path(args.text).read_text(encoding="utf-8"), dur)
    else:
        ap.print_help()
        return 1

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(words, indent=2) + "\n", encoding="utf-8")
    issues = validate_words(words)
    print(f"Wrote {len(words)} words to {out_path} ({len(issues)} warnings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

