# Zunair Video Studio: Complete Handoff Guide (for a new Hark account)

Prepared 2026-11-22 by Hark (old account). Give this whole zip to the new account and say:
"Read HANDOFF-GUIDE.md fully, set up everything in section 3 yourself, tell me when done, then I will give you a topic."

---

## 0. Who the user is
- M Zunair, Pakistan (Asia/Karachi), Gmail asufi1109@gmail.com. Writes Roman Urdu / Hindi script; reply to him in simple Roman Urdu.
- Runs faceless Urdu YouTube documentary channels for a Pakistani audience (Pakistan development, China tech, mega projects, "good news" angle).
- Wants fast turnaround, starts work WITHOUT asking permission ("start work without asking"), but always shows script/sample first on new styles.
- Prefers small targeted fixes, not full rebuilds. Hates repetition, wrong facts, English words on screen.

## 1. Standing rules (apply to EVERY video)
1. Language: ALL on-screen text in Urdu Nastaliq (never Hindi, never English), RTL, right-aligned; timelines/graphs/arrows run right to left.
2. Voice: Gemini TTS, voice **Charon** (male, energetic hook, cinematic body, slightly faster). For the "Everyday Secrets" channel a female voice **Leda**. Sometimes he records the voice himself in Google AI Studio from our script and uploads the WAV.
3. Voice (TTS) is made ONLY from the narration text of the script; cut every heading, chapter title, marker or note before TTS (he said 2026-11-24). Script docx must contain ONLY spoken text. Markers (subscribe points, chapter notes) go in a separate list, otherwise he pastes them into TTS and they get spoken.
4. Length: long videos 15-20+ min, also for breaking-news topics (a 4:26 astronaut build on 2026-11-24 was a big mistake per him). Video length = voice length; never pad/slow down.
5. Subscribe call with on-screen subscribe button + bell icon: at start, twice mid-video, and at end.
6. Facts must be sourced (Dawn, Tribune, APP, pc.gov.pk, official sites 2025-26). Keep a sources.md. Flag inaccurate hooks honestly (e.g. ML-1 "$7bn China deal finalised" was wrong).
7. Visuals match the narration ~99% (each shot starts when its line starts).
8. Music and SFX must be copyright-free. We generate our own (synth via numpy) -> see tools/music.
9. Never reuse visuals from earlier videos, especially in the first 4-5 min. Keep work/used_clips.txt (Pexels/Pixabay ids) and skip used ids.
10. First 4-5 minutes = strongest visuals.
11. A transition on every clip (varied xfade types), some speed-ramped clips with music.
12. Where stock lacks a Pakistan-specific shot: HQ AI image animated CapCut-style (pan side to side, zoom into a detail, then another detail; or 2.5D parallax), not just slow center zoom. Use AI only when stock is missing. Label AI news-like photos "علامتی تصویر".
13. Final MP4 must be **yuv420p, H.264 High**, 1080p, ~6.5 Mbps (yuv444p would not open in his Windows player).
14. Deliver finals by uploading to his Google Drive (asufi1109@gmail.com) and sending the link. His Drive has little free space (~1.4 GB): re-encode to ~6.5 Mbps first.
15. Allowed: 4-5 vertical 9:16 clips per video, 1-2 s each, centered with blurred sides.

## 2. Current style (latest, from 2026-11-22)
Vox / Johnny Harris documentary motion graphics:
- Photo slides in on half screen, animated Urdu text, lines, graphs, maps (d3-geo), typewriter captions, counters, pinned photo cards, timelines.
- Whoosh / pop / hit / tick / riser SFX matched to words; music ducks under voice and rises in gaps; paper texture, grain, vignette.
- Images should feel like video: 2.5D parallax (cut photo into fg/mid/sky layers), camera push, smoke, light leaks, particles.
- Tool: **Remotion** (React video, github.com/remotion-dev/remotion). Free for individuals/companies up to 3 people (remotion.dev/docs/license/pricing). Render graphic segments separately, join with stock footage via ffmpeg.
- Sample: `samples/Gwadar-Sample.mp4` (1:30) + full source in `remotion-gwadar/`.
- Music reference: his "Ibrahim Traore 10 mega projects" video. Analysis: ~80 BPM, F# minor, dark cinematic documentary bed, heavy sub-bass swells, airy pads, taiko-like hits, risers per 8-bar phrase. Our original copy: `samples/Cinematic-Documentary-Music.mp3`, made by `tools/music/make_music.py <seconds> <out.wav>`.

