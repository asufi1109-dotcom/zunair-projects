# ScriptReel Studio v3 repair (2026-11-16)
- Source (read-only): work/x/ScriptReel-Studio-Windows ; repaired copy: work/build/ScriptReel-Studio-Windows
- Output: work/out/ScriptReel-Studio-Windows-v3.zip (366,074,216 bytes, 5144 entries, unzip -t OK)
- Packages restored with: uv pip install --target wtmp --python-platform x86_64-pc-windows-msvc --python-version 3.12 --only-binary :all: -r pins.txt
  (pins.txt = every existing dist-info pinned + huggingface_hub==2.4.0, uvicorn[standard], python-multipart, requests, google-genai, tqdm); merged with cp -rn (no overwrite)
- Checks: checkdeps.py (Requires-Dist under Windows markers: 64 dists, 0 problems), checkrecord.py (4380 RECORD files present)
- New engine: resources/server/app/{main,settings,pipeline,research,gemini}.py + static/index.html ; fonts/ (Noto, OFL) ; music/<6 moods>
- main.js: pre-spawn existence check + try/catch spawn + engine 'error' handler (Roman Urdu dialogs)
- Not tested: real Windows / wine (not available, host is aarch64). Pexels/Pixabay/Gemini success paths untested (no keys).
