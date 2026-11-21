# Prompt Templates for ClipForge AI Collaboration

DRAFT_MODE_PROMPT_LIST = """
ClipForge, I have a new video: {video_path}. Please execute **draft mode**.
Requirements:
1. Align start/end times based on the transcript to natural sentence boundaries.
2. Segment length: 60 seconds.
3. Output to: {output_dir}.

Notes:
{notes_content}
"""

DRAFT_MODE_PROMPT_SEARCH = """
ClipForge, in video {video_path}, I noticed at approximately {time_estimate} an interaction regarding {topic_description}.
Please find the precise start and end points and generate a ~30s clip.
"""
