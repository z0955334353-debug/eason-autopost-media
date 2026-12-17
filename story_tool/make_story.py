"""IG 限動圖產生器（老闆 2026-12-17 同意）：封面上傳到本 repo 後，自動在同資料夾產生 <封面檔名>_story.jpg。
直式封面（9:16）＝原圖加一行「點我頭像」；輪播封面（4:5）＝縮小置中、模糊底補滿。
文字都放在 y 250～1650（IG 上下會被介面蓋到）。用法：python3 make_story.py 封面.jpg [...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"


def make(src: Path) -> Path:
    im = Image.open(src).convert("RGB")
    tall = im.height / im.width > 1.6
    if tall:
        bg = im.resize((W, H), Image.LANCZOS)
        text, cy = "新影片上線，點我頭像看完整版", 1575
    else:
        s = max(W / im.width, H / im.height)
        bg = im.resize((round(im.width * s), round(im.height * s)))
        x, y = (bg.width - W) // 2, (bg.height - H) // 2
        bg = ImageEnhance.Brightness(bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(50))).enhance(0.5)
        w = 940
        card = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        mask = Image.new("L", card.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 36, fill=255)
        bg.paste(card, ((W - w) // 2, 270), mask)
        text, cy = "新圖文上線，點我頭像看完整版", 270 + card.height + 95
    d = ImageDraw.Draw(bg)
    f = ImageFont.truetype(FONT, 50, index=3)  # 3 = TC
    tw = d.textlength(text, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 44, cy - 54, (W + tw) / 2 + 44, cy + 54), 54, fill="#F5C518")
    d.text((W / 2, cy), text, font=f, fill="#111111", anchor="mm")
    out = src.with_name(src.stem + "_story.jpg")
    bg.save(out, quality=92)
    return out


if __name__ == "__main__":
    for a in sys.argv[1:]:
        p = Path(a)
        if p.exists() and not p.stem.endswith("_story"):
            print(make(p))
