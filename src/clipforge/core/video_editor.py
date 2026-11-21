import subprocess
import logging
from pathlib import Path
from typing import List, Dict, Any
import shutil

logger = logging.getLogger(__name__)

class VideoEditor:
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path
        # Use external workspace for heavy temporary files
        self.workspace_dir = Path("/mnt/hgfs/VideoWorkspace/tmp_render")

    def render_clip(self, video_path: Path, segments: List[Dict[str, Any]], subtitle_path: Path, output_path: Path):
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        final_local_path = self.workspace_dir / output_path.name
        
        clip = segments[0]
        
        # Re-encoding without subtitle burning
        render_cmd = [
            self.ffmpeg_path, "-y", 
            "-ss", str(clip['start']), 
            "-to", str(clip['end']),
            "-i", str(video_path),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            str(final_local_path)
        ]
        
        logger.info(f"Rendering {output_path.name} without subtitles...")
        subprocess.run(render_cmd, check=True, capture_output=True)
        
        try:
            shutil.copy(final_local_path, output_path)
            logger.info(f"Render complete: {output_path}")
            # Clean up after successful copy
            final_local_path.unlink()
        except Exception as e:
            logger.warning(f"Rendered at {final_local_path}, but copy failed: {e}")
