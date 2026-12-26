# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI-powered video highlight detection and editing engine.

## Core Features & Usage

### 1. Note-Driven Draft Mode (New)
The most efficient way to generate rough cuts based on your notes.

**Usage:**
```bash
uv run python -m clipforge draft \
    --raw "/mnt/hgfs/VideoWorkspace/video.mp4" \
    --notes-file "my_notes.txt" \
    --output-dir "/mnt/hgfs/VideoWorkspace/output/drafts/"
```
*(Add `--burn-subtitles` to burn subtitles into the video; default is to output ASS sidecar files.)*

**精華快剪 v1 (Highlights Quick Cut v1) 模板:**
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


### 2. Keyword Clipping (Feature)
### 4. Keyword Clipping (Feature)
Automatically extract clips containing specific keywords.

**Usage:**
```bash
uv run python -m clipforge keyword-clip \
    --raw "/mnt/hgfs/VideoWorkspace/video.mp4" \
    --keyword "your_keyword"
```
*(Add `--burn-subtitles` to burn subtitles into the video.)*

**關鍵字剪輯 (Keyword Clipping) 模板:**
> ### 🎥 關鍵字剪輯需求
>
> **1. 原始影片路徑：**
> (請填寫路徑)
>
> **2. 關鍵字：**
> (請填寫關鍵字)

### 3. Personalized Style Learning
### 2. Personalized Style Learning
```bash
uv run python -m clipforge learn \
    --raw "/mnt/hgfs/VideoWorkspace/long-video.mp4" \
    --shorts-dir "/mnt/hgfs/VideoWorkspace/my-shorts/" \
    --output "style_profile.json"
```

### 4. Final Rendering
```bash
uv run python -m clipforge render --raw "video.mp4" --clips-plan "plan.json"
```
*(Add `--burn-subtitles` to burn subtitles into the video.)*

### 5. Watch Mode (Automated)
Watch a shared folder for input files (`notes.txt` or `keywords.txt`) and automatically process them when they appear.

**Usage:**
```bash
uv run python -m clipforge watch --dir /mnt/hgfs/VideoWorkspace/tmp_render
```
*(Add `--burn-subtitles` to burn subtitles; add `--model <size>` to specify whisper model.)*

## Technologies Used
- **Python 3.12**
- **FFmpeg 7.0.2** (For video processing)
- **faster-whisper** (For transcription)
- **librosa** (For audio analysis)
- **uv** (Package management)

*Note: `draft`/`keyword-clip`/`render` only require standard Python libraries + FFmpeg; `transcribe` requires faster-whisper + opencc.*

## AI-Powered Collaborative Development
Built through a collaborative AI-assisted engineering workflow involving Human Developer, ChatGPT, Google Gemini, and Codex CLI.

```mermaid
flowchart TD
    A["Human Developer"] --> B["ChatGPT"]
    A --> C["Gemini"]
    B <--> C
    B --> D["Task Definition"]
    C --> D
    D --> E["Codex CLI"]
    E --> F["Testing"]
    F --> G{"Success?"}
    G -- "No" --> H["Feedback"]
    H --> B
    G -- "Yes" --> I["Human Review"]
    I --> J["ClipForge Release"]
```
