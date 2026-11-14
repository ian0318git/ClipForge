import json
import subprocess
from pathlib import Path
from clipforge.core.highlight_extractor import HighlightExtractor
from clipforge.core.subtitle_builder import SubtitleBuilder
from clipforge.core.video_editor import VideoEditor

# 1. Generate Plan
extractor = HighlightExtractor()
plan = extractor.extract_highlights(Path('/mnt/hgfs/VideoWorkspace/output/transcripts/Screenrecorder-2026-11-08-23-58-29-313.json'), num_clips=3)

video = Path("/mnt/hgfs/VideoWorkspace/Screenrecorder-2026-11-08-23-58-29-313.mp4")
output_dir = Path("/mnt/hgfs/VideoWorkspace/output/clips")
output_dir.mkdir(parents=True, exist_ok=True)
tmp_dir = Path("/tmp/clipforge")
tmp_dir.mkdir(parents=True, exist_ok=True)

sub_builder = SubtitleBuilder()
editor = VideoEditor()

# 2. Render
for i, clip in enumerate(plan["clips"]):
    ass_path = tmp_dir / f"sub_{i}.ass"
    sub_builder.generate_ass(clip, f"精華片段 {i+1}", ass_path)
    
    output_path = output_dir / f"real_clip_{i+1}.mp4"
    # Execute FFmpeg manually to be robust
    print(f"Rendering {output_path}...")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(video),
        "-ss", str(clip['start']), "-to", str(clip['end']),
        "-vf", f"ass='{ass_path}'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k", str(output_path)
    ], check=True)
