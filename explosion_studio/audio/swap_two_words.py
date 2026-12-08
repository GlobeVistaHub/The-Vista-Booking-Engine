"""Exact 2-word surgical swap directly on duo_master_golden_backup.wav.

1. Uses Gemini 2.5 Flash audio timestamping on two short windows to locate ONLY:
   - Word 1: "تخطف" inside [0.0s .. 3.0s]
   - Word 2: "بيتفككوا" inside [9.5s .. 18.0s]
2. Snaps start/end boundaries within +-80ms to nearest local 10ms RMS minimum.
3. Generates ONLY those 2 single words (تِخْطَف and بِيتْعِرِضُوا) via Gemini 3.1 Flash TTS (Enceladus).
4. Splices ONLY those 2 words right-to-left into duo_master_golden_backup.wav -> duo_master_raw24k.wav.
"""

from __future__ import annotations

import base64
import json
import os
import re
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

import numpy as np
from dotenv import load_dotenv


ROOT = Path(r"e:\Projects\the-vista_booking_engine")
load_dotenv(ROOT / ".env.local")
API_KEY = os.getenv("GOOGLE_AI_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing GOOGLE_AI_API_KEY in .env.local")

TTS_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-tts-preview:generateContent?key={API_KEY}"
ANALYZE_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

SR = 24000
STEMS = ROOT / "explosion_studio" / "audio" / "stems"
GOLDEN = STEMS / "duo_master_golden_backup.wav"
OUT_RAW24 = STEMS / "duo_master_raw24k.wav"


