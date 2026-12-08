"""Build Phase 2 Beat-Locked Audio Master: Clean Split & Shifted VO (+2.37s after f=551) + 120 BPM Multi-Layer Foley."""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy import signal

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
V2_AUDIO_DIR = ROOT / "explosion_studio" / "v2" / "audio"
SFX_V2_DIR = V2_AUDIO_DIR / "sfx_v2"
LEGACY_AUDIO_DIR = ROOT / "explosion_studio" / "audio"
LEGACY_SFX_DIR = LEGACY_AUDIO_DIR / "sfx"
STEMS_DIR = LEGACY_AUDIO_DIR / "stems"
SCRATCH_DIR = ROOT / "scratch"

if str(LEGACY_AUDIO_DIR) not in sys.path:
    sys.path.insert(0, str(LEGACY_AUDIO_DIR))

from build_vo_and_foley import FPS, SR, TURNS, save_stereo_wav
from master_final_vo import (
    apply_arabic_stft_deesser,
    apply_vocal_eq_and_compressor,
    decode_24bit_to_48k_mono,
    decode_audio_48k_stereo,
)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SRC_FINAL_WAV = STEMS_DIR / "voice-over-final.wav"


def filter_stereo(stereo: np.ndarray, hp_hz: float | None = None, lp_hz: float | None = None) -> np.ndarray:
    y = stereo.astype(np.float32).copy()
    if hp_hz is not None and hp_hz > 20.0:
        sos = signal.butter(2, hp_hz, btype="highpass", fs=SR, output="sos")
        y = signal.sosfiltfilt(sos, y, axis=0).astype(np.float32)
    if lp_hz is not None and lp_hz < 20000.0:
        sos = signal.butter(2, lp_hz, btype="lowpass", fs=SR, output="sos")
        y = signal.sosfiltfilt(sos, y, axis=0).astype(np.float32)
    return y


