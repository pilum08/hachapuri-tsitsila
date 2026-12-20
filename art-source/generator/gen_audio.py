# -*- coding: utf-8 -*-
"""Процедурная генерация звуков и фоновой музыки (WAV) без сторонних сэмплов.
Все звуки синтезируются numpy: щелчки, шипение, звон монет, мурлыканье, кипение,
фоновая мелодия в грузинском духе."""
import os, sys, wave, math
import numpy as np

SR = 44100
rng = np.random.default_rng(42)


def write_wav(path, sig, sr=SR):
    sig = np.asarray(sig, dtype=np.float64)
    sig = np.clip(sig, -1.0, 1.0)
    pcm = (sig * 32767.0).astype('<i2')
    ch = 1 if pcm.ndim == 1 else pcm.shape[1]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def t_axis(dur, sr=SR):
    return np.arange(int(dur * sr)) / sr


def fade(sig, a=0.005, r=0.03, sr=SR):
    n = len(sig)
    na, nr = min(n, int(a * sr)), min(n, int(r * sr))
    out = sig.copy()
    if na > 0: out[:na] *= np.linspace(0, 1, na)
    if nr > 0: out[-nr:] *= np.linspace(1, 0, nr)
    return out


def noise(n, sr=SR):
    return rng.standard_normal(n)


def lowpass(sig, cutoff, sr=SR):
    # простой однополюсный фильтр (накопительное сглаживание)
    a = math.exp(-2 * math.pi * cutoff / sr)
    out = np.empty_like(sig)
    acc = 0.0
    for i in range(len(sig)):
        acc = (1 - a) * sig[i] + a * acc
        out[i] = acc
    return out


def lp_fast(sig, cutoff, sr=SR):
    """Быстрый ФНЧ через FFT (для шумов)."""
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    spec *= 1.0 / np.sqrt(1.0 + (freqs / max(1.0, cutoff)) ** 4)
    return np.fft.irfft(spec, n)


def hp_fast(sig, cutoff, sr=SR):
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    spec *= (freqs / max(1.0, cutoff)) ** 2 / np.sqrt(1.0 + (freqs / max(1.0, cutoff)) ** 4)
    return np.fft.irfft(spec, n)


def bp_fast(sig, lo, hi, sr=SR):
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    spec *= 1.0 / np.sqrt(1.0 + (freqs / hi) ** 6) * (freqs ** 2 / (freqs ** 2 + lo ** 2))
    return np.fft.irfft(spec, n)


def tone(freq_start, freq_end, dur, sr=SR, shape='sine'):
    t = t_axis(dur, sr)
    if isinstance(freq_start, (int, float)) and isinstance(freq_end, (int, float)):
        f = np.linspace(freq_start, freq_end, len(t))
    else:
        f = np.asarray(freq_start)
    phase = 2 * np.pi * np.cumsum(f) / sr
    if shape == 'sine':
        return np.sin(phase)
    if shape == 'tri':
        return 2 / np.pi * np.arcsin(np.sin(phase))
    if shape == 'saw':
        return 2 * ((phase / (2 * np.pi)) % 1.0) - 1
    return np.sin(phase)


def add_at(buf, start, sig, gain=1.0):
    n = len(buf)
    if start >= n: return
    end = min(n, start + len(sig))
    buf[start:end] += sig[:end - start] * gain


def norm(sig, peak=0.85):
    m = np.max(np.abs(sig)) + 1e-9
    return sig / m * peak


# ---------------------------------------------------------------- SFX

def sfx_click():
    t = t_axis(0.09)
    s = np.sin(2 * np.pi * 1100 * t) * np.exp(-t * 60) + 0.4 * np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 90)
    s[:int(0.004 * SR)] += noise(int(0.004 * SR)) * 0.4
    return norm(fade(s, 0.002, 0.02), 0.6)


def sfx_pop():
    t = t_axis(0.13)
    s = tone(380, 980, 0.13) * np.exp(-t * 26)
    s += 0.25 * tone(760, 1960, 0.13) * np.exp(-t * 40)
    return norm(fade(s, 0.003, 0.02), 0.65)


def sfx_roll():
    dur = 0.38
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp_fast(noise(n), 300, 1800) * np.sin(np.pi * t / dur) ** 1.2
    s *= 0.5 + 0.5 * np.sin(2 * np.pi * 18 * t)
    return norm(fade(s, 0.03, 0.06), 0.45)


