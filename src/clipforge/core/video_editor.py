import subprocess
import logging
import shutil
import tempfile
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class VideoEditor:
    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def _render_segment(self, video_path: Path, clip: Dict[str, Any], out_path: Path,
                        subtitle_path: Path = None):
        # Absolute paths: cwd changes when burning subtitles (see below),
        # which would otherwise break relative input/output paths.
        video_path = Path(video_path).resolve()
        out_path = Path(out_path).resolve()
        cmd = [
            self.ffmpeg_path, "-y",
            "-ss", str(clip["start"]),
            "-to", str(clip["end"]),
            "-i", str(video_path),
        ]
        cwd = None
        if subtitle_path is not None:
            # Copy the ASS to an ASCII name in a temp dir so the subtitles
            # filter never has to escape spaces/CJK/Windows drive colons.
            tmp_dir = Path(tempfile.mkdtemp(prefix="clipforge-subs-"))
            shutil.copy(subtitle_path, tmp_dir / "subs.ass")
            cmd += ["-vf", "subtitles=subs.ass"]
            cwd = str(tmp_dir)
        cmd += [
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            str(out_path),
        ]
        subprocess.run(cmd, check=True, capture_output=True, cwd=cwd)

    def render_clip(self, video_path: Path, segments: List[Dict[str, Any]],
                    subtitle_path: Path, output_path: Path,
                    burn_subtitles: bool = False):
        """Render one clip. Default keeps the original behaviour: the ASS is a
        sidecar file and is not burned in. Pass burn_subtitles=True to burn it."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        subs = subtitle_path if (burn_subtitles and subtitle_path and Path(subtitle_path).exists()) else None

        if len(segments) == 1:
            logger.info(f"Rendering {output_path.name} (burn_subtitles={bool(subs)})...")
            self._render_segment(video_path, segments[0], output_path, subs)
        else:
            # Multiple segments: render each, concat with stream copy, then
            # burn subtitles in one final pass if requested.
            with tempfile.TemporaryDirectory(prefix="clipforge-render-") as tmp:
                tmp_dir = Path(tmp)
                parts = []
                for i, clip in enumerate(segments):
                    part = tmp_dir / f"part_{i:03d}.mp4"
                    self._render_segment(video_path, clip, part)
                    parts.append(part)
                concat_list = tmp_dir / "concat.txt"
                concat_list.write_text(
                    "".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
                joined = tmp_dir / "joined.mp4"
                subprocess.run(
                    [self.ffmpeg_path, "-y", "-f", "concat", "-safe", "0",
                     "-i", str(concat_list), "-c", "copy",
                     "-movflags", "+faststart", str(joined)],
                    check=True, capture_output=True)
                if subs:
                    self._render_segment(joined, {"start": 0, "end": 10**9},
                                         output_path, subs)
                else:
                    shutil.copy(joined, output_path)
        logger.info(f"Render complete: {output_path}")
