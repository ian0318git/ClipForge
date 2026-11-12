from pathlib import Path
from datetime import datetime
from typing import Dict, Any

def generate_markdown_report(info: Dict[str, Any], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # Clean filename
    safe_name = "".join(c for c in info['filename'] if c.isalnum() or c in (' ', '.', '_')).rstrip()
    report_path = output_dir / f"report_{safe_name}_{timestamp}.md"
    
    content = f"""# 影片分析報告 - {info['filename']}
分析時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

- **檔案名稱:** {info['filename']}
- **檔案大小:** {info['size_bytes'] / (1024*1024):.2f} MB
- **影片長度:** {info['duration']:.2f} 秒
- **Video Codec:** {info['video_codec']}
- **解析度:** {info['resolution']}
- **Frame Rate:** {info['frame_rate']}
- **Audio Codec:** {info['audio_codec']}
- **Audio Channels:** {info['audio_channels']}
- **Bitrate:** {info['bitrate']} bps
"""
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)
        
    return report_path