def sfx_plop():
    t = t_axis(0.28)
    f = 260 * np.exp(-t * 8) + 70
    s = tone(f, f * 0.5, 0.28) * np.exp(-t * 12)
    s += 0.35 * bp_fast(noise(len(t)), 400, 2500) * np.exp(-t * 25)
    return norm(fade(s, 0.004, 0.04), 0.7)


def sfx_pinch():
    t = t_axis(0.17)
    f = 780 + 420 * (t / 0.17) + 60 * np.sin(2 * np.pi * 40 * t)
    s = tone(f, f, 0.17, shape='tri') * np.sin(np.pi * t / 0.17) ** 0.8
    s += 0.25 * tone(f * 2, f * 2, 0.17) * np.sin(np.pi * t / 0.17)
    return norm(fade(s, 0.01, 0.04), 0.45)


def sfx_bell():
    t = t_axis(1.1)
    s = np.zeros_like(t)
    for f, a, d in [(1318.5, 1.0, 4.0), (1975.5, 0.5, 6.0), (2637.0, 0.25, 8.0), (3951.0, 0.15, 11.0)]:
        s += a * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
    return norm(fade(s, 0.002, 0.15), 0.65)


def sfx_star():
    t = t_axis(0.42)
    s = np.sin(2 * np.pi * 1568 * t) * np.exp(-t * 9) + 0.6 * np.sin(2 * np.pi * 2093 * t) * np.exp(-t * 11)
    s += 0.3 * np.sin(2 * np.pi * 3136 * t) * np.exp(-t * 16)
    return norm(fade(s, 0.002, 0.06), 0.55)


def sfx_coin():
    dur = 0.55; n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for start, f1, f2 in [(0.0, 1976, 2637), (0.07, 2349, 3136)]:
        tt = t[:n - int(start * SR)]
        part = (np.sin(2 * np.pi * f1 * tt) + 0.7 * np.sin(2 * np.pi * f2 * tt) + 0.4 * np.sin(2 * np.pi * f1 * 1.5 * tt)) * np.exp(-tt * 9)
        s[int(start * SR):] += part
    s += 0.15 * hp_fast(noise(n), 3000) * np.exp(-t * 12)
    return norm(fade(s, 0.002, 0.1), 0.7)


def _pluck_simple(freq, dur, decay=4.0, harm=5):
    t = t_axis(dur)
    s = np.zeros_like(t)
    for h in range(1, harm + 1):
        s += (1.0 / h ** 1.3) * np.sin(2 * np.pi * freq * h * t) * np.exp(-t * decay * (1 + 0.25 * h))
    s += 0.25 * np.sin(2 * np.pi * freq * 2.003 * t) * np.exp(-t * decay * 2)
    return fade(s, 0.004, 0.05)


def sfx_success():
    dur = 1.1; buf = np.zeros(int(dur * SR))
    for i, m in enumerate([72, 76, 79, 84, 88]):
        add_at(buf, int(i * 0.11 * SR), _pluck_simple(440 * 2 ** ((m - 69) / 12), 0.7, 5.0, 5), 0.45)
    return norm(buf, 0.7)


def sfx_fail():
    dur = 1.0; buf = np.zeros(int(dur * SR))
    for i, (m, st) in enumerate([(69, 0.0), (65, 0.18), (62, 0.36), (57, 0.56)]):
        t = t_axis(0.42)
        f = 440 * 2 ** ((m - 69) / 12)
        s = tone(f, f * 0.97, 0.42, shape='saw')
        s = lp_fast(s, 900) * np.exp(-t * 4.5)
        add_at(buf, int(st * SR), fade(s, 0.01, 0.08), 0.5)
    return norm(buf, 0.55)


def sfx_levelup():
    dur = 1.8; buf = np.zeros(int(dur * SR))
    seq = [72, 76, 79, 84, 88, 91, 96]
    for i, m in enumerate(seq):
        add_at(buf, int(i * 0.09 * SR), _pluck_simple(440 * 2 ** ((m - 69) / 12), 1.2, 3.0, 6), 0.42)
    for i, m in enumerate([84, 88, 91, 96]):
        add_at(buf, int((0.65 + i * 0.06) * SR), _pluck_simple(440 * 2 ** ((m - 69) / 12), 0.9, 3.5, 4), 0.3)
    for k in range(10):
        st = int((0.5 + k * 0.11) * SR)
        tt = t_axis(0.12)
        f = rng.uniform(2200, 4400)
        add_at(buf, st, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 30), 0.1)
    return norm(buf, 0.72)


