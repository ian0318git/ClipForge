import pytest
from pathlib import Path
from clipforge.core.concert_analyzer import ConcertAnalyzer
import numpy as np
import soundfile as sf

def test_concert_analyzer():
    # Create a dummy audio file
    dummy_audio = Path("/tmp/dummy.wav")
    sr = 22050
    data = np.random.uniform(-1, 1, sr * 5)
    sf.write(dummy_audio, data, sr)
    
    analyzer = ConcertAnalyzer()
    plan = analyzer.analyze(dummy_audio, num_clips=1)
    
    assert "clips" in plan
    assert len(plan["clips"]) <= 1
    
    dummy_audio.unlink()
