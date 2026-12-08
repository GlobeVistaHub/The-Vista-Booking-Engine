"""Surgical patch #2: preserve golden duo audio (including patched تِخْطَف), replacing ONLY Turn 2 (01_fashion) with بِيتْعِرِضُوا."""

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
BAK_TAKHTAF = STEMS / "duo_master_after_takhtaf.wav"
TARGET_RAW24 = STEMS / "duo_master_raw24k.wav"
PATCH_WAV = STEMS / "patch_fashion_raw24k.wav"

LINE_PROMPT = (
    "Speak purely in natural everyday Egyptian Cairo Arabic (0% Fusha) as Mazen — "
    "confident, energetic creative director delivering a commercial Reel line, crisp studio microphone, "
    "pronounce بِيتْعِرِضُوا clearly with kasra under ع in Cairo Egyptian dialect: "
    "أول ترند.. البراندات واللبس! الهودي والكوتش والنضارة بِيتْعِرِضُوا قدامك ثري دي في استوديو كامل."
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


def fetch_patch_line() -> Path:
    payload = {
        "contents": [{"parts": [{"text": LINE_PROMPT}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": "Enceladus"}
                }
            },
        },
    }
    print("[Patch2] Generating crisp بِيتْعِرِضُوا turn via Gemini 3.1 Flash TTS (Enceladus)...")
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
                print("[Patch2] 429 rate-limit, sleeping 35s...")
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
    if not BAK_TAKHTAF.exists():
        shutil.copy2(TARGET_RAW24, BAK_TAKHTAF)
        print(f"[Backup] Saved pre-fashion backup -> {BAK_TAKHTAF.name}")

    sr24 = 24000
    base = read_wav24(BAK_TAKHTAF)

    hop = int(0.020 * sr24)
    n_bins = len(base) // hop
    env = np.sqrt(np.mean(base[: n_bins * hop].reshape(n_bins, hop) ** 2, axis=1))

    # Valley 1: between Mariya's hook ("يهندسنا!") and Mazen's Turn 2 ("أول ترند...") around [8.8s .. 11.2s]
    b0_a, b1_a = int(8.8 / 0.020), int(11.2 / 0.020)
    idx_a = b0_a + int(np.argmin(env[b0_a:b1_a]))
    t_a = idx_a * 0.020
    s_a = int(t_a * sr24)

    # Valley 2: between Mazen's Turn 2 ("كامل.") and Mariya's Turn 3 ("تاني ترند...") around [17.0s .. 19.6s]
    b0_b, b1_b = int(17.0 / 0.020), int(19.6 / 0.020)
    idx_b = b0_b + int(np.argmin(env[b0_b:b1_b]))
    t_b = idx_b * 0.020
    s_b = int(t_b * sr24)

    print(f"[Patch2] Turn 2 window: {t_a:.3f}s -> {t_b:.3f}s (env={env[idx_a]:.5f}, {env[idx_b]:.5f})")

    before = base[:s_a].copy()
    after = base[s_b:].copy()
    fn = int(0.015 * sr24)
    before[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
    after[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)

    fetch_patch_line()
    seg2 = read_wav24(PATCH_WAV)
    active = np.where(np.abs(seg2) > 0.005)[0]
    if len(active) > 0:
        pad = int(0.04 * sr24)
        seg2 = seg2[max(0, int(active[0]) - pad) : min(len(seg2), int(active[-1]) + pad)]
    seg2[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)
    seg2[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)

    orig_seg2 = base[s_a:s_b]
    rms_orig = float(np.sqrt(np.mean(orig_seg2 ** 2)))
    rms_new = float(np.sqrt(np.mean(seg2 ** 2))) + 1e-6
    seg2 = seg2 * (rms_orig / rms_new)

    gap = np.zeros(int(0.12 * sr24), dtype=np.float32)
    patched = np.concatenate([before, gap, seg2, gap, after])
    write_wav24(TARGET_RAW24, patched)
    print(f"[Patch2] Wrote seamless patched master -> {TARGET_RAW24.name} ({len(patched)/sr24:.2f}s)")


if __name__ == "__main__":
    main()
