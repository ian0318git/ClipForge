import subprocess
import logging
import tempfile
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

class AudioExtractor:
    def __init__(self, tmp_dir: str = None):
        if tmp_dir:
            self.tmp_dir = Path(tmp_dir)
        else:
            self.tmp_dir = Path(tempfile.gettempdir()) / "clipforge"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self.last_output = None

    def extract_audio(self, video_path: Path, start_sec: Optional[float] = None, duration_sec: Optional[float] = None) -> Path:
        output_path = self.tmp_dir / f"{video_path.stem}_temp.wav"
        
        cmd = ["ffmpeg", "-y"]
        if start_sec is not None:
            cmd.extend(["-ss", str(start_sec)])
        if duration_sec is not None:
            cmd.extend(["-t", str(duration_sec)])
            
        cmd.extend([
            "-i", str(video_path), "-ac", "1", "-ar", "16000",
            "-vn", "-acodec", "pcm_s16le", str(output_path)
        ])
        
        logger.info(f"Extracting audio to {output_path}...")
        subprocess.run(cmd, capture_output=True, check=True)
        self.last_output = output_path
        return output_path

    def cleanup_temp_files(self):
        if self.last_output and self.last_output.exists():
            self.last_output.unlink()

# Wrapper functions for backward compatibility
def extract_audio(video_path: Path, start_sec: float, duration_sec: float) -> Path:
    extractor = AudioExtractor()
    return extractor.extract_audio(video_path, start_sec, duration_sec)

def cleanup_audio(audio_path: Path):
    if audio_path.exists():
        audio_path.unlink()
