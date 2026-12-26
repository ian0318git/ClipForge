# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI-powered video highlight detection and editing engine.

## Core Features & Usage

### 1. Note-Driven Draft Mode (New)
The most efficient way to generate rough cuts based on your notes.

**Usage:**
```bash
uv run python -m clipforge draft \
    --raw "./video.mp4" \
    --notes-file "my_notes.txt" \
    --output-dir "./output/drafts/"
```
*(Add `--burn-subtitles` to burn subtitles into the video; default is to output ASS sidecar files.)*

**Highlights Quick Cut v1 Template:**
> ### 🎥 Video Editing Request
>
> **1. Raw Video Path:**
> (Enter path)
>
> **2. Output Directory:**
> (Enter path)
>
> **3. Timestamps & Notes:**
> (Enter timestamps and descriptions in MM:SS format)
> - [MM:SS] [Description]
>
> **4. Parameters:**
> - Start Offset: -10 seconds
> - Clip Length: 60 seconds


### 2. Keyword Clipping (Feature)
Automatically extract clips containing specific keywords.

**Usage:**
```bash
uv run python -m clipforge keyword-clip \
    --raw "./video.mp4" \
    --keyword "your_keyword" \
    --output-dir "./output/clips/"
```
*(Add `--burn-subtitles` to burn subtitles into the video.)*

**Keyword Clipping Template:**
> ### 🎥 Keyword Clipping Request
>
> **1. Raw Video Path:**
> (Enter path)
>
> **2. Keyword:**
> (Enter keyword)

### 3. Personalized Style Learning
```bash
uv run python -m clipforge learn \
    --raw "./long-video.mp4" \
    --shorts-dir "./my-shorts/" \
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
uv run python -m clipforge watch --dir ./tmp_render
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
