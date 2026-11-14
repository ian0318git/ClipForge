import pytest
from pathlib import Path
from clipforge.core.highlight_extractor import HighlightExtractor
import json

def test_extract_highlights_categorization(tmp_path):
    transcript = [
        {"start": 0.0, "end": 10.0, "text": "哈哈這太好笑了。"},
        {"start": 10.0, "end": 20.0, "text": "你怎麼這麼可愛。"}
    ]
    transcript_file = tmp_path / "transcript.json"
    with open(transcript_file, "w", encoding="utf-8") as f:
        json.dump(transcript, f)
        
    extractor = HighlightExtractor()
    plan = extractor.extract_highlights(transcript_file)
    
    assert plan["clips"][0]["category"] == "情緒峰值與笑聲"
    assert plan["clips"][1]["category"] == "高甜與曖昧張力"
