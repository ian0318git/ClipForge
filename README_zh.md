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

ClipForge 運用一系列強大的工具和函式庫，實現其 AI 驅動的影片剪輯功能：

### 核心影音處理
*   **FFmpeg / FFprobe**: 核心工具，用於音軌提取、影片裁切、拼接、縮放 (1080x1920 直式輸出)、背景模糊、音量標準化 (loudnorm) 以及燒錄 ASS 字幕與大字卡。

### AI 語音與音訊處理
*   **faster-whisper**: 高效能語音轉文字函式庫，專為 CPU 推理優化，使用 `base` 模型與 `int8` 量化。
*   **OpenCC (Open Chinese Convert)**: 用於將 `faster-whisper` 產生的簡體中文逐字稿轉換為繁體中文。
*   **Librosa**: 音樂與音訊分析函式庫，在演唱會模式中用於 RMS 能量包絡線、節拍強度計算及高能量區段識別。
*   **soundfile**: 提供穩健的音訊檔案 I/O，用於 `faster-whisper` 和 `librosa` 處理前的 WAV 檔案讀取。

### 開發與管理
*   **Python 3.12**: 主要程式語言。
*   **uv**: 快速的 Python 套件管理器與虛擬環境工具。
*   **Git / GitHub**: 版本控制與協作開發。
*   **pytest**: 單元測試框架。
*   **pathlib**: Python 標準函式庫，提供物件導向的檔案路徑操作。
*   **subprocess**: Python 標準函式庫，用於安全地執行 FFmpeg 等外部命令。
*   **JSON**: 用於結構化資料儲存 (逐字稿、剪輯計畫)。
*   **Markdown**: 用於生成報告與文件。
*   **ASS (Advanced SubStation Alpha)**: 一種進階字幕格式，用於自定義樣式的字幕與大字卡。

## CLI 使用方式

### 個人化風格學習
透過對比原始長片與您手動剪輯好的短片資料夾，自動歸納您的剪輯風格。

```bash
uv run python -m clipforge learn \
    --raw "/mnt/hgfs/VideoWorkspace/your-long-video.mp4" \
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
