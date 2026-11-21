# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI-powered video highlight detection and editing engine.

## Core Features & Usage

### 1. Note-Driven Draft Mode - Highlights Quick Cut v1
The most efficient way to generate rough cuts based on your notes.

**Usage:**
```bash
uv run python -m clipforge draft \
    --raw "/mnt/hgfs/VideoWorkspace/video.mp4" \
    --notes-file "my_notes.txt" \
    --output-dir "/mnt/hgfs/VideoWorkspace/output/drafts/"
```

**Highlights Quick Cut v1 Template:**
> ### 🎥 Video Editing Requirements
>
> **1. Raw Video Path:**
> (Please fill in the path)
>
> **2. Output Directory:**
> (Please fill in the path)
>
> **3. Clip Timestamps & Highlights:**
> (Format: MM:SS Description)
> - [MM:SS] [Description]
>
> **4. Special Parameters:**
> - Start Offset: 10 seconds before
> - Clip Length: 60 seconds

### 2. Keyword Clipping (New)
Automatically clip sentences containing a specific keyword.

**Usage:**
```bash
uv run python -m clipforge keyword-clip \
    --raw "/mnt/hgfs/VideoWorkspace/video.mp4" \
    --keyword "your_keyword" \
    --output-dir "/mnt/hgfs/VideoWorkspace/output/clips/"
```

**Keyword Clipping Prompt:**
> ### 關鍵字剪輯:
> **1. 幫我剪輯影片，原始檔在：**
> (Please fill in the path)
>
> **2. 請把輸出結果存到：**
> (Please fill in the path)
>
> **3. 我的剪輯關鍵字：**
> (Please fill in the keyword)

### 3. Personalized Style Learning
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

## Technologies Used
- **Python 3.12**
- **FFmpeg 7.0.2**
- **faster-whisper**
- **librosa**
- **uv**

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
