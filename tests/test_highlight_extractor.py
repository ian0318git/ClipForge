import pytest
import json
from pathlib import Path
from clipforge.core.highlight_extractor import HighlightExtractor

def test_extract_highlights_structure(tmp_path):
    # Setup dummy transcript
    transcript = [
        {"start": 0.0, "end": 15.0, "text": "這是一段很長很長並且應該要被選進來的句子。"},
        {"start": 15.0, "end": 30.0, "text": "第二段測試片段。"}
    ]
    transcript_file = tmp_path / "transcript.json"
    with open(transcript_file, "w", encoding="utf-8") as f:
        json.dump(transcript, f)
        
    extractor = HighlightExtractor()
    plan = extractor.extract_highlights(transcript_file, num_clips=1)
    
    # Check structure
    assert "clips" in plan
    assert len(plan["clips"]) == 1
    assert "start" in plan["clips"][0]
