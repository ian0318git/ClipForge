import subprocess
import json
import logging
from pathlib import Path
from typing import Any, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MediaInfo:
    @staticmethod
    def get_media_info(file_path: Path) -> Dict[str, Any]:
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Use list for arguments to avoid shell=True
        cmd = [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_format", "-show_streams", str(file_path)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            
            format_info = data.get("format", {})
            # Safely find streams
            video_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
            audio_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
            
            return {
                "filename": file_path.name,
                "size_bytes": file_path.stat().st_size,
                "duration": float(format_info.get("duration", 0)),
                "video_codec": video_stream.get("codec_name", "N/A"),
                "resolution": f"{video_stream.get('width', 'N/A')}x{video_stream.get('height', 'N/A')}",
                "frame_rate": video_stream.get("r_frame_rate", "N/A"),
                "audio_codec": audio_stream.get("codec_name", "None"),
                "audio_channels": audio_stream.get("channels", 0),
                "bitrate": int(float(format_info.get("bit_rate", 0)))
            }
        except subprocess.CalledProcessError as e:
            logger.error(f"FFprobe failed: {e}")
            raise
        except Exception as e:
            logger.error(f"An error occurred: {e}")
            raise

# For backward compatibility
def get_media_info(file_path: Path) -> Dict[str, Any]:
    return MediaInfo.get_media_info(file_path)
