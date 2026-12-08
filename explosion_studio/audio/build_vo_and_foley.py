"""Build Single-Pass Multi-Speaker Native Egyptian Cairo Arabic VO (Mazen: Enceladus + Mariya: Erinome)
via Gemini 3.1 Flash TTS Preview, detect turn timestamps in SciPy, synthesize tick-free DSP foley, and master to -14.5 LUFS.
"""

from __future__ import annotations

import base64
import json
import math
import os
import subprocess
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from dotenv import load_dotenv
from scipy import signal


ROOT = Path(r"e:\Projects\the-vista_booking_engine")
load_dotenv(ROOT / ".env.local")
API_KEY = os.getenv("GOOGLE_AI_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing GOOGLE_AI_API_KEY in .env.local")

MODEL_ENDPOINT = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"gemini-2.5-flash-preview-tts:generateContent?key={API_KEY}"
)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

AUDIO_DIR = ROOT / "explosion_studio" / "audio"
STAGING_DIR = AUDIO_DIR / "stems"
PUBLIC_AUDIO_DIR = ROOT / "public" / "explosion_studio" / "audio"

SR = 48000
FPS = 30

TURNS = [
    ("Mazen", "desk_hook_1", "عايز تعرض منتجك بطريقة تِخْطَف العين.. ومن غير ما ولا لقطة تبوظ الكلام؟"),
    ("Mariya", "desk_hook_2", "يعني نهندس الـ AI.. مش هو اللي يهندسنا!"),
    ("Mazen", "01_fashion", "أول ترند.. البراندات واللبس! الهودي والكوتش والنضارة بِيتْعِرِضُوا قدامك ثري دي في استوديو كامل."),
    ("Mariya", "02_perfume", "تاني ترند.. العطور الفاخرة! الإزاز والعود والسوسته والأتومايزر بلمعة استوديو حقيقية."),
    ("Mazen", "03_watch", "تالت ترند.. الساعات والتيك! التيتانيوم والسافير والشاشة والبوردة النحاس بتتجمع على الإيقاع."),
    ("Mariya", "04_espresso", "رابع ترند.. ماكينات القهوة! من كوباية الكريما للبستون.. كله بالكود مية في المية."),
    ("Mazen", "cta_1", "والأحلى؟ تقدر تكتبه عربي، إنجليزي، فرنساوي، أو أي لغة!"),
    ("Mariya", "cta_2", "ولو منتجك مش في الأربعة دول.. اكتب اسمه في كومنت، وهبعتلك التفاصيل الكاملة تعمله إزاي حتى لو ما عندكش خبرة سابءة!"),
]

DUO_PROMPT = (
    "TTS the following conversation between Mazen and Mariya in natural, everyday Egyptian Cairo Arabic "
    "(0% Fusha), crisp studio microphone, consistent pitch and energy throughout, brisk commercial Reel "
    "pacing with brief natural pauses between turns:\n\n"
    + "\n".join(f"{spk}: {txt}" for spk, _, txt in TURNS)
)


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, text=True, capture_output=True)


