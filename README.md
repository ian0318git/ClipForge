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
