"""把封面放在影片最前面 0.1 秒（3 格）。
脆、抖音、FB 粉專不能另外上傳封面圖，都拿影片第一格當封面 → 這幾個平台發這一版；IG 用原本的影片＋cover 欄位，不要用這版。
用法：python3 cover_first.py <影片.mp4> <封面.jpg> <輸出.mp4>
"""
import subprocess
import sys

src, cover, dst = sys.argv[1:4]
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", "0.1", "-i", cover, "-i", src,
    "-filter_complex",
    "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p,fps=30[c];"
    "[1:v]setsar=1,format=yuv420p,fps=30[v];[c][v]concat=n=2:v=1:a=0[o];[1:a]adelay=100|100[a]",
    "-map", "[o]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
    "-c:a", "aac", "-aac_coder", "fast", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", dst], check=True)
print("完成", dst)