def sfx_whoosh():
    dur = 0.3; n = int(dur * SR); t = np.arange(n) / SR
    s = bp_fast(noise(n), 300, 2200) * np.sin(np.pi * t / dur) ** 1.5
    return norm(fade(s, 0.02, 0.05), 0.42)


def sfx_chop():
    t = t_axis(0.13)
    s = lp_fast(noise(len(t)), 1200) * np.exp(-t * 45) + 0.5 * np.sin(2 * np.pi * 170 * t) * np.exp(-t * 30)
    return norm(fade(s, 0.002, 0.03), 0.65)


def sfx_meow():
    dur = 0.7; n = int(dur * SR); t = np.arange(n) / SR
    # контур «мяу»: подъём и спад частоты
    pts_t = np.array([0.0, 0.15, 0.35, 0.55, 0.7])
    pts_f = np.array([520, 760, 880, 680, 480])
    f = np.interp(t, pts_t, pts_f) * (1 + 0.015 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.zeros(n)
    for h, a in [(1, 1.0), (2, 0.65), (3, 0.45), (4, 0.25), (5, 0.12)]:
        s += a * np.sin(ph * h)
    # формантный фильтр «а-у»
    s = bp_fast(s, 400, 2400) + 0.3 * bp_fast(s, 700, 1200)
    env = np.interp(t, [0, 0.08, 0.3, 0.55, 0.7], [0, 1, 0.9, 0.5, 0])
    return norm(s * env, 0.55)


def sfx_purr():
    dur = 1.6; n = int(dur * SR); t = np.arange(n) / SR
    # низкочастотное урчание с амплитудной модуляцией ~25 Гц
    base = np.sin(2 * np.pi * 55 * t) * 0.5 + 0.4 * np.sin(2 * np.pi * 110 * t + 0.4)
    base += 0.5 * bp_fast(noise(n), 90, 450)
    mod = (0.55 + 0.45 * np.sin(2 * np.pi * 24 * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * t))
    s = lp_fast(base * mod, 420)
    return norm(fade(s, 0.08, 0.2), 0.55)


def sfx_pour_done():
    dur = 0.6; buf = np.zeros(int(dur * SR))
    for i, st in enumerate([0.0, 0.1, 0.2]):
        tt = t_axis(0.14)
        f = 300 - i * 40 + 160 * np.exp(-tt * 30)
        add_at(buf, int(st * SR), np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 20), 0.6)
    add_at(buf, int(0.32 * SR), _pluck_simple(1568, 0.4, 8.0, 3), 0.35)
    return norm(fade(buf, 0.005, 0.08), 0.6)


def sfx_sizzle():
    dur = 0.9; n = int(dur * SR); t = np.arange(n) / SR
    s = hp_fast(noise(n), 1800)
    crack = (rng.random(n) > 0.985).astype(float) * noise(n) * 2.5
    crack = hp_fast(crack, 2000)
    env = np.interp(t, [0, 0.05, 0.5, 0.9], [0, 1, 0.5, 0])
    return norm(fade((s * 0.35 + crack) * env, 0.01, 0.12), 0.5)


def sfx_scoop():
    dur = 0.4; n = int(dur * SR); t = np.arange(n) / SR
    metal = np.sin(2 * np.pi * 1750 * t) * np.exp(-t * 22) + 0.5 * np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 30)
    swish = bp_fast(noise(n), 500, 2600) * np.exp(-((t - 0.12) / 0.07) ** 2)
    plop = np.sin(2 * np.pi * (180 * np.exp(-t * 6) + 60) * t) * np.exp(-((t - 0.25) / 0.06) ** 2)
    return norm(fade(0.5 * metal + 0.6 * swish + 0.8 * plop, 0.005, 0.06), 0.6)


def sfx_crack():
    dur = 0.22; n = int(dur * SR); t = np.arange(n) / SR
    s = hp_fast(noise(n), 1500) * np.exp(-t * 60)
    s += 0.6 * np.sin(2 * np.pi * 320 * t) * np.exp(-t * 25)
    return norm(fade(s, 0.002, 0.04), 0.65)


def sfx_grind():
    dur = 0.25; n = int(dur * SR); t = np.arange(n) / SR
    s = bp_fast(noise(n), 250, 1100) * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * t)) * np.sin(np.pi * t / dur)
    return norm(fade(s, 0.01, 0.04), 0.4)


