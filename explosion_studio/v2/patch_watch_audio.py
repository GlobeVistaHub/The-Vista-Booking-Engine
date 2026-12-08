"""Patch v2_orig_audio.m4a strictly inside Studio 3 Watch (33.80s..40.98s) with real horology SFX & +5st crystal pause shimmer."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy import signal
from scipy.io import wavfile

V2_DIR = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
AUDIO_DIR = V2_DIR / "audio"
SFX_V2_DIR = AUDIO_DIR / "sfx_v2"
SCRATCH_DIR = Path(r"e:\Projects\the-vista_booking_engine\scratch")
if str(V2_DIR) not in sys.path:
    sys.path.insert(0, str(V2_DIR))
if str(Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\audio")) not in sys.path:
    sys.path.insert(0, str(Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\audio")))

import build_v2_audio as bva

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR = bva.SR


def make_watch_crystal_pause_shimmer(dur_sec: float = 1.52, semitones: float = 5.0) -> np.ndarray:
    """Perfume crystal chime resonance shifted +5 semitones for Watch titanium core silence."""
    factor = 2.0 ** (semitones / 12.0)
    raw_aura = bva.make_perfume_orbit_aura()
    tmp_in = SCRATCH_DIR / "_perf_aura_tmp.wav"
    tmp_out = SCRATCH_DIR / "_watch_crystal_shimmer_5st.wav"
    bva.save_stereo_wav(tmp_in, raw_aura)
    atempo = 1.0 / factor
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(tmp_in),
            "-af", f"asetrate={int(SR)}*{factor:.6f},aresample={SR},atempo={atempo:.6f}",
            "-ar", str(SR), "-ac", "2", str(tmp_out),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    _, shifted = wavfile.read(tmp_out)
    arr = (shifted.astype(np.float32) / 32768.0)
    n_tgt = int(round(dur_sec * SR))
    # Take bright resonant heart of shifted crystal bed & shape silky swell-in / fade-out
    start_i = min(int(0.45 * SR), max(0, len(arr) - n_tgt))
    seg = arr[start_i : start_i + n_tgt].copy() if len(arr) >= n_tgt else np.pad(arr, ((0, n_tgt - len(arr)), (0, 0)))
    seg = bva.filter_stereo(seg, hp_hz=920.0, lp_hz=8600.0)
    seg *= 0.85 / (float(np.max(np.abs(seg))) + 1e-6)
    fi, fo = int(0.30 * SR), int(0.40 * SR)
    seg[:fi] *= (0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, fi, dtype=np.float32)))[:, None]
    seg[-fo:] *= (0.5 + 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, fo, dtype=np.float32)))[:, None]
    return seg.astype(np.float32)


def apply_3layer_arabic_deesser(mono: np.ndarray) -> np.ndarray:
    """Post-EQ 3-layer dynamic STFT de-esser targeting Arabic sh (2.6-4.8k), dental s (4.8-8.5k) & air (8.5-13k)."""
    nperseg, noverlap = 1024, 768
    freqs, _, Zxx = signal.stft(mono, fs=SR, nperseg=nperseg, noverlap=noverlap)
    mag = np.abs(Zxx)
    body_mask = (freqs >= 120.0) & (freqs <= 2400.0)
    body_e = np.sqrt(np.mean(mag[body_mask, :] ** 2, axis=0)) + 0.015
    bands = [
        ((freqs >= 2600.0) & (freqs <= 4800.0), 0.25, 0.45, -6.5, "L1_sh_2.6-4.8k"),
        ((freqs > 4800.0) & (freqs <= 8500.0), 0.14, 0.30, -5.5, "L2_s_4.8-8.5k"),
        ((freqs > 8500.0) & (freqs <= 13000.0), 0.09, 0.24, -5.0, "L3_air_8.5-13k"),
    ]
    Z_out = Zxx.copy()
    kern = np.ones(7, dtype=np.float32) / 7.0
    for mask, thr, span, max_cut_db, lbl in bands:
        band_e = np.sqrt(np.mean(mag[mask, :] ** 2, axis=0))
        excess_s = np.convolve(np.clip((band_e / body_e - thr) / span, 0.0, 1.0), kern, mode="same")
        gain = 1.0 - excess_s * (1.0 - 10.0 ** (max_cut_db / 20.0))
        Z_out[mask, :] *= gain[None, :]
        print(f"  [3-Layer De-Esser] {lbl}: active={100.0*float(np.mean(excess_s>0.05)):.1f}%, max_cut={20.0*float(np.log10(float(np.min(gain))+1e-8)):.2f} dB")
    _, y = signal.istft(Z_out, fs=SR, nperseg=nperseg, noverlap=noverlap)
    return y[: len(mono)].astype(np.float32)


def _assemble_full_vo(vo_polished: np.ndarray, ref_timing_vo: np.ndarray | None = None) -> tuple[np.ndarray, float, float]:
    """Assemble exact 67.33s VO timeline using fixed silence boundaries from ref_timing_vo."""
    ref = vo_polished if ref_timing_vo is None else ref_timing_vo
    split1_sec = bva.find_silence_split(ref, approx_sec=16.95)
    split2_sec = bva.find_silence_split(ref, approx_sec=24.83)
    split3_mid_sec = bva.find_silence_split(ref, approx_sec=30.925)
    b_watch_end = bva.find_silence_split(ref, approx_sec=32.88)
    b_esp_end = bva.find_silence_split(ref, approx_sec=39.95)

    s1_idx, s2_idx = int(round(split1_sec * SR)), int(round(split2_sec * SR))
    s3m_idx, bwe_idx, bee_idx = int(round(split3_mid_sec * SR)), int(round(b_watch_end * SR)), int(round(b_esp_end * SR))

    def trim_l(seg, ref_seg):
        act = np.where(np.abs(ref_seg) > 0.005)[0]
        return seg[max(0, int(act[0]) - int(0.025 * SR)) :].copy() if len(act) > 0 else seg

    def trim_t(seg, ref_seg, ref_start=0):
        act = np.where(np.abs(ref_seg) > 0.005)[0]
        if len(act) > 0:
            i0 = max(0, int(act[0]) - int(0.025 * SR)) if ref_start == 0 else 0
            return seg[i0 : min(len(seg), int(act[-1]) + int(0.045 * SR))].copy()
        return seg

    vo_pre = vo_polished[:s1_idx].copy()
    vo_perf = trim_t(trim_l(vo_polished[s1_idx:s2_idx], ref[s1_idx:s2_idx]), trim_l(ref[s1_idx:s2_idx], ref[s1_idx:s2_idx]), 1)
    vo_watch_a = trim_t(trim_l(vo_polished[s2_idx:s3m_idx], ref[s2_idx:s3m_idx]), trim_l(ref[s2_idx:s3m_idx], ref[s2_idx:s3m_idx]), 1)
    vo_watch_b = trim_t(trim_l(vo_polished[s3m_idx:bwe_idx], ref[s3m_idx:bwe_idx]), trim_l(ref[s3m_idx:bwe_idx], ref[s3m_idx:bwe_idx]), 1)
    vo_espresso = trim_t(trim_l(vo_polished[bwe_idx:bee_idx], ref[bwe_idx:bee_idx]), trim_l(ref[bwe_idx:bee_idx], ref[bwe_idx:bee_idx]), 1)
    vo_cta_all = trim_l(vo_polished[bee_idx:], ref[bee_idx:])

    fn_split = int(0.025 * SR)
    vo_pre[-fn_split:] *= np.linspace(1.0, 0.0, fn_split, dtype=np.float32)
    for seg in (vo_perf, vo_watch_a, vo_watch_b, vo_espresso):
        seg[:fn_split] *= np.linspace(0.0, 1.0, fn_split, dtype=np.float32)
        seg[-fn_split:] *= np.linspace(1.0, 0.0, fn_split, dtype=np.float32)
    vo_cta_all[:fn_split] *= np.linspace(0.0, 1.0, fn_split, dtype=np.float32)

    start_pad = np.zeros(int(0.20 * SR), dtype=np.float32)
    gap_pad = np.zeros(int(round(max(0.2, 21.30 - (0.20 + len(vo_pre) / SR)) * SR)), dtype=np.float32)
    st3_target_sec = 32.00
    gap3_pad = np.zeros(int(round(max(0.2, st3_target_sec - (21.30 + len(vo_perf) / SR)) * SR)), dtype=np.float32)
    watch_pause_sec = 1.40
    watch_pause_pad = np.zeros(int(round(watch_pause_sec * SR)), dtype=np.float32)
    watch_b_start_sec = st3_target_sec + len(vo_watch_a) / SR + watch_pause_sec
    watch_b_end_sec = watch_b_start_sec + len(vo_watch_b) / SR
    gap4_pad = np.zeros(int(round(max(0.15, 43.75 - watch_b_end_sec) * SR)), dtype=np.float32)
    gap5_pad = np.zeros(int(round(max(0.15, 53.30 - (43.75 + len(vo_espresso) / SR)) * SR)), dtype=np.float32)
    end_pad = np.zeros(int(1.25 * SR), dtype=np.float32)

    vo_full = np.concatenate(
        [start_pad, vo_pre, gap_pad, vo_perf, gap3_pad, vo_watch_a, watch_pause_pad, vo_watch_b, gap4_pad, vo_espresso, gap5_pad, vo_cta_all, end_pad]
    )
    return vo_full, st3_target_sec + len(vo_watch_a) / SR + 0.03, watch_b_start_sec


def build_clean_watch_window() -> tuple[np.ndarray, float, float, np.ndarray, np.ndarray]:
    """Build VO + Music Bed + authentic Watchmaking SFX (with 3-Layer post-EQ Arabic de-esser)."""
    raw_vo = bva.decode_24bit_to_48k_mono(bva.SRC_FINAL_WAV)
    sos_hp = signal.butter(3, 80.0, btype="highpass", fs=SR, output="sos")
    vo_hp = signal.sosfilt(sos_hp, raw_vo).astype(np.float32)
    vo_deessed_pre = bva.apply_arabic_stft_deesser(vo_hp)
    vo_pol_old = bva.apply_vocal_eq_and_compressor(vo_deessed_pre)
    vo_pol_new = apply_3layer_arabic_deesser(vo_pol_old)

    vo_full_old, _, _ = _assemble_full_vo(vo_pol_old, ref_timing_vo=vo_pol_old)
    vo_full, core_sil0, watch_b_start_sec = _assemble_full_vo(vo_pol_new, ref_timing_vo=vo_pol_old)
    st3_target_sec = 32.00
    vo_watch_a_len = int(round((core_sil0 - 0.03 - st3_target_sec) * SR))
    vo_watch_a = np.zeros(vo_watch_a_len, dtype=np.float32)  # kept only for length compatibility below
    n_samples = len(vo_full)
    mix = np.zeros((n_samples, 2), dtype=np.float32)
    mix[:, 0] = vo_full * 0.90
    mix[:, 1] = vo_full * 0.90

    # Shared helper transition & sub SFX used right inside Watch Studio
    dive_whoosh, pk_dive = bva.extract_peak_aligned(SFX_V2_DIR / "air_whoosh_raw.mp3", (0.05, 1.2), 0.42, 0.48, hp_hz=85.0, lp_hz=1250.0, reverse=False)
    fn_d = min(int(0.14 * SR), len(dive_whoosh) // 3)
    dive_whoosh[:fn_d] *= (0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, fn_d, dtype=np.float32)))[:, None]
    pull_whoosh, pk_pull = bva.extract_peak_aligned(SFX_V2_DIR / "air_whoosh_raw.mp3", (0.05, 1.2), 0.36, 0.52, hp_hz=100.0, lp_hz=2000.0, reverse=False)
    velvet_sub = bva.make_velvet_sub(0.28)
    sfx_watch, pk_watch = bva.extract_peak_aligned(bva.LEGACY_SFX_DIR / "sfx_watch_click.mp3", None, 0.08, 1.00)
    sfx_watch_verb = bva.apply_reverb_echo(sfx_watch, tail_sec=0.65, wet=0.38)
    sfx_tapestop, pk_ts = bva.extract_peak_aligned(bva.SCRATCH_DIR / "tape_stop_raw.wav", None, 0.12, 0.28)
    hb_lubdub, pk_hb = bva.make_lub_dub_heartbeat(0.175)
    sfx_sapphire_unseal, pk_sap_unseal = bva.make_sapphire_unseal_release(pull_whoosh, pk_pull)

    # 6 brand-new Mixkit real horology SFX replacing every camera shutter click in Watch Studio!
    w_clasp, pk_wclasp = bva.extract_peak_aligned(SFX_V2_DIR / "watch_clasp_click_raw.mp3", None, 0.04, 0.30, hp_hz=420.0, lp_hz=11500.0)
    w_screw, pk_wscrew = bva.extract_peak_aligned(SFX_V2_DIR / "watch_screw_spin_raw.mp3", None, 0.06, 0.28, hp_hz=350.0, lp_hz=10500.0)
    w_gear_l, pk_wgear_l = bva.extract_peak_aligned(SFX_V2_DIR / "watch_gear_lock_raw.mp3", None, 0.04, 0.28, hp_hz=260.0, lp_hz=11000.0)
    w_gear_t, pk_wgear_t = bva.extract_peak_aligned(SFX_V2_DIR / "watch_gear_tap_raw.mp3", None, 0.04, 0.26, hp_hz=320.0, lp_hz=12000.0)
    w_bridge, pk_wbridge = bva.extract_peak_aligned(SFX_V2_DIR / "watch_bridge_tick_raw.mp3", None, 0.04, 0.24, hp_hz=500.0, lp_hz=12500.0)
    w_dial, pk_wdial = bva.extract_peak_aligned(SFX_V2_DIR / "watch_dial_lock_raw.mp3", None, 0.04, 0.26, hp_hz=240.0, lp_hz=10500.0)

    w_clasp_v = bva.apply_reverb_echo(w_clasp, tail_sec=0.45, wet=0.34)
    w_screw_v = bva.apply_reverb_echo(w_screw, tail_sec=0.38, wet=0.30)
    w_gear_v = bva.apply_reverb_echo(w_gear_l, tail_sec=0.42, wet=0.32)
    w_bridge_v = bva.apply_reverb_echo(w_bridge, tail_sec=0.42, wet=0.34)
    w_dial_v = bva.apply_reverb_echo(w_dial, tail_sec=0.40, wet=0.32)

    # Act 1 (33.90..35.30s): Horology Burst Impact (no shutter!)
    bva.add_peak_at(mix, velvet_sub, 0.02, 33.90, gain=0.44)
    bva.add_peak_at(mix, sfx_watch_verb, pk_watch, 33.91, gain=0.42)
    bva.add_peak_at(mix, w_clasp_v, pk_wclasp, 34.14, gain=0.36)            # Real clasp latch
    bva.add_peak_at(mix, w_gear_t, pk_wgear_t, 34.42, gain=0.28)             # Escapement gear scatter
    bva.add_peak_at(mix, sfx_sapphire_unseal, pk_sap_unseal, 34.72, gain=0.34)
    bva.add_peak_at(mix, w_bridge, pk_wbridge, 35.10, gain=0.24)             # Rotor micro-tick

    # Act 2 Core Pause Silence: Tape-Stop + Heartbeat + +5 semitone Crystal Chime Resonance!
    core_sil0 = st3_target_sec + len(vo_watch_a) / SR + 0.03
    core_sil1 = watch_b_start_sec - 0.04
    bva.add_peak_at(mix, dive_whoosh, pk_dive, 37.52, gain=0.32)
    bva.add_peak_at(mix, sfx_tapestop, pk_ts, core_sil0 - 0.06, gain=0.36)
    bva.add_peak_at(mix, hb_lubdub, pk_hb, core_sil0 + 0.22, gain=0.48)
    bva.add_peak_at(mix, hb_lubdub, pk_hb, core_sil0 + 0.84, gain=0.52)
    bva.add_peak_at(mix, sfx_watch_verb, pk_watch, core_sil0 + 0.48, gain=0.16)

    crystal_shimmer = make_watch_crystal_pause_shimmer(dur_sec=max(0.8, core_sil1 - core_sil0 + 0.06), semitones=5.0)
    bva.add_peak_at(mix, crystal_shimmer, 0.0, max(0.0, core_sil0 - 0.02), gain=0.12)

    # Act 3 (39.19..40.95s): Distinct horology locks per item assembled (ZERO camera shutter; final glass lock @ 41.05+ stays in v2_orig!)
    bva.add_peak_at(mix, velvet_sub, 0.02, watch_b_start_sec - 0.02, gain=0.44)
    bva.add_peak_at(mix, pull_whoosh, pk_pull, watch_b_start_sec + 0.04, gain=0.32)
    bva.add_peak_at(mix, w_clasp_v, pk_wclasp, watch_b_start_sec + 0.42, gain=0.40)     # 1. Straps + Clasp metallic latch
    bva.add_peak_at(mix, w_screw_v, pk_wscrew, watch_b_start_sec + 0.72, gain=0.44)     # 2. Caseback + 4 Screws torque twist
    bva.add_peak_at(mix, w_gear_v, pk_wgear_l, watch_b_start_sec + 1.02, gain=0.38)     # 3. 5 Gears + Balance Wheel lock
    bva.add_peak_at(mix, w_gear_t, pk_wgear_t, watch_b_start_sec + 1.04, gain=0.22)     #    Gear tooth mesh harmonic
    bva.add_peak_at(mix, w_bridge_v, pk_wbridge, watch_b_start_sec + 1.32, gain=0.44)   # 4. Bridge + Jewels + Screws click
    bva.add_peak_at(mix, w_dial_v, pk_wdial, watch_b_start_sec + 1.62, gain=0.40)       # 5. Dial face solid seat lock

    sfx_duck_hits = [9.24, 17.82, 23.57, 24.57, 33.91, watch_b_start_sec + 1.92, 47.46, 48.55]
    bed = bva.build_dynamic_music_bed(
        bva.LEGACY_SFX_DIR / "luxury_fashion_music.mp3", n_samples, vo_full, [(core_sil0, core_sil1)], sfx_focus_times=sfx_duck_hits
    )
    mix += bed

    # Normalize the patched segment identically (-14.5 LUFS, 0.89 limit) before splicing into v2_orig_audio.m4a
    raw_tmp = SCRATCH_DIR / "_watch_patch_raw.wav"
    norm_tmp = SCRATCH_DIR / "_watch_patch_norm.wav"
    bva.save_stereo_wav(raw_tmp, mix)
    subprocess.run(
        [FFMPEG, "-y", "-i", str(raw_tmp), "-af", "alimiter=limit=0.89,loudnorm=I=-14.5:TP=-1.2:LRA=11", "-ar", str(SR), "-ac", "2", str(norm_tmp)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    _, norm_i16 = wavfile.read(norm_tmp)
    return (norm_i16.astype(np.float32) / 32768.0), core_sil0, watch_b_start_sec, vo_full_old, vo_full


def main() -> None:
    v2_orig_m4a = AUDIO_DIR / "v2_orig_audio.m4a"
    v2_orig_wav = SCRATCH_DIR / "_v2_orig_full_48k.wav"
    subprocess.run([FFMPEG, "-y", "-i", str(v2_orig_m4a), "-ar", str(SR), "-ac", "2", str(v2_orig_wav)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, orig_i16 = wavfile.read(v2_orig_wav)
    orig = orig_i16.astype(np.float32) / 32768.0

    patched_full, core_sil0, watch_b_start_sec, vo_full_old, vo_full_new = build_clean_watch_window()

    # Apply sample-exact 3-Layer Arabic De-Esser delta across all non-Watch turns (preserving 100% of orig SFX & music!)
    vo_delta = (vo_full_new - vo_full_old).astype(np.float32)
    h0, h1 = int(2.0 * SR), int(16.0 * SR)
    orig_m = orig.mean(axis=1)
    best_vo_lag, best_vo_c = 0, -1e18
    for lag in range(-600, 601, 2):
        i0 = max(0, h0 - lag)
        cand = vo_full_old[i0 : i0 + (h1 - h0)]
        if len(cand) == (h1 - h0):
            c = float(np.dot(orig_m[h0:h1], cand))
            if c > best_vo_c:
                best_vo_c, best_vo_lag = c, lag
    for lag in range(best_vo_lag - 3, best_vo_lag + 4):
        i0 = max(0, h0 - lag)
        cand = vo_full_old[i0 : i0 + (h1 - h0)]
        if len(cand) == (h1 - h0):
            c = float(np.dot(orig_m[h0:h1], cand))
            if c > best_vo_c:
                best_vo_c, best_vo_lag = c, lag
    ref_vo_aligned = np.zeros(len(orig), dtype=np.float32)
    delta_aligned = np.zeros(len(orig), dtype=np.float32)
    for dst_i in range(len(orig)):
        src_i = dst_i - best_vo_lag
        if 0 <= src_i < len(vo_delta):
            ref_vo_aligned[dst_i] = vo_full_old[src_i]
            delta_aligned[dst_i] = vo_delta[src_i]
    vo_scale = float(np.dot(orig_m[h0:h1], ref_vo_aligned[h0:h1]) / (np.dot(ref_vo_aligned[h0:h1], ref_vo_aligned[h0:h1]) + 1e-9))
    print(f"[3-Layer De-Esser] Aligned VO lag={best_vo_lag} samples, vo_scale={vo_scale:.3f}")
    orig = orig + (delta_aligned * vo_scale)[:, None]

    # Find exact sub-20ms AAC delay lag over 31.8..33.7s so sample splice is phase-aligned (zero click/pop)
    a0, a1 = int(31.8 * SR), int(33.7 * SR)
    ref = orig[a0:a1].mean(axis=1)
    best_lag, best_corr = 0, -1e18
    for lag in range(-2400, 2401, 2):
        cand = patched_full[max(0, a0 - lag) : max(0, a0 - lag) + (a1 - a0)].mean(axis=1)
        if len(cand) != len(ref):
            continue
        c = float(np.dot(ref, cand))
        if c > best_corr:
            best_corr, best_lag = c, lag
    # Refine +-1 sample around best_lag
    for lag in range(best_lag - 3, best_lag + 4):
        cand = patched_full[max(0, a0 - lag) : max(0, a0 - lag) + (a1 - a0)].mean(axis=1)
        if len(cand) == len(ref):
            c = float(np.dot(ref, cand))
            if c > best_corr:
                best_corr, best_lag = c, lag

    print(f"[Watch Patch] Aligned v2_orig lag = {best_lag} samples ({best_lag / SR * 1000:.2f} ms), watch_b_start={watch_b_start_sec:.2f}s, core_sil0={core_sil0:.2f}s")

    # Splice ONLY [33.75s .. 40.98s] cleanly via 75ms raised-cosine crossfades (keeping 41.00s+ Glass Lock & Coffee 100% untouched v2!)
    out = orig.copy()
    p_aligned = np.zeros_like(out)
    for dst_i in range(len(out)):
        src_i = dst_i - best_lag
        if 0 <= src_i < len(patched_full):
            p_aligned[dst_i] = patched_full[src_i]

    t_in0, t_in1 = int(33.72 * SR), int(33.80 * SR)
    t_out0, t_out1 = int(40.92 * SR), int(40.99 * SR)
    w = np.zeros(len(out), dtype=np.float32)
    w[t_in1:t_out0] = 1.0
    w[t_in0:t_in1] = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, t_in1 - t_in0, dtype=np.float32))
    w[t_out0:t_out1] = 0.5 + 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, t_out1 - t_out0, dtype=np.float32))

    # Equalize local RMS level at t=32.5..33.7s so loudness continuity across splice is exact
    rms_orig = float(np.sqrt(np.mean(orig[a0:a1] ** 2))) + 1e-8
    rms_pat = float(np.sqrt(np.mean(p_aligned[a0:a1] ** 2))) + 1e-8
    p_aligned *= (rms_orig / rms_pat)

    out = out * (1.0 - w[:, None]) + p_aligned * w[:, None]

    out_wav = AUDIO_DIR / "v2_watch_patched.wav"
    out_m4a = AUDIO_DIR / "v2_watch_patched.m4a"
    bva.save_stereo_wav(out_wav, np.clip(out, -0.99, 0.99))
    subprocess.run([FFMPEG, "-y", "-i", str(out_wav), "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), str(out_m4a)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[Watch Patch] Built {out_m4a} ({len(out)/SR:.2f}s, rms_scale={rms_orig/rms_pat:.3f})")


if __name__ == "__main__":
    main()
