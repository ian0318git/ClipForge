import librosa
import numpy as np
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class ConcertAnalyzer:
    def __init__(self):
        pass

    def analyze(self, audio_path: Path, num_clips: int = 3) -> Dict[str, Any]:
        logger.info("Analyzing concert audio for high-energy segments...")
        y, sr = librosa.load(str(audio_path), sr=22050)
        
        # Calculate RMS energy
        rms = librosa.feature.rms(y=y)[0]
        # Calculate Onset Strength
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        
        # Combine energy and onset
        energy = rms * 10 + onset_env * 5
        
        # Smooth the energy curve
        smooth_energy = np.convolve(energy, np.ones(100)/100, mode='same')
        
        # Find high energy segments (35-50s)
        # Simplified: Find peaks
        hop_length = 512
        peak_indices = librosa.util.peak_pick(smooth_energy, pre_max=20, post_max=20, pre_avg=20, post_avg=20, delta=0.5, wait=20)
        
        clips = []
        used_times = []
        for peak in peak_indices:
            start_sec = max(0, (peak * hop_length / sr) - 20)
            end_sec = start_sec + 40
            
            # Check overlap
            if any(abs(start_sec - u) < 30 for u in used_times):
                continue
                
            clips.append({
                "start": float(start_sec),
                "end": float(end_sec),
                "text": f"高潮片段 (能量峰值: {smooth_energy[peak]:.2f})",
                "score": float(smooth_energy[peak])
            })
            used_times.append(start_sec)
            if len(clips) >= num_clips:
                break
        
        return {
            "title": "演唱會精華企劃",
            "total_duration": sum(c["end"] - c["start"] for c in clips),
            "clips": clips
        }
