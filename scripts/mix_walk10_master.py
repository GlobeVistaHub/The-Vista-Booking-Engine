import os, wave, numpy as np

def load_wav(path):
    with wave.open(path, 'rb') as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16)
        if ch == 1:
            data = np.column_stack((data, data))
        else:
            data = data.reshape(-1, 2)
        return sr, data.astype(np.float32) / 32768.0

def save_wav(path, sr, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Peak normalize to -1.0 dBFS (0.891)
    peak = np.max(np.abs(data))
    if peak > 0:
        data = data * (0.891 / peak)
    int_data = (np.clip(data, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(int_data.tobytes())

SR = 48000
TOTAL_DUR = 12.0 # 360 frames @ 30fps
TOTAL_SAMPLES = int(TOTAL_DUR * SR)

# 1. Load Background Music
sr_m, music_raw = load_wav('scratch/Tech-Noir_Score_53s_Master.wav')
music = music_raw[:TOTAL_SAMPLES]
if len(music) < TOTAL_SAMPLES:
    music = np.pad(music, ((0, TOTAL_SAMPLES - len(music)), (0, 0)))

# Music tail fade out (11.2s to 12.0s)
fade_start = int(11.2 * SR)
fade_len = TOTAL_SAMPLES - fade_start
fade_curve = np.linspace(1.0, 0.0, fade_len)[:, np.newaxis]
music[fade_start:] *= fade_curve

# 2. 10 Style-Specific Diegetic Micro-Foley Cues (Zero repeated whooshes)
sr_w, whoosh_raw = load_wav('scratch/whoosh.wav')
whoosh = whoosh_raw[:int(0.4 * SR)] # subtle 0.4s intro riser
sfx_track = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)

# Subtle intro energy lift at 0.0s
sfx_track[0:len(whoosh)] += whoosh * 0.18

# Synthesize tactile micro-cues (Punchy, distinct, high-clarity foley)
def synthesize_micro_cues():
    cues = []
    # 0. Blueprint CAD: Vector laser tick (1400Hz -> 3200Hz, 45ms)
    t = np.linspace(0, 0.045, int(SR * 0.045))
    cues.append(np.sin(2 * np.pi * (1400 + 1800 * t / 0.045) * t) * np.exp(-t * 60) * 0.70)
    
    # 1. Terminal ASCII: Crisp mechanical typewriter relay snap (40ms)
    t = np.linspace(0, 0.04, int(SR * 0.04))
    cues.append(((np.random.rand(len(t)) * 2 - 1) * 0.5 + np.sin(2 * np.pi * 1200 * t) * 0.4) * np.exp(-t * 100) * 0.85)
    
    # 2. PS1: 8-bit retro power chime (60ms)
    t_a = np.linspace(0, 0.03, int(SR * 0.03))
    t_b = np.linspace(0, 0.03, int(SR * 0.03))
    p1 = np.sign(np.sin(2 * np.pi * 987 * t_a)) * np.exp(-t_a * 40) * 0.45
    p2 = np.sign(np.sin(2 * np.pi * 1975 * t_b)) * np.exp(-t_b * 40) * 0.45
    cues.append(np.concatenate([p1, p2]))
    
    # 3. Spider-Verse: Comic book snap / camera shutter pop (60ms)
    t = np.linspace(0, 0.06, int(SR * 0.06))
    cues.append(((np.random.rand(len(t)) * 2 - 1) * 0.6 + np.sin(2 * np.pi * 600 * t) * 0.5) * np.exp(-t * 65) * 0.85)
    
    # 4. Cyberpunk Neon: Xenon discharge electrical zap (70ms)
    t = np.linspace(0, 0.07, int(SR * 0.07))
    cues.append((np.sin(2 * np.pi * 160 * t) * 0.4 + (np.random.rand(len(t)) * 2 - 1) * np.sin(2 * np.pi * 2800 * t) * 0.5) * np.exp(-t * 40) * 0.85)
    
    # 5. Chalkboard: Sharp slate chalk tap (50ms)
    t = np.linspace(0, 0.05, int(SR * 0.05))
    cues.append((np.sin(2 * np.pi * 750 * t) * 0.6 + (np.random.rand(len(t)) * 2 - 1) * 0.3) * np.exp(-t * 70) * 0.80)
    
    # 6. Pop-Art Comic: Punchy CMYK ink stamp slap (70ms)
    t = np.linspace(0, 0.07, int(SR * 0.07))
    cues.append((np.sin(2 * np.pi * 95 * t) * 0.7 + (np.random.rand(len(t)) * 2 - 1) * 0.35) * np.exp(-t * 45) * 0.85)
    
    # 7. Voxel / Brick: High-impact Lego brick snap & click (80ms)
    t = np.linspace(0, 0.08, int(SR * 0.08))
    click1 = np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) * 0.7
    offset = int(0.012 * SR)
    click2 = np.zeros_like(t)
    click2[offset:] = np.sin(2 * np.pi * 3800 * (t[offset:] - 0.012)) * np.exp(-(t[offset:] - 0.012) * 150) * 0.6
    noise7 = (np.random.rand(len(t)) * 2 - 1) * np.exp(-t * 80) * 0.35
    cues.append((click1 + click2 + noise7) * 0.85)
    
    # 8. Claymation: Tactile clay squelch & settle with smooth fade-out (850ms)
    dur_clay = 0.85
    t_c = np.linspace(0, dur_clay, int(SR * dur_clay))
    squelch = (np.sin(2 * np.pi * 320 * np.exp(-t_c * 18) * t_c) * 0.75 + (np.random.rand(len(t_c)) * 2 - 1) * 0.3 * np.sin(2 * np.pi * 1400 * t_c)) * np.exp(-t_c * 16)
    body_freq = 180 + 40 * np.sin(2 * np.pi * 4 * t_c)
    clay_body = np.sin(2 * np.pi * body_freq * t_c) * 0.35 * np.exp(-t_c * 3.5)
    fade_out = np.linspace(1.0, 0.0, len(t_c))**1.5
    clay_sfx = (squelch + clay_body) * fade_out * 0.70
    cues.append(clay_sfx)
    
    # 9. Cinematic Realism: Hollywood Anamorphic Lens Whip + Blockbuster Hero Slam (950ms)
    sr_slam, slam_raw = load_wav('scratch/harfen_inspect/harfen-video/public/sfx_master/sfx_hero_slam_835_48k.wav')
    sr_whip, whip_raw = load_wav('scratch/harfen_inspect/harfen-video/public/sfx_master/sfx_lens_whip_snap_470_48k.wav')
    cine_slam = slam_raw.copy()
    cine_slam[:len(whip_raw)] += whip_raw * 0.70
    p = np.max(np.abs(cine_slam))
    if p > 0:
        cine_slam = cine_slam * (0.88 / p)
    cues.append(cine_slam)
    
    return cues

micro_cues = synthesize_micro_cues()
TRANSITIONS = [i * 1.2 for i in range(10)]
for i, t_sec in enumerate(TRANSITIONS):
    cue = micro_cues[i]
    st = int(t_sec * SR)
    en = min(st + len(cue), TOTAL_SAMPLES)
    act_len = en - st
    if act_len > 0:
        if cue.ndim == 1:
            stereo_cue = np.column_stack((cue[:act_len], cue[:act_len]))
        else:
            stereo_cue = cue[:act_len]
        sfx_track[st:en] += stereo_cue

# 3. Build Mixer for a given VO
def build_master(vo_path, out_paths, vo_start_sec=0.45, is_arabic=False):
    sr_v, vo_raw = load_wav(vo_path)
    vo_track = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    start_idx = int(vo_start_sec * SR)
    end_idx = min(start_idx + len(vo_raw), TOTAL_SAMPLES)
    actual_len = end_idx - start_idx
    vo_track[start_idx:end_idx] = vo_raw[:actual_len] * 0.92

    # Music ducking envelope (-8dB under VO)
    duck = np.ones(TOTAL_SAMPLES, dtype=np.float32)
    ramp = int(0.25 * SR)
    if start_idx > ramp:
        duck[start_idx - ramp:start_idx] = np.linspace(1.0, 0.38, ramp)
    duck[start_idx:end_idx] = 0.38
    if end_idx + ramp < TOTAL_SAMPLES:
        duck[end_idx:end_idx + ramp] = np.linspace(0.38, 1.0, ramp)
        duck[end_idx + ramp:] = 1.0

    ducked_music = music * duck[:, np.newaxis] * 0.70

    # Bring down overall SFX volume slightly (-2.5dB / 0.74x) for refined balance
    balanced_sfx = (sfx_track * 0.74).copy()
    
    # In Arabic version, attenuate Voxel SFX at 8.4s while narrator says "حرفين"
    if is_arabic:
        st_vox = int(8.40 * SR)
        en_vox = int(8.55 * SR)
        balanced_sfx[st_vox:en_vox] *= 0.08 # Extra low whisper (-22dB) so 'حرفين' is 100% pristine

    master = ducked_music + balanced_sfx + vo_track
    for p in out_paths:
        save_wav(p, SR, master)
        print(f"Master saved to: {p}")

print("Mixing English Edition...")
build_master(
    'scratch/walk10_audio/walk10_vo_en_48k.wav',
    [
        'public/audio/walk10_master_en.wav',
        'scratch/empty_public/audio/walk10_master_en.wav'
    ],
    vo_start_sec=0.4,
    is_arabic=False
)

print("Mixing Arabic Edition (Native Egyptian Flash TTS - Tightened Harfein W Laken)...")
build_master(
    'scratch/walk10_audio/walk10_vo_ar_puck_tight_48k.wav',
    [
        'public/audio/walk10_master_ar.wav',
        'scratch/empty_public/audio/walk10_master_ar.wav'
    ],
    vo_start_sec=0.5,
    is_arabic=True
)

print("ALL AUDIO MASTERS COMPLETED SUCCESSFULLY!")
