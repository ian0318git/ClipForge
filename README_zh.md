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

## 使用的技術

ClipForge 運用一系列強大的工具和函式庫：

### 核心影音處理
*   **FFmpeg / FFprobe**: 核心工具，用於音軌提取、影片裁切、拼接、縮放 (1080x1920 直式輸出)、背景模糊、音量標準化 (loudnorm) 以及燒錄 ASS 字幕與大字卡。

### AI 語音與音訊處理
*   **faster-whisper**: 高效能語音轉文字函式庫 (base 模型, int8 量化)。
*   **OpenCC**: 簡轉繁體中文轉換。
*   **Librosa**: 音樂與音訊分析，用於演唱會模式的能量包絡線與高潮區段定位。

## CLI 使用方式

### 個人化風格學習
透過對比原始長片與您手動剪輯好的短片資料夾，自動歸納您的剪輯風格。

```bash
uv run python -m clipforge learn \
    --raw "/mnt/hgfs/VideoWorkspace/long-video.mp4" \
    --shorts-dir "/mnt/hgfs/VideoWorkspace/my-shorts/" \
    --output "style_profile.json"
```

### 應用風格渲染
使用學習到的風格設定檔或預設的「雙人直播切片模式 (CP Mode)」進行渲染。

```bash
# 使用風格設定檔
uv run python -m clipforge render "video.mp4" "plan.json" --style-profile "style_profile.json"

# 使用雙人直播切片預設模式
uv run python -m clipforge render "video.mp4" "plan.json" --preset cp
```

## AI 協作開發模式

ClipForge 是透過人類開發者監督，協同三個 AI 工具完成的協作工程專案。

### AI 開發團隊

| 參與者 | 職責 |
|---|---|
| 人類開發者 | 專案方向、需求、架構決策與最終審查 |
| ChatGPT | 技術分析、架構設計與問題解決 |
| Google Gemini | 獨立分析、替代方案評估與交叉審查 |
| Codex CLI | 程式碼實作、除錯、測試與重構 |

\`\`\`mermaid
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
\`\`\`