def sfx_sparkle():
    dur = 0.6; buf = np.zeros(int(dur * SR))
    for k in range(7):
        tt = t_axis(0.12)
        f = 2000 + k * 420 + rng.uniform(-100, 100)
        add_at(buf, int(k * 0.065 * SR), np.sin(2 * np.pi * f * tt) * np.exp(-tt * 28), 0.35)
    return norm(fade(buf, 0.002, 0.1), 0.45)


def sfx_splash():
    dur = 0.35; n = int(dur * SR); t = np.arange(n) / SR
    s = bp_fast(noise(n), 500, 3200) * np.exp(-t * 14) + 0.7 * np.sin(2 * np.pi * (220 * np.exp(-t * 9) + 60) * t) * np.exp(-t * 11)
    return norm(fade(s, 0.005, 0.06), 0.65)


def sfx_knead():
    dur = 0.3; n = int(dur * SR); t = np.arange(n) / SR
    s = lp_fast(noise(n), 500) * np.exp(-((t - 0.08) / 0.06) ** 2) + 0.7 * np.sin(2 * np.pi * 110 * t) * np.exp(-((t - 0.08) / 0.06) ** 2)
    return norm(fade(s, 0.01, 0.06), 0.5)


def sfx_stir():
    dur = 0.35; n = int(dur * SR); t = np.arange(n) / SR
    s = bp_fast(noise(n), 350, 1200) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 3.5 * t))) * np.sin(np.pi * t / dur)
    return norm(fade(s, 0.03, 0.06), 0.38)


def loop_boil():
    dur = 3.0; n = int(dur * SR); t = np.arange(n) / SR
    base = bp_fast(noise(n), 250, 1400) * 0.25
    s = base.copy()
    for k in range(38):
        st = rng.integers(0, n - int(0.12 * SR))
        tt = t_axis(rng.uniform(0.04, 0.11))
        f = rng.uniform(260, 720)
        blip = np.sin(2 * np.pi * (f * (1 + 0.6 * np.exp(-tt * 35))) * tt) * np.exp(-tt * 30) * rng.uniform(0.25, 0.55)
        add_at(s, st, blip)
    # делаем петлю бесшовной по громкости
    env = np.ones(n); fl = int(0.05 * SR)
    env[:fl] = np.linspace(0.6, 1, fl); env[-fl:] = np.linspace(1, 0.6, fl)
    return norm(s * env, 0.42)


def loop_pour():
    dur = 2.0; n = int(dur * SR); t = np.arange(n) / SR
    s = bp_fast(noise(n), 450, 1800) * 0.5
    s *= 0.65 + 0.35 * np.sin(2 * np.pi * 7.5 * t) + 0.12 * np.sin(2 * np.pi * 23 * t)
    for k in range(10):
        tt = t_axis(0.07)
        add_at(s, int(k * 0.19 * SR), np.sin(2 * np.pi * 360 * tt) * np.exp(-tt * 25) * 0.25)
    fl = int(0.04 * SR); env = np.ones(n); env[:fl] = np.linspace(0.7, 1, fl); env[-fl:] = np.linspace(1, 0.7, fl)
    return norm(s * env, 0.35)


def loop_rub():
    dur = 1.5; n = int(dur * SR); t = np.arange(n) / SR
    s = bp_fast(noise(n), 250, 1000) * (0.3 + 0.7 * np.abs(np.sin(2 * np.pi * 2.0 * t))) * 0.6
    return norm(s, 0.28)


# ---------------------------------------------------------------- музыка

MUSIC_SR = 22050


def midi_f(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def instrument_pluck(freq, dur, sr=MUSIC_SR):
    t = np.arange(int(dur * sr)) / sr
    s = np.zeros_like(t)
    for h in range(1, 7):
        s += (1.0 / h ** 1.35) * np.sin(2 * np.pi * freq * h * t) * np.exp(-t * (2.8 + 0.45 * h))
    s += 0.2 * np.sin(2 * np.pi * freq * 2.004 * t) * np.exp(-t * 6)
    return fade(s, 0.004, 0.04, sr)


def instrument_pad(freq, dur, sr=MUSIC_SR):
    t = np.arange(int(dur * sr)) / sr
    s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * 2 * freq * t) + 0.1 * np.sin(2 * np.pi * 3 * freq * t)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.5
    return s * env


