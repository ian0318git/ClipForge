import json
import logging
import soundfile as sf
import numpy as np
from pathlib import Path
from typing import List, Dict, Any
from faster_whisper import WhisperModel
from opencc import OpenCC

logger = logging.getLogger(__name__)

class Transcriber:
    def __init__(self, model_size="base"):
        # Adjusted to "base" model for better accuracy/speed balance
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8", cpu_threads=4)
        self.converter = OpenCC("s2twp")

    def transcribe(self, audio_path: Path) -> List[Dict[str, Any]]:
        logger.info("Starting transcription...")
        audio_data, _ = sf.read(str(audio_path), dtype="float32")
        
        # Added beam_size=1 and best_of=1 for faster CPU inference
        segments, _ = self.model.transcribe(
            audio_data,
            vad_filter=True,
            beam_size=1, 
            best_of=1, 
            # Other common parameters for Mandarin:
            language="zh", 
            task="transcribe"
        )
        
        results = []
        for segment in segments:
            text = self.converter.convert(segment.text)
            results.append({
                "start": segment.start,
                "end": segment.end,
                "text": text.strip()
            })
        return results

    def save_srt(self, results: List[Dict[str, Any]], output_path: Path):
        with open(output_path, "w", encoding="utf-8") as f:
            for i, seg in enumerate(results, 1):
                f.write(f"{i}\n")
                f.write(f"{self._format_ts(seg["start"])} --> {self._format_ts(seg["end"])}\n")
                f.write(f"{seg["text"]}\n\n")

    def save_json(self, results: List[Dict[str, Any]], output_path: Path):
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)

    def _format_ts(self, seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{hours:02}:{minutes:02}:{secs:02},{ms:03}"
