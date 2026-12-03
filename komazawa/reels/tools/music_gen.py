"""駒澤屋自製配樂產生器（2026-12-03 工程師）

用程式從零合成背景音樂，不取樣、不用任何他人作品 → 著作權屬駒澤屋／壹神，可商用、可上任何平台。
輸出 komazawa/reels/music/<名稱>.m4a（48kHz 立體聲、約 60 秒、可無縫循環），並寫 music/library.json。
用法：python3 komazawa/reels/tools/music_gen.py
"""
import json
import subprocess
from pathlib import Path

import numpy as np

SR = 48000
OUT = Path(__file__).resolve().parent.parent / "music"

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def chord(root, kind):
    iv = {"maj7": [0, 4, 7, 11], "m7": [0, 3, 7, 10], "7": [0, 4, 7, 10], "maj": [0, 4, 7], "m": [0, 3, 7], "sus": [0, 5, 7, 10]}[kind]
    return [root + i for i in iv]


def env(n, a=0.01, d=0.3, s=0.5, r=0.2):
    t = np.arange(n) / SR
    e = np.ones(n) * s
    an, dn = int(a * SR), int(d * SR)
    e[:an] = np.linspace(0, 1, an) if an else e[:an]
    if dn:
        e[an:an + dn] = np.linspace(1, s, len(e[an:an + dn]))
    rn = min(int(r * SR), n)
    e[n - rn:] *= np.linspace(1, 0, rn)
    return e


def epiano(f, dur, vel=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3) + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 6)
    x *= np.exp(-t * 1.2) * (1 + 0.04 * np.sin(2 * np.pi * 5 * t))
    return vel * x * env(n, 0.005, 0.1, 1.0, 0.15)


def pluck(f, dur, vel=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 * np.exp(-t * (3 + k)) for k in range(1, 6))
    return vel * x * env(n, 0.002, 0.05, 1.0, 0.05)


def pad(f, dur, vel=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * (1 + dt) * t) for dt in (-0.003, 0, 0.004))
    return vel * x / 3 * env(n, min(0.6, dur / 3), 0.1, 1.0, min(0.6, dur / 3))


def bass(f, dur, vel=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * 2 * f * t)
    return vel * x * env(n, 0.01, 0.2, 0.6, 0.08)


rng = np.random.default_rng(7)


def kick(vel=0.6):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 25) + 45
    return vel * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def hat(vel=0.08, length=0.05):
    n = int(length * SR)
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0)  # 高通
    return vel * x * np.exp(-np.arange(n) / SR * 60)


def snare(vel=0.18):
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    return vel * (rng.standard_normal(n) * np.exp(-t * 22) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30))


def add(buf, x, at):
    i = int(at * SR)
    j = min(len(buf), i + len(x))
    if i < len(buf):
        buf[i:j] += x[: j - i]


