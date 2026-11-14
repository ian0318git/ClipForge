import json
import logging
from pathlib import Path
from typing import List, Dict, Any
from rapidfuzz import process, fuzz
from clipforge.core.transcriber import Transcriber
from clipforge.core.media_info import get_media_info
from clipforge.core.audio_extractor import extract_audio, cleanup_audio

logger = logging.getLogger(__name__)

class StyleLearner:
    def __init__(self):
        self.transcriber = Transcriber(model_size="base")

    def _get_transcript(self, video_path: Path) -> List[Dict[str, Any]]:
        cache_path = video_path.with_suffix(".json")
        if cache_path.exists():
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        
        audio = extract_audio(video_path, 0, int(get_media_info(video_path).get("duration", 60)))
        transcript = self.transcriber.transcribe(audio)
        cleanup_audio(audio)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(transcript, f, ensure_ascii=False, indent=4)
        return transcript

    def align_segments(self, raw_transcript: List[Dict[str, Any]], shorts_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        logger.info("Aligning shorts with raw video transcript using rapidfuzz...")
        alignments = []
        raw_texts = [s["text"] for s in raw_transcript]
        
        for short in shorts_data:
            short_text_full = " ".join([s["text"] for s in short["transcript"]])
            # 使用 rapidfuzz 進行模糊匹配，找出最相似的對話視窗
            match = process.extractOne(short_text_full, raw_texts, scorer=fuzz.token_sort_ratio)
            
            if match and match[1] > 70: # 閥值設為 70，比之前嚴謹
                matched_idx = match[2]
                alignments.append({
                    "short_name": short["path"].name,
                    "matched_raw_start": raw_transcript[matched_idx]["start"],
                    "matched_raw_end": raw_transcript[matched_idx]["start"] + short["info"]["duration"],
                    "reasoning": {"clip_category": "直播互動", "selection_reason": "根據文字相似度匹配"}
                })
        return alignments

    def learn(self, raw_video_path: Path, shorts_dir: Path, output_dir: Path):
        output_dir.mkdir(parents=True, exist_ok=True)
        raw_transcript = self._get_transcript(raw_video_path)
        shorts_data = [{"path": s, "transcript": self._get_transcript(s), "info": get_media_info(s)} for s in shorts_dir.glob("*.mp4")]
        
        alignments = self.align_segments(raw_transcript, shorts_data)
        
        with open(output_dir / "ground_truth_profile.json", "w", encoding="utf-8") as f:
            json.dump(alignments, f, ensure_ascii=False, indent=4)
        logger.info("Analysis complete.")
