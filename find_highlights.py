import json
from pathlib import Path

def find_better_highlights(json_path, num_clips=5):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    triggers = ["哈哈", "玩笑", "好笑", "虧", "吐槽", "真的假的", "你怎麼知道"]
    candidates = []
    
    # Simple sliding window/context expansion
    for i, seg in enumerate(data):
        if any(t in seg['text'] for t in triggers):
            # Context: 5 seconds before, 15 seconds after
            start = max(0, seg['start'] - 5)
            end = min(seg['end'] + 15, data[-1]['end'])
            
            # Filter for 15-30s
            duration = end - start
            if 15 <= duration <= 35:
                candidates.append({
                    "start": round(start, 2),
                    "end": round(end, 2),
                    "text": f"精華互動片段: {seg['text']}"
                })
    
    # Simple de-duplication (if overlaps too much)
    final_clips = []
    for c in candidates:
        if not final_clips or c['start'] > final_clips[-1]['end']:
            final_clips.append(c)
        if len(final_clips) >= num_clips:
            break
            
    plan = {"clips": final_clips, "total_duration": sum(c['end']-c['start'] for c in final_clips)}
    with open('new_plan.json', 'w', encoding='utf-8') as f:
        json.dump(plan, f, ensure_ascii=False, indent=4)
    print(json.dumps(plan, ensure_ascii=False, indent=4))

find_better_highlights('/mnt/hgfs/VideoWorkspace/output/transcripts/Screenrecorder-2026-11-08-23-58-29-313.json')
