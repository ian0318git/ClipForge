import json
import logging
from pathlib import Path
from typing import List, Dict, Any
from difflib import SequenceMatcher
from clipforge.core.transcriber import Transcriber
from clipforge.core.media_info import get_media_info
from clipforge.core.audio_extractor import extract_audio, cleanup_audio

logger = logging.getLogger(__name__)

class StyleLearner:
    def __init__(self):
        self.transcriber = Transcriber(model_size="base")

    def scan_shorts(self, shorts_dir: Path) -> List[Dict[str, Any]]:
        logger.info(f"Scanning shorts in {shorts_dir}...")
        shorts_data = []
        for video_path in shorts_dir.glob("*.mp4"):
            try:
                info = get_media_info(video_path)
                # 修正：先提取音訊再轉錄
                audio_path = extract_audio(video_path, 0, int(info.get("duration", 60)))
                transcript = self.transcriber.transcribe(audio_path)
                cleanup_audio(audio_path)
                
                shorts_data.append({
                    "path": video_path,
                    "info": info,
                    "transcript": transcript,
                    "combined_text": "".join([s["text"] for s in transcript])
                })
            except Exception as e:
                logger.error(f"Failed to scan {video_path}: {e}")
        return shorts_data

    def align_segments(self, raw_transcript: List[Dict[str, Any]], shorts_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        logger.info("Aligning shorts with raw video transcript...")
        alignments = []
        raw_text_full = "".join([s["text"] for s in raw_transcript])
        
        for short in shorts_data:
            short_text = short["combined_text"]
            s = SequenceMatcher(None, raw_text_full, short_text)
            match = s.find_longest_match(0, len(raw_text_full), 0, len(short_text))
            
            if match.size > 10:
                text_progress = match.a / len(raw_text_full)
                estimated_start = raw_transcript[int(text_progress * len(raw_transcript))]["start"]
                estimated_end = estimated_start + short["info"]["duration"]
                
                alignments.append({
                    "short_name": short["path"].name,
                    "raw_start": estimated_start,
                    "raw_end": estimated_end,
                    "short_duration": short["info"]["duration"]
                })
        return alignments

    def summarize_style(self, alignments: List[Dict[str, Any]]) -> Dict[str, Any]:
        logger.info("Summarizing personalized style (Mocked)...")
        avg_duration = sum(a["short_duration"] for a in alignments) / len(alignments) if alignments else 30
        style_rules = f"- 偏好時長分佈：傾向選擇 {int(avg_duration - 5)}-{int(avg_duration + 5)} 秒的片段。\n- 進刀點習慣：對話開始前 0.5 秒切入。\n- 出刀點習慣：語句結束後 0.8 秒切出。"
        return {"personalized_style_rules": style_rules}

    def learn(self, raw_video_path: Path, shorts_dir: Path, output_profile: Path):
        # 修正：先提取音訊再轉錄
        logger.info(f"Transcribing raw video: {raw_video_path.name}")
        raw_audio_path = extract_audio(raw_video_path, 0, int(get_media_info(raw_video_path).get("duration", 300)))
        raw_transcript = self.transcriber.transcribe(raw_audio_path)
        cleanup_audio(raw_audio_path)
        
        shorts_data = self.scan_shorts(shorts_dir)
        alignments = self.align_segments(raw_transcript, shorts_data)
        style_profile = self.summarize_style(alignments)
        
        with open(output_profile, "w", encoding="utf-8") as f:
            json.dump(style_profile, f, ensure_ascii=False, indent=4)
        logger.info(f"Style profile saved to {output_profile}")
