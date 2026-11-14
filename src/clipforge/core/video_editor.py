import subprocess
import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class VideoEditor:
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def render_clip(self, video_path: Path, segments: List[Dict[str, Any]], subtitle_path: Path, output_path: Path):
        # 建立本地暫存目錄 (避免寫入共享資料夾導致損壞)
        local_tmp_dir = Path("/home/ian/tmp_render")
        local_tmp_dir.mkdir(parents=True, exist_ok=True)
        
        # 確保目標檔案路徑指向本地 (最後再視情況複製)
        # 這裡我們直接輸出到 /home/ian/output_final/ (先前已建立)
        final_local_path = Path("/home/ian/output_final") / output_path.name
        
        # 1. 步驟一：極速切片 (無濾鏡，確保檔案頭部完整)
        # 這裡簡化為只處理第一個片段 (ClipForge 目前的 JSON 結構)
        clip = segments[0]
        temp_cut = local_tmp_dir / "temp_cut.mp4"
        
        cut_cmd = [
            self.ffmpeg_path, "-y", "-i", str(video_path),
            "-ss", str(clip['start']), "-to", str(clip['end']),
            "-c", "copy", str(temp_cut)
        ]
        logger.info(f"Step 1: Cutting clip locally...")
        subprocess.run(cut_cmd, check=True, capture_output=True)

        # 2. 步驟二：輕量渲染字幕與轉碼
        sub_path_str = str(subtitle_path).replace("'", r"'\''")
        
        render_cmd = [
            self.ffmpeg_path, "-y", "-i", str(temp_cut),
            "-vf", f"subtitles='{sub_path_str}'",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            str(final_local_path)
        ]
        logger.info(f"Step 2: Rendering with subtitles...")
        subprocess.run(render_cmd, check=True, capture_output=True)
        
        # 3. 清理暫存並複製至共享目錄
        if temp_cut.exists(): temp_cut.unlink()
        
        # 複製回共享目錄 (若目標依然失敗，至少本地已有可用檔案)
        import shutil
        try:
            shutil.copy(final_local_path, output_path)
            logger.info(f"Render complete and synced: {output_path}")
        except Exception as e:
            logger.warning(f"Rendered locally at {final_local_path}, but sync to shared folder failed: {e}")

