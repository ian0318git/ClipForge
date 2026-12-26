# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI 驅動的影片高光偵測與自動剪輯引擎。

## 核心功能與使用方式

### 1. 筆記驅動草稿模式 (Note-Driven Draft Mode) - 精華快剪 v1
基於您的筆記快速生成初剪。

**用法：**（路徑都是相對路徑，任何機器都能跑；先 `pip install -e .` 或設 `PYTHONPATH=src`）
```bash
python -m clipforge draft \
    --raw "./video.mp4" \
    --notes-file "my_notes.txt" \
    --output-dir "./output/drafts/"
```

**精華快剪 v1 模板：**
> ### 🎥 影片剪輯需求
>
> **1. 原始影片路徑：**
> (請填寫路徑)
>
> **2. 輸出儲存資料夾：**
> (請填寫路徑)
>
> **3. 剪輯時間點與重點紀錄：**
> (請填寫時間點與描述，格式 MM:SS 描述)
> - [MM:SS] [描述]
>
> **4. 特殊參數確認：**
> - 開始偏移量：往前 10 秒
> - 剪輯長度：60 秒

### 2. 關鍵字剪輯 (Keyword Clipping) - 新功能
根據指定的關鍵字，自動剪輯包含該關鍵字的語句。

**用法：**
```bash
python -m clipforge keyword-clip \
    --raw "./video.mp4" \
    --keyword "您的關鍵字" \
    --output-dir "./output/clips/"
```

**關鍵字剪輯 prompt：**
> ### 關鍵字剪輯:
> **1. 幫我剪輯影片，原始檔在：**
> (請填寫路徑)
>
> **2. 請把輸出結果存到：**
> (請填寫路徑)
>
> **3. 我的剪輯關鍵字：**
> (請填寫關鍵字)

### 3. 個人化風格學習
```bash
python -m clipforge learn \
    --raw "./long-video.mp4" \
    --shorts-dir "./my-shorts/" \
    --output "style_profile.json"
```

### 4. 最終渲染
```bash
python -m clipforge render --raw "video.mp4" --clips-plan "plan.json"
```

### 5. 自動監控模式 (Watch Mode)
監控共享資料夾中的輸入檔案 (`notes.txt` 或 `keywords.txt`)，並在它們出現時自動進行處理。

**用法：**
```bash
python -m clipforge watch --dir ./tmp_render
```
*(加上 `--burn-subtitles` 可將字幕燒錄進影片；使用 `--model <size>` 可指定 whisper 模型。)*

## 技術棧
- **Python 3.12**
- **FFmpeg 7.0.2**
- **faster-whisper** (逐字稿生成)
- **librosa** (音訊分析)
- **uv** (套件管理)

## AI 協作開發模式
本專案是由人類開發者主導，協同 ChatGPT、Google Gemini 與 Codex CLI 三個 AI 工具完成的協作工程專案。

```mermaid
flowchart TD
    A["人類開發者"] --> B["ChatGPT"]
    A --> C["Gemini"]
    B <--> C
    B --> D["任務定義"]
    C --> D
    D --> E["Codex CLI"]
    E --> F["自動化測試"]
    F --> G{"符合預期？"}
    G -- "否" --> H["問題回饋"]
    H --> B
    G -- "是" --> I["人工審查"]
    I --> J["ClipForge 發佈"]
```

> 字幕預設輸出 ASS 旁檔、不燒進影片（原行為）；加 `--burn-subtitles` 才燒字幕。
> `draft`/`keyword-clip`/`render` 只需要 Python 標準函式庫 + FFmpeg；`transcribe` 才需要 faster-whisper + opencc。
