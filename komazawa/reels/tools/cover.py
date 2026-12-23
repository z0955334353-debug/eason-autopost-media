"""駒澤屋 Reels 封面（老闆 12/23：封面跟標題要另外做，要能吸引人點進去）。
用法：python3 cover.py <影片或圖片> <秒數> "<小標>" "<大字>" "<副標>" <輸出.jpg>
- 1080x1920；字全部放在 IG 主頁格子會保留的 3:4 範圍（y 240～1680）的上半部，肉放下半部不被字蓋住。
- 大字 6 字內、是問題或反差；副標 12 字內；小標是系列名＋集數（例：開鍋組 EP02）。
- 同時輸出 <輸出>_grid.jpg（模擬主頁格子裁切）給人檢查。"""
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,sec,tag,big,sub,out=sys.argv[1:7]
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
if src.lower().endswith((".mp4",".mov")):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(sec),"-i",src,"-frames:v","1","-q:v","2","/tmp/_cv.jpg"],check=True);src="/tmp/_cv.jpg"
im=Image.open(src).convert("RGB")
W,H=1080,1920;s=max(W/im.width,H/im.height);im=im.resize((int(im.width*s+.5),int(im.height*s+.5)),Image.LANCZOS)
im=im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
sh=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(sh)
for y in range(1050):
    a=int(235*(1-max(0,(y-580))/470)) if y>580 else 235
    d.line([(0,y),(W,y)],fill=(26,13,5,a))
im=Image.alpha_composite(im.convert("RGBA"),sh);d=ImageDraw.Draw(im)
def fit(t,size,maxw):
    while True:
        f=ImageFont.truetype(F,size)
        if d.textlength(t,font=f)<=maxw or size<40: return f
        size-=6
ft=ImageFont.truetype(F,44);tw=d.textlength(tag,font=ft)
d.rounded_rectangle([(W-tw)/2-30,300,(W+tw)/2+30,372],12,fill=(121,30,35))
d.text((W/2,336),tag,font=ft,fill=(233,219,194),anchor="mm")
fb=fit(big,210,980);d.text((W/2,520),big,font=fb,fill=(245,197,24),anchor="mm",stroke_width=6,stroke_fill=(20,10,4))
fs=fit(sub,74,980);d.text((W/2,700),sub,font=fs,fill="white",anchor="mm",stroke_width=4,stroke_fill=(20,10,4))
im=im.convert("RGB");im.save(out,quality=92)
im.crop((0,240,1080,1680)).resize((270,360)).save(out.rsplit(".",1)[0]+"_grid.jpg",quality=85)
print("ok",out)
