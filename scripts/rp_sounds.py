# -*- coding: utf-8 -*-
"""原创合成音效：numpy 合成 WAV，ffmpeg 转 OGG，写入资源包音频与 sounds.json。"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 44100
HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "sounds" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
RP = HERE.parent / "resourcepack" / "Douluo_Gameplay"
SOUND_DIR = RP / "assets" / "douluo" / "sounds"
SOUND_DIR.mkdir(parents=True, exist_ok=True)
FFMPEG = r"C:\Users\32088\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"


def t_arr(dur):
    return np.linspace(0, dur, int(SR * dur), endpoint=False)


def env_ad(t, a=0.01, d=0.2, sustain=0.0, total=None):
    total = total or (t[-1] + 1 / SR)
    e = np.exp(-np.maximum(t - a, 0) / max(d, 1e-4))
    e[t < a] = t[t < a] / max(a, 1e-4)
    return e


def noise(n, rng):
    return rng.uniform(-1, 1, n)


def lowpass(x, k=8):
    if k <= 1:
        return x
    return np.convolve(x, np.ones(k) / k, mode="same")


def highpass(x, k=6):
    return x - lowpass(x, k)


def sweep_sine(t, f0, f1, phase=0.0):
    f = np.linspace(f0, f1, len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR + phase
    return np.sin(ph)


def bell(t, freq, decay=0.8, partials=(1.0, 2.01, 3.02, 4.15, 5.43), amps=(1.0, 0.45, 0.3, 0.2, 0.12)):
    out = np.zeros_like(t)
    for p, a in zip(partials, amps):
        out += a * np.sin(2 * np.pi * freq * p * t) * np.exp(-t / (decay / (0.6 + p * 0.25)))
    return out


def norm(x, peak=0.88):
    m = np.max(np.abs(x))
    if m < 1e-6:
        return x
    x = x / m * peak
    return np.tanh(x * 1.2) / np.tanh(1.2) * peak


def write_wav(name, x):
    SOUND_DIR.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    x = norm(np.asarray(x, dtype=np.float64))
    path = RAW / f"{name}.wav"
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(path), "-c:a", "libvorbis", "-q:a", "5",
                    str(SOUND_DIR / f"{name}.ogg")], check=True)


def fade_edges(x, ms=8):
    n = int(SR * ms / 1000)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def gen_all():
    rng = np.random.default_rng(20261220)
    subs = {}

    # 1 魂环吸收：上升空灵风声 + 多层钟音
    t = t_arr(1.8)
    x = 0.25 * sweep_sine(t, 180, 720) * np.sin(np.pi * t / 1.8) ** 1.5
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        t0 = 0.15 + i * 0.22
        seg = np.maximum(t - t0, 0)
        x += 0.55 * bell(seg, f, 1.1) * (t >= t0)
    sw = lowpass(noise(len(t), rng), 24) * np.sin(np.pi * t / 1.8) ** 2 * 0.5
    x += sw
    write_wav("ring_absorb", fade_edges(x))
    subs["ring_absorb"] = "魂环融入体内"

    # 2 武魂附体：低频冲击 + 上升气流 + 共鸣
    t = t_arr(1.6)
    x = 0.8 * sweep_sine(t, 65, 38) * np.exp(-t / 0.35)
    x += 0.5 * lowpass(noise(len(t), rng), 40) * np.sin(np.pi * t / 1.6) ** 1.2
    x += 0.35 * sweep_sine(t, 110, 330) * np.exp(-((t - 0.55) / 0.45) ** 2)
    for f in (220, 330, 440):
        x += 0.12 * np.sin(2 * np.pi * f * t) * np.exp(-((t - 0.75) / 0.5) ** 2)
    write_wav("possess", fade_edges(x))
    subs["possess"] = "武魂附体"

    # 3 武魂真身：宏大低鸣 + 铜管和弦 + 圣咏闪光
    t = t_arr(2.8)
    x = 0.9 * sweep_sine(t, 55, 30) * np.exp(-t / 0.8)
    chord = [110, 164.81, 220, 329.63, 440]
    for i, f in enumerate(chord):
        e = np.clip((t - i * 0.08) / 0.25, 0, 1) * np.exp(-t / 1.8)
        x += 0.22 * np.sin(2 * np.pi * f * t + 0.4 * np.sin(2 * np.pi * 5 * t)) * e
    x += 0.3 * lowpass(noise(len(t), rng), 60) * np.exp(-((t - 0.5) / 0.4) ** 2)
    for i, f in enumerate([880, 1318.5, 1760]):
        t0 = 0.4 + i * 0.1
        x += 0.25 * bell(np.maximum(t - t0, 0), f, 1.6) * (t >= t0)
    write_wav("true_body", fade_edges(x))
    subs["true_body"] = "武魂真身降临"

    # 4 魂技施放：短促蓄力 + 清亮释放
    t = t_arr(0.5)
    x = 0.5 * sweep_sine(t, 220, 1200) * np.exp(-((t - 0.18) / 0.12) ** 2)
    x += 0.6 * highpass(noise(len(t), rng), 10) * np.exp(-((t - 0.24) / 0.06) ** 2)
    x += 0.4 * bell(t, 1320, 0.35) * (t > 0.18)
    write_wav("skill_cast", fade_edges(x, 4))
    subs["skill_cast"] = "魂技释放"

    # 5 金系：金属撞击铿锵
    t = t_arr(0.9)
    x = 0
    for f, a, d in [(410, 1.0, 0.6), (733, 0.7, 0.5), (1187, 0.55, 0.4), (1733, 0.4, 0.3), (2610, 0.3, 0.2), (3920, 0.2, 0.15)]:
        x = x + a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    x = x + 0.6 * highpass(noise(len(t), rng), 4) * np.exp(-t / 0.03)
    write_wav("skill_metal", fade_edges(x, 4))
    subs["skill_metal"] = "金系魂技"

    # 6 雷系：电弧噼啪 + 爆鸣
    t = t_arr(0.95)
    x = 0.6 * sweep_sine(t, 2400, 90) * np.exp(-((t - 0.08) / 0.07) ** 2)
    for t0 in (0.0, 0.12, 0.27, 0.38, 0.52):
        seg = np.where(t >= t0, np.exp(-(t - t0) / 0.025), 0)
        x = x + 0.5 * noise(len(t), rng) * seg * ((t - t0) > 0) * (t - t0 < 0.06)
    x = x + 0.7 * lowpass(noise(len(t), rng), 30) * np.exp(-t / 0.12)
    write_wav("skill_lightning", fade_edges(x, 4))
    subs["skill_lightning"] = "雷系魂技"

    # 7 火系：烈焰呼啸
    t = t_arr(1.1)
    nz = noise(len(t), rng)
    x = 0.9 * lowpass(nz, 18) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t + 0.3 * np.sin(2 * np.pi * 3 * t))) * np.sin(np.pi * t / 1.1) ** 0.8
    x = x + 0.6 * lowpass(noise(len(t), rng), 5) * np.exp(-t / 0.4)
    x = x + 0.35 * sweep_sine(t, 140, 520) * np.exp(-((t - 0.3) / 0.25) ** 2)
    write_wav("skill_fire", fade_edges(x))
    subs["skill_fire"] = "火系魂技"

    # 8 神圣系：大教堂钟声 + 高音光辉
    t = t_arr(1.4)
    x = bell(t, 523.25, 1.3) + 0.6 * bell(t, 783.99, 1.1) + 0.35 * bell(t, 1046.5, 0.9)
    x = x + 0.35 * lowpass(noise(len(t), rng), 30) * np.sin(np.pi * t / 1.4) ** 2
    write_wav("skill_holy", fade_edges(x))
    subs["skill_holy"] = "神圣魂技"

    # 9 自然系：藤叶沙沙 + 清脆风铃
    t = t_arr(1.0)
    x = 0.8 * highpass(noise(len(t), rng), 6) * (0.4 + 0.6 * np.sin(2 * np.pi * 11 * t) ** 2) * np.sin(np.pi * t / 1.0) ** 1.2
    for i, f in enumerate([659.25, 880, 1174.7]):
        t0 = 0.1 + i * 0.14
        x = x + 0.35 * bell(np.maximum(t - t0, 0), f, 0.5) * (t >= t0)
    x = x + 0.3 * sweep_sine(t, 90, 180) * np.sin(np.pi * t / 1.0)
    write_wav("skill_nature", fade_edges(x))
    subs["skill_nature"] = "自然系魂技"

    # 10 毒系：气泡、腐蚀嘶响
    t = t_arr(0.95)
    x = 0.8 * highpass(lowpass(noise(len(t), rng), 6), 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 16 * t) ** 2) * np.exp(-t / 0.6)
    for t0 in np.arange(0.02, 0.8, 0.075):
        tt = t - t0
        x = x + 0.4 * np.sin(2 * np.pi * (220 + 500 * rng.random()) * tt) * np.exp(-np.maximum(tt, 0) / 0.03) * (tt >= 0)
    write_wav("skill_poison", fade_edges(x))
    subs["skill_poison"] = "毒系魂技"

    # 11 暗影系：倒吸暗涌 + 低频低吼
    t = t_arr(1.0)
    x = 0.8 * noise(len(t), rng) * (t / 1.0) ** 3 * 0.6
    x = x + 0.6 * sweep_sine(t, 55, 110) * (t / 1.0) ** 1.5 * np.exp(-np.maximum(t - 0.75, 0) / 0.08)
    x = x + 0.35 * np.sin(2 * np.pi * 73 * t + 2 * np.sin(2 * np.pi * 9 * t)) * np.exp(-((t - 0.8) / 0.15) ** 2)
    x = lowpass(x, 10)
    write_wav("skill_shadow", fade_edges(x))
    subs["skill_shadow"] = "暗影魂技"

    # 12 辅助系：温暖上行竖琴琶音
    t = t_arr(1.1)
    x = np.zeros_like(t)
    for i, f in enumerate([392.0, 493.88, 587.33, 783.99, 987.77, 1174.66]):
        t0 = i * 0.09
        x += bell(np.maximum(t - t0, 0), f, 0.7) * (t >= t0) * 0.6
    x = x + 0.15 * np.sin(2 * np.pi * 196 * t) * np.exp(-t / 0.8)
    write_wav("skill_support", fade_edges(x))
    subs["skill_support"] = "辅助魂技"

    # 13 食物系：咕噜冒泡 + 轻快叮
    t = t_arr(0.75)
    x = 0.5 * lowpass(noise(len(t), rng), 8) * np.exp(-((t - 0.2) / 0.15) ** 2)
    for t0 in (0.05, 0.16, 0.28, 0.4):
        tt = t - t0
        x = x + 0.5 * np.sin(2 * np.pi * (300 + 260 * rng.random()) * tt) * np.exp(-np.maximum(tt, 0) / 0.04) * (tt >= 0)
    x = x + 0.45 * bell(t, 1318.5, 0.35) * (t >= 0.32)
    write_wav("skill_food", fade_edges(x, 4))
    subs["skill_food"] = "食物系魂技"

    # 14 敏攻系：迅捷挥空 + 破风
    t = t_arr(0.55)
    nz = noise(len(t), rng)
    x = 0.9 * highpass(lowpass(nz, 5), 1) * np.exp(-((t - 0.16) / 0.06) ** 2)
    x = x + 0.5 * sweep_sine(t, 900, 260) * np.exp(-((t - 0.14) / 0.07) ** 2)
    x = x + 0.3 * bell(t, 1568, 0.2) * (t >= 0.2)
    write_wav("skill_agile", fade_edges(x, 4))
    subs["skill_agile"] = "敏攻魂技"

    # 15 Boss 咆哮（泰坦巨猿）
    def roar(dur, f_lo, f_hi, growl=22, formants=((450, 0.5), (900, 0.3), (1500, 0.15)), rough=0.6, rise=0.15):
        t = t_arr(dur)
        e = np.clip(t / rise, 0, 1) * np.exp(-np.maximum(t - dur * 0.35, 0) / (dur * 0.3))
        f0 = np.linspace(f_lo, f_hi, len(t)) * (1 + 0.04 * np.sin(2 * np.pi * growl * t))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        src = np.sign(np.sin(ph)) * 0.5 + np.sin(ph) * 0.5
        src = lowpass(src + rough * noise(len(t), rng) * 0.5, 6)
        out = np.zeros_like(t)
        for fc, amp in formants:
            out += amp * np.sin(2 * np.pi * fc * t + 0.6 * src) * (0.5 + 0.5 * src)
        out = lowpass(out, 3) * e + 0.35 * lowpass(noise(len(t), rng), 8) * e * (0.6 + 0.4 * np.sin(2 * np.pi * growl * 0.5 * t))
        return np.tanh(out * 2.2)

    write_wav("boss_roar_ape", fade_edges(roar(2.2, 48, 34, growl=17, formants=((300, 0.7), (640, 0.4), (1100, 0.2)), rough=0.7)))
    subs["boss_roar_ape"] = "泰坦巨猿咆哮"

    # 16 Boss 咆哮（天青牛蟒/龙吟雷吼）
    t = t_arr(2.5)
    e = np.clip(t / 0.25, 0, 1) * np.exp(-np.maximum(t - 0.8, 0) / 0.7)
    x = roar(2.5, 95, 58, growl=28, formants=((520, 0.6), (1150, 0.45), (2300, 0.3)), rough=0.5, rise=0.25)
    x = x + 0.6 * roar(2.5, 180, 90, growl=33, formants=((780, 0.4), (1600, 0.3)), rough=0.3, rise=0.3)
    for t0 in (0.5, 1.05, 1.6):
        x = x + 0.35 * highpass(noise(len(t), rng), 2) * np.exp(-np.maximum(t - t0, 0) / 0.04) * (t >= t0)
    write_wav("boss_roar_dragon", fade_edges(x))
    subs["boss_roar_dragon"] = "天青牛蟒怒吼"

    # 17 Boss 鲸鸣（深海魔鲸王）
    t = t_arr(3.2)
    f0 = 95 + 55 * np.sin(np.pi * t / 3.2) ** 2 + 12 * np.sin(2 * np.pi * 0.8 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = np.sin(ph) * 0.6 + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    x = x * np.sin(np.pi * t / 3.2) ** 0.7
    x = x + 0.5 * lowpass(noise(len(t), rng), 50) * np.sin(np.pi * t / 3.2) ** 1.2
    x = x + 0.5 * np.sin(2 * np.pi * 46 * t) * np.exp(-((t - 1.4) / 0.8) ** 2)
    write_wav("boss_roar_whale", fade_edges(x))
    subs["boss_roar_whale"] = "深海魔鲸王长鸣"

    # 18 Boss 冰蝎：节肢喀哒 + 寒风尖啸
    t = t_arr(2.0)
    x = 0.5 * highpass(noise(len(t), rng), 3) * (0.4 + 0.6 * np.sin(2 * np.pi * 3 * t) ** 2) * np.sin(np.pi * t / 2.0) ** 1.3
    for t0 in np.arange(0.05, 1.8, 0.085):
        tt = t - t0
        x = x + 0.45 * noise(len(t), rng) * np.exp(-np.maximum(tt, 0) / 0.012) * (tt >= 0) * (tt < 0.04)
    x = x + 0.4 * sweep_sine(t, 1500, 700) * np.exp(-((t - 0.6) / 0.35) ** 2)
    x = x + 0.3 * sweep_sine(t, 60, 40) * np.exp(-t / 0.9)
    write_wav("boss_roar_scorpion", fade_edges(x))
    subs["boss_roar_scorpion"] = "冰碧帝皇蝎嘶鸣"

    # 19 杀戮之都环境：阴风低鸣 + 远方金属余响
    t = t_arr(4.2)
    x = 0.55 * lowpass(noise(len(t), rng), 80) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.22 * t)) * np.maximum(np.sin(np.pi * t / 4.2), 0) ** 0.5
    x = x + 0.5 * np.sin(2 * np.pi * 41 * t) * (0.4 + 0.3 * np.sin(2 * np.pi * 0.35 * t)) * np.maximum(np.sin(np.pi * t / 4.2), 0)
    x = x + 0.3 * lowpass(noise(len(t), rng), 160) * np.maximum(np.sin(np.pi * t / 4.2), 0)
    for t0, f in [(1.1, 311), (2.6, 233)]:
        x = x + 0.18 * bell(np.maximum(t - t0, 0), f, 1.4) * (t >= t0)
    write_wav("shalu_ambient", fade_edges(x, 60))
    subs["shalu_ambient"] = "杀戮之都阴风"

    events = {}
    for name, sub in subs.items():
        events[name] = {"subtitle": f"subtitles.douluo.{name}", "sounds": [{"name": f"douluo:{name}", "stream": False}]}
    (RP / "assets" / "douluo" / "sounds.json").write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8")
    return list(subs.keys())


if __name__ == "__main__":
    names = gen_all()
    print("sounds:", len(names), names)