#!/usr/bin/env python3
"""逐鏡頭拆片表：硬切點、每個鏡頭幾秒、畫面上的字（OCR）、多久換一次資訊。

用法：python3 shotlist.py 影片.mp4 [輸出.md] [--step 0.5] [--scd 5]
需要：ffmpeg / ffprobe（PATH 上）、pip install rapidocr-onnxruntime
影片不會上傳到任何地方，全部在本機（雲端工作區）跑。

為什麼不只看硬切：爆款財經 Reels 常常一個版型撐整支（場景偵測只抓到 0～1 刀），
真正的節奏是「畫面上的字多久換一次」，所以另外每 step 秒讀一次字，記下新出現的字。
"""
import json, re, subprocess, sys, tempfile, os, difflib

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def duration(path):
    r = sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', path])
    return float(json.loads(r.stdout)['format']['duration'])

def cuts(path, thr):
    r = sh(['ffmpeg', '-hide_banner', '-i', path, '-vf', f"select='gt(scene,{thr / 100})',showinfo", '-an', '-f', 'null', '-'])
    return sorted({round(float(m), 2) for m in re.findall(r'pts_time:([\d.]+)', r.stderr)})

def frames(path, step, tmp):
    sh(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', path, '-vf', f'fps=1/{step},scale=540:-2', os.path.join(tmp, 'f_%05d.jpg')])
    fs = sorted(f for f in os.listdir(tmp) if f.startswith('f_'))
    return [(i * step, os.path.join(tmp, f)) for i, f in enumerate(fs)]

def ocr_all(items):
    from rapidocr_onnxruntime import RapidOCR
    eng = RapidOCR()
    try:
        from opencc import OpenCC; cc = OpenCC('s2twp').convert      # 模型輸出簡體，轉成台灣繁體
    except Exception:
        cc = lambda x: x
    out = []
    for t, f in items:
        res, _ = eng(f)
        lines = []
        for box, txt, conf in (res or []):
            if float(conf) < .6 or len(txt.strip()) < 2: continue
            y = sum(p[1] for p in box) / 4
            lines.append((y, cc(txt.strip())))
        out.append((t, [s for _, s in sorted(lines)]))
    return out

def new_text(prev, cur):
    """lines in cur that weren't (roughly) on screen in prev"""
    fresh = []
    for s in cur:
        if not any(difflib.SequenceMatcher(None, s, p).ratio() > .6 or s in p for p in prev):
            fresh.append(s)
    return fresh

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    opt = dict(zip(sys.argv[1::1], sys.argv[2::1]))
    step = float(opt.get('--step', .5)); thr = float(opt.get('--scd', 5))
    src = a[0]; dst = a[1] if len(a) > 1 else os.path.splitext(src)[0] + '_拆片.md'
    dur = duration(src); cs = cuts(src, thr)
    bounds = [0.0] + [c for c in cs if 0.2 < c < dur - .2] + [dur]
    shots = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]
    with tempfile.TemporaryDirectory() as tmp:
        seen = ocr_all(frames(src, step, tmp))
    # 整支片一直在的字（標題、帳號名）不算資訊變化：出現在超過 6 成畫面的就排除
    allv = [s for _, cur in seen for s in cur]
    static = [s for s in set(allv) if sum(any(difflib.SequenceMatcher(None, s, c).ratio() > .6 for c in cur) for _, cur in seen) > .6 * len(seen)]
    events, recent = [], []
    for t, cur in seen:
        cur = [s for s in cur if not any(difflib.SequenceMatcher(None, s, x).ratio() > .6 for x in static)]
        f = new_text([p for r in recent for p in r], cur)       # 跟前 3 張比，避免同一行字辨識有誤差被重算
        if f: events.append((t, f))
        recent = (recent + [cur])[-3:]
    lens = [b - a_ for a_, b in shots]
    gaps = [events[i + 1][0] - events[i][0] for i in range(len(events) - 1)]
    hook = ' / '.join(s for t, f in events if t < 3 for s in f)
    L = [f'# 拆片：{os.path.basename(src)}', '',
         f'- 總長 {dur:.1f} 秒｜硬切 {len(shots) - 1} 刀（每分鐘 {(len(shots) - 1) / dur * 60:.0f} 刀）｜鏡頭平均 {sum(lens) / len(lens):.1f} 秒、最短 {min(lens):.1f}、最長 {max(lens):.1f}',
         f'- 畫面文字換了 {len(events)} 次，平均每 {(sum(gaps) / len(gaps) if gaps else dur):.1f} 秒出現新的字',
         f'- 前 3 秒畫面上的字（鉤子）：{hook or "（沒有字）"}', '',
         '## 鏡頭', '', '| # | 起 | 迄 | 長度 |', '|---|---|---|---|']
    L += [f'| {i + 1} | {a_:.1f} | {b:.1f} | {b - a_:.1f} |' for i, (a_, b) in enumerate(shots)]
    L += ['', '## 畫面上新出現的字', '', '| 秒 | 鏡頭 | 新出現的字 |', '|---|---|---|']
    for t, f in events:
        k = next(i for i, (a_, b) in enumerate(shots) if a_ <= t < b or i == len(shots) - 1) + 1
        L.append(f'| {t:.1f} | {k} | {"／".join(f)} |')
    open(dst, 'w').write('\n'.join(L) + '\n')
    print(dst); print('\n'.join(L[2:5]))

if __name__ == '__main__':
    main()