Older style (still valid for stock videos): competitor **Exploration World (@Exploration138)**, see `docs/exploration-world-playbook.md`. Real HD stock clips cut every 4-6 s, chapter card (small yellow "باب N" + yellow rule + big white Nastaliq title on dimmed clip), gold stat numbers with white label, crossfades, whoosh/hit SFX.

Script formula (competitor-based): hook question -> "ناظرین گرامی" + stakes + "بازی پلٹ دی" promise (first 30 s) -> problem with hard numbers and Pakistani cities/institutions -> "دوستو" pivot to the technology explained step by step with analogies -> benefits one by one -> economics (crore PKR, jobs, dollars) -> national-pride close + "اللہ حافظ". Formal Urdu, ~140 wpm, 9-10 chapters ("باب").


Editing rules he added 2026-11-23 (refs: Johnny Harris Djibouti yczYThn4nDI, Think School 7UdCt_Rsevk, iqs1qw80rUs):
- Hook/start: very fast editing, many short clips (1-2 s) to grab and hold the viewer.
- Visual changes on every word/phrase, synced to the voice's speed (not one clip per sentence).
- Where Pexels/Pixabay have nothing (Pakistani leaders, officials, ministers speaking, Pakistani places/events), use real news/YouTube clips for a few seconds; zoom/crop to hide channel logos.
- Sandbox YouTube download is 403-blocked: try webshare proxy / Apify downloader, else ask him to upload clips.

## 3. Setup the new account must do itself
1. Connect Google (asufi1109@gmail.com) connector: Drive upload, Gmail.
2. Ask Zunair to save these API keys in the new account's vault (Hark Secured form; key VALUES cannot be exported):
   - Gemini API key (Google AI Studio) -> service host generativelanguage.googleapis.com, header `x-goog-api-key`. Used for TTS (model gemini-3.8-flash-tts / -lite; free tier ~10 requests/day/model) and text.
   - Pexels API key -> api.pexels.com, header `Authorization`.
   - Pixabay API key -> pixabay.com, query param `key`.
3. Install in sandbox: `pip install faster-whisper librosa soundfile numpy scipy pillow rembg python-docx`; ffmpeg; node 22 + `npm i` inside remotion-gwadar (remotion, @remotion/cli, renderer, bundler, transitions, paths, react 18, d3-geo, topojson-client, world-atlas).
4. Fonts in `fonts/` (Noto Nastaliq Urdu, Naskh). Copy into each project.
5. Report back to Zunair: "Setup done: Gemini, Pexels, Pixabay connected, Remotion installed. Topic dijiye."

## 4. Workflow per video (trigger -> action)
1. **Topic received** -> research 2024-26 sourced facts -> write script_full.txt (hook + 9-10 baab + subscribe anchors) and script.txt (voice only) -> deliver Script.docx (spoken text only) + sources.md. Also thumbnail + SEO pack later.
2. **Script approved** -> generate voice (tts.py, Charon) or wait for his WAV.
3. **Voice ready** -> ASR (faster-whisper, base model, in chunks `asr_chunks.py`) to get word timings -> plan.py anchors (line -> clip/graphic/overlay) -> search Pexels/Pixabay (fetch.py/dl.py), contact-sheet check every clip (sheets.py) -> build.py renders shots with transitions, overlays, chapter cards synced to spoken "باب N", subscribe overlay at spoken "subscribe" -> mix voice + music + SFX -> final yuv420p.
4. **Motion-graphics style** -> scenes in Remotion (`remotion-gwadar/src/Video.jsx` as template), render, join with stock via ffmpeg.
5. **Deliver** -> upload to Drive, send link; offer thumbnails + SEO.
6. **Feedback** -> fix only what he names.

## 5. Thumbnail standard
- Copy the ML1-1 formula (`thumbs/reference/`): black top band, one-line hype Urdu headline with one yellow keyword ending in "!", e.g. "بلوچستان کے لیے بڑی خوشخبری آگئی!", "تھر والوں کی قسمت بدل گئی!" (good-news angle for affected people).
- Generate the whole scene with generate_image passing the real leader photo (PM Shehbaz Sharif / CM Maryam Nawaz, pointing or surprised) + ML1-1 as style refs so lighting matches. Cut-and-paste cutouts were rejected (looked pasted). Scripts: `tools/thumbs/make2.py`, `run2.py`, `run_ml1.py`.
- SEO pack: English clickbait title, Urdu+English description with chapters, tags.

