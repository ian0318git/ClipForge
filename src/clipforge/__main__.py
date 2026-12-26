import sys
import argparse
import logging
from pathlib import Path
import json
from typing import List, Dict, Any
import re

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
logger = logging.getLogger(__name__)

# Portable defaults: relative to the current working directory.
# Override with --output-dir / --transcript-dir on any machine.
DEFAULT_TRANSCRIPT_DIR = Path("output/transcripts")
DEFAULT_CLIPS_DIR = Path("output/clips")


def _load_transcript(transcript_dir: Path, raw: Path, required: bool) -> List[Dict[str, Any]]:
    path = transcript_dir / (raw.stem + ".json")
    if not path.exists():
        if required:
            logger.error(
                f"Raw video transcript not found at {path}. "
                f"Please transcribe first: python -m clipforge transcribe --video {raw} "
                f"--output-dir {transcript_dir}"
            )
            sys.exit(1)
        logger.warning(f"Raw video transcript not found at {path}. Subtitles might be empty.")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _clip_dialogues(full_transcript, clip_start: float, clip_end: float):
    """Dialogues inside the clip, copied and shifted to clip-relative time."""
    return [
        {**d, "start": d["start"] - clip_start, "end": d["end"] - clip_start}
        for d in full_transcript
        if d["start"] >= clip_start and d["end"] <= clip_end
    ]


def _render_clips(raw: Path, clips_plan, full_transcript, output_dir: Path, burn_subtitles: bool):
    from clipforge.core.video_editor import VideoEditor
    from clipforge.core.subtitle_builder import SubtitleBuilder

    video_editor = VideoEditor()
    subtitle_builder = SubtitleBuilder()
    output_dir.mkdir(parents=True, exist_ok=True)

    for clip_data in clips_plan:
        output_filename = clip_data["output_filename"]
        segments = clip_data["segments"]
        clip_start = segments[0]["start"]
        clip_end = segments[-1]["end"]

        clip_dialogues = _clip_dialogues(full_transcript, clip_start, clip_end)
        clip_ass_path = output_dir / (Path(output_filename).stem + ".ass")
        subtitle_builder.generate_ass_from_dialogues(clip_dialogues, clip_ass_path)

        final_output_path = output_dir / output_filename
        video_editor.render_clip(
            video_path=raw,
            segments=segments,
            subtitle_path=clip_ass_path,
            output_path=final_output_path,
            burn_subtitles=burn_subtitles,
        )
        logger.info(f"Rendered clip: {final_output_path}")


def _normalize_plan(plan):
    """Accept both plan shapes: [{output_filename, segments}] and {"clips": [{start, end}]}."""
    if isinstance(plan, dict) and "clips" in plan:
        return [
            {
                "output_filename": c.get("output_filename", f"clip_{i+1:02d}.mp4"),
                "segments": c.get("segments", [{"start": c["start"], "end": c["end"]}]),
            }
            for i, c in enumerate(plan["clips"])
        ]
    return plan


