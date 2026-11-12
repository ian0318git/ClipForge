# ClipForge

[English](README.md) | [繁體中文](README_zh.md)

AI 驅動的影片高光偵測與自動剪輯引擎。

## 第一階段使用說明

分析影片檔案：

```bash
uv run python -m clipforge info "/mnt/hgfs/VideoWorkspace/your-video.mp4"
```

報告將產生於 `/mnt/hgfs/VideoWorkspace/output/`。

## 開發

- 使用 `uv` 管理依賴。
- 執行測試: `uv run pytest`

## AI 協作開發模式

ClipForge 是透過人類開發者監督，協同三個 AI 工具完成的協作工程專案。

### AI 開發團隊

| 參與者 | 職責 |
|---|---|
| 人類開發者 | 專案方向、需求、架構決策與最終審查 |
| ChatGPT | 技術分析、架構設計與問題解決 |
| Google Gemini | 獨立分析、替代方案評估與交叉審查 |
| Codex CLI | 程式碼實作、除錯、測試與重構 |

### 工程哲學

AI 生成建議與程式碼，但工程決策始終由人類監督。目標不僅是加速編碼，而是將 AI 作為協作工具，構建可測試、易維護且實用的軟體。

```mermaid
flowchart TD
    A["人類開發者<br/>需求與目標定義"] --> B["ChatGPT<br/>架構分析與技術方案"]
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

    G -- "Yes" --> I["人類驗收與版本確認"]
    I --> J["ClipForge Release"]
```
