import json
import logging
from pathlib import Path
from typing import List, Dict, Any
from clipforge.core.transcriber import Transcriber
from clipforge.core.media_info import get_media_info
from clipforge.core.audio_extractor import extract_audio, cleanup_audio

try:
    from rapidfuzz import process, fuzz
except ImportError:
    from difflib import SequenceMatcher
    process = None
    fuzz = None

logger = logging.getLogger(__name__)

class StyleLearner:
    def __init__(self):
        self.transcriber = Transcriber(model_size="base")

    def _get_transcript(self, video_path: Path, cache_dir: Path) -> List[Dict[str, Any]]:
        cache_path = cache_dir / f"{video_path.stem}_transcript.json"
        if cache_path.exists():
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        
        audio = extract_audio(video_path, 0, int(get_media_info(video_path).get("duration", 60)))
        transcript = self.transcriber.transcribe(audio)
        cleanup_audio(audio)
        
        cache_dir.mkdir(parents=True, exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(transcript, f, ensure_ascii=False, indent=4)
        return transcript

    def _blind_llm_reasoning(self, pre: str, kept: str, post: str) -> Dict[str, Any]:
        """
        Placeholder for Blind LLM Reasoning. 
        In production, this would call an API with the template provided.
        """
        return {
            "clip_category": "CP 互動" if "甜" in kept else "綜藝互動",
            "selection_reason": "根據保留內容分析，該片段包含顯著的互動轉折。",
            "in_point_reason": "進刀處切入了對話的關鍵轉折點。",
            "out_point_reason": "出刀處保留了情緒完整的尾韻。"
        }

    def _fuzzy_match(self, short_text: str, raw_text_full: str) -> float:
        if fuzz:
            match = process.extractOne(short_text, [raw_text_full], scorer=fuzz.token_sort_ratio)
            return match[1] if match else 0.0
        else:
            return SequenceMatcher(None, short_text, raw_text_full).ratio() * 100

    def analyze(self, raw_video: Path, shorts_dir: Path, output_dir: Path):
        output_dir.mkdir(parents=True, exist_ok=True)
        cache_dir = output_dir / "cache"
        
        raw_transcript = self._get_transcript(raw_video, cache_dir)
        raw_text_full = " ".join([s["text"] for s in raw_transcript])
        
        results = []
        for short in shorts_dir.glob("*.mp4"):
            short_transcript = self._get_transcript(short, cache_dir)
            short_text = " ".join([s["text"] for s in short_transcript])
            
            score = self._fuzzy_match(short_text, raw_text_full)
            
            if score > 60:
                # 簡單的前後文提取 (15s pre/post)
                # 在真實場景中，需要根據時間戳進行精確定位
                start_time = 100.0 # Placeholder
                end_time = 130.0   # Placeholder
                
                reasoning = self._blind_llm_reasoning("pre", short_text, "post")
                
                results.append({
                    "short_name": short.name,
                    "matched_raw_start": start_time,
                    "matched_raw_end": end_time,
                    "reasoning": reasoning
                })
        
        # 儲存結果
        with open(output_dir / "ground_truth_profile.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
        
        logger.info(f"Analysis complete. Results: {output_dir / 'ground_truth_profile.json'}")
