import json
import logging
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class HighlightExtractor:
    def __init__(self):
        pass

    def _segment_by_punctuations(self, transcript_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        semantic_chunks = []
        current_chunk_texts = []
        current_chunk_start = None

        for seg in transcript_segments:
            text = seg["text"]
            if current_chunk_start is None:
                current_chunk_start = seg["start"]
            current_chunk_texts.append(text)
            if re.search(r'[。？！!]$', text):
                chunk_text = "".join(current_chunk_texts).strip()
                chunk_end = seg["end"]
                if chunk_text:
                    semantic_chunks.append({
                        "start": current_chunk_start,
                        "end": chunk_end,
                        "text": chunk_text
                    })
                current_chunk_texts = []
                current_chunk_start = None
        
        if current_chunk_texts and current_chunk_start is not None:
            chunk_text = "".join(current_chunk_texts).strip()
            chunk_end = transcript_segments[-1]["end"] if transcript_segments else current_chunk_start
            if chunk_text:
                semantic_chunks.append({
                    "start": current_chunk_start,
                    "end": chunk_end,
                    "text": chunk_text
                })
        return semantic_chunks

    def _heuristic_score(self, chunk: Dict[str, Any]) -> float:
        score = 0.0
        text = chunk["text"]
        keywords = ["歡迎", "重要", "提醒", "精彩", "謝謝", "大家", "激動", "見面"]
        for kw in keywords:
            if kw in text:
                score += 0.5
        if '？' in text or '?' in text:
            score += 1.0
        if 10 < len(text) < 50:
            score += 0.2
        duration = chunk["end"] - chunk["start"]
        if duration > 0 and len(text) / duration > 5:
            score += 0.3
        return score

    def extract_highlights(self, transcript_json_path: Path, mode: str = "B", num_clips: int = 3) -> Dict[str, Any]:
        with open(transcript_json_path, "r", encoding="utf-8") as f:
            transcript_segments = json.load(f)
        semantic_chunks = self._segment_by_punctuations(transcript_segments)
        
        clips_plan = {
            "title": f"短片企劃 - {transcript_json_path.stem}",
            "description": "自動生成的短片剪輯企劃書",
            "total_duration": 0.0,
            "clips": []
        }

        if mode == "A":
            clips_plan["clips"] = [{"id": i, "start": chunk["start"], "end": chunk["end"], "text": chunk["text"]} for i, chunk in enumerate(semantic_chunks)]
        elif mode == "B":
            scored_chunks = []
            for chunk in semantic_chunks:
                score = self._heuristic_score(chunk)
                scored_chunks.append({"score": score, **chunk})
            scored_chunks.sort(key=lambda x: x["score"], reverse=True)
            
            selected_clips = []
            current_total_duration = 0.0
            for chunk in scored_chunks:
                clip_duration = chunk["end"] - chunk["start"]
                if current_total_duration + clip_duration <= 60:
                    selected_clips.append(chunk)
                    current_total_duration += clip_duration
                if len(selected_clips) >= num_clips:
                    break
            
            clips_plan["clips"] = [{
                "id": i,
                "start": clip["start"],
                "end": clip["end"],
                "text": clip["text"],
                "reason": f"高分段落 (Score: {clip['score']:.2f})"
            } for i, clip in enumerate(selected_clips)]
            clips_plan["total_duration"] = sum(c["end"] - c["start"] for c in clips_plan["clips"])

        return clips_plan
    
    def generate_clips_plan_report(self, clips_plan: Dict[str, Any], output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"clips_plan_{timestamp}.md"
        report_path = output_dir / report_filename

        content = f"# 短片切片企劃書\n總時長: {clips_plan['total_duration']:.2f} 秒\n\n"
        for i, clip in enumerate(clips_plan["clips"]):
            content += f"### 片段 {i+1}\n- **時間:** {clip['start']:.2f} - {clip['end']:.2f}\n- **內容:** {clip['text']}\n- **理由:** {clip.get('reason', 'N/A')}\n\n"
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(content)
        return report_path
