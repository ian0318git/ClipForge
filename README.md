# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI-powered video highlight detection and editing engine.

## Phase 1 Usage

Analysis of video files:

```bash
uv run python -m clipforge info "/mnt/hgfs/VideoWorkspace/your-video.mp4"
```

Reports are generated in `/mnt/hgfs/VideoWorkspace/output/`.

## Development

- Use `uv` for dependency management.
- Run tests: `uv run pytest`

## Technologies Used

ClipForge leverages a suite of powerful tools and libraries:

### Core Video Processing
*   **FFmpeg / FFprobe**: Audio extraction, video trimming, concatenation, 1080x1920 vertical output, background blurring, audio normalization (loudnorm), and burning stylized ASS subtitles.

### AI Speech & Audio Processing
*   **faster-whisper**: High-performance Speech-to-Text (base model, int8 quantization).
*   **OpenCC**: Simplified to Traditional Chinese conversion.
*   **Librosa**: Music and audio analysis for concert/highlight detection.

## CLI Usage

### Personalized Style Learning
Learn your unique editing style by comparing a raw video with your manually edited shorts.

```bash
uv run python -m clipforge learn \
    --raw "/mnt/hgfs/VideoWorkspace/long-video.mp4" \
    --shorts-dir "/mnt/hgfs/VideoWorkspace/my-shorts/" \
    --output "style_profile.json"
```

### Rendering with Style
Apply a learned style profile or use the CP-interaction preset for automated editing.

```bash
# Using a style profile
uv run python -m clipforge render "video.mp4" "plan.json" --style-profile "style_profile.json"

# Using the CP-interaction preset
uv run python -m clipforge render "video.mp4" "plan.json" --preset cp
```

## AI-Powered Collaborative Development

ClipForge was built through a collaborative AI-assisted engineering workflow involving three AI tools, coordinated and supervised by a human developer.

### The AI Development Team

| Participant | Responsibility |
|---|---|
| Human Developer | Project direction, requirements, architecture decisions and final review |
| ChatGPT | Technical analysis, architecture design and problem solving |
| Google Gemini | Independent analysis, alternative approaches and cross-review |
| Codex CLI | Code implementation, debugging, testing and refactoring |

\`\`\`mermaid
flowchart TD
    A["Human Developer<br/>Requirements & Goals"] --> B["ChatGPT<br/>Architecture & Solutions"]
    A --> C["Gemini<br/>Independent Analysis & Challenge"]

    B <--> C

    B --> D["Integration & Task Definition"]
    C --> D

    D --> E["Codex CLI<br/>Implementation & Modification"]
    E --> F["Automated Testing & Verification"]
    F --> G{"Meet Expectations?"}

    G -- "No" --> H["Feedback Issues & Results"]
    H --> B
    H --> C

    G -- "Yes" --> I["Human Review & Confirmation"]
    I --> J["ClipForge Release"]
\`\`\`
