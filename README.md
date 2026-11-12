# ClipForge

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

Rather than relying on a single AI coding assistant, the project uses multiple AI systems with different perspectives to improve technical decisions and implementation quality.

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