def read_wav24(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def write_wav24(path: Path, mono: np.ndarray) -> None:
    clipped = np.clip(mono, -0.999, 0.999)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def locate_word_in_clip(clip_path: Path, target_word: str, full_transcript: str) -> tuple[float, float]:
    """Ask Gemini 2.5 Flash for the exact [start_sec, end_sec] of target_word inside a short WAV clip."""
    audio_b64 = base64.b64encode(clip_path.read_bytes()).decode("ascii")
    prompt = (
        f"Listen carefully to this Arabic audio clip. The transcript is:\n\"{full_transcript}\"\n\n"
        f"Locate the EXACT spoken start time and end time (in seconds, decimal like 1.24) of ONLY the single word \"{target_word}\". "
        f"Return STRICT JSON only with keys start_sec and end_sec, no markdown, e.g. {{\"start_sec\": 1.15, \"end_sec\": 1.62}}"
    )
    payload = {
        "contents": [
            {
                "parts": [
                    {"inlineData": {"mimeType": "audio/wav", "data": audio_b64}},
                    {"text": prompt},
                ]
            }
        ],
        "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        ANALYZE_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    txt = data["candidates"][0]["content"]["parts"][0]["text"]
    m = re.search(r"\{.*\}", txt, re.S)
    parsed = json.loads(m.group(0) if m else txt)
    s0, s1 = float(parsed["start_sec"]), float(parsed["end_sec"])
    if not (0.15 <= (s1 - s0) <= 1.4):
        raise RuntimeError(f"Unreasonable word span for '{target_word}': {s0}..{s1} (raw: {txt})")
    return s0, s1


def snap_to_rms_valley(mono: np.ndarray, t_sec: float, window_ms: float = 80.0) -> float:
    """Snap a timestamp within +-window_ms to the lowest 10ms RMS valley."""
    hop = int(0.010 * SR)
    center = int(round(t_sec * SR))
    half = int(round((window_ms / 1000.0) * SR))
    lo = max(0, center - half)
    hi = min(len(mono) - hop, center + half)
    best_pos = center
    best_rms = 1e9
    for pos in range(lo, hi + 1, hop // 2):
        rms = float(np.sqrt(np.mean(mono[pos : pos + hop] ** 2)))
        if rms < best_rms:
            best_rms = rms
            best_pos = pos + hop // 2
    return best_pos / SR


def generate_single_word(word_id: str, prompt_text: str) -> np.ndarray:
    """Generate ONLY 1 single word via Gemini 3.1 Flash TTS (Enceladus)."""
    out_wav = STEMS / f"{word_id}_raw24k.wav"
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": "Enceladus"}
                }
            },
        },
    }
    print(f"[Word TTS] Generating ONLY '{word_id}' (Enceladus)...")
    for attempt in range(5):
        req = urllib.request.Request(
            TTS_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            if e.code == 429 and attempt < 4:
                print(f"[Word TTS] 429 rate-limit on {word_id}, sleeping 35s...")
                time.sleep(35)
                continue
            raise RuntimeError(f"HTTP {e.code}: {err_body}") from e

    raw_b64 = data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    pcm_bytes = base64.b64decode(raw_b64)
    write_wav24(out_wav, np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0)

    arr = read_wav24(out_wav)
    active = np.where(np.abs(arr) > 0.008)[0]
    if len(active) > 0:
        pad = int(0.015 * SR)
        arr = arr[max(0, int(active[0]) - pad) : min(len(arr), int(active[-1]) + pad)]
    fn = min(int(0.010 * SR), len(arr) // 4)
    if fn > 1:
        arr[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)
        arr[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
    return arr


def splice_word(base: np.ndarray, t0: float, t1: float, replacement: np.ndarray) -> np.ndarray:
    """Splice replacement word strictly between [t0, t1] with 12ms edge fades & RMS matching."""
    i0, i1 = int(round(t0 * SR)), int(round(t1 * SR))
    orig_slice = base[i0:i1]
    rms_orig = float(np.sqrt(np.mean(orig_slice ** 2))) + 1e-6
    rms_rep = float(np.sqrt(np.mean(replacement ** 2))) + 1e-6
    rep = replacement * (rms_orig / rms_rep)

    fn = int(0.012 * SR)
    before = base[:i0].copy()
    after = base[i1:].copy()
    if len(before) > fn:
        before[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
    if len(after) > fn:
        after[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)

    pad_gap = np.zeros(int(0.015 * SR), dtype=np.float32)
    return np.concatenate([before, pad_gap, rep, pad_gap, after])


def main() -> None:
    if not GOLDEN.exists():
        raise FileNotFoundError(f"Missing {GOLDEN}")
    golden = read_wav24(GOLDEN)
    print(f"[Loaded Golden Backup] {len(golden)/SR:.2f}s untouched")

    # Save tiny analysis clips
    clip1_path = STEMS / "probe_w1.wav"
    clip2_path = STEMS / "probe_w2.wav"
    c2_offset = 9.5
    write_wav24(clip1_path, golden[: int(3.0 * SR)])
    write_wav24(clip2_path, golden[int(c2_offset * SR) : int(18.0 * SR)])

    raw_w1_s, raw_w1_e = locate_word_in_clip(
        clip1_path, "تخطف", "عايز تعرض منتجك بطريقة تخطف العين"
    )
    w1_s = snap_to_rms_valley(golden, raw_w1_s)
    w1_e = snap_to_rms_valley(golden, raw_w1_e)
    print(f"[Locate Word 1 'تخطف'] raw=({raw_w1_s:.3f}s..{raw_w1_e:.3f}s) -> snapped=({w1_s:.3f}s..{w1_e:.3f}s)")

    raw_w2_s, raw_w2_e = locate_word_in_clip(
        clip2_path, "بيتفككوا", "أول ترند البراندات واللبس الهودي والكوتش والنضارة بيتفككوا قدامك ثري دي في استوديو كامل"
    )
    w2_s = snap_to_rms_valley(golden, c2_offset + raw_w2_s)
    w2_e = snap_to_rms_valley(golden, c2_offset + raw_w2_e)
    print(f"[Locate Word 2 'بيتفككوا'] raw=({c2_offset+raw_w2_s:.3f}s..{c2_offset+raw_w2_e:.3f}s) -> snapped=({w2_s:.3f}s..{w2_e:.3f}s)")

    # Use already-generated single word 1 ('تِخْطَف')
    w1_path = STEMS / "word1_takhtaf_raw24k.wav"
    w1_raw = read_wav24(w1_path)
    active1 = np.where(np.abs(w1_raw) > 0.008)[0]
    w1_audio = w1_raw[max(0, int(active1[0]) - int(0.015 * SR)) : min(len(w1_raw), int(active1[-1]) + int(0.015 * SR))]
    fn1 = min(int(0.010 * SR), len(w1_audio) // 4)
    w1_audio[:fn1] *= np.linspace(0.0, 1.0, fn1, dtype=np.float32)
    w1_audio[-fn1:] *= np.linspace(1.0, 0.0, fn1, dtype=np.float32)

    # Extract ONLY the single mid-sentence word 'بيتعرضوا' from already-generated patch_fashion_raw24k.wav (0 TTS calls!)
    patch2_path = STEMS / "patch_fashion_raw24k.wav"
    p2_raw = read_wav24(patch2_path)
    raw_p2_s, raw_p2_e = locate_word_in_clip(
        patch2_path, "بيتعرضوا", "أول ترند البراندات واللبس الهودي والكوتش والنضارة بيتعرضوا قدامك ثري دي في استوديو كامل"
    )
    p2_s = snap_to_rms_valley(p2_raw, raw_p2_s)
    p2_e = snap_to_rms_valley(p2_raw, raw_p2_e)
    print(f"[Extract Word 2 'بِيتْعِرِضُوا'] from {patch2_path.name}: {p2_s:.3f}s..{p2_e:.3f}s")
    w2_audio = p2_raw[int(round(p2_s * SR)) : int(round(p2_e * SR))].copy()
    fn2 = min(int(0.010 * SR), len(w2_audio) // 4)
    w2_audio[:fn2] *= np.linspace(0.0, 1.0, fn2, dtype=np.float32)
    w2_audio[-fn2:] *= np.linspace(1.0, 0.0, fn2, dtype=np.float32)

    # Splice right-to-left (Word 2 first, then Word 1) so earlier timestamps never shift!
    res = splice_word(golden, w2_s, w2_e, w2_audio)
    res = splice_word(res, w1_s, w1_e, w1_audio)
    write_wav24(OUT_RAW24, res)
    print(f"[Swap Complete] Saved 2-word patched master -> {OUT_RAW24.name} ({len(res)/SR:.2f}s)")


if __name__ == "__main__":
    main()
