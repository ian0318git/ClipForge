import re
from typing import List, Dict, Any

class NoteParser:
    @staticmethod
    def parse_notes(notes_text: str) -> List[Dict[str, Any]]:
        """
        Parses text like:
        4:25 Description
        01:12:30 Long description
        """
        lines = notes_text.strip().split("\n")
        parsed_notes = []
        
        # Regex to match MM:SS or HH:MM:SS followed by description
        time_pattern = r"(\d{1,2}:)?(\d{1,2}):(\d{2})"
        
        for line in lines:
            match = re.search(time_pattern, line)
            if match:
                time_str = match.group(0)
                desc = line.replace(time_str, "").strip()
                
                # Convert to seconds
                parts = list(map(int, time_str.split(":")))
                if len(parts) == 3: # HH:MM:SS
                    seconds = parts[0] * 3600 + parts[1] * 60 + parts[2]
                else: # MM:SS
                    seconds = parts[0] * 60 + parts[1]
                    
                parsed_notes.append({
                    "target_time": seconds,
                    "description": desc
                })
        return parsed_notes
