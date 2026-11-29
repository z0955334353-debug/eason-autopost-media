# shotlist.py：逐鏡頭拆片表（11/29 加）

學自 jasonxtsai 推的付費工具 crv Pro 的做法（不買工具，用免費的 ffmpeg 場景偵測＋RapidOCR 自己做）。

輸出一份 Markdown：總長、硬切幾刀（每分鐘幾刀）、每個鏡頭幾秒、畫面文字多久換一次、前 3 秒畫面上的字（鉤子），以及每個時間點「新出現的字」。

```sh
pip install --break-system-packages rapidocr-onnxruntime opencc-python-reimplemented
python3 eason/tools/shotlist.py 影片.mp4            # 產生 影片_拆片.md
```

- 硬切門檻預設 --scd 5（scene score 0.05）：深色同版型的切換分數只有約 0.06，真人片的切換通常 >0.3。
- 字幕辨識模型是簡體，會自動轉台灣繁體；偶爾錯字（例：外資→外餐），看節奏夠用，引用原文要對畫面。
- 一直在畫面上的字（標題、帳號）會自動排除，不算資訊變化。
- 用在：①每週檢討自己的片（跟爆款比每幾秒換一次資訊）②老闆傳來的參考影片檔。IG 跟拍任務規定只能一般瀏覽、不下載，所以每日跟拍 Jay 不用這支。
- 11/27 法人對決自測：23.5 秒、0 刀、每 1.2 秒出現新的字。