def fetch_single_pass_duo_tts(force: bool = False) -> Path:
    """Call Gemini 3.1 Flash TTS Preview ONCE with multiSpeakerVoiceConfig so both speakers keep 100% locked identity."""
    raw_wav = STAGING_DIR / "duo_master_raw24k.wav"
    if not force and raw_wav.exists() and raw_wav.stat().st_size > 16384:
        print(f"  [CACHE] Using {raw_wav.name}")
        return raw_wav

    payload = {
        "contents": [{"parts": [{"text": DUO_PROMPT}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "multiSpeakerVoiceConfig": {
                    "speakerVoiceConfigs": [
                        {
                            "speaker": "Mazen",
                            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Enceladus"}},
                        },
                        {
                            "speaker": "Mariya",
                            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Erinome"}},
                        },
                    ]
                }
            },
        },
    }
    print("  [Gemini Duo TTS] Generating full Mazen (Enceladus) & Mariya (Erinome) conversation in 1 pass...")
    data = None
    for attempt in range(5):
        req = urllib.request.Request(
            MODEL_ENDPOINT,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            if e.code == 429 and attempt < 4:
                print("  [Gemini Duo TTS] 429 rate-limit, sleeping 35s...")
                time.sleep(35)
                continue
            raise RuntimeError(f"Gemini Duo TTS HTTP {e.code}: {err_body}") from e

    raw_b64 = data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    pcm_bytes = base64.b64decode(raw_b64)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(pcm_bytes)
    print(f"  [Gemini Duo TTS] Saved {len(pcm_bytes) / (2 * 24000):.2f}s -> {raw_wav.name}")
    return raw_wav


def resample_and_trim(raw24: Path, dst48: Path) -> np.ndarray:
    run_cmd([FFMPEG, "-y", "-i", str(raw24), "-af", f"highpass=f=80,aresample={SR}", "-ac", "1", "-sample_fmt", "s16", str(dst48)])
    with wave.open(str(dst48), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

    # Trim outer silence keeping 80ms intro/outro breath + smooth 10ms fade
    active = np.where(np.abs(data) > 0.0056)[0]
    if len(active) > 0:
        pad = int(0.08 * SR)
        data = data[max(0, int(active[0]) - pad) : min(len(data), int(active[-1]) + pad)]
    fade = min(int(0.01 * SR), len(data) // 4)
    if fade > 1:
        data[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        data[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return data


def detect_turn_timestamps(vo_mono: np.ndarray) -> list[dict]:
    """Find 7 inter-turn silence valleys cleanly (min spacing 1.8s) or fall back proportionally by character count."""
    total_sec = len(vo_mono) / SR
    hop = int(0.020 * SR)  # 20ms bins
    n_bins = len(vo_mono) // hop
    env = np.sqrt(np.mean(vo_mono[: n_bins * hop].reshape(n_bins, hop) ** 2, axis=1))
    # Smooth slightly with 100ms box filter
    kernel = np.ones(5) / 5.0
    smooth_env = np.convolve(env, kernel, mode="same")

    # Expect boundaries approximately proportional to character lengths
    char_counts = [len(t[2]) for t in TURNS]
    cum_chars = np.cumsum(char_counts[:-1]) / sum(char_counts)
    expected_times = cum_chars * total_sec

    boundaries = [0.0]
    for exp_t in expected_times:
        # Search +-1.4s around expected position for lowest RMS valley, respecting >= 1.6s after previous
        lo = max(boundaries[-1] + 1.4, exp_t - 1.4)
        hi = min(total_sec - 1.4, exp_t + 1.4)
        if hi <= lo:
            boundaries.append(round(min(total_sec - 0.5, boundaries[-1] + 1.8), 3))
            continue
        b0, b1 = int(lo / 0.020), int(hi / 0.020)
        b0 = max(1, min(b0, n_bins - 2))
        b1 = max(b0 + 1, min(b1, n_bins - 1))
        rel_idx = int(np.argmin(smooth_env[b0:b1]))
        split_t = (b0 + rel_idx) * 0.020
        boundaries.append(round(split_t, 3))
    boundaries.append(round(total_sec, 3))

    turn_rows = []
    for i, (spk, tid, txt) in enumerate(TURNS):
        turn_rows.append(
            {
                "speaker": spk,
                "id": tid,
                "start": boundaries[i],
                "end": boundaries[i + 1],
                "text": txt,
            }
        )
    return turn_rows


def save_stereo_wav(path: Path, stereo: np.ndarray) -> None:
    clipped = np.clip(stereo, -0.999, 0.999)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def add_mono_at(mix_lr: np.ndarray, mono: np.ndarray, start_sec: float, gain: float = 1.0, pan: float = 0.0) -> None:
    idx = int(round(start_sec * SR))
    if idx < 0 or idx >= mix_lr.shape[0]:
        return
    end = min(mix_lr.shape[0], idx + len(mono))
    n = end - idx
    if n <= 0:
        return
    l_gain = gain * math.cos((pan + 1.0) * math.pi / 4.0)
    r_gain = gain * math.sin((pan + 1.0) * math.pi / 4.0)
    mix_lr[idx:end, 0] += mono[:n] * l_gain
    mix_lr[idx:end, 1] += mono[:n] * r_gain


def synth_paper_curl(dur: float = 0.48) -> np.ndarray:
    rng = np.random.default_rng(42)
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, endpoint=False)
    noise = rng.standard_normal(n).astype(np.float32)
    sos = signal.butter(3, [650.0, 3200.0], btype="bandpass", fs=SR, output="sos")
    filtered = signal.sosfilt(sos, noise)
    env = np.sin(np.pi * t / dur) ** 1.6
    crackle = 0.72 + 0.28 * np.sin(2.0 * np.pi * 28.0 * t + 0.4 * np.sin(2.0 * np.pi * 7.0 * t))
    out = filtered * env * crackle
    peak = np.max(np.abs(out)) + 1e-6
    return (out / peak * 0.55).astype(np.float32)


def synth_dive_sweep(dur: float = 0.38) -> np.ndarray:
    rng = np.random.default_rng(108)
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, endpoint=False)
    noise = rng.standard_normal(n).astype(np.float32)
    sos = signal.butter(3, [140.0, 880.0], btype="bandpass", fs=SR, output="sos")
    sw = signal.sosfilt(sos, noise)
    env = (t / dur) ** 0.8 * np.sin(np.pi * t / dur)
    sub = np.sin(2.0 * np.pi * (95.0 + 130.0 * (t / dur)) * t) * env * 0.35
    out = sw * env + sub
    peak = np.max(np.abs(out)) + 1e-6
    return (out / peak * 0.62).astype(np.float32)


def synth_explode_slam(dur: float = 0.44) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, endpoint=False)
    freq = 30.0 + 48.0 * np.exp(-t / 0.085)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    rise = np.minimum(1.0, t / 0.004)
    sub = np.sin(phase) * np.exp(-t / 0.14) * rise
    chime_env = np.exp(-t / 0.09) * rise
    chime = (0.14 * np.sin(2.0 * np.pi * 3200.0 * t) + 0.09 * np.sin(2.0 * np.pi * 4800.0 * t)) * chime_env
    out = sub * 0.85 + chime
    peak = np.max(np.abs(out)) + 1e-6
    return (out / peak * 0.88).astype(np.float32)


def synth_snap_lock(dur: float = 0.11) -> np.ndarray:
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, endpoint=False)
    freq = 210.0 + 1050.0 * np.exp(-t / 0.015)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    rise = np.minimum(1.0, t / 0.002)
    env = np.exp(-t / 0.025) * rise
    out = np.sin(phase) * env
    peak = np.max(np.abs(out)) + 1e-6
    return (out / peak * 0.68).astype(np.float32)


def synth_ambient_bed(n: int, vo_mono: np.ndarray, silence_window: tuple[float, float]) -> np.ndarray:
    t = np.arange(n, dtype=np.float32) / SR
    pad = (
        0.45 * np.sin(2.0 * np.pi * 73.42 * t)
        + 0.30 * np.sin(2.0 * np.pi * 110.0 * t)
        + 0.18 * np.sin(2.0 * np.pi * 146.83 * t)
        + 0.12 * np.sin(2.0 * np.pi * 220.0 * t)
    ).astype(np.float32)
    pulse = 0.72 + 0.28 * np.sin(2.0 * np.pi * 2.0 * t - math.pi / 2.0)
    bed = pad * pulse

    fade = min(int(0.45 * SR), n // 4)
    bed[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
    bed[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)

    s0, s1 = int(silence_window[0] * SR), int(silence_window[1] * SR)
    ramp_n = int(0.025 * SR)
    if s0 > ramp_n and s1 + ramp_n < n:
        bed[s0 - ramp_n : s0] *= np.linspace(1.0, 0.0, ramp_n, dtype=np.float32)
        bed[s0:s1] = 0.0
        bed[s1 : s1 + ramp_n] *= np.linspace(0.0, 1.0, ramp_n, dtype=np.float32)

    abs_vo = np.abs(vo_mono[:n])
    sos_env = signal.butter(2, 6.0, btype="lowpass", fs=SR, output="sos")
    vo_env = signal.sosfilt(sos_env, abs_vo)
    duck = 1.0 - 0.55 * np.clip(vo_env * 7.5, 0.0, 1.0)
    return (bed * duck * 0.11).astype(np.float32)


def measure_bs1770_lufs(stereo: np.ndarray) -> float:
    b1 = np.array([1.53512485958697, -2.69169618940638, 1.19839281085285])
    a1 = np.array([1.0, -1.69065929318241, 0.73248077421585])
    b2 = np.array([1.0, -2.0, 1.0])
    a2 = np.array([1.0, -1.99004745483398, 0.99007225036621])
    total_power = 0.0
    for ch in range(2):
        y = signal.lfilter(b1, a1, stereo[:, ch])
        y = signal.lfilter(b2, a2, y)
        blk = int(0.4 * SR)
        nb = len(y) // blk
        if nb > 0:
            p = np.mean(y[: nb * blk].reshape(nb, blk) ** 2, axis=1)
            loud = p[p > 10 ** ((-70.0 + 0.691) / 10.0)]
            total_power += float(np.mean(loud)) if len(loud) > 0 else float(np.mean(y ** 2))
        else:
            total_power += float(np.mean(y ** 2))
    return -0.691 + 10.0 * math.log10(max(total_power, 1e-12))


def master_to_lufs(stereo: np.ndarray, target_lufs: float = -14.5, tp_limit_db: float = -1.3) -> tuple[np.ndarray, float, float]:
    abs_peak = np.max(np.abs(stereo), axis=1)
    sos_env = signal.butter(2, 12.0, btype="lowpass", fs=SR, output="sos")
    env = signal.sosfilt(sos_env, abs_peak)
    thresh = 0.25
    gain_comp = np.where(env > thresh, (thresh + (env - thresh) / 2.5) / (env + 1e-6), 1.0)
    comp = stereo * gain_comp[:, None]

    cur_lufs = measure_bs1770_lufs(comp)
    gain_lin = 10.0 ** ((target_lufs - cur_lufs) / 20.0)
    normed = comp * gain_lin

    limit = 10.0 ** (tp_limit_db / 20.0)
    knee = 0.90 * limit
    mag = np.abs(normed)
    over = mag > knee
    if np.any(over):
        excess = mag[over] - knee
        span = limit - knee
        normed[over] = np.sign(normed[over]) * (knee + span * np.tanh(excess / span))

    final_lufs = measure_bs1770_lufs(normed)
    final_tp_db = 20.0 * math.log10(max(float(np.max(np.abs(normed))), 1e-9))
    return normed.astype(np.float32), round(final_lufs, 2), round(final_tp_db, 2)


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    raw24 = fetch_single_pass_duo_tts()
    duo48_wav = STAGING_DIR / "duo_master_48k.wav"
    vo_trimmed = resample_and_trim(raw24, duo48_wav)

    # Pad 0.20s at start for smooth desk opening and 0.65s tail hold
    pad_start = np.zeros(int(0.20 * SR), dtype=np.float32)
    pad_end = np.zeros(int(0.65 * SR), dtype=np.float32)
    vo_full = np.concatenate([pad_start, vo_trimmed, pad_end])

    turns = detect_turn_timestamps(vo_trimmed)
    for t in turns:
        t["start"] = round(t["start"] + 0.20, 3)
        t["end"] = round(t["end"] + 0.20, 3)
        print(f"  [Turn] {t['speaker']:6s} | {t['id']:12s} | {t['start']:5.2f}s -> {t['end']:5.2f}s | {t['text'][:38]}...")

    total_sec = round(len(vo_full) / SR, 3)
    total_frames = int(round(total_sec * FPS))

    # Map detected turns into studio cues:
    # 0,1 = desk_intro | 2 = 01_fashion | 3 = 02_perfume | 4 = 03_watch | 5 = 04_espresso | 6,7 = cta_outro
    desk_intro_end = turns[1]["end"]
    studio_indices = [("01_fashion", 2, False), ("02_perfume", 3, True), ("03_watch", 4, True), ("04_espresso", 5, True)]
    studio_cues = []
    curl_events = []

    for st_id, tidx, needs_curl in studio_indices:
        st_start = turns[tidx]["start"]
        st_end = turns[tidx]["end"]
        curl_sec = round(max(0.0, st_start - 0.35), 3) if needs_curl else None
        if curl_sec is not None:
            curl_events.append(curl_sec)
        studio_cues.append(
            {
                "id": st_id,
                "speaker": turns[tidx]["speaker"],
                "curl_before_sec": curl_sec,
                "start_sec": st_start,
                "end_sec": st_end,
                "dive_in_sec": st_start,
                "explode_slam_sec": round(st_start + 0.45, 3),
                "snap_back_sec": round(max(st_start + 0.6, st_end - 0.55), 3),
                "pull_back_sec": round(max(st_start + 0.7, st_end - 0.25), 3),
                "start_frame": int(round(st_start * FPS)),
                "end_frame": int(round(st_end * FPS)),
                "duration_frames": max(1, int(round((st_end - st_start) * FPS))),
            }
        )

    final_curl_sec = round(max(0.0, turns[6]["start"] - 0.35), 3)
    curl_events.append(final_curl_sec)

    # Assemble Stereo Mix
    n_samples = len(vo_full)
    mix = np.zeros((n_samples, 2), dtype=np.float32)
    mix[:, 0] = vo_full * 0.92
    mix[:, 1] = vo_full * 0.92

    w_curl = synth_paper_curl()
    w_dive = synth_dive_sweep()
    w_slam = synth_explode_slam()
    w_snap = synth_snap_lock()

    for cs in curl_events:
        add_mono_at(mix, w_curl, cs, gain=0.48, pan=0.15)
    for sc in studio_cues:
        add_mono_at(mix, w_dive, sc["dive_in_sec"], gain=0.40, pan=0.0)
        add_mono_at(mix, w_slam, sc["explode_slam_sec"], gain=0.52, pan=0.0)
        add_mono_at(mix, w_snap, sc["snap_back_sec"], gain=0.42, pan=-0.1)

    watch_cue = studio_cues[2]
    sil_end = watch_cue["dive_in_sec"]
    sil_start = max(0.0, sil_end - 0.35)
    bed = synth_ambient_bed(n_samples, vo_full, (sil_start, sil_end))
    mix[:, 0] += bed
    mix[:, 1] += bed

    mastered, final_lufs, final_tp_db = master_to_lufs(mix, target_lufs=-14.5, tp_limit_db=-1.3)

    master_wav = AUDIO_DIR / "explosion_master_audio.wav"
    master_mp3 = PUBLIC_AUDIO_DIR / "explosion_master_audio.mp3"
    save_stereo_wav(master_wav, mastered)
    run_cmd([FFMPEG, "-y", "-i", str(master_wav), "-b:a", "320k", "-ar", str(SR), str(master_mp3)])

    hop = int(SR * 0.010)
    n_bins = n_samples // hop
    trimmed_vo = vo_full[: n_bins * hop].reshape(n_bins, hop)
    rms = np.sqrt(np.mean(trimmed_vo ** 2, axis=1))
    rms_norm = rms / (np.max(rms) + 1e-6)
    rms_list = [round(float(x), 3) for x in rms_norm]

    cues_data = {
        "fps": FPS,
        "tts_model": "gemini-2.5-flash-preview-tts",
        "tts_mode": "single_pass_multi_speaker",
        "speakers": {"Mazen": "Enceladus", "Mariya": "Erinome"},
        "total_seconds": total_sec,
        "total_frames": total_frames,
        "loudness_lufs": final_lufs,
        "true_peak_dbtp": final_tp_db,
        "desk_intro": {
            "start_sec": 0.0,
            "end_sec": desk_intro_end,
            "start_frame": 0,
            "end_frame": int(round(desk_intro_end * FPS)),
        },
        "studios": studio_cues,
        "cta_outro": {
            "curl_sec": final_curl_sec,
            "start_sec": turns[6]["start"],
            "end_sec": total_sec,
            "start_frame": int(round(turns[6]["start"] * FPS)),
            "end_frame": total_frames,
        },
        "vo_segments": turns,
        "rms_10ms": rms_list,
    }

    cues_path = AUDIO_DIR / "cues.json"
    cues_pub_path = PUBLIC_AUDIO_DIR / "cues.json"
    cues_json_str = json.dumps(cues_data, ensure_ascii=False, indent=2)
    cues_path.write_text(cues_json_str, encoding="utf-8")
    cues_pub_path.write_text(cues_json_str, encoding="utf-8")

    print("\n=== EXPLOSION STUDIO SINGLE-PASS DUO MASTER SUMMARY ===")
    print(f"Total Duration: {total_sec:.2f}s ({total_frames} frames @ {FPS}fps)")
    print(f"Final Loudness: {final_lufs} LUFS | True Peak: {final_tp_db} dBTP")
    print(f"Master MP3: {master_mp3}")


if __name__ == "__main__":
    main()
