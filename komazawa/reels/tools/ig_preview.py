"""發之前先看「IG 壓縮後長怎樣」。
12/23 老闆：駒澤屋影片畫質不好。IG 給我們的畫質只有 720p 約 2.5 Mbps（上傳的是 18 Mbps），
濃蒸氣、滾泡泡、糖粒這種畫面會糊成一片，盤子上的肉、夾起來的肉不會。

用法：python3 ig_preview.py <成片.mp4> <剪輯單.json> [輸出.jpg]
- 模擬 IG 壓縮，每一刀印出清楚度（1＝跟原片一樣）；低於 0.94 標 ⚠️
- 輸出每一刀中間那格「壓縮後」的對照圖（預設 out/<slug>_igsim.jpg），用眼睛看一遍
"""
import json
import re
import subprocess
import sys
from pathlib import Path

src, edl = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
dst = Path(sys.argv[3]) if len(sys.argv) > 3 else src.with_name(src.stem + "_igsim.jpg")
tmp = Path("/tmp/igsim")
tmp.mkdir(exist_ok=True)
for f in tmp.glob("*"):
    f.unlink()
sim, log = tmp / "sim.mp4", tmp / "ssim.txt"
ff = ["ffmpeg", "-v", "error", "-y"]
subprocess.run(ff + ["-i", str(src), "-an", "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
                     "-profile:v", "high", "-b:v", "2460k", "-maxrate", "3000k", "-bufsize", "5000k", str(sim)], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-i", str(sim), "-i", str(src), "-filter_complex",
                f"[1:v]scale=720:1280:flags=lanczos[b];[0:v][b]ssim=stats_file={log}", "-an", "-f", "null", "-"], check=True)
val = [float(re.search(r"Y:([\d.]+)", ln).group(1)) for ln in log.read_text().splitlines()]
t, bad, shots = 0.0, [], []
for k, c in enumerate(edl["clips"]):
    n = float(c["dur"]) if c.get("photo") else (float(c["end"]) - float(c["start"])) / float(c.get("speed", 1) or 1)
    part = val[int(t * 30) + 2:max(int(t * 30) + 3, int((t + n) * 30) - 1)] or [1.0]
    s = sum(part) / len(part)
    print(f"{'⚠️' if s < 0.94 else '  '} 第 {k + 1:>2} 刀 {t:5.1f} 秒 {c.get('tag', ''):<8} 清楚度 {s:.3f}")
    if s < 0.94:
        bad.append((k + 1, c.get("tag", ""), n))
    out = tmp / f"{k:02d}.jpg"
    subprocess.run(ff + ["-ss", f"{t + n / 2:.2f}", "-i", str(sim), "-frames:v", "1", "-vf", "scale=270:-1", "-q:v", "3", str(out)], check=True)
    shots.append(str(out))
    t += n
cols = 8
subprocess.run(["montage", "-mode", "concatenate", "-tile", f"{cols}x", *shots, "-quality", "88", str(dst)], check=True)
tot = sum(x[2] for x in bad)
print(f"壓縮後會糊的有 {len(bad)} 刀、共 {tot:.1f} 秒；對照圖 {dst}")
if edl["clips"] and bad and bad[0][0] == 1:
    print("⚠️ 第一刀壓縮後會糊：開場一定要清楚，換一刀")
if tot > 5:
    print("⚠️ 會糊的超過 5 秒：把蒸氣、泡泡的刀換掉幾刀（換成盤子上的肉、夾起來的肉、沾蛋、人物），或每刀放長到 1.5 秒以上")
