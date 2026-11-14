import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SubtitleBuilder:
    def __init__(self, font_name: str = "WenQuanYi Zen Hei"):
        self.font_name = font_name

    def generate_ass(self, segments: List[Dict[str, Any]], title: str, output_path: Path, watermark: str = ""):
        """
        Generate an ASS subtitle file with multiple styles:
        - Default: Bottom Bilingual
        - CalloutTop: Top stickers/callouts
        - Watermark: Fixed text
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
            # Default Style: Bottom, Bilingual (Zh + En)
            f"Style: Default, {self.font_name}, 50, &H00FFFFFF, &H000000FF, &H00000000, &H00000000, 1, 0, 0, 0, 100, 100, 0, 0, 1, 3, 1, 2, 80, 80, 200, 1",
            # CalloutTop Style: Top, Bold, Glow effect (simulated with shadow/outline)
            f"Style: CalloutTop, {self.font_name}, 70, &H0000FFFF, &H000000FF, &H00FFFFFF, &H00000000, 1, 0, 0, 0, 100, 100, 0, 0, 1, 4, 4, 8, 50, 50, 100, 1",
            # Watermark Style: Fixed position
            f"Style: Watermark, {self.font_name}, 40, &H80FFFFFF, &H000000FF, &H00000000, &H00000000, 0, 0, 0, 0, 100, 100, 0, 0, 1, 1, 0, 7, 30, 30, 30, 1",
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
        ]

        # Add Watermark (Persistent)
        if watermark:
            clip_duration = 3600 # Assume max 1 hour for watermark duration if not specified
            ass_content.append(f"Dialogue: 0,0:00:00.00,{self._format_ts(clip_duration)},Watermark,,0,0,0,,{watermark}")

        # Add Dialogues (Default style)
        # Expect segments to have 'start', 'end', 'speaker', 'zh', 'en'
        for seg in segments.get("dialogues", []):
            start_ts = self._format_ts(seg["start"])
            end_ts = self._format_ts(seg["end"])
            # Format: Speaker: Zh \N En
            speaker_prefix = f"{seg.get('speaker', 'Xx')}: "
            text = f"{speaker_prefix}{seg['zh']}\\N{{\\fs35}}{seg.get('en', '')}"
            ass_content.append(f"Dialogue: 1,{start_ts},{end_ts},Default,,0,0,0,,{text}")

        # Add Callouts (CalloutTop style)
        for callout in segments.get("stickers_or_callouts", []):
            start_ts = self._format_ts(callout["start"])
            end_ts = self._format_ts(callout["end"])
            ass_content.append(f"Dialogue: 2,{start_ts},{end_ts},CalloutTop,,0,0,0,,{callout['text']}")

        with open(output_path, "w", encoding="utf-8-sig") as f:
            f.write("\n".join(ass_content))
        
        logger.info(f"Enhanced ASS subtitle generated: {output_path}")

    def _format_ts(self, seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 100)
        return f"{h}:{m:02}:{s:02}.{ms:02}"
