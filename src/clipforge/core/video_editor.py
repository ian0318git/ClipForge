import subprocess
import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class VideoEditor:
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def render_clip(self, video_path: Path, segments: List[Dict[str, Any]], subtitle_path: Path, output_path: Path):
        tmp_dir = Path("/tmp/clipforge")
        tmp_dir.mkdir(parents=True, exist_ok=True)
        
        # Build complex filter
        filter_complex = ""
        concat_input = ""
        for i, seg in enumerate(segments):
            s, e = seg["start"], seg["end"]
            filter_complex += f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}]; "
            filter_complex += f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}]; "
            concat_input += f"[v{i}][a{i}]"
        
        filter_complex += f"{concat_input}concat=n={len(segments)}:v=1:a=1[v_raw][a_raw]; "
        filter_complex += "[v_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[v_scaled]; "
        
        # Subtitles and audio
        sub_path_str = str(subtitle_path).replace("'", r"'\''")
        filter_complex += f"[v_scaled]ass='{sub_path_str}'[outv]; "
        filter_complex += "[a_raw]loudnorm[outa]"

        cmd = [
            self.ffmpeg_path, "-y",
            "-i", str(video_path),
            "-filter_complex", filter_complex,
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
            "-c:a", "aac", "-b:a", "128k",
            "-threads", "4",
            str(output_path)
        ]

        logger.info(f"Command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            logger.error(f"FFmpeg stdout: {result.stdout}")
            logger.error(f"FFmpeg stderr: {result.stderr}")
            raise RuntimeError(f"FFmpeg failed with return code {result.returncode}")
        
        logger.info(f"Render complete: {output_path}")
