import json
import subprocess
from pathlib import Path

# 定義影片與計畫路徑
video_path = "/mnt/hgfs/VideoWorkspace/Screenrecorder-2026-11-08-23-58-29-313.mp4"
plan_path = "/mnt/hgfs/VideoWorkspace/output/real_plan_Screenrecorder-2026-11-08-23-58-29-313.json"
output_dir = Path("/home/ian/output_clips")
output_dir.mkdir(parents=True, exist_ok=True)
tmp_dir = Path("/tmp/clipforge_render")
tmp_dir.mkdir(parents=True, exist_ok=True)

with open(plan_path, 'r', encoding='utf-8') as f:
    plan = json.load(f)

for i, clip in enumerate(plan["clips"]):
    output_name = f"final_clip_{i+1}.mp4"
    local_path = output_dir / output_name
    ass_path = tmp_dir / f"clip_{i+1}.ass"
    
    # 建立正確編碼的 ASS 字幕檔
    with open(ass_path, "w", encoding="utf-8-sig") as f:
        f.write("[Script Info]\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\n")
        f.write("Style: Default,WenQuanYi Zen Hei,60,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,1,2,80,80,200,1\n")
        f.write("[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        f.write(f"Dialogue: 1,0:00:00.00,0:00:20.00,Default,,0,0,0,,{clip['text']}\n")
    
    # 渲染至本地目錄 (避開共享目錄的鎖定問題)
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-ss", str(clip['start']), "-to", str(clip['end']),
        "-vf", f"subtitles='{ass_path}':fontsdir='/usr/share/fonts/truetype/wqy/'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(local_path)
    ]
    
    print(f"Rendering {output_name}...")
    subprocess.run(cmd, check=True)
    
    # 驗證檔案
    probe = subprocess.run(["ffprobe", "-v", "error", str(local_path)], capture_output=True)
    if probe.returncode == 0:
        print(f"Verified: {output_name}")
    else:
        print(f"Error: {output_name} is corrupted!")

