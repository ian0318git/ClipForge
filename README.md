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

ClipForge leverages a suite of powerful tools and libraries for its AI-powered video editing capabilities:

### Core Video Processing
*   **FFmpeg / FFprobe**: Essential for audio extraction, video trimming, concatenation, scaling (1080x1920 vertical output), background blurring, audio normalization (loudnorm), and burning ASS subtitles/headers.

### AI Speech & Audio Processing
*   **faster-whisper**: High-performance Speech-to-Text library optimized for CPU inference, utilizing the  model with  quantization.
*   **OpenCC (Open Chinese Convert)**: Used for converting Simplified Chinese transcripts to Traditional Chinese.
*   **Librosa**: A library for music and audio analysis, employed in concert mode for RMS energy envelope, onset strength calculation, and identifying high-energy segments.
*   **soundfile**: Provides robust audio file I/O, used to read WAV files for  and  processing.

### Development & Management
*   **Python 3.12**: The primary programming language.
*   **uv**: A fast Python package manager and virtual environment tool.
*   **Git / GitHub**: For version control and collaborative development.
*   **pytest**: The testing framework for unit tests.
*   **pathlib**: Python`s standard library for object-oriented filesystem paths.
*   **subprocess**: Python`s standard library for running external commands like FFmpeg.
*   **JSON**: For structured data storage (transcripts, clip plans).
*   **Markdown**: For generating reports and documentation.
*   **ASS (Advanced SubStation Alpha)**: An advanced subtitle format for custom-styled subtitles and headers.

### Runtime Environment
*   **Ubuntu 24.04 LTS**: The primary Linux environment.
*   **VMware**: Virtualization platform for Linux on Windows.
*   **Shared Folders**: For seamless media sharing between host and VM.
*   **WenQuanYi Zen Hei (文泉驛正黑)**: Default Traditional Chinese font for accurate subtitle rendering.

## CLI Usage

### Personalized Style Learning
Learn your editing style from a raw video and a folder of your manually cut shorts.

```bash
uv run python -m clipforge learn \
    --raw "/mnt/hgfs/VideoWorkspace/your-long-video.mp4" \
    --shorts-dir "/mnt/hgfs/VideoWorkspace/my-shorts/" \
    --output "/mnt/hgfs/VideoWorkspace/output/my_style_profile.json"
```

### Auto Pipeline with Personalized Style
Run the full automated pipeline (analyze -> render) using a personalized style profile or a preset.

```bash
# Using a personalized style profile
uv run python -m clipforge render "/mnt/hgfs/VideoWorkspace/your-video.mp4" "/mnt/hgfs/VideoWorkspace/output/your_clip_plan.json" \
    --style-profile "/mnt/hgfs/VideoWorkspace/output/my_style_profile.json"

# Using a CP-interaction preset
uv run python -m clipforge render "/mnt/hgfs/VideoWorkspace/your-video.mp4" "/mnt/hgfs/VideoWorkspace/output/your_clip_plan.json" \
    --preset cp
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

### Development Workflow

1. **Discuss** – Use ChatGPT and Gemini to explore requirements, technical approaches and potential issues.
2. **Challenge** – Compare different recommendations and evaluate engineering trade-offs.
3. **Implement** – Translate agreed technical decisions into actionable tasks for Codex CLI.
4. **Verify** – Run tests, inspect implementation results and investigate failures.
5. **Iterate** – Feed findings back into the AI discussion and refine the implementation.

### Engineering Philosophy

AI generates suggestions and code, but engineering decisions remain under human supervision.

The goal is not simply to generate code faster, but to use multiple AI systems as collaborative engineering tools to build software that is testable, maintainable and practical.

```mermaid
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
```