def extract_peak_aligned(
    path: Path,
    search_window: tuple[float, float] | None,
    pre_sec: float,
    post_sec: float,
    hp_hz: float | None = None,
    lp_hz: float | None = None,
    reverse: bool = False,
) -> tuple[np.ndarray, float]:
    """Slice exact region around peak so acoustic impulse occurs at exact `pre_sec` offset inside clip."""
    lim_sec = max(6.0, (search_window[1] + post_sec + 1.0) if search_window else 6.0)
    raw = decode_audio_48k_stereo(path, max_sec=lim_sec)
    raw = filter_stereo(raw, hp_hz=hp_hz, lp_hz=lp_hz)
    mono = np.max(np.abs(raw), axis=1)
    if search_window is not None:
        s0 = max(0, int(search_window[0] * SR))
        s1 = min(len(mono), int(search_window[1] * SR))
        pk_idx = s0 + int(np.argmax(mono[s0:s1]))
    else:
        pk_idx = int(np.argmax(mono))

    i0 = max(0, pk_idx - int(pre_sec * SR))
    i1 = min(len(raw), pk_idx + int(post_sec * SR))
    clip = raw[i0:i1].copy()
    actual_pre = (pk_idx - i0) / SR

    if reverse:
        clip = clip[::-1].copy()
        actual_pre = len(clip) / SR - actual_pre

    pk = float(np.max(np.abs(clip))) + 1e-6
    clip *= 0.88 / pk
    fn_in = min(int(0.015 * SR), len(clip) // 4)
    fn_out = min(int(0.035 * SR), len(clip) // 3)
    if fn_in > 1:
        clip[:fn_in] *= np.linspace(0.0, 1.0, fn_in, dtype=np.float32)[:, None]
    if fn_out > 1:
        clip[-fn_out:] *= np.linspace(1.0, 0.0, fn_out, dtype=np.float32)[:, None]
    return clip.astype(np.float32), actual_pre


def make_velvet_sub(dur_sec: float = 0.28, f0: float = 58.0, f1: float = 34.0) -> np.ndarray:
    """Warm controlled body-air sub thump for Couture hoodie burst (no distorted boom)."""
    n = int(dur_sec * SR)
    t = np.linspace(0.0, dur_sec, n, dtype=np.float32)
    freq = f1 + (f0 - f1) * np.exp(-t * 16.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 11.5)
    mono = (np.sin(phase) * env).astype(np.float32)
    return np.column_stack([mono, mono])


def apply_reverb_echo(clip_lr: np.ndarray, tail_sec: float = 0.75, wet: float = 0.38) -> np.ndarray:
    """Add stereo hall early-reflections + damped ping-pong delay tail onto metallic/crystal impacts."""
    pad = np.zeros((int(tail_sec * SR), 2), dtype=np.float32)
    dry = np.vstack([clip_lr.astype(np.float32), pad])
    wet_buf = np.zeros_like(dry)
    # Multi-tap exponential hall reflections & L/R ping-pong delays
    taps = [
        (0.029, 0.34, 0.28, 0.22),
        (0.047, 0.26, 0.20, 0.30),
        (0.083, 0.21, 0.35, 0.14),
        (0.137, 0.16, 0.12, 0.34),
        (0.211, 0.11, 0.32, 0.16),
        (0.317, 0.075, 0.14, 0.28),
        (0.449, 0.045, 0.24, 0.12),
    ]
    n_src = len(clip_lr)
    for d_s, g, gl, gr in taps:
        d_idx = int(d_s * SR)
        end = min(len(wet_buf), d_idx + n_src)
        take = end - d_idx
        if take > 0:
            wet_buf[d_idx:end, 0] += clip_lr[:take, 0] * (g * gl * 2.2)
            wet_buf[d_idx:end, 1] += clip_lr[:take, 1] * (g * gr * 2.2)
    wet_lp = filter_stereo(wet_buf, hp_hz=180.0, lp_hz=4800.0)
    out = dry + wet * wet_lp
    fn = min(int(0.08 * SR), len(out) // 3)
    if fn > 1:
        out[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)[:, None]
    return out.astype(np.float32)


def make_lub_dub_heartbeat(lub_dub_gap: float = 0.175) -> tuple[np.ndarray, float]:
    """Deep physical suspense chest-thump heartbeat (Lub -> 175ms -> tighter Dub) with hall warmth."""
    lub = make_velvet_sub(0.22, f0=54.0, f1=29.0) * 0.92
    dub = make_velvet_sub(0.18, f0=68.0, f1=36.0) * 0.68
    gap_n = int(lub_dub_gap * SR)
    total_n = max(len(lub), gap_n + len(dub))
    hb = np.zeros((total_n, 2), dtype=np.float32)
    hb[: len(lub)] += lub
    hb[gap_n : gap_n + len(dub)] += dub
    hb = apply_reverb_echo(hb, tail_sec=0.45, wet=0.22)
    return hb, 0.012


def make_titanium_tick_chime(freq: float = 2400.0, dur_sec: float = 0.22) -> tuple[np.ndarray, float]:
    """Precision horology metallic/sapphire harmonic snap with clean stereo hall sparkle."""
    n = int(dur_sec * SR)
    t = np.linspace(0.0, dur_sec, n, dtype=np.float32)
    env = np.minimum(1.0, t / 0.0025) * np.exp(-t * 19.0)
    tone = (0.65 * np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * (freq * 1.618) * t)) * env
    lr = np.column_stack([tone * 0.95, tone * 1.05]).astype(np.float32)
    return apply_reverb_echo(lr, tail_sec=0.55, wet=0.42), 0.003


def make_sapphire_unseal_release(air_clip: np.ndarray, air_pk: float) -> tuple[np.ndarray, float]:
    """Smooth pressurized O-ring sapphire gasket unseal + intact crystalline shimmer (zero breaking glass!)."""
    # Crisp soft suction-pop envelope (`t=0..0.14s`) + intact sapphire optical resonance (1640Hz + 3280Hz)
    dur = 0.32
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    f_pop = 210.0 + 480.0 * (1.0 - np.exp(-t * 38.0))
    pop_env = np.minimum(1.0, t / 0.004) * np.exp(-t * 28.0)
    pop = np.sin(2.0 * np.pi * np.cumsum(f_pop) / SR) * pop_env * 0.45
    shim_env = np.minimum(1.0, t / 0.012) * np.exp(-t * 11.0)
    shimmer = (0.55 * np.sin(2.0 * np.pi * 1640.0 * t) + 0.35 * np.sin(2.0 * np.pi * 3280.0 * t)) * shim_env * 0.32
    air_hp = filter_stereo(air_clip, hp_hz=1800.0, lp_hz=9200.0)
    pk_i = min(len(air_hp) - 1, max(0, int(air_pk * SR)))
    pre_air = min(pk_i, int(0.08 * SR))
    air_slice = air_hp[pk_i - pre_air : min(len(air_hp), pk_i - pre_air + n)]
    mix_clip = np.column_stack([pop + shimmer, pop * 0.96 + shimmer * 1.04]).astype(np.float32)
    m_len = min(len(mix_clip), len(air_slice))
    mix_clip[:m_len] += air_slice[:m_len] * 0.42
    mix_clip = apply_reverb_echo(mix_clip, tail_sec=0.72, wet=0.44)
    return mix_clip, 0.015


def make_perfume_crystal_bloom(air_clip: np.ndarray, air_pk: float) -> tuple[np.ndarray, float]:
    """Warm Amber Oud burst: magnetic brass cap unlatch + helical spring ping + luxurious crystal bell bloom."""
    dur = 0.42
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    cap_pop = np.sin(2.0 * np.pi * np.cumsum(180.0 + 380.0 * (1.0 - np.exp(-t * 42.0))) / SR) * np.minimum(1.0, t / 0.004) * np.exp(-t * 24.0) * 0.48
    bell_env = np.minimum(1.0, t / 0.010) * np.exp(-t * 7.5)
    crystal_bell = (0.60 * np.sin(2.0 * np.pi * 1180.0 * t) + 0.30 * np.sin(2.0 * np.pi * 2360.0 * t) + 0.18 * np.sin(2.0 * np.pi * 3540.0 * t)) * bell_env * 0.36
    air_lp = filter_stereo(air_clip, hp_hz=900.0, lp_hz=6800.0)
    pk_i = min(len(air_lp) - 1, max(0, int(air_pk * SR)))
    pre = min(pk_i, int(0.06 * SR))
    sl = air_lp[pk_i - pre : min(len(air_lp), pk_i - pre + n)]
    clip = np.column_stack([cap_pop + crystal_bell, cap_pop * 0.97 + crystal_bell * 1.03]).astype(np.float32)
    m = min(len(clip), len(sl))
    clip[:m] += sl[:m] * 0.35
    return apply_reverb_echo(clip, tail_sec=0.85, wet=0.45), 0.012


def make_perfume_orbit_aura() -> np.ndarray:
    """Subtle Haute Parfumerie singing-crystal + airy silk aura panning L->C->R across Perfume 360° orbit."""
    dur = 2.95
    n = int(dur * SR)
    hum = decode_audio_48k_stereo(SFX_V2_DIR / "wine_glass_hum_raw.mp3", max_sec=4.0)
    hum = filter_stereo(hum, hp_hz=680.0, lp_hz=4800.0)
    hum *= 0.85 / (float(np.max(np.abs(hum))) + 1e-6)

    tex = decode_audio_48k_stereo(SFX_V2_DIR / "crystal_chime_texture_raw.mp3", max_sec=4.0)
    tex = filter_stereo(tex, hp_hz=1850.0, lp_hz=7200.0)
    tex *= 0.65 / (float(np.max(np.abs(tex))) + 1e-6)

    s0_h = min(int(0.4 * SR), max(0, len(hum) - n))
    s0_t = min(int(0.8 * SR), max(0, len(tex) - n))
    a_h = hum[s0_h : s0_h + n] if len(hum) >= n else np.pad(hum, ((0, n - len(hum)), (0, 0)))
    a_t = tex[s0_t : s0_t + n] if len(tex) >= n else np.pad(tex, ((0, n - len(tex)), (0, 0)))

    aura = (0.76 * a_h + 0.24 * a_t).astype(np.float32)
    # Smooth L -> C -> R orbital pan synced to 360° camera sweep
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)
    pan_r = 0.50 + 0.34 * np.sin(2.0 * np.pi * t)
    pan_l = 1.0 - pan_r
    aura[:, 0] *= np.sqrt(pan_l * 2.0)
    aura[:, 1] *= np.sqrt(pan_r * 2.0)

    # Silky 500ms swell-in + 750ms tail fade-out
    fi, fo = int(0.50 * SR), int(0.75 * SR)
    aura[:fi] *= (0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, fi, dtype=np.float32)))[:, None]
    aura[-fo:] *= (0.5 + 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, fo, dtype=np.float32)))[:, None]
    aura = apply_reverb_echo(aura, tail_sec=0.65, wet=0.32)
    return aura[:n].astype(np.float32)


