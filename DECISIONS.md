2026-11-17: Updated DRAFT_MODE_PROMPT_LIST segment length from '15-40 seconds' to '60 seconds' to better align with production requirements.
2026-11-19: Named the 10s offset + 60s length configuration '精華快剪 v1' (Highlights Quick Cut v1).
2026-11-19: Resolved OOM issue during transcription of long-form videos by manually preprocessing audio to 16kHz mono WAV using ffmpeg before passing to Transcriber. This bypasses the memory-intensive automatic audio extraction for large files.
2026-11-21: Implemented 'keyword-clip' command in main branch to support keyword-based video clipping, by porting the logic from feature/keyword-clipping.
2026-11-21: Reverted direct main branch modification for 'keyword-clip' to adhere to proper PR workflow. Will prepare a proper contribution PR for this feature.
