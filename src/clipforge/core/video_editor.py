import subprocess
import logging
import tempfile
from pathlib import Path
from typing import List, Dict, Any, Optional
import shutil

logger = logging.getLogger(__name__)

class VideoEditor:
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def render_clip(self, video_path: Path, segments: List[Dict[str, Any]], subtitle_path: Optional[Path], output_path: Path, burn_subtitles: bool = False):
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        clip = segments[0]
        
        # Build command
        cmd = [self.ffmpeg_path, "-y"]
        cmd.extend(["-ss", str(clip['start']), "-to", str(clip['end'])])
        cmd.extend(["-i", str(video_path)])
        
        if burn_subtitles and subtitle_path and subtitle_path.exists():
            temp_ass = Path(tempfile.gettempdir()) / "burn_subtitles.ass"
            shutil.copy(subtitle_path, temp_ass)
            
            escaped_ass = str(temp_ass).replace(":", "\:").replace("\", "/")
            cmd.extend(["-vf", f"ass={escaped_ass}"])
            
        cmd.extend([
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            str(output_path)
        ])
        
        logger.info(f"Rendering {output_path.name}...")
        subprocess.run(cmd, check=True, capture_output=True)
        logger.info(f"Render complete: {output_path}")

