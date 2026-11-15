# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI 驅動的影片高光偵測與自動剪輯引擎。

## 使用方式

### 分析影片
```bash
uv run python -m clipforge info "/mnt/hgfs/VideoWorkspace/your-video.mp4"
```

### 渲染影片 (穩定流程)
ClipForge 會產出高品質的純淨短片與同步的 SRT 逐字稿。

```bash
uv run python -m clipforge render "video.mp4" "plan.json"
```

**重要說明：** 由於虛擬機資源限制，為確保系統穩定性，目前的版本預設產出「不含字幕」的純淨影片。建議將產出的影片與 SRT 檔案匯入 Windows 端的剪輯軟體（如：剪映、CapCut、Premiere）進行最後的字幕與花字渲染。

## AI 協作開發模式
本專案是由人類開發者主導，協同 ChatGPT、Google Gemini 與 Codex CLI 三個 AI 工具完成的協作工程專案。

\`\`\`mermaid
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
\`\`\`
