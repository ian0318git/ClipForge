import subprocess
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

def extract_audio(video_path: Path, start_sec: int, duration_sec: int) -> Path:
    tmp_dir = Path("/tmp/clipforge")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    output_path = tmp_dir / "temp_audio.wav"
    
    cmd = [
        "ffmpeg", "-y", "-ss", str(start_sec), "-t", str(duration_sec),
        "-i", str(video_path), "-ac", "1", "-ar", "16000",
        "-vn", "-acodec", "pcm_s16le", str(output_path)
    ]
    
    logger.info(f"Extracting audio to {output_path}...")
    subprocess.run(cmd, capture_output=True, check=True)
    return output_path

def cleanup_audio(audio_path: Path):
    if audio_path.exists():
        audio_path.unlink()
