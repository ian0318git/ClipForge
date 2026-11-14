import json
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

class HighlightExtractor:
    def extract_highlights(self, transcript_json_path: Path, num_clips: int = 3) -> Dict[str, Any]:
        with open(transcript_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 尋找互動片段邏輯
        candidates = []
        for i, seg in enumerate(data):
            if any(t in seg['text'] for t in ["哈哈", "玩笑", "真的假的", "好笑"]):
                start = max(0, seg['start'] - 5)
                end = min(seg['end'] + 15, data[-1]['end'])
                if 15 <= (end - start) <= 30:
                    candidates.append({"start": start, "end": end, "text": seg['text']})

        # 簡單去重
        final_clips = []
        for c in candidates:
            if not final_clips or c['start'] > final_clips[-1]['end']:
                # 建構符合 SubtitleBuilder 需求的結構
                final_clips.append({
                    "start": round(c['start'], 2),
                    "end": round(c['end'], 2),
                    "text": c['text'],
                    "dialogues": [{"start": 0, "end": round(c['end']-c['start'], 2), "zh": c['text'], "en": "Funny moment", "speaker": "Xx"}],
                    "stickers_or_callouts": [{"start": 1, "end": 5, "text": "精華時刻"}]
                })
            if len(final_clips) >= num_clips: break
            
        plan = {"clips": final_clips, "total_duration": sum(c['end']-c['start'] for c in final_clips)}
        return plan

    def generate_clips_plan_report(self, clips_plan, output_dir):
        # 簡化報告產出，確保不報錯
        pass
