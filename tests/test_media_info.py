import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from clipforge.core.media_info import get_media_info

def test_get_media_info_success():
    # Mock subprocess.run
    mock_json = """{
        "format": {"duration": "10.0", "bit_rate": "1000000"},
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080, "r_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac", "channels": 2}
        ]
    }"""
    
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(stdout=mock_json, returncode=0)
        
        # Need a fake file
        fake_file = Path("test.mp4")
        # Creating a temporary file is tricky without write perms, 
        # but since I have R/W now, I can create it.
        with open(fake_file, "w") as f:
            f.write("dummy")
            
        info = get_media_info(fake_file)
        
        assert info["video_codec"] == "h264"
        assert info["resolution"] == "1920x1080"
        
        fake_file.unlink()
