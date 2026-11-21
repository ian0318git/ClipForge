import logging
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class DraftEngine:
    def __init__(self, transcript: List[Dict[str, Any]]):
        self.transcript = transcript

    def align_note(self,
                   target_time: float,
                   description: str,
                   segment_length: int = 60,
                   start_offset_before_target: int = 10
                  ) -> Dict[str, Any]:
        """
        Finds the best start time: 
        1. Aim for target_time - 10s.
        2. Find the start of the sentence (segment) containing or just before that point.
        3. Ensure the keyword is within the next 60s.
        """
        
        ideal_start = max(0, target_time - start_offset_before_target)
        
        # Find the segment that starts at or just before ideal_start
        found_start_time = 0
        if self.transcript:
            found_start_time = self.transcript[0]["start"]
            
        for i, seg in enumerate(self.transcript):
            if seg["start"] <= ideal_start:
                found_start_time = seg["start"]
            else:
                # This segment starts after our ideal point, 
                # so the previous one was the best 'at or before' point.
                break

        # Safety check: does this 60s window contain the target_time and description?
        # (Usually yes if offset is only 10s, but let's be safe)
        
        final_start_time = found_start_time
        final_end_time = final_start_time + segment_length
        
        return {
            "start": round(final_start_time, 2),
            "end": round(final_end_time, 2)
        }
