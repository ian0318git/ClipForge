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

... (rest of the English content) ...

```mermaid
flowchart TD
    A["Human Developer<br/>需求與目標定義"] --> B["ChatGPT<br/>架構分析與技術方案"]
    A --> C["Gemini<br/>獨立分析與方案挑戰"]

    B <--> C

    B --> D["整合技術方案與開發任務"]
    C --> D

    D --> E["Codex CLI<br/>程式實作與修改"]
    E --> F["自動化測試與執行驗證"]
    F --> G{"是否符合預期？"}

    G -- "No" --> H["回饋問題與分析結果"]
    H --> B
    H --> C

    G -- "Yes" --> I["Human Review<br/>人工驗收與版本確認"]
    I --> J["ClipForge Release"]
```