def _write_status(watch_dir: Path, state: str, message: str, outputs=None, raw=None):
    """Status file in the shared folder, so an outside watcher (e.g. Muse
    reading the Windows side) can follow progress without touching the VM."""
    import datetime
    status = {
        "state": state,
        "message": message,
        "raw": raw.name if raw else None,
        "outputs": outputs or [],
        "updated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    tmp = watch_dir / "clipforge_status.json.tmp"
    tmp.write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(watch_dir / "clipforge_status.json")
    logger.info(f"[watch] {state}: {message}")


def _pick_raw(watch_dir: Path, raw_arg):
    if raw_arg:
        return raw_arg if raw_arg.is_absolute() else watch_dir / raw_arg
    candidates = [
        f for f in watch_dir.glob("*.mp4")
        if not f.name.startswith(("draft_", "clip_", "keyword_clip_"))
    ]
    return max(candidates, key=lambda f: f.stat().st_size) if candidates else None


def _signature(paths):
    sig = []
    for f in paths:
        if f and f.exists():
            st = f.stat()
            sig.append([f.name, st.st_size, int(st.st_mtime)])
        else:
            sig.append([f.name if f else None, None, None])
    return sig


def _run_watch_once(watch_dir: Path, raw: Path, burn_subtitles: bool, model: str):
    import subprocess, time
    transcript_dir = watch_dir / "output" / "transcripts"
    output_dir = watch_dir
    notes_file = watch_dir / "notes.txt"
    keywords_file = watch_dir / "keywords.txt"
    started = time.time()

    def run_cli(*cli_args):
        cmd = [sys.executable, "-m", "clipforge", *cli_args]
        logger.info(f"[watch] running: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)

    transcript_json = transcript_dir / (raw.stem + ".json")
    if not transcript_json.exists():
        _write_status(watch_dir, "transcribing", f"Transcribing {raw.name}", raw=raw)
        run_cli("transcribe", "--video", str(raw),
                "--output-dir", str(transcript_dir), "--model", model)

    if notes_file.exists() and notes_file.read_text(encoding="utf-8").strip():
        _write_status(watch_dir, "drafting", "Rendering draft clips from notes.txt", raw=raw)
        cli = ["draft", "--raw", str(raw), "--notes-file", str(notes_file),
               "--output-dir", str(output_dir), "--transcript-dir", str(transcript_dir)]
        if burn_subtitles:
            cli.append("--burn-subtitles")
        run_cli(*cli)

    if keywords_file.exists():
        for keyword in keywords_file.read_text(encoding="utf-8").splitlines():
            keyword = keyword.strip()
            if not keyword:
                continue
            _write_status(watch_dir, "keyword", f"Keyword clip: {keyword}", raw=raw)
            cli = ["keyword-clip", "--raw", str(raw), "--keyword", keyword,
                   "--output-dir", str(output_dir), "--transcript-dir", str(transcript_dir)]
            if burn_subtitles:
                cli.append("--burn-subtitles")
            run_cli(*cli)

    outputs = sorted(
        f.name for f in output_dir.glob("*.mp4")
        if f.stat().st_mtime >= started - 1 and f.resolve() != raw.resolve()
    )
    _write_status(watch_dir, "done", f"Finished, {len(outputs)} clip(s) ready",
                  outputs=outputs, raw=raw)
    return outputs


def _watch(args):
    """Watch a shared folder: when notes.txt / keywords.txt appear or change
    (and file sizes are stable, i.e. copying finished), transcribe if needed
    and render the rough cuts. Progress goes to clipforge_status.json."""
    import time
    watch_dir = args.dir.resolve()
    watch_dir.mkdir(parents=True, exist_ok=True)
    state_path = watch_dir / ".clipforge_watch_state.json"
    last_done = None
    if state_path.exists():
        try:
            last_done = json.loads(state_path.read_text(encoding="utf-8")).get("signature")
        except Exception:
            last_done = None
    pending = None
    # No idle write at startup: it would overwrite a previous done/error
    # status that an outside watcher may not have read yet.
    while True:
        raw = _pick_raw(watch_dir, args.raw)
        watched = [raw, watch_dir / "notes.txt", watch_dir / "keywords.txt"]
        sig = _signature(watched)
        has_job = raw is not None and raw.exists() and any(
            (watch_dir / n).exists() and (watch_dir / n).read_text(encoding="utf-8").strip()
            for n in ("notes.txt", "keywords.txt")
        )
        # In loop mode require the same signature twice in a row, so a video
        # still being copied into the shared folder is never processed early.
        stable = args.once or sig == pending
        pending = sig
        if has_job and stable and sig != last_done:
            try:
                _run_watch_once(watch_dir, raw, args.burn_subtitles, args.model)
                last_done = sig
                state_path.write_text(json.dumps({"signature": sig}), encoding="utf-8")
            except Exception as e:
                _write_status(watch_dir, "error", f"{type(e).__name__}: {e}", raw=raw)
                if args.once:
                    raise
                last_done = sig  # do not retry the same broken job every poll
        if args.once:
            if not has_job:
                _write_status(watch_dir, "idle", "Nothing to do (no raw video or empty notes/keywords)")
            return
        time.sleep(args.interval)


def main():
    parser = argparse.ArgumentParser(description="ClipForge: AI-powered video editing engine.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    la_parser = subparsers.add_parser("learn-analyze", help="Analyze creator's editing style.")
    la_parser.add_argument("--raw", type=Path, required=True, help="Path to the raw long-form video.")
    la_parser.add_argument("--shorts-dir", type=Path, required=True, help="Directory containing manually edited shorts.")
    la_parser.add_argument("--output-dir", type=Path, default=Path("output/style_learning"),
                           help="Output directory for style learning results.")

    transcribe_parser = subparsers.add_parser("transcribe", help="Transcribe audio from a video.")
    transcribe_parser.add_argument("--video", type=Path, required=True, help="Path to the input video file.")
    transcribe_parser.add_argument("--output-dir", type=Path, default=DEFAULT_TRANSCRIPT_DIR,
                                   help="Output directory for transcripts (JSON and SRT).")
    transcribe_parser.add_argument("--model", default="base", help="faster-whisper model size (default: base).")

    draft_parser = subparsers.add_parser("draft", help="Generate rough cuts from human notes.")
    draft_parser.add_argument("--raw", type=Path, required=True, help="Path to the raw long-form video.")
    draft_parser.add_argument("--notes-file", type=Path, required=True, help="Path to the notes file (e.g., 'MM:SS Description').")
    draft_parser.add_argument("--output-dir", type=Path, default=DEFAULT_CLIPS_DIR,
                              help="Output directory for rendered draft clips.")
    draft_parser.add_argument("--transcript-dir", type=Path, default=DEFAULT_TRANSCRIPT_DIR)
    draft_parser.add_argument("--burn-subtitles", action="store_true", help="Burn the ASS subtitles into the video.")

    keyword_parser = subparsers.add_parser("keyword-clip", help="Clip sentences containing a keyword.")
    keyword_parser.add_argument("--raw", type=Path, required=True, help="Path to the raw long-form video.")
    keyword_parser.add_argument("--keyword", required=True, help="Keyword to search in the transcript.")
    keyword_parser.add_argument("--output-dir", type=Path, default=DEFAULT_CLIPS_DIR,
                                help="Output directory for rendered clips.")
    keyword_parser.add_argument("--transcript-dir", type=Path, default=DEFAULT_TRANSCRIPT_DIR)
    keyword_parser.add_argument("--burn-subtitles", action="store_true", help="Burn the ASS subtitles into the video.")

    render_parser = subparsers.add_parser("render", help="Render video clips based on a plan.")
    render_parser.add_argument("--raw", type=Path, required=True, help="Path to the raw long-form video.")
    render_parser.add_argument("--clips-plan", type=Path, required=True, help="Path to the clips plan JSON file.")
    render_parser.add_argument("--output-dir", type=Path, default=DEFAULT_CLIPS_DIR,
                               help="Output directory for rendered clips.")
    render_parser.add_argument("--transcript-dir", type=Path, default=DEFAULT_TRANSCRIPT_DIR)
    render_parser.add_argument("--burn-subtitles", action="store_true", help="Burn the ASS subtitles into the video.")

    watch_parser = subparsers.add_parser("watch", help="Watch a shared folder and auto-cut when notes/keywords arrive.")
    watch_parser.add_argument("--dir", type=Path, required=True, help="Shared folder to watch (contains the raw mp4).")
    watch_parser.add_argument("--raw", type=Path, default=None, help="Raw video name/path; default: largest non-clip mp4 in --dir.")
    watch_parser.add_argument("--interval", type=int, default=5, help="Poll seconds (default 5).")
    watch_parser.add_argument("--once", action="store_true", help="Process once and exit (for testing).")
    watch_parser.add_argument("--model", default="base")
    watch_parser.add_argument("--burn-subtitles", action="store_true")

    args = parser.parse_args()

    if args.command == "learn-analyze":
        # Lazy import: only this command needs rapidfuzz / faster-whisper.
        from clipforge.learning.analyzer import StyleLearner
        learner = StyleLearner()
        learner.analyze(args.raw, args.shorts_dir, args.output_dir)

    elif args.command == "transcribe":
        from clipforge.core.transcriber import Transcriber
        from clipforge.core.audio_extractor import AudioExtractor

        audio_extractor = AudioExtractor()
        transcriber = Transcriber(model_size=args.model)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        temp_audio_path = audio_extractor.extract_audio(args.video)
        try:
            transcript_results = transcriber.transcribe(temp_audio_path)
            json_output_path = args.output_dir / (args.video.stem + ".json")
            srt_output_path = args.output_dir / (args.video.stem + ".srt")
            transcriber.save_json(transcript_results, json_output_path)
            transcriber.save_srt(transcript_results, srt_output_path)
            logger.info(f"Transcription saved to {json_output_path} and {srt_output_path}")
        finally:
            audio_extractor.cleanup_temp_files()

    elif args.command == "draft":
        from clipforge.core.note_parser import NoteParser
        from clipforge.core.draft_engine import DraftEngine

        full_transcript = _load_transcript(args.transcript_dir, args.raw, required=True)
        draft_engine = DraftEngine(full_transcript)
        note_parser = NoteParser()

        with open(args.notes_file, "r", encoding="utf-8") as f:
            notes_content = f.read()
        parsed_notes = note_parser.parse_notes(notes_content)

        generated_clips_plan = []
        for i, note in enumerate(parsed_notes):
            aligned_segment = draft_engine.align_note(
                target_time=note["target_time"],
                description=note["description"],
                segment_length=60,  # 精華快剪 v1: fixed 60s
                start_offset_before_target=10,  # 精華快剪 v1: fixed 10s offset
            )
            description_for_filename = re.sub(r'[\\/:*?"<>|]', '', note["description"]).strip()
            description_for_filename = re.sub(r'[\s]+', '_', description_for_filename)
            if len(description_for_filename) > 50:
                description_for_filename = description_for_filename[:50]
            generated_clips_plan.append({
                "output_filename": f"clip_{i+1:02d}_{description_for_filename}.mp4",
                "segments": [aligned_segment],
            })

        args.output_dir.mkdir(parents=True, exist_ok=True)
        temp_clips_plan_path = args.output_dir / "generated_draft_plan.json"
        with open(temp_clips_plan_path, "w", encoding="utf-8") as f:
            json.dump(generated_clips_plan, f, ensure_ascii=False, indent=4)
        logger.info(f"Draft plan generated at {temp_clips_plan_path}. Starting render...")

        _render_clips(args.raw, generated_clips_plan, full_transcript,
                      args.output_dir, args.burn_subtitles)

    elif args.command == "keyword-clip":
        full_transcript = _load_transcript(args.transcript_dir, args.raw, required=True)
        matching_dialogues = [
            d for d in full_transcript
            if args.keyword.lower() in d["text"].lower()
        ]
        if not matching_dialogues:
            logger.info(f"No dialogues found containing keyword: {args.keyword}")
            sys.exit(0)

        safe_keyword = re.sub(r'[\\/:*?"<>|\s]+', '_', args.keyword)
        clips_plan = [
            {
                "output_filename": f"keyword_clip_{i+1:02d}_{safe_keyword}.mp4",
                "segments": [{"start": d["start"], "end": d["end"]}],
            }
            for i, d in enumerate(matching_dialogues)
        ]
        _render_clips(args.raw, clips_plan, full_transcript,
                      args.output_dir, args.burn_subtitles)

    elif args.command == "render":
        with open(args.clips_plan, "r", encoding="utf-8") as f:
            clips_plan = _normalize_plan(json.load(f))
        full_transcript = _load_transcript(args.transcript_dir, args.raw, required=False)
        _render_clips(args.raw, clips_plan, full_transcript,
                      args.output_dir, args.burn_subtitles)

    elif args.command == "watch":
        _watch(args)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
