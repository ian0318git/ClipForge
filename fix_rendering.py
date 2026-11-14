import subprocess
from pathlib import Path

def fix_clip(video_path, start, end, output_name):
    tmp_output = Path(f"/tmp/clipforge/{output_name}")
    final_output = Path(f"/mnt/hgfs/VideoWorkspace/output/clips/{output_name}")
    
    # Render to tmp
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-ss", str(start), "-to", str(end),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k", str(tmp_output)
    ]
    
    subprocess.run(cmd, check=True)
    
    # Verify
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1", str(tmp_output)], capture_output=True, text=True)
    duration = float(probe.stdout.split('=')[-1])
    
    if duration > 10:
        subprocess.run(["cp", str(tmp_output), str(final_output)], check=True)
        print(f"Success: {output_name} ({duration}s)")
    else:
        print(f"Failed: {output_name} (Duration {duration}s)")

# Clips from previous analysis
clips = [
    (1777.39, 1798.39, "clip1.mp4"),
    (1993.14, 2015.14, "clip2.mp4"),
    (2155.88, 2177.88, "clip3.mp4")
]

video = "/mnt/hgfs/VideoWorkspace/Screenrecorder-2026-11-08-23-58-29-313.mp4"
for s, e, n in clips:
    fix_clip(video, s, e, n)