def instrument_bass(freq, dur, sr=MUSIC_SR):
    t = np.arange(int(dur * sr)) / sr
    s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * 2 * freq * t)
    return fade(s * np.exp(-t * 2.2), 0.01, 0.08, sr)


def instrument_lead(freq, dur, sr=MUSIC_SR):
    t = np.arange(int(dur * sr)) / sr
    f = freq * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t))
    ph = 2 * np.pi * np.cumsum(f) / sr
    s = 0.7 * np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = np.interp(t, [0, 0.04, max(0.05, dur - 0.12), dur], [0, 1, 0.72, 0])
    return s * env


def add_stereo(buf, start, sig, pan=0.0, gain=1.0):
    # pan от -1 (лево) до 1 (право)
    l = math.cos((pan + 1) * math.pi / 4) * gain
    r = math.sin((pan + 1) * math.pi / 4) * gain
    n = len(buf)
    if start >= n: return
    end = min(n, start + len(sig))
    buf[start:end, 0] += sig[:end - start] * l
    buf[start:end, 1] += sig[:end - start] * r


def make_music():
    sr = MUSIC_SR
    bpm = 112.0
    beat = 60.0 / bpm
    bars = 12
    total_beats = bars * 4
    total = int(total_beats * beat * sr)
    tail = int(2.5 * sr)
    buf = np.zeros((total + tail, 2))

    # аккорды по тактам: (бас, [тоны арпеджио], [тоны пэда])
    Dm = (50, [50, 57, 62, 65, 69], [62, 65, 69])
    Gm = (43, [43, 50, 55, 58, 62], [55, 58, 62])
    A7 = (45, [45, 52, 57, 61, 64], [57, 61, 64])
    Bb = (46, [46, 53, 58, 62, 65], [58, 62, 65])
    prog = [Dm, Dm, Gm, A7, Bb, Gm, A7, Dm, Dm, Gm, A7, Dm]

    melody = [
        (0, [(0, 1.0, 74), (1, 0.5, 69), (1.5, 0.5, 74), (2, 0.75, 77), (2.75, 0.5, 76), (3.25, 0.75, 74)]),
        (1, [(0, 1.2, 72), (1.2, 0.6, 69), (1.8, 0.6, 67), (2.4, 0.5, 69), (2.9, 0.5, 72), (3.4, 0.6, 74)]),
        (2, [(0, 0.9, 70), (0.9, 0.5, 74), (1.4, 0.5, 79), (1.9, 0.75, 77), (2.65, 0.5, 76), (3.15, 0.85, 74)]),
        (3, [(0, 1.5, 69), (1.5, 0.5, 73), (2.0, 0.5, 74), (2.5, 0.5, 76), (3.0, 1.0, 76)]),
        (4, [(0, 1.0, 77), (1, 0.5, 76), (1.5, 0.5, 74), (2, 0.75, 72), (2.75, 0.5, 70), (3.25, 0.75, 69)]),
        (5, [(0, 1.0, 67), (1, 0.5, 70), (1.5, 0.5, 74), (2, 0.75, 72), (2.75, 0.5, 69), (3.25, 0.75, 67)]),
        (6, [(0, 0.5, 65), (0.5, 0.5, 69), (1, 0.5, 74), (1.5, 0.5, 77), (2, 1.0, 76), (3, 1.0, 73)]),
        (7, [(0, 2.0, 74), (2.0, 0.5, 69), (2.5, 0.5, 74), (3.0, 1.0, 77)]),
        (8, [(0, 1.0, 74), (1, 0.5, 69), (1.5, 0.5, 74), (2, 0.75, 77), (2.75, 0.5, 79), (3.25, 0.75, 81)]),
        (9, [(0, 1.0, 79), (1, 0.5, 77), (1.5, 0.5, 76), (2, 0.75, 74), (2.75, 0.5, 70), (3.25, 0.75, 74)]),
        (10, [(0, 0.75, 73), (0.75, 0.5, 76), (1.25, 0.5, 79), (1.75, 0.75, 76), (2.5, 0.5, 73), (3.0, 0.5, 69), (3.5, 0.5, 73)]),
        (11, [(0, 3.6, 74), (2.0, 0.5, 69), (2.5, 0.5, 74), (3.0, 0.9, 77)]),
    ]
    rnd = np.random.default_rng(7)
    for b in range(bars):
        bass_note, arp, pad_notes = prog[b]
        bar_start = b * 4 * beat
        # бас
        for beat_off, dur_b in [(0.0, 1.3), (2.5, 0.9)]:
            sig = instrument_bass(midi_f(bass_note), dur_b * beat, sr)
            add_stereo(buf, int((bar_start + beat_off * beat) * sr), sig, 0.0, 0.34)
        # пэд
        for m in pad_notes:
            sig = instrument_pad(midi_f(m), 4.1 * beat, sr)
            add_stereo(buf, int(bar_start * sr), sig, -0.25 if m == pad_notes[0] else 0.25, 0.035)
        # арпеджио (лёгкие щипки на каждый восьмой такт)
        pattern = [0, 1, 2, 3, 2, 1, 2, 4]
        for k in range(8):
            st = bar_start + k * 0.5 * beat
            m = arp[pattern[k]]
            sig = instrument_pluck(midi_f(m), 0.9 * beat, sr)
            pan = -0.45 + 0.12 * k
            add_stereo(buf, int(st * sr), sig, pan, 0.11 if k % 2 == 0 else 0.085)
        # перкуссия: мягкий барабан и шейкер
        for beat_off in (0.0, 2.0):
            tt = np.arange(int(0.2 * sr)) / sr
            dr = np.sin(2 * np.pi * (95 * np.exp(-tt * 13) + 48) * tt) * np.exp(-tt * 22)
            add_stereo(buf, int((bar_start + beat_off * beat) * sr), dr, 0.0, 0.16)
        for k in range(8):
            if k in (0, 4): continue
            tt = np.arange(int(0.06 * sr)) / sr
            sh = hp_fast(rnd.standard_normal(len(tt)), 3500, sr) * np.exp(-tt * 65)
            add_stereo(buf, int((bar_start + k * 0.5 * beat) * sr), sh, 0.35 if k % 2 else -0.35, 0.035)
    # мелодия: щипковая арфа + мягкий дудук
    for bar, notes in melody:
        for (bo, dur_b, m) in notes:
            st = (bar * 4 + bo) * beat
            sig = instrument_pluck(midi_f(m), max(0.5, dur_b * beat * 1.5), sr)
            add_stereo(buf, int(st * sr), sig, -0.12, 0.30)
            lead = instrument_lead(midi_f(m), max(0.35, dur_b * beat * 0.94), sr)
            add_stereo(buf, int(st * sr), lead, 0.18, 0.075)
    # лёгкое эхо
    delay = int(0.18 * sr)
    wet = buf.copy()
    wet[delay:, 0] += buf[:-delay, 1] * 0.16
    wet[delay:, 1] += buf[:-delay, 0] * 0.16
    wet[delay * 2:, 0] += buf[:-delay * 2, 1] * 0.07
    wet[delay * 2:, 1] += buf[:-delay * 2, 0] * 0.07
    buf = wet
    # заворачиваем хвост в начало для бесшовной петли
    loop = buf[:total].copy()
    loop[:tail] += buf[total:total + tail]
    # мягкая нормализация
    peak = np.max(np.abs(loop)) + 1e-9
    loop = loop / peak * 0.82
    return loop


