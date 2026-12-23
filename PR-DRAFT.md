Title: Fix keyword-clip, make paths portable, add shared-folder watch mode

Description:
This PR ports the portable and watch-mode improvements:
1. **Portability**: Replaced hardcoded `/mnt/hgfs/...` paths with relative paths and `tempfile.gettempdir()`.
2. **Keyword Clipping**: Fixed SyntaxError and registered the `keyword-clip` command.
3. **Robust Transcription**: Replaced whole-file soundfile reading with 10-minute chunked reading using stdlib `wave` and `numpy` to prevent OOM errors on long-form videos.
4. **Dependencies**: Streamlined core dependencies in `pyproject.toml`, moving `librosa` and `soundfile` to optional `[project.optional-dependencies]` (`concert`).
5. **Watch Mode**: Added `watch` command to monitor shared folders for `notes.txt` / `keywords.txt` and automatically trigger transcription/rendering.
6. **Tests**: All tests passed (`test_concert_analyzer`, `test_highlight_extractor`, `test_media_info`).
