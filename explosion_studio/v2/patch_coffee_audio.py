"""Batch 1 Surgical Coffee & Music Audio Patch (preserves 0..48.10s Watch SFX/De-Esser & 52.50..67.33s untouched)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
V2_DIR = ROOT / "explosion_studio" / "v2"
AUDIO_DIR = V2_DIR / "audio"
LEGACY_SFX_DIR = ROOT / "explosion_studio" / "audio" / "sfx"
QA_DIR = V2_DIR / "stills" / "final_qa"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000

if str(V2_DIR) not in sys.path:
    sys.path.insert(0, str(V2_DIR))

import build_v2_audio as bva
import patch_watch_audio as pwa


def main() -> None:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    cur_wav = AUDIO_DIR / "v2_watch_patched.wav"
    ref_wav = AUDIO_DIR / "shot1_curl_master_v2.wav"

    sr_c, cur_i16 = wavfile.read(cur_wav)
    sr_r, ref_i16 = wavfile.read(ref_wav)
    assert sr_c == SR and sr_r == SR
    cur = cur_i16.astype(np.float32) / 32768.0
    ref = ref_i16.astype(np.float32) / 32768.0
    n = len(cur)

    # 1. Exact lag alignment between current patched master and intact shot1_curl_master_v2 over 46.0..48.0s
    a0, a1 = int(46.0 * SR), int(48.0 * SR)
    cm = cur[a0:a1].mean(axis=1)
    best_lag, best_corr = 0, -1e18
    for lag in range(-2400, 2401):
        i0 = a0 - lag
        if i0 < 0 or i0 + (a1 - a0) > len(ref):
            continue
        c = float(np.dot(cm, ref[i0 : i0 + (a1 - a0)].mean(axis=1)))
        if c > best_corr:
            best_corr, best_lag = c, lag

    ref_aligned = np.zeros_like(cur)
    for dst_i in range(n):
        src_i = dst_i - best_lag
        if 0 <= src_i < len(ref):
            ref_aligned[dst_i] = ref[src_i]

    # 2. Apply exact 3-Layer Arabic De-Esser delta on the spliced Espresso VO tail (48.10..51.0s)
    raw_vo = bva.decode_24bit_to_48k_mono(bva.SRC_FINAL_WAV)
    sos_hp = bva.signal.butter(3, 80.0, btype="highpass", fs=SR, output="sos")
    vo_hp = bva.signal.sosfilt(sos_hp, raw_vo).astype(np.float32)
    vo_pol_old = bva.apply_vocal_eq_and_compressor(bva.apply_arabic_stft_deesser(vo_hp))
    vo_pol_new = pwa.apply_3layer_arabic_deesser(vo_pol_old)
    vo_full_old, _, _ = pwa._assemble_full_vo(vo_pol_old, ref_timing_vo=vo_pol_old)
    vo_full_new, _, _ = pwa._assemble_full_vo(vo_pol_new, ref_timing_vo=vo_pol_old)
    vo_delta = (vo_full_new - vo_full_old).astype(np.float32)

    # Align VO lag directly to cur over 44.0..48.0s
    v0, v1 = int(44.0 * SR), int(48.0 * SR)
    best_vlag, best_vc = 0, -1e18
    cm_v = cur[v0:v1].mean(axis=1)
    for lag in range(-600, 601):
        i0 = v0 - lag
        if i0 < 0 or i0 + (v1 - v0) > len(vo_full_old):
            continue
        c = float(np.dot(cm_v, vo_full_old[i0 : i0 + (v1 - v0)]))
        if c > best_vc:
            best_vc, best_vlag = c, lag
    delta_aligned = np.zeros(n, dtype=np.float32)
    ref_vo_aligned = np.zeros(n, dtype=np.float32)
    for dst_i in range(n):
        si = dst_i - best_vlag
        if 0 <= si < len(vo_delta):
            delta_aligned[dst_i] = vo_delta[si]
            ref_vo_aligned[dst_i] = vo_full_old[si]
    vo_scale = float(np.dot(cm_v, ref_vo_aligned[v0:v1]) / (np.dot(ref_vo_aligned[v0:v1], ref_vo_aligned[v0:v1]) + 1e-9))
    ref_aligned = ref_aligned + (delta_aligned * vo_scale)[:, None]

    # 3. Extend espresso pour smoothly through 51.50s -> fade cleanly to 0 right at 51.80s (0.2s trimmed) while keeping music bed continuous!
    pour_ext, pk_ext = bva.extract_peak_aligned(LEGACY_SFX_DIR / "sfx_espresso_steam.mp3", (9.2, 13.5), 0.12, 1.40)
    fi_n = int(0.28 * SR)
    pour_ext[:fi_n] *= (0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, fi_n, dtype=np.float32)))[:, None]
    # Hard cutoff mask so espresso pour reaches exact 0 at t = 51.80s (300ms cosine fade 51.50..51.80s)
    tmp_pour = np.zeros_like(ref_aligned)
    bva.add_peak_at(tmp_pour, pour_ext, pk_ext, 51.10, gain=0.28)
    cut0, cut1 = int(51.50 * SR), int(51.80 * SR)
    tmp_pour[cut0:cut1] *= (0.5 + 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, cut1 - cut0, dtype=np.float32)))[:, None]
    tmp_pour[cut1:] = 0.0
    ref_aligned = ref_aligned + tmp_pour

    # 4. Splice ONLY [48.10s .. 52.50s] via 150ms raised-cosine crossfades (0..48.10s and 52.50..67.33s stay 100% bit-exact!)
    t_in0, t_in1 = int(48.10 * SR), int(48.25 * SR)
    t_out0, t_out1 = int(52.35 * SR), int(52.50 * SR)
    w = np.zeros(n, dtype=np.float32)
    w[t_in1:t_out0] = 1.0
    w[t_in0:t_in1] = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, t_in1 - t_in0, dtype=np.float32))
    w[t_out0:t_out1] = 0.5 + 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, t_out1 - t_out0, dtype=np.float32))

    # Match local RMS in 47.0..48.0s right before crossfade
    g0, g1 = int(47.0 * SR), int(48.0 * SR)
    rms_cur = float(np.sqrt(np.mean(cur[g0:g1] ** 2))) + 1e-8
    rms_ref = float(np.sqrt(np.mean(ref_aligned[g0:g1] ** 2))) + 1e-8
    ref_aligned *= (rms_cur / rms_ref)

    out = cur * (1.0 - w[:, None]) + ref_aligned * w[:, None]

    # Verify untouched windows stay identical
    pre_diff = float(np.max(np.abs(out[:t_in0] - cur[:t_in0])))
    post_diff = float(np.max(np.abs(out[t_out1:] - cur[t_out1:])))
    print(f"[Batch 1 Coffee Audio] lag={best_lag} samp, vo_lag={best_vlag} samp, vo_scale={vo_scale:.3f}, pre_diff={pre_diff:.6f}, post_diff={post_diff:.6f}")

    bva.save_stereo_wav(cur_wav, np.clip(out, -0.985, 0.985))
    out_m4a = AUDIO_DIR / "v2_watch_patched.m4a"
    subprocess.run([FFMPEG, "-y", "-i", str(cur_wav), "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), str(out_m4a)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Export short 44..56s listening slice for instant user review
    clip_m4a = QA_DIR / "batch1_coffee_audio_check_44_56s.m4a"
    subprocess.run([FFMPEG, "-y", "-ss", "44.0", "-t", "12.0", "-i", str(cur_wav), "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), str(clip_m4a)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Print 0.25s levels 48..53s and overall LUFS
    for t_ms in range(48000, 53250, 250):
        i = int(t_ms / 1000.0 * SR)
        j = i + int(0.25 * SR)
        db = 20.0 * np.log10(float(np.sqrt(np.mean(out[i:j] ** 2) + 1e-12)) + 1e-12)
        print(f"  {t_ms/1000:5.2f}s: {db:6.2f} dB")
    ln = subprocess.run([FFMPEG, "-i", str(out_m4a), "-af", "loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json", "-f", "null", "NUL"], capture_output=True, text=True)
    for line in ln.stderr.splitlines():
        if any(k in line for k in ("input_i", "input_tp")):
            print(" ", line.strip())


if __name__ == "__main__":
    main()
