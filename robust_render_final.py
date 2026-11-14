import subprocess
from pathlib import Path

def render_clip(video_path, start, end, name):
    local_ass = Path(f"/home/ian/{name}.ass")
    local_output = Path(f"/home/ian/output_final/{name}.mp4")
    
    # 建立簡易 ASS 字幕
    with open(local_ass, "w", encoding="utf-8-sig") as f:
        f.write("[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\n")
        f.write("Style: Default,WenQuanYi Zen Hei,60,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,200,1\n")
        f.write("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        f.write(f"Dialogue: 1,0:00:00.00,0:00:20.00,Default,,0,0,0,,精華片段 {name}\n")
    
    # FFmpeg 渲染到本地 (使用本地絕對路徑)
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-ss", str(start), "-to", str(end),
        "-vf", f"subtitles='{local_ass}':fontsdir='/usr/share/fonts/truetype/wqy/'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(local_output)
    ]
    
    print(f"Rendering {name}...")
    subprocess.run(cmd, check=True)
    
    # 驗證
    probe = subprocess.run(["ffprobe", "-v", "error", str(local_output)], capture_output=True)
    if probe.returncode == 0:
        print(f"Success: {local_output}")
    else:
        print(f"Failed: {local_output}")

video = "/mnt/hgfs/VideoWorkspace/Screenrecorder-2026-11-08-23-58-29-313.mp4"
clips = [
    (1777.39, 1798.39, "clip1"),
    (1993.14, 2015.14, "clip2"),
    (2155.88, 2177.88, "clip3")
]

for s, e, n in clips:
    render_clip(video, s, e, n)
