"""Surgical patch: preserve golden 53.28s duo take from clause 2 onward, replacing ONLY clause 1 with explicit Cairo harakat تِخْطَف."""

from __future__ import annotations

import base64
import json
import os
import shutil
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

MODEL_ENDPOINT = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"gemini-3.1-flash-tts-preview:generateContent?key={API_KEY}"
)

STEMS = ROOT / "explosion_studio" / "audio" / "stems"
GOLDEN_BAK = STEMS / "duo_master_golden_backup.wav"
TARGET_RAW24 = STEMS / "duo_master_raw24k.wav"
PATCH_WAV = STEMS / "patch_clause1_raw24k.wav"

CLAUSE_PROMPT = (
    "Speak purely in natural everyday Egyptian Cairo Arabic (0% Fusha) as Mazen — "
    "confident, energetic, charismatic creative director delivering a commercial Reel hook, "
    "crisp studio microphone, pronounce تِخْطَف clearly in Cairo Egyptian dialect: "
    "عايز تعرض منتجك بطريقة تِخْطَف العين"
)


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
        wf.setframerate(24000)
        wf.writeframes(pcm.tobytes())


def fetch_patch_clause() -> Path:
    payload = {
        "contents": [{"parts": [{"text": CLAUSE_PROMPT}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": "Enceladus"}
                }
            },
        },
    }
    print("[Patch] Generating crisp تِخْطَف clause via Gemini 3.1 Flash TTS (Enceladus)...")
    for attempt in range(5):
        req = urllib.request.Request(
            MODEL_ENDPOINT,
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
                print("[Patch] 429 rate-limit, sleeping 35s...")
                time.sleep(35)
                continue
            raise RuntimeError(f"HTTP {e.code}: {err_body}") from e

    raw_b64 = data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    pcm_bytes = base64.b64decode(raw_b64)
    with wave.open(str(PATCH_WAV), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(pcm_bytes)
    return PATCH_WAV


def main() -> None:
    if not GOLDEN_BAK.exists():
        shutil.copy2(TARGET_RAW24, GOLDEN_BAK)
        print(f"[Backup] Saved golden take -> {GOLDEN_BAK.name}")

    sr24 = 24000
    golden = read_wav24(GOLDEN_BAK)

    # Locate the pause valley between "العين.." and "ومن غير ما ولا لقطة..." in [1.6s .. 3.6s]
    hop = int(0.020 * sr24)
    n_bins = len(golden) // hop
    env = np.sqrt(np.mean(golden[: n_bins * hop].reshape(n_bins, hop) ** 2, axis=1))
    b0, b1 = int(1.6 / 0.020), int(3.6 / 0.020)
    valley_idx = b0 + int(np.argmin(env[b0:b1]))
    split_sec = valley_idx * 0.020
    split_sample = int(split_sec * sr24)
    print(f"[Patch] Detected clause pause valley at {split_sec:.3f}s (env={env[valley_idx]:.5f})")

    # Trim golden tail right from the silence valley onward
    tail = golden[split_sample:].copy()
    # Clean 20ms fade-in on tail start
    fade_n = int(0.020 * sr24)
    tail[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)

    # Generate & trim new clause 1
    fetch_patch_clause()
    c1 = read_wav24(PATCH_WAV)
    active = np.where(np.abs(c1) > 0.005)[0]
    if len(active) > 0:
        pad = int(0.04 * sr24)
        c1 = c1[max(0, int(active[0]) - pad) : min(len(c1), int(active[-1]) + pad)]
    c1_fade = int(0.012 * sr24)
    c1[:c1_fade] *= np.linspace(0.0, 1.0, c1_fade, dtype=np.float32)
    c1[-c1_fade:] *= np.linspace(1.0, 0.0, c1_fade, dtype=np.float32)

    # RMS-match clause 1 cleanly to original clause 1 energy
    orig_c1 = golden[:split_sample]
    rms_orig = float(np.sqrt(np.mean(orig_c1 ** 2)))
    rms_new = float(np.sqrt(np.mean(c1 ** 2))) + 1e-6
    c1 = c1 * (rms_orig / rms_new)

    gap = np.zeros(int(0.11 * sr24), dtype=np.float32)
    patched = np.concatenate([c1, gap, tail])
    write_wav24(TARGET_RAW24, patched)
    print(f"[Patch] Wrote seamless patched master -> {TARGET_RAW24.name} ({len(patched)/sr24:.2f}s)")


if __name__ == "__main__":
    main()
