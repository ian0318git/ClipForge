import json
import pytest
from pathlib import Path
from clipforge.core.highlight_extractor import HighlightExtractor

def test_segment_by_punctuations():
    extractor = HighlightExtractor()
    transcript = [
        {"start": 0.0, "end": 2.0, "text": "你好"},
        {"start": 2.0, "end": 4.0, "text": "。歡迎大家。"},
        {"start": 4.0, "end": 6.0, "text": "今天很開心。"}
    ]
    chunks = extractor._segment_by_punctuations(transcript)
    assert len(chunks) == 2
    assert "歡迎大家。" in chunks[0]["text"]
    assert "今天很開心。" in chunks[1]["text"]

def test_heuristic_score():
    extractor = HighlightExtractor()
    chunk_with_q = {"start": 0.0, "end": 5.0, "text": "這是一個問題嗎？"}
    chunk_normal = {"start": 5.0, "end": 10.0, "text": "這是一般陳述。"}
    
    score_q = extractor._heuristic_score(chunk_with_q)
    score_n = extractor._heuristic_score(chunk_normal)
    
    assert score_q > score_n