def make_sapphire_seal_lock() -> tuple[np.ndarray, float]:
    """Sharp intact sapphire compression seal thud + bright quartz lock transient (zero shatter debris)."""
    dur = 0.24
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    thud = np.sin(2.0 * np.pi * np.cumsum(140.0 + 280.0 * np.exp(-t * 45.0)) / SR) * np.minimum(1.0, t / 0.002) * np.exp(-t * 26.0) * 0.50
    crisp = (0.55 * np.sin(2.0 * np.pi * 2850.0 * t) + 0.45 * np.sin(2.0 * np.pi * 4320.0 * t)) * np.minimum(1.0, t / 0.0015) * np.exp(-t * 32.0) * 0.44
    lr = np.column_stack([thud + crisp, thud + crisp * 0.96]).astype(np.float32)
    return apply_reverb_echo(lr, tail_sec=0.72, wet=0.40), 0.004


def add_peak_at(mix_lr: np.ndarray, clip: np.ndarray, peak_offset_sec: float, target_sec: float, gain: float) -> None:
    start_sec = target_sec - peak_offset_sec
    idx = int(round(start_sec * SR))
    if idx < 0:
        clip = clip[-idx:]
        idx = 0
    if idx >= mix_lr.shape[0] or len(clip) == 0:
        return
    end = min(mix_lr.shape[0], idx + len(clip))
    n = end - idx
    if n > 0:
        mix_lr[idx:end] += clip[:n] * gain


