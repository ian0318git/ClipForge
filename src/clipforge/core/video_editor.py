import subprocess
import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class VideoEditor:
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def render_clip(self, video_path: Path, segments: List[Dict[str, Any]], subtitle_path: Path, output_path: Path):
        local_tmp_dir = Path("./tmp_render")
        local_tmp_dir.mkdir(parents=True, exist_ok=True)
        final_local_path = Path("./output/final") / output_path.name
        
        clip = segments[0]
        
        # Combined cutting and rendering to avoid -c copy issues
        sub_path_str = str(subtitle_path).replace("'", r"'\''")
        
        # Use re-encoding directly to ensure robustness
        render_cmd = [
            self.ffmpeg_path, "-y", 
            "-ss", str(clip['start']), 
            "-to", str(clip['end']),
            "-i", str(video_path),
            "-vf", f"subtitles='{sub_path_str}'",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            str(final_local_path)
        ]
        
        logger.info(f"Rendering {output_path.name} directly...")
        subprocess.run(render_cmd, check=True, capture_output=True)
        
        import shutil
        try:
            shutil.copy(final_local_path, output_path)
            logger.info(f"Render complete and synced: {output_path}")
        except Exception as e:
            logger.warning(f"Rendered locally at {final_local_path}, but sync failed: {e}")
