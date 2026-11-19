import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SubtitleBuilder:
    def __init__(self, font_name: str = "WenQuanYi Zen Hei"):
        self.font_name = font_name

    def generate_ass_from_dialogues(self, dialogues: List[Dict[str, Any]], output_path: Path):
        """
        Simple ASS generator for speech transcription.
        """
        ass_content = [
            "[Script Info]",
            "ScriptType: v4.00+",
            "PlayResX: 1080",
            "PlayResY: 1920",
            "ScaledBorderAndShadow: yes",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            f"Style: Default, {self.font_name}, 40, &H00FFFFFF, &H000000FF, &H00000000, &H00000000, 1, 0, 0, 0, 100, 100, 0, 0, 1, 3, 1, 2, 80, 80, 150, 1",
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
        ]

        for seg in dialogues:
            start_ts = self._format_ts(seg["start"])
            end_ts = self._format_ts(seg["end"])
            text = seg["text"].replace("\n", "\\N")
            ass_content.append(f"Dialogue: 1,{start_ts},{end_ts},Default,,0,0,0,,{text}")

        with open(output_path, "w", encoding="utf-8-sig") as f:
            f.write("\n".join(ass_content))
        
        logger.info(f"ASS subtitle generated: {output_path}")

    def _format_ts(self, seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 100)
        return f"{h}:{m:02}:{s:02}.{ms:02}"
