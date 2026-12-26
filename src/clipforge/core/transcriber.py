import json
import logging
from pathlib import Path
from typing import List, Dict, Any
from faster_whisper import WhisperModel

try:
    from opencc import OpenCC
except ImportError:  # optional: without it, text stays as Whisper output it
    OpenCC = None

logger = logging.getLogger(__name__)

class Transcriber:
    def __init__(self, model_size="base"):
        # Adjusted to "base" model for better accuracy/speed balance
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8", cpu_threads=4)
        self.converter = OpenCC("s2twp") if OpenCC else None
        if self.converter is None:
            logger.warning("opencc not installed; skipping simplified->Taiwan conversion")

    def transcribe(self, audio_path: Path, chunk_seconds: int = 600) -> List[Dict[str, Any]]:
        logger.info("Starting transcription...")
        # AudioExtractor always produces 16kHz mono 16-bit WAV. Read it with
        # the stdlib wave module in 10-minute chunks: bounded memory on long
        # videos (the old whole-file soundfile read OOMed), no soundfile
        # dependency, and no reliance on faster-whisper's own file decoder.
        import wave
        import numpy as np

        results = []
        with wave.open(str(audio_path), "rb") as wav:
            rate = wav.getframerate()
            assert wav.getnchannels() == 1 and wav.getsampwidth() == 2, \
                "expected 16kHz mono 16-bit WAV from AudioExtractor"
            offset = 0.0
            while True:
                frames = wav.readframes(rate * chunk_seconds)
                if not frames:
                    break
                audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
                segments, _ = self.model.transcribe(
                    audio,
                    vad_filter=True,
                    beam_size=1,
                    best_of=1,
                    language="zh",
                    task="transcribe",
                )
                for segment in segments:
                    text = self.converter.convert(segment.text) if self.converter else segment.text
                    results.append({
                        "start": round(offset + segment.start, 3),
                        "end": round(offset + segment.end, 3),
                        "text": text.strip(),
                    })
                offset += len(audio) / rate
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