def find_silence_split(vo_mono: np.ndarray, approx_sec: float = 18.15) -> float:
    """Locate exact minimum RMS valley near Studio 1->Studio 2 turn boundary."""
    lo = int((approx_sec - 0.8) * SR)
    hi = int((approx_sec + 0.8) * SR)
    hop = int(0.010 * SR)
    bins = range(lo, hi - hop, hop)
    rms_vals = [float(np.sqrt(np.mean(vo_mono[b : b + hop] ** 2))) for b in bins]
    best_idx = int(np.argmin(rms_vals))
    return (lo + best_idx * hop + hop // 2) / SR


def detect_shifted_turns(
    vo_mono: np.ndarray,
    split1_sec: float,
    split2_sec: float,
    split3_mid_sec: float,
    b_watch_end: float,
    b_esp_end: float,
    st2_start: float,
    st3_start: float,
    watch_pause_sec: float,
    shift4_esp: float,
    shift5_cta: float,
) -> list[dict]:
    """Compute exact shifted turn start/end timestamps using real speaker pauses (+ dramatic pauses)."""
    b_hook1 = find_silence_split(vo_mono, approx_sec=5.29)
    b_hook2 = find_silence_split(vo_mono, approx_sec=8.66)
    b_cta1_end = find_silence_split(vo_mono, approx_sec=45.12)

    tot_sec = len(vo_mono) / SR
    shift1 = st2_start - split1_sec
    shift2 = st3_start - split2_sec
    shift3_post = shift2 + watch_pause_sec

    raw_spans = [
        (0.0, b_hook1, 0.20),
        (b_hook1, b_hook2, 0.20),
        (b_hook2, split1_sec, 0.20),
        (split1_sec, split2_sec, shift1),
        (split2_sec, b_watch_end, shift2),
        (b_watch_end, b_esp_end, shift4_esp),
        (b_esp_end, b_cta1_end, shift5_cta),
        (b_cta1_end, tot_sec, shift5_cta),
    ]
    out = []
    for (spk, tid, txt), (t0, t1, off) in zip(TURNS, raw_spans):
        end_val = (t1 + shift3_post) if tid == "03_watch" else (t1 + off)
        out.append({"speaker": spk, "id": tid, "start": round(t0 + off, 3), "end": round(end_val, 3), "text": txt})
    return out


def _peaking_eq_coeffs(fc: float, gain_db: float, q: float, fs: float) -> tuple[np.ndarray, np.ndarray]:
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * np.pi * fc / fs
    alpha = np.sin(w0) / (2.0 * q)
    b = np.array([1.0 + alpha * A, -2.0 * np.cos(w0), 1.0 - alpha * A], dtype=np.float64)
    a = np.array([1.0 + alpha / A, -2.0 * np.cos(w0), 1.0 - alpha / A], dtype=np.float64)
    return b / a[0], a / a[0]


def build_dynamic_music_bed(
    music_path: Path,
    n_samples: int,
    vo_full: np.ndarray,
    silence_windows: list[tuple[float, float]],
    sfx_focus_times: list[float] | None = None,
) -> np.ndarray:
    """Loop luxury track cleanly before its outro fade, carve vocal-pocket EQ, and apply 20ms look-ahead asymmetric ducking."""
    raw = decode_audio_48k_stereo(music_path, highpass_hz=40.0)
    # Trim track cleanly at 48.00s (96 beats @ 120 BPM) BEFORE its 50-53s fade-out so music stays continuous after Coffee!
    if len(raw) > int(48.5 * SR):
        raw = raw[: int(48.0 * SR)].copy()
    raw *= 0.85 / (float(np.max(np.abs(raw))) + 1e-6)

    cf = min(int(1.0 * SR), len(raw) // 5)
    step = len(raw) - cf
    bed = np.zeros((n_samples, 2), dtype=np.float32)
    pos = 0
    while pos < n_samples:
        chunk = raw.copy()
        if pos > 0 and cf > 1:
            chunk[:cf] *= np.sqrt(np.linspace(0.0, 1.0, cf, dtype=np.float32))[:, None]
        end = min(n_samples, pos + len(chunk))
        take = end - pos
        if pos > 0 and cf > 1:
            ov = min(cf, take)
            bed[pos : pos + ov] *= np.sqrt(np.linspace(1.0, 0.0, ov, dtype=np.float32))[:, None]
        bed[pos:end] += chunk[:take]
        pos += step

    fade_out_end = min(int(1.2 * SR), n_samples // 10)
    bed[-fade_out_end:] *= np.linspace(1.0, 0.0, fade_out_end, dtype=np.float32)[:, None]

    # Signature silence drop on Watch Core Slow-Mo Vacuum Pause
    ramp = int(0.030 * SR)
    for sw0, sw1 in silence_windows:
        s0, s1 = int(sw0 * SR), int(sw1 * SR)
        if s0 > ramp and s1 + ramp < n_samples:
            bed[s0 - ramp : s0] *= np.linspace(1.0, 0.0, ramp, dtype=np.float32)[:, None]
            bed[s0:s1] = 0.0
            bed[s1 : s1 + ramp] *= np.linspace(0.0, 1.0, ramp, dtype=np.float32)[:, None]

    # Dynamic vocal-pocket EQ (-2.8 dB @ 1.9 kHz, Q=0.9) keeps Mazen & Mariya ultra-intelligible over groove
    b_eq, a_eq = _peaking_eq_coeffs(1900.0, -2.8, 0.9, float(SR))
    bed_pocket = signal.lfilter(b_eq, a_eq, bed, axis=0).astype(np.float32)

    # 20ms Look-Ahead Asymmetric Envelope Follower (15ms fast attack, 240ms velvety release -> smooth swell between lines)
    la_n = int(0.020 * SR)
    src_env = np.abs(vo_full[:n_samples])
    shifted = np.pad(src_env[la_n:], (0, min(la_n, len(src_env))))[:n_samples]
    att = math.exp(-1.0 / (0.015 * SR))
    rel = math.exp(-1.0 / (0.240 * SR))
    # Downsample to 200 Hz control rate for fast exact follower, then linearly upsample
    ctrl_step = SR // 200
    ctrl = shifted[::ctrl_step]
    env_ctrl = np.zeros_like(ctrl)
    cur = 0.0
    a_c = math.exp(-1.0 / (0.015 * 200.0))
    r_c = math.exp(-1.0 / (0.240 * 200.0))
    for i in range(len(ctrl)):
        v = float(ctrl[i])
        cur = a_c * cur + (1.0 - a_c) * v if v > cur else r_c * cur + (1.0 - r_c) * v
        env_ctrl[i] = cur
    vo_env = np.interp(np.arange(n_samples), np.arange(len(env_ctrl)) * ctrl_step, env_ctrl).astype(np.float32)
    vo_presence = np.clip(vo_env * 9.5, 0.0, 1.0)

    # Subtle -2.6 dB transient tuck under major mechanical SFX moments
    sfx_duck = np.ones(n_samples, dtype=np.float32)
    if sfx_focus_times:
        for ts in sfx_focus_times:
            i_c = int(ts * SR)
            w0, w1 = max(0, i_c - int(0.04 * SR)), min(n_samples, i_c + int(0.28 * SR))
            if w1 > w0:
                span = w1 - w0
                curve = 1.0 - 0.26 * np.sin(np.linspace(0.0, np.pi, span, dtype=np.float32))
                sfx_duck[w0:w1] = np.minimum(sfx_duck[w0:w1], curve)

    bed_shaped = bed * (1.0 - vo_presence)[:, None] + bed_pocket * vo_presence[:, None]
    duck = (1.0 - 0.68 * vo_presence) * sfx_duck
    return (bed_shaped * duck[:, None] * 0.275).astype(np.float32)


def main() -> None:
    V2_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    raw_vo = decode_24bit_to_48k_mono(SRC_FINAL_WAV)
    sos_hp = signal.butter(3, 80.0, btype="highpass", fs=SR, output="sos")
    vo_hp = signal.sosfilt(sos_hp, raw_vo).astype(np.float32)
    vo_deessed = apply_arabic_stft_deesser(vo_hp)
    vo_polished = apply_vocal_eq_and_compressor(vo_deessed)

    # Split cleanly at exact 0.55s speaker silence (16.95s) AFTER Mazen finishes Studio 1 ("في استوديو كامل.")
    # AND exact 0.54s silence (24.83s) AFTER Mariya finishes Studio 2 ("بلمعة استوديو حقيقية.")!
    split1_sec = find_silence_split(vo_polished, approx_sec=16.95)
    split2_sec = find_silence_split(vo_polished, approx_sec=24.83)
    split3_mid_sec = find_silence_split(vo_polished, approx_sec=30.925)
    b_watch_end = find_silence_split(vo_polished, approx_sec=32.88)
    b_esp_end = find_silence_split(vo_polished, approx_sec=39.95)

    s1_idx = int(round(split1_sec * SR))
    s2_idx = int(round(split2_sec * SR))
    s3m_idx = int(round(split3_mid_sec * SR))
    bwe_idx = int(round(b_watch_end * SR))
    bee_idx = int(round(b_esp_end * SR))

    vo_pre = vo_polished[:s1_idx].copy()
    vo_perf = vo_polished[s1_idx:s2_idx].copy()
    vo_watch_a = vo_polished[s2_idx:s3m_idx].copy()
    vo_watch_b = vo_polished[s3m_idx:bwe_idx].copy()
    vo_espresso = vo_polished[bwe_idx:bee_idx].copy()
    vo_cta_all = vo_polished[bee_idx:].copy()

    fn_split = int(0.025 * SR)

    def trim_leading(seg: np.ndarray) -> np.ndarray:
        act = np.where(np.abs(seg) > 0.005)[0]
        if len(act) > 0:
            trim_i = max(0, int(act[0]) - int(0.025 * SR))
            return seg[trim_i:].copy()
        return seg

    def trim_trailing(seg: np.ndarray) -> np.ndarray:
        act = np.where(np.abs(seg) > 0.005)[0]
        if len(act) > 0:
            return seg[: min(len(seg), int(act[-1]) + int(0.045 * SR))].copy()
        return seg

    vo_perf = trim_trailing(trim_leading(vo_perf))
    vo_watch_a = trim_trailing(trim_leading(vo_watch_a))
    vo_watch_b = trim_trailing(trim_leading(vo_watch_b))
    vo_espresso = trim_trailing(trim_leading(vo_espresso))
    vo_cta_all = trim_leading(vo_cta_all)

    vo_pre[-fn_split:] *= np.linspace(1.0, 0.0, fn_split, dtype=np.float32)
    for seg in (vo_perf, vo_watch_a, vo_watch_b, vo_espresso):
        seg[:fn_split] *= np.linspace(0.0, 1.0, fn_split, dtype=np.float32)
        seg[-fn_split:] *= np.linspace(1.0, 0.0, fn_split, dtype=np.float32)
    vo_cta_all[:fn_split] *= np.linspace(0.0, 1.0, fn_split, dtype=np.float32)

    # Anchors: Pre @ 0.20s | Studio 2 @ 21.30s | Studio 3 @ 32.00s (+1.40s pause) | Studio 4 @ 43.75s | Outro 4-Card Desk @ 53.30s
    start_pad = np.zeros(int(0.20 * SR), dtype=np.float32)
    gap_target_sec = 21.30
    gap_sec = max(0.2, gap_target_sec - (0.20 + len(vo_pre) / SR))
    gap_pad = np.zeros(int(round(gap_sec * SR)), dtype=np.float32)

    st3_target_sec = 32.00
    gap3_sec = max(0.2, st3_target_sec - (gap_target_sec + len(vo_perf) / SR))
    gap3_pad = np.zeros(int(round(gap3_sec * SR)), dtype=np.float32)

    watch_pause_sec = 1.40
    watch_pause_pad = np.zeros(int(round(watch_pause_sec * SR)), dtype=np.float32)
    watch_b_start_sec = st3_target_sec + len(vo_watch_a) / SR + watch_pause_sec
    watch_b_end_sec = watch_b_start_sec + len(vo_watch_b) / SR

    st4_target_sec = 43.75
    gap4_sec = max(0.15, st4_target_sec - watch_b_end_sec)
    gap4_pad = np.zeros(int(round(gap4_sec * SR)), dtype=np.float32)

    cta_target_sec = 53.30
    gap5_sec = max(0.15, cta_target_sec - (st4_target_sec + len(vo_espresso) / SR))
    gap5_pad = np.zeros(int(round(gap5_sec * SR)), dtype=np.float32)

    end_pad = np.zeros(int(1.25 * SR), dtype=np.float32)

    vo_full = np.concatenate(
        [start_pad, vo_pre, gap_pad, vo_perf, gap3_pad, vo_watch_a, watch_pause_pad, vo_watch_b, gap4_pad, vo_espresso, gap5_pad, vo_cta_all, end_pad]
    )
    n_samples = len(vo_full)
    total_sec = round(n_samples / SR, 3)

    shift4_esp = st4_target_sec - b_watch_end
    shift5_cta = cta_target_sec - b_esp_end
    print(f"[VO Timing] Split1={split1_sec:.3f}s | Studio 2={gap_target_sec:.2f}s | Watch A={st3_target_sec:.2f}s | CorePause={watch_pause_sec:.2f}s | Espresso={st4_target_sec:.2f}->{st4_target_sec+len(vo_espresso)/SR:.2f}s | CTA={cta_target_sec:.2f}->{total_sec:.2f}s")

    turns = detect_shifted_turns(vo_polished, split1_sec, split2_sec, split3_mid_sec, b_watch_end, b_esp_end, gap_target_sec, st3_target_sec, watch_pause_sec, shift4_esp, shift5_cta)

    # Extract peak-aligned tactile SFX layers (zero lag!)
    pen_stroke, pk_pen = extract_peak_aligned(SFX_V2_DIR / "pen_writing_raw.mp3", (0.2, 2.5), 0.14, 0.34, hp_hz=1800.0, lp_hz=8500.0)
    # Soften air whooshes cleanly (smooth forward warm air glide instead of harsh reverse snap!)
    dive_whoosh, pk_dive = extract_peak_aligned(SFX_V2_DIR / "air_whoosh_raw.mp3", (0.05, 1.2), 0.42, 0.48, hp_hz=85.0, lp_hz=1250.0, reverse=False)
    fn_d = min(int(0.14 * SR), len(dive_whoosh) // 3)
    dive_whoosh[:fn_d] *= (0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, fn_d, dtype=np.float32)))[:, None]
    pull_whoosh, pk_pull = extract_peak_aligned(SFX_V2_DIR / "air_whoosh_raw.mp3", (0.05, 1.2), 0.36, 0.52, hp_hz=100.0, lp_hz=2000.0, reverse=False)
    # Subtle warm brushed-air orbit drift for 360° Studio 1 camera sweep (L -> R spatial pan, stays far below vocal band)
    orbit_air, pk_orbit = extract_peak_aligned(SFX_V2_DIR / "air_whoosh_raw.mp3", (0.05, 1.2), 0.45, 0.65, hp_hz=110.0, lp_hz=880.0, reverse=False)
    pan_lr = np.linspace(0.75, 1.25, len(orbit_air), dtype=np.float32)
    orbit_air[:, 0] *= (2.0 - pan_lr)
    orbit_air[:, 1] *= pan_lr
    fabric_snap, pk_fab = extract_peak_aligned(LEGACY_SFX_DIR / "sfx_fashion_fabric.mp3", (1.35, 2.20), 0.20, 0.55, hp_hz=280.0, lp_hz=11000.0)
    cloth_air, pk_cloth = extract_peak_aligned(SFX_V2_DIR / "cloth_snap_raw.mp3", (2.30, 2.85), 0.14, 0.38, hp_hz=950.0, lp_hz=10000.0)
    velvet_sub = make_velvet_sub(0.28)
    marble_tap, pk_tap = extract_peak_aligned(SFX_V2_DIR / "shoe_step_raw.mp3", (2.40, 3.05), 0.04, 0.22, hp_hz=60.0, lp_hz=2400.0)
    page_lift, pk_lift = extract_peak_aligned(SFX_V2_DIR / "page_turn_alt_raw.mp3", (0.01, 0.55), 0.04, 0.26, hp_hz=1200.0, lp_hz=9000.0)
    page_curl_main, pk_curl = extract_peak_aligned(SFX_V2_DIR / "page_flip_single_raw.mp3", (0.12, 1.25), 0.22, 0.72, hp_hz=180.0, lp_hz=11000.0)
    page_settle, pk_settle = extract_peak_aligned(SFX_V2_DIR / "page_turn_alt_raw.mp3", (0.01, 0.55), 0.05, 0.22, hp_hz=90.0, lp_hz=950.0)

    # Remaining Studio 2..4 SFX shifted seamlessly to new turns
    sfx_spray, pk_spray = extract_peak_aligned(LEGACY_SFX_DIR / "sfx_perfume_spray.mp3", None, 0.10, 0.75)
    sfx_watch, pk_watch = extract_peak_aligned(LEGACY_SFX_DIR / "sfx_watch_click.mp3", None, 0.08, 1.00)
    sfx_clasp, pk_clasp = extract_peak_aligned(SCRATCH_DIR / "shutter.wav", None, 0.04, 0.38)
    sfx_tapestop, pk_ts = extract_peak_aligned(SCRATCH_DIR / "tape_stop_raw.wav", None, 0.12, 0.28)
    # Full 3.15s espresso extraction stream/crema pour covering Studio 4 liquid extraction window (48.35s..51.50s)
    sfx_espresso, pk_esp = extract_peak_aligned(LEGACY_SFX_DIR / "sfx_espresso_steam.mp3", (8.0, 14.0), 0.20, 3.15)
    esp_tail_n = min(int(0.28 * SR), len(sfx_espresso) // 3)
    sfx_espresso[-esp_tail_n:] *= np.linspace(1.0, 0.0, esp_tail_n, dtype=np.float32)[:, None]

    mix = np.zeros((n_samples, 2), dtype=np.float32)
    mix[:, 0] = vo_full * 0.90
    mix[:, 1] = vo_full * 0.90

    # --- SHOT 1 & DESK SFX (Aligned to Exact Visuals + 120 BPM Beats) ---
    # 1. Hairline rules + TRILINGUAL fountain strokes (EN 0.84s, AR 3.79s, FR 5.84s)
    add_peak_at(mix, pen_stroke, pk_pen, 0.30, gain=0.10)
    add_peak_at(mix, pen_stroke, pk_pen, 0.84, gain=0.14)
    add_peak_at(mix, pen_stroke, pk_pen, 3.79, gain=0.14)
    add_peak_at(mix, pen_stroke, pk_pen, 5.84, gain=0.14)

    # 2. Portal Dive soft satin lens glide across f=248..266 (8.27s..8.87s, blends under hoodie burst)
    add_peak_at(mix, dive_whoosh, pk_dive, 8.58, gain=0.12)

    # 3. Studio 1 Couture Burst (f=277 = 9.23s): controlled body sub + linen snap
    add_peak_at(mix, velvet_sub, 0.02, 9.24, gain=0.33)
    add_peak_at(mix, fabric_snap, pk_fab, 9.26, gain=0.36)
    add_peak_at(mix, cloth_air, pk_cloth, 9.25, gain=0.20)
    # Soft suede stride lift-off + subtle 360° orbit spatial air & cotton breath cues (f=304..504 -> 10.13s..16.80s)
    add_peak_at(mix, cloth_air, pk_cloth, 9.65, gain=0.065)
    add_peak_at(mix, orbit_air, pk_orbit, 11.80, gain=0.060)
    add_peak_at(mix, cloth_air, pk_cloth, 13.45, gain=0.050)
    add_peak_at(mix, orbit_air, pk_orbit, 15.10, gain=0.055)

    # 4. Sneakers symmetrical marble plinth landing (f=535 = 17.83s) + feather-light hoodie/glasses settle exhale (17.90s)
    add_peak_at(mix, marble_tap, pk_tap, 17.82, gain=0.24)
    add_peak_at(mix, cloth_air, pk_cloth, 17.90, gain=0.060)

    # --- PHASE 2 BRIDGE: 45f PULL-OUT (18.40..19.87s) + 3D PAGE CURL (19.90..21.27s) + 45f DIVE (21.47..22.93s) ---
    add_peak_at(mix, pull_whoosh, pk_pull, 19.05, gain=0.16)
    add_peak_at(mix, page_lift, pk_lift, 19.95, gain=0.22)
    add_peak_at(mix, page_curl_main, pk_curl, 20.30, gain=0.46)
    add_peak_at(mix, page_settle, pk_settle, 21.24, gain=0.24)

    # --- SHIFTS FOR STUDIOS 2..4 & OUTRO ---
    st2_s = turns[3]["start"]
    st3_s = turns[4]["start"]
    st4_s = turns[5]["start"]
    cta_s = turns[6]["start"]

    sfx_perfume_bloom, pk_perf_bloom = make_perfume_crystal_bloom(pull_whoosh, pk_pull)

    # Studio 2 Perfume (45f portal dive 21.47..22.93s, f=707=23.57s explode+spring, f=737=24.57s spray, orbital crystal aura 23.90..26.85s, f=815=27.17s lock)
    sfx_perf_aura = make_perfume_orbit_aura()
    add_peak_at(mix, dive_whoosh, pk_dive, 22.30, gain=0.08)
    add_peak_at(mix, velvet_sub, 0.02, 23.56, gain=0.16)
    add_peak_at(mix, sfx_clasp, pk_clasp, 23.565, gain=0.14)
    add_peak_at(mix, sfx_perfume_bloom, pk_perf_bloom, 23.57, gain=0.28)
    add_peak_at(mix, cloth_air, pk_cloth, 23.57, gain=0.06)
    add_peak_at(mix, sfx_perf_aura, 0.0, 23.90, gain=0.095)
    add_peak_at(mix, sfx_spray, pk_spray, 24.57, gain=0.25)
    add_peak_at(mix, marble_tap, pk_tap, 27.17, gain=0.10)
    add_peak_at(mix, sfx_clasp, pk_clasp, 27.17, gain=0.13)

    # Bridge 3: Calm Hero Beauty Hold (27.30..28.70s while Mariya finishes!) -> 45f Pull-Out (28.80..30.27s)
    # -> 3D Curl Spread 03 (30.30..31.67s) -> 0.35s Tape Stop Silence (31.65..32.00s) -> 45f Watch Dive (31.90..33.37s)
    add_peak_at(mix, pull_whoosh, pk_pull, 29.40, gain=0.16)
    add_peak_at(mix, page_lift, pk_lift, 30.35, gain=0.22)
    add_peak_at(mix, page_curl_main, pk_curl, 30.72, gain=0.44)
    add_peak_at(mix, page_settle, pk_settle, 31.64, gain=0.22)

    # Keep background music gliding continuously across Spread 03 curl & Dive into "تالت ترند" (only drop inside Core Pause!)
    add_peak_at(mix, dive_whoosh, pk_dive, 32.55, gain=0.10)

    sfx_watch_verb = apply_reverb_echo(sfx_watch, tail_sec=0.65, wet=0.38)
    sfx_clasp_verb = apply_reverb_echo(sfx_clasp, tail_sec=0.65, wet=0.36)
    hb_lubdub, pk_hb = make_lub_dub_heartbeat(0.175)

    sfx_sapphire_unseal, pk_sap_unseal = make_sapphire_unseal_release(pull_whoosh, pk_pull)

    # Act 1 (33.90s -> 35.80s): Cascading Horology Burst Impact (Pressure -> Bracelet/Clasp -> Escapement Gears -> Sapphire Unseal)
    add_peak_at(mix, velvet_sub, 0.02, 33.90, gain=0.44)
    add_peak_at(mix, sfx_watch_verb, pk_watch, 33.91, gain=0.42)
    add_peak_at(mix, sfx_clasp_verb, pk_clasp, 34.14, gain=0.30)            # Bracelet & Deployment Clasp unlatch
    add_peak_at(mix, sfx_watch, pk_watch, 34.42, gain=0.22)                 # Escapement gear train scatter click
    add_peak_at(mix, sfx_sapphire_unseal, pk_sap_unseal, 34.72, gain=0.34)  # Intact pressurized IOR 1.77 Sapphire unseal
    add_peak_at(mix, sfx_watch, pk_watch, 35.10, gain=0.16)                 # Subtle mechanical rotor spin tick

    # Act 2 (37.45s -> 39.15s): Dive Motion-Blur Swoosh -> Tape-Stop Music & VO Vacuum -> Suspense Heartbeat Lub-Dub + Echo Ticks!
    add_peak_at(mix, dive_whoosh, pk_dive, 37.52, gain=0.32)
    core_sil0 = st3_target_sec + len(vo_watch_a) / SR + 0.03
    core_sil1 = watch_b_start_sec - 0.04
    add_peak_at(mix, sfx_tapestop, pk_ts, core_sil0 - 0.06, gain=0.36)
    # 2 Double-Pulse Suspense Heartbeats inside the silent slow-motion Core Pause!
    add_peak_at(mix, hb_lubdub, pk_hb, core_sil0 + 0.22, gain=0.52)
    add_peak_at(mix, hb_lubdub, pk_hb, core_sil0 + 0.84, gain=0.56)
    add_peak_at(mix, sfx_watch_verb, pk_watch, core_sil0 + 0.48, gain=0.18)

    # Act 3 (39.19s -> 41.38s): Whip Pull-Back -> 7 Stacked On-Beat Mechanical Locks ("بتتجمع على الإيقاع.")
    add_peak_at(mix, velvet_sub, 0.02, watch_b_start_sec - 0.02, gain=0.46)
    add_peak_at(mix, pull_whoosh, pk_pull, watch_b_start_sec + 0.04, gain=0.34)
    add_peak_at(mix, sfx_clasp_verb, pk_clasp, watch_b_start_sec + 0.42, gain=0.34)  # Straps + Locker Clasp snap
    add_peak_at(mix, sfx_watch_verb, pk_watch, watch_b_start_sec + 0.72, gain=0.36)  # Caseback + 4 Screws torque
    add_peak_at(mix, sfx_clasp, pk_clasp, watch_b_start_sec + 1.02, gain=0.28)       # 5 Gears + Balance Wheel mesh
    add_peak_at(mix, sfx_watch_verb, pk_watch, watch_b_start_sec + 1.32, gain=0.38)  # Bridge + Jewels + 6 Screws snap
    add_peak_at(mix, sfx_clasp_verb, pk_clasp, watch_b_start_sec + 1.62, gain=0.40)  # Dial face click
    # Final IOR 1.77 Sapphire Pressure Seal & Hero Plinth Lock w/ Echo Ring-Out (zero phone tone!)
    sfx_sapphire_seal, pk_sap_seal = make_sapphire_seal_lock()
    lock_final_t = max(watch_b_start_sec + 1.92, turns[4]["end"] - 0.18)
    add_peak_at(mix, velvet_sub, 0.02, lock_final_t, gain=0.42)
    add_peak_at(mix, sfx_sapphire_seal, pk_sap_seal, lock_final_t, gain=0.32)
    add_peak_at(mix, sfx_clasp_verb, pk_clasp, lock_final_t + 0.02, gain=0.44)

    # Bridge 4 (41.60..46.77s): 45f Pull-Out (41.60..43.07) -> 3D Curl (43.10..44.47) -> Persistent Candle Hold -> Sunlight Dive (45.30..46.77)
    add_peak_at(mix, pull_whoosh, pk_pull, 42.20, gain=0.16)
    add_peak_at(mix, page_lift, pk_lift, 43.15, gain=0.22)
    add_peak_at(mix, page_curl_main, pk_curl, 43.52, gain=0.44)
    add_peak_at(mix, page_settle, pk_settle, 44.44, gain=0.22)
    add_peak_at(mix, dive_whoosh, pk_dive, 46.00, gain=0.12)

    # Studio 4 Morning Daylight Espresso (46.80..51.80s): Walnut Portafilter Lock -> Brew Lever -> Full 9-Bar Extraction!
    add_peak_at(mix, velvet_sub, 0.02, 47.45, gain=0.28)
    add_peak_at(mix, sfx_clasp_verb, pk_clasp, 47.46, gain=0.34)
    add_peak_at(mix, sfx_watch_verb, pk_watch, 48.10, gain=0.18)
    add_peak_at(mix, sfx_espresso, pk_esp, 48.45, gain=0.38)

    # Bridge 5 Outro Curl (51.80..54.70s) -> Closing 4-Card Living Collector Grid CTA (54.70..67.3s)
    add_peak_at(mix, pull_whoosh, pk_pull, 52.45, gain=0.16)
    add_peak_at(mix, page_lift, pk_lift, 53.35, gain=0.22)
    add_peak_at(mix, page_curl_main, pk_curl, 53.72, gain=0.42)
    add_peak_at(mix, page_settle, pk_settle, 54.64, gain=0.22)
    # Subtle tactile paper/shutter micro-ticks synced to sequential 4-card spotlight switches
    for t_card in (55.15, 56.25, 57.35, 58.45):
        add_peak_at(mix, sfx_watch, pk_watch, t_card, gain=0.065)
    add_peak_at(mix, marble_tap, pk_tap, 58.65, gain=0.16)

    # Dynamic 120 BPM music bed w/ Vocal-Pocket EQ, 20ms look-ahead ducking & hero SFX transient breathing
    sfx_duck_hits = [9.24, 17.82, 23.57, 24.57, 33.91, lock_final_t, 47.46, 48.55]
    bed = build_dynamic_music_bed(
        LEGACY_SFX_DIR / "luxury_fashion_music.mp3", n_samples, vo_full, [(core_sil0, core_sil1)], sfx_focus_times=sfx_duck_hits
    )
    mix += bed

    raw_wav = V2_AUDIO_DIR / "v2_raw_mix.wav"
    save_stereo_wav(raw_wav, mix)

    master_wav = V2_AUDIO_DIR / "shot1_curl_master_v2.wav"
    master_mp3 = V2_AUDIO_DIR / "shot1_curl_master_v2.mp3"

    subprocess.run(
        [FFMPEG, "-y", "-i", str(raw_wav), "-af", "alimiter=limit=0.89,loudnorm=I=-14.5:TP=-1.2:LRA=11", "-ar", str(SR), "-ac", "2", str(master_wav)],
        check=True,
        capture_output=True,
    )
    subprocess.run([FFMPEG, "-y", "-i", str(master_wav), "-b:a", "320k", "-ar", str(SR), str(master_mp3)], check=True, capture_output=True)

    probe = subprocess.run(
        [FFMPEG, "-i", str(master_mp3), "-af", "loudnorm=I=-14.5:TP=-1.2:LRA=11:print_format=summary", "-f", "null", "-"],
        text=True,
        capture_output=True,
    )
    stderr = probe.stderr or ""
    lufs_m = re.search(r"Input Integrated:\s+([-\d.]+)\s+LUFS", stderr)
    tp_m = re.search(r"Input True Peak:\s+([-\d.]+)\s+dBTP", stderr)
    final_lufs = float(lufs_m.group(1)) if lufs_m else -14.5
    final_tp = float(tp_m.group(1)) if tp_m else -1.2

    cues_out = {
        "fps": FPS,
        "bpm": 120.0,
        "total_seconds": total_sec,
        "loudness_lufs": final_lufs,
        "true_peak_dbtp": final_tp,
        "shot1_pullout_curl_window": {"pullout_start_f": 552, "curl_start_f": 583, "curl_end_f": 624, "spread2_vo_start_sec": gap_target_sec},
        "turns": turns,
    }
    (V2_AUDIO_DIR / "cues_v2.json").write_text(json.dumps(cues_out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[Audio V2 Master] Built {master_mp3.name} ({total_sec:.2f}s, {final_lufs} LUFS / {final_tp} dBTP)")
    for t in turns:
        print(f"  {t['id']:12s} ({t['speaker']:6s}): {t['start']:6.2f}s -> {t['end']:6.2f}s")


if __name__ == "__main__":
    main()
