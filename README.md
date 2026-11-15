# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI-powered video highlight detection and editing engine.

## Phase 1 Usage

Analysis of video files:

```bash
uv run python -m clipforge info "/mnt/hgfs/VideoWorkspace/your-video.mp4"
```

## CLI Usage

### Personalized Style Learning
```bash
uv run python -m clipforge learn \
    --raw "/mnt/hgfs/VideoWorkspace/long-video.mp4" \
    --shorts-dir "/mnt/hgfs/VideoWorkspace/my-shorts/" \
    --output "style_profile.json"
```

### Rendering (Stable Workflow)
ClipForge generates high-quality raw clips and synchronized SRT subtitles.

```bash
uv run python -m clipforge render "video.mp4" "plan.json"
```

**Note:** Due to VM resource constraints, burning subtitles directly via FFmpeg is disabled for stability. Please use external tools (e.g., CapCut, Premiere) for final subtitle rendering.

## AI-Powered Collaborative Development
Built through a collaborative AI-assisted engineering workflow involving Human Developer, ChatGPT, Google Gemini, and Codex CLI.

\`\`\`mermaid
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
\`\`\`