def song(name, key, prog, bpm, bars, style):
    beat = 60 / bpm
    bar = beat * 4
    total = bar * bars
    L = np.zeros(int(total * SR) + SR)
    R = np.zeros_like(L)
    k = NOTE[key] + 48
    for b in range(bars):
        root, kind = prog[b % len(prog)]
        notes = chord(k + root, kind)
        t0 = b * bar
        # 和弦
        if style in ("lofi", "night", "jazz"):
            for i, m in enumerate(notes):
                x = epiano(hz(m + 12), bar * 0.95, 0.10)
                add(L, x * (0.6 + 0.1 * i), t0 + i * 0.012)
                add(R, x * (0.9 - 0.1 * i), t0 + i * 0.012)
            if style == "jazz":
                for m in notes[1:]:
                    x = epiano(hz(m + 12), beat * 0.6, 0.06)
                    add(L, x, t0 + beat * 2.5)
                    add(R, x, t0 + beat * 2.5)
        if style in ("night", "warm"):
            for m in notes:
                x = pad(hz(m + 12), bar, 0.09)
                add(L, x, t0)
                add(R, x, t0)
        if style in ("pop", "warm", "festive"):
            pat = [0, 2, 1, 2, 3, 2, 1, 2] if style != "festive" else [0, 1, 2, 3, 2, 1, 2, 3]
            for s, idx in enumerate(pat):
                m = notes[idx % len(notes)] + 24
                x = pluck(hz(m), beat * 0.5, 0.11)
                pan = 0.5 + 0.35 * np.sin(s)
                add(L, x * (1 - pan) * 1.4, t0 + s * beat / 2)
                add(R, x * pan * 1.4, t0 + s * beat / 2)
        # 低音
        bpat = [0, 2] if style in ("night", "lofi") else [0, 1.5, 2, 3]
        for bt in bpat:
            x = bass(hz(k + root - 12), beat * 0.9, 0.30)
            add(L, x, t0 + bt * beat)
            add(R, x, t0 + bt * beat)
        # 鼓
        if style != "night":
            swing = 0.06 if style in ("lofi", "jazz") else 0
            for q in range(4):
                if q in (0, 2) or (style in ("pop", "festive") and True):
                    add(L, kick(0.45 if style == "lofi" else 0.55), t0 + q * beat)
                    add(R, kick(0.45 if style == "lofi" else 0.55), t0 + q * beat)
                if q in (1, 3):
                    s = snare(0.12 if style == "lofi" else 0.16)
                    add(L, s, t0 + q * beat)
                    add(R, s, t0 + q * beat)
                for h in (0, 0.5):
                    off = h * beat + (swing * beat if h else 0)
                    hv = hat(0.05 if h else 0.07)
                    add(L, hv * 0.8, t0 + q * beat + off)
                    add(R, hv, t0 + q * beat + off)
    # 收尾淡出＋循環接點
    n = int(total * SR)
    L, R = L[:n], R[:n]
    fade = int(1.5 * SR)
    L[-fade:] *= np.linspace(1, 0, fade)
    R[-fade:] *= np.linspace(1, 0, fade)
    if style == "lofi":  # 黑膠感：輕微去高頻＋底噪
        for ch in (L, R):
            ch[1:] = 0.7 * ch[1:] + 0.3 * ch[:-1]
            ch += rng.standard_normal(n) * 0.002
    st = np.stack([L, R], 1)
    st /= max(1e-9, np.abs(st).max()) / 0.8
    return st, total


TRACKS = [
    # 名稱, 調, 和弦進行(根音半音, 種類), BPM, 小節, 風格, 適合
    ("暖鍋慢火", "F", [(0, "maj7"), (9, "m7"), (2, "m7"), (7, "7")], 78, 20, "lofi", "倒帶型、份量特寫、慢節奏"),
    ("半夜還開", "D", [(0, "m7"), (5, "maj7"), (10, "maj7"), (7, "m7")], 70, 18, "night", "深夜情境、時間版"),
    ("小酒館爵士", "A#", [(2, "m7"), (7, "7"), (0, "maj7"), (9, "7")], 96, 24, "jazz", "品項連發、店內氛圍"),
    ("滋滋開鍋", "G", [(0, "maj"), (7, "maj"), (9, "m"), (5, "maj")], 112, 28, "pop", "單品快版、一鏡到底、節奏快"),
    ("下班一鍋", "C", [(0, "maj7"), (5, "maj7"), (9, "m7"), (7, "sus")], 88, 22, "warm", "開店前 EP、職人備料"),
    ("今天哪一派", "E", [(0, "maj"), (9, "m"), (5, "maj"), (7, "maj")], 120, 30, "festive", "二選一問答、互動題"),
    ("和牛油花", "A", [(0, "maj7"), (4, "m7"), (5, "maj7"), (7, "sus")], 84, 21, "jazz", "和牛特寫、生食材"),
    ("巷口燈籠", "D#", [(0, "m7"), (8, "maj7"), (3, "maj7"), (10, "7")], 100, 25, "warm", "店外夜景、收尾、通用"),
]


def main():
    OUT.mkdir(exist_ok=True)
    lib = []
    for name, key, prog, bpm, bars, style, fit in TRACKS:
        st, total = song(name, key, prog, bpm, bars, style)
        wav = Path("/tmp") / f"{name}.raw"
        wav.write_bytes((st * 32767).astype("<i2").tobytes())
        out = OUT / f"{name}.m4a"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", str(wav),
                        "-af", "loudnorm=I=-20:TP=-2:LRA=9", "-ar", str(SR), "-c:a", "aac", "-b:a", "160k", str(out)], check=True)
        wav.unlink()
        lib.append({"file": f"komazawa/reels/music/{name}.m4a", "name": name, "bpm": bpm, "style": style,
                    "seconds": round(total, 1), "fit": fit,
                    "license": "自製（music_gen.py 程式合成，未取樣他人作品），著作權屬駒澤屋／壹神，可商用、所有平台可用"})
        print("完成", out.name, round(total, 1), "秒")
    (OUT / "library.json").write_text(json.dumps(lib, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