def main(root):
    out = os.path.join(root, 'audio')
    os.makedirs(out, exist_ok=True)
    funcs = {
        'click': sfx_click, 'pop': sfx_pop, 'roll': sfx_roll, 'plop': sfx_plop, 'pinch': sfx_pinch,
        'bell': sfx_bell, 'star': sfx_star, 'coin': sfx_coin, 'success': sfx_success, 'fail': sfx_fail,
        'levelup': sfx_levelup, 'whoosh': sfx_whoosh, 'chop': sfx_chop, 'meow': sfx_meow, 'purr': sfx_purr,
        'pour_done': sfx_pour_done, 'sizzle': sfx_sizzle, 'scoop': sfx_scoop, 'crack': sfx_crack,
        'grind': sfx_grind, 'sparkle': sfx_sparkle, 'splash': sfx_splash, 'knead': sfx_knead, 'stir': sfx_stir,
        'boil_loop': loop_boil, 'pour_loop': loop_pour, 'rub_loop': loop_rub,
    }
    for name, fn in funcs.items():
        sig = fn()
        write_wav(os.path.join(out, name + '.wav'), sig, SR)
        print(f'  {name}.wav ({len(sig) / SR:.2f}s)')
    music = make_music()
    write_wav(os.path.join(out, 'music_hall.wav'), music, MUSIC_SR)
    print(f'  music_hall.wav ({len(music) / MUSIC_SR:.2f}s)')
    print('audio done')


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    main(root)
