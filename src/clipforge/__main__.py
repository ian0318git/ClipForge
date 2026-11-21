import sys
import argparse
import logging
from pathlib import Path
import json
from typing import List, Dict, Any
import shutil
import re # Import re module for regex

from clipforge.learning.analyzer import StyleLearner
from clipforge.core.transcriber import Transcriber
from clipforge.core.audio_extractor import AudioExtractor
from clipforge.core.video_editor import VideoEditor
from clipforge.core.subtitle_builder import SubtitleBuilder
from clipforge.core.media_info import MediaInfo
from clipforge.core.note_parser import NoteParser
from clipforge.core.draft_engine import DraftEngine

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="ClipForge: AI-powered video editing engine.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- learn-analyze command ---
    la_parser = subparsers.add_parser("learn-analyze", help="Analyze creator's editing style.")
    la_parser.add_argument("--raw", type=Path, required=True, help="Path to the raw long-form video.")
    la_parser.add_argument("--shorts-dir", type=Path, required=True, help="Directory containing manually edited shorts.")
    la_parser.add_argument("--output-dir", type=Path, default=Path("/mnt/hgfs/VideoWorkspace/output/style_learning/"),
                           help="Output directory for style learning results.")

    # --- transcribe command ---
    transcribe_parser = subparsers.add_parser("transcribe", help="Transcribe audio from a video.")
    transcribe_parser.add_argument("--video", type=Path, required=True, help="Path to the input video file.")
    transcribe_parser.add_argument("--output-dir", type=Path, default=Path("/mnt/hgfs/VideoWorkspace/output/transcripts/"),
                                help="Output directory for transcripts (JSON and SRT).")

    # --- draft command ---
    draft_parser = subparsers.add_parser("draft", help="Generate rough cuts from human notes.")
    draft_parser.add_argument("--raw", type=Path, required=True, help="Path to the raw long-form video.")
    draft_parser.add_argument("--notes-file", type=Path, required=True, help="Path to the notes file (e.g., 'MM:SS Description').")
    draft_parser.add_argument("--output-dir", type=Path, default=Path("/mnt/hgfs/VideoWorkspace/output/clips/"),
                               help="Output directory for rendered draft clips.")

    # --- render command ---
    render_parser = subparsers.add_parser("render", help="Render video clips based on a plan.")
    render_parser.add_argument("--raw", type=Path, required=True, help="Path to the raw long-form video.")
    render_parser.add_argument("--clips-plan", type=Path, required=True, help="Path to the clips plan JSON file.")
    render_parser.add_argument("--output-dir", type=Path, default=Path("/mnt/hgfs/VideoWorkspace/output/clips/"),
                               help="Output directory for rendered clips.")

    args = parser.parse_args()

    if args.command == "learn-analyze":
        learner = StyleLearner()
        learner.analyze(args.raw, args.shorts_dir, args.output_dir)
    elif args.command == "transcribe":
        audio_extractor = AudioExtractor()
        transcriber = Transcriber()
        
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
        # Ensure transcript exists for draft mode
        raw_video_transcript_json_path = Path("/mnt/hgfs/VideoWorkspace/output/transcripts/") / (args.raw.stem + ".json")
        if not raw_video_transcript_json_path.exists():
            logger.error(f"Raw video transcript not found at {raw_video_transcript_json_path}. Please transcribe the raw video first using 'uv run python -m clipforge transcribe --video {args.raw}'.")
            sys.exit(1)

        with open(raw_video_transcript_json_path, "r", encoding="utf-8") as f:
            full_transcript = json.load(f)
        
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
                segment_length=60, # Fixed to 60s as per user requirement
                start_offset_before_target=10 # Fixed to 10s offset as per user requirement
            )
            
            # Sanitize description for filename
            description_for_filename = re.sub(r'[\\/:*?"<>|]', '', note["description"]).strip() # Remove invalid chars
            description_for_filename = re.sub(r'[\s]+', '_', description_for_filename) # Replace spaces with underscores
            # Ensure it's not too long, e.g., max 50 chars for the description part
            if len(description_for_filename) > 50:
                description_for_filename = description_for_filename[:50]

            generated_clips_plan.append({
                "output_filename": f"clip_{i+1:02d}_{description_for_filename}.mp4",
                "segments": [aligned_segment]
            })

        # Save the generated plan for render command
        temp_clips_plan_path = args.output_dir / "generated_draft_plan.json"
        with open(temp_clips_plan_path, "w", encoding="utf-8") as f:
            json.dump(generated_clips_plan, f, ensure_ascii=False, indent=4)
        
        logger.info(f"Draft plan generated at {temp_clips_plan_path}. Starting render...")

        # Now call render command logic directly
        video_editor = VideoEditor()
        subtitle_builder = SubtitleBuilder()
        
        args.output_dir.mkdir(parents=True, exist_ok=True)
        
        for clip_data in generated_clips_plan:
            output_filename = clip_data["output_filename"]
            
            clip_start = clip_data["segments"][0]["start"]
            clip_end = clip_data["segments"][0]["end"]
            
            clip_dialogues = [
                d for d in full_transcript 
                if d["start"] >= clip_start and d["end"] <= clip_end
            ]
            
            # Shift timestamps to be relative to clip start
            for d in clip_dialogues:
                d["start"] -= clip_start
                d["end"] -= clip_start

            clip_ass_path_shared = args.output_dir / (Path(output_filename).stem + ".ass")
            subtitle_builder.generate_ass_from_dialogues(clip_dialogues, clip_ass_path_shared)

            final_shared_output_path = args.output_dir / output_filename
            
            video_editor.render_clip(
                video_path=args.raw,
                segments=clip_data["segments"],
                subtitle_path=clip_ass_path_shared,
                output_path=final_shared_output_path
            )
            logger.info(f"Rendered draft clip: {final_shared_output_path}
    elif args.command == "keyword-clip":
        raw_video_transcript_json_path = Path("/mnt/hgfs/VideoWorkspace/output/transcripts/") / (args.raw.stem + ".json")
        if not raw_video_transcript_json_path.exists():
            logger.error(f"Raw video transcript not found at {raw_video_transcript_json_path}. Please transcribe the raw video first.")
            sys.exit(1)

        with open(raw_video_transcript_json_path, "r", encoding="utf-8") as f:
            full_transcript = json.load(f)
            
        args.output_dir.mkdir(parents=True, exist_ok=True)
        
        video_editor = VideoEditor()
        subtitle_builder = SubtitleBuilder()
        
        matching_dialogues = [
            d for d in full_transcript
            if args.keyword.lower() in d["text"].lower()
        ]
        
        if not matching_dialogues:
            logger.info(f"No dialogues found containing keyword: {args.keyword}")
            sys.exit(0)

        for i, dialogue in enumerate(matching_dialogues):
            output_filename = f"keyword_clip_{i+1:02d}_{args.keyword}.mp4"
            segment = {"start": dialogue["start"], "end": dialogue["end"]}
            
            clip_ass_path_shared = args.output_dir / (Path(output_filename).stem + ".ass")
            subtitle_builder.generate_ass_from_dialogues([dialogue], clip_ass_path_shared)

            final_shared_output_path = args.output_dir / output_filename
            
            video_editor.render_clip(
                video_path=args.raw,
                segments=[segment],
                subtitle_path=clip_ass_path_shared,
                output_path=final_shared_output_path
            )
            logger.info(f"Rendered keyword clip: {final_shared_output_path}")
")
")

    elif args.command == "render":
        video_editor = VideoEditor()
        subtitle_builder = SubtitleBuilder()
        
        args.output_dir.mkdir(parents=True, exist_ok=True)
        
        with open(args.clips_plan, "r", encoding="utf-8") as f:
            clips_plan = json.load(f)

        raw_video_transcript_json_path = Path("/mnt/hgfs/VideoWorkspace/output/transcripts/") / (args.raw.stem + ".json")
        
        full_transcript = []
        if raw_video_transcript_json_path.exists():
            with open(raw_video_transcript_json_path, "r", encoding="utf-8") as f:
                full_transcript = json.load(f)
        else:
            logger.warning(f"Raw video transcript not found at {raw_video_transcript_json_path}. Subtitles might be empty.")

        for clip_data in clips_plan:
            output_filename = clip_data["output_filename"]
            
            clip_start = clip_data["segments"][0]["start"]
            clip_end = clip_data["segments"][0]["end"]
            
            clip_dialogues = [
                d for d in full_transcript 
                if d["start"] >= clip_start and d["end"] <= clip_end
            ]
            
            # Shift timestamps to be relative to clip start
            for d in clip_dialogues:
                d["start"] -= clip_start
                d["end"] -= clip_start

            clip_ass_path_shared = args.output_dir / (Path(output_filename).stem + ".ass")
            subtitle_builder.generate_ass_from_dialogues(clip_dialogues, clip_ass_path_shared)

            final_shared_output_path = args.output_dir / output_filename
            
            video_editor.render_clip(
                video_path=args.raw,
                segments=clip_data["segments"],
                subtitle_path=clip_ass_path_shared,
                output_path=final_shared_output_path
            )
            logger.info(f"Rendered clip: {final_shared_output_path}")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