## 6. Technical lessons (important)
- Pexels "pakistan ..." queries return off-topic clips (scouts, NGOs): always contact-sheet check.
- Pixabay downloads sometimes 65-byte files: check sizes.
- Some Pexels clips have "reserved" colorspace -> fix with h264_metadata bsf (matrix/primaries/transfer=1).
- Sandbox background jobs die at ~1200 s: run ASR in chunks, keep renders resumable (seg/*.ok), join batches with concat-copy, write .tmp then rename.
- Gemini TTS sometimes READS THE STYLE PROMPT aloud or adds English: check the head with whisper and trim (trim.py). 429 -> back off and retry.
- faster-whisper: feed PCM via ffmpeg pipe; small/base models are unreliable for exact Urdu words, use only to locate.
- Remotion: `npx remotion bundle` then render; render output to /tmp then copy (faststart fails on /workspace JuiceFS). For stills use @remotion/renderer renderStill.
- YouTube blocks yt-dlp from sandbox: ask him to upload MP4/MP3.
- crf19 20-min output ~2.9 GB: re-encode ~6.5 Mbps superfast before upload.

## 7. Project history (sequence)
1. 2026-11-13 (older account): Urdu two-character economics story videos (Dubai wala bhai vs gaon ka dukandar; Doodh wala vs dairy farm; Desi murghi wali vs poultry farm). 2D AI comic stills + Veo clips from Google Flow he made himself.
2. 2026-11-16: Repaired his ScriptReel Studio Windows app (Electron + Python FastAPI engine). v3 zip, gemini.py model fallback. Folder `scriptreel/` notes.
3. 2026-11-16: Kabari Urdu video.
4. 2026-11-17: Studied competitor Exploration World -> playbook. Reko Diq 1:44 sample. Plastic-bricks video (9:42).
5. 2026-11-17: Pakistan Healthcare modernization video (11:47, 208 shots).
6. 2026-11-18: Thumbnails v1 rejected, v2 method (generated scenes) accepted. SEO packs.
7. 2026-11-19: ML-1 railway video (8:23) + thumbnails ML1-1..3 (ML1-1 = his favourite) + SEO.
8. 2026-11-19: Desert goats video (20:52), YouTube https://youtu.be/jA_vd4jdrdM.
9. 2026-11-19: "Everyday Secrets" remake (99% people don't know real meaning of these things), female voice Leda.
10. 2026-11-20: Fish farming in desert video (19:52) with subscribe button overlays.
11. 2026-11-22: Gwadar video script (3,548 words, docx) + Remotion Vox-style 1:30 sample + new cinematic music. NEXT: his feedback on sample, then full ~19-20 min Gwadar build in Remotion style. Facts to verify: runway 3,658 m, airport cost (Rs55bn vs 60.2bn vs 66bn), "fully operational" vs 3 producing units, A380 claim.

## 8. Folder map of this zip
- docs/ : this guide, competitor playbook, ScriptReel notes, project brief.
- tools/stock-pipeline/ : asr_chunks.py, fetch.py, dl.py, sheets.py, plan.py, build.py, picks.py, sub.py, mkdoc.py (from the Fish video, the most complete version).
- tools/everyday-secrets/ : tts.py, trim.py, music.py, bgs.py, build3.py, final.py etc.
- tools/music/ : make_music.py (cinematic bed).
- tools/thumbs/ : thumbnail scripts + reference thumbnails.
- remotion-gwadar/ : full Remotion project (src, public assets, package.json, tts.py, script.txt). Run `npm i` then `npx remotion render`.
- scripts/ : script texts of past videos (to learn tone).
- fonts/ , sfx/ , overlays/ (subscribe.mov).
- samples/ : Gwadar-Sample.mp4, Cinematic-Documentary-Music.mp3.

### 2026-11-24 PiP style idea (pending his OK)
Clip shown in a smaller "screen" (1440x810, white 6px border, soft shadow) floating gently (sine up/down/sideways, tiny tilt) over the same clip blurred+darkened; text cards full-frame on top. Hides pixelation of zoomed clips. Code: /workspace/work/pip/build_pip.py render().
He may send his own Charon voice as one WAV; split into chapters with astro/asr_user.py.
- 2026-11-24 RULES (his words): small floating screen ONLY for logo/low-pixel clips, entering with slide from top/side; HD clips full screen; where a visual can be AI-generated cleanly, use a full-screen AI image (علامتی تصویر). When he sends his own voice, speed it to 1.25x (atempo 1.25).
