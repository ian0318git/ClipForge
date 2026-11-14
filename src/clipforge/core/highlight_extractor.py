import json
import re
from pathlib import Path
from typing import List, Dict, Any

class HighlightExtractor:
    def extract_highlights(self, transcript_json_path: Path, num_clips: int = 3) -> Dict[str, Any]:
        with open(transcript_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        categorized_clips = []
        for seg in data:
            # 實作多維度分類邏輯
            category = "一般互動"
            if any(w in seg['text'] for w in ["哈哈", "笑死", "好笑"]):
                category = "情緒峰值與笑聲"
            elif any(w in seg['text'] for w in ["甜", "可愛", "見面"]):
                category = "高甜與曖昧張力"
            elif any(w in seg['text'] for w in ["整蠱", "反差", "做壞事"]):
                category = "打鬧整蠱與反差萌"
                
            categorized_clips.append({
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"],
                "category": category,
                "reason": f"自動分類為 {category}"
            })
            
        return {"clips": categorized_clips[:num_clips], "total_duration": sum(c['end']-c['start'] for c in categorized_clips[:num_clips])}
