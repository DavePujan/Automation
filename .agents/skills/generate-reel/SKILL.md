---
name: generate-reel
description: >-
  End-to-end zero-API local production pipeline for 1080x1920 Hinglish govt-job Reels & Shorts
  (and future 16:9 long-form): free Edge-TTS/Kokoro/Sherpa voiceover with word-level timing,
  dark-red grid canvas rendering via FFmpeg/Remotion/HyperFrames with kinetic terminal cards,
  URL official assets, reaction memes, bottom-center Hinglish captions, -14 LUFS audio mixing,
  automated video QA, non-AI thumbnails (checking /thumbnail examples first), and complete
  Instagram Reels + YouTube Shorts publishing package.
---

# Generate Reel (Local Render + Non-AI Thumbnail + Full Social Package)

Use this skill once `scripts_manifest.json` (from `write-script`) and `media_manifest.json` (from `find-content`) exist for a job.

## Rules
- **Voiceover Engines (3 Channel Voices):** Default is local GPU **AI4Bharat Indic Parler-TTS** (`indic_tts/`, **Rohit** Hindi/Hinglish voice via `--voice rohit`) + universal `hinglish_normalizer.py`, with free `edge-tts` (`en-IN-PrabhatNeural`) fallback. Second voice is **`liam`** via `generate_tts.py --voice liam` (ElevenLabs Hindi `TX3LPaxmHKxFdv7VOQHJ`, `eleven_v4`, `language_code="hi"`, key from `.env`). Third voice is **`fish` / `narration`** via `generate_tts.py --voice fish` (Fish Audio **Narration**, `0de8162a9e384545a0106046b57488a7`, default `s3-pro-free` or `FISH_TTS_MODEL`, `FISH_API_KEY` from `.env`, raw Romanized Hinglish).
- **Verbatim Synced Captions:** `caption_text` MUST match verbatim what TTS is speaking (`word-for-word`). `render_reel.py` chunks words into 2–4 word karaoke cards with active yellow `#FFE600` highlighting synced to `timings.json` `words[]`.
- **Real-Time Timer & Pro Transitions:** Use `countdown-video`, `video-transitions`, `cutting-rhythm`, `motion-design-craft`, `motion-overlays`, and `video-overlay`. Top-left HUD MUST tick every second in real time alongside a 30fps live bar; beat cuts MUST use varied NLE transitions (`slide_left`, `slide_up`, `zoom_punch`, `wipe_reveal`, `flash_cut`, `cross_dissolve`) + real Openverse CC0 SFX (`assets/sfx/`).
- **Check `thumbnail/` first!** Always check if the user added reference thumbnails inside `thumbnail/`. If present, visually inspect them with `read_file` and replicate their typography, layout, and non-AI editorial aesthetic.
- **Zero `MaruGujarat` or `Source Details` in descriptions/covers:** Only credit/link official government portals and direct quiz/result portals in `publish_package.md` and covers.
- **Contextual Meme Enforcement (Zero Random Memes):** Run `.agents/skills/find-content/scripts/select_meme_context.py --audit-manifest jobs/<slug>/scripts/scripts_manifest.json --apply` before rendering. `render_reel.py` resolves `[MEME_CUT]` beats strictly via contextual scoring (`emotion_tags`, `context_keywords`, `when_not_to_use_keywords`) and automatically falls back to a kinetic `terminal_card` + `mascot` sticker if no contextual meme qualifies.
- **Keep `style_bible/` consistent:** Load colors, safe zones, fonts, and loudness targets directly from `style_bible/brand_tokens.json` and `style_bible/STYLE_BIBLE.md`.
- **Always run QA before delivering:** Probe video streams, `-14 LUFS` loudness, and inspect both `_qa_sheet.png` and `_timer_transition_strip.png` with `read_file`.

## Step 1: Generate Voiceover + Word Timestamps (Local Indic Parler-TTS / Zero-API)
Run:
```powershell
python .agents/skills/generate-reel/scripts/generate_tts.py --manifest "jobs/<slug>/scripts/scripts_manifest.json" --part 1 --engine indic_parler --voice rohit
```
- Runs `indic_tts/synth_manifest.py` inside `indic_tts/.venv` (`ai4bharat/indic-parler-tts` FP16 on RTX 2050, **Rohit** voice + local `faster-whisper` forced word alignment onto verbatim `caption_text` -> `.wav`, `timings.json`, `.srt`, `.ass`).
- Fallback: `--engine edge` (`en-IN-PrabhatNeural`).

## Step 2: Render Video (`1080x1920 @ 30fps` Shorts/Reels, or `--aspect 16:9` Future Long-Form)
Option A (Deterministic Python + Pillow + FFmpeg compositor — fast, reliable on Windows):
```powershell
python .agents/skills/generate-reel/scripts/render_reel.py --job-dir "jobs/<slug>" --part 1 --aspect 9:16
```
Option B (Programmatic React / HTML5 motion — when bespoke charts/3D/GSAP animations are needed):
- Load `remotion-best-practices` / `hyperframes` / `d3-animated-data-visualization` / `text-to-lottie` using `style_bible/brand_tokens.json` and beat timings from Step 1.

Both routes must obey `style_bible/STYLE_BIBLE.md`:
- `#0D090A` + `#3D0E12` dark-red grid background
- Top-left ticking countdown HUD (`0:45 LEFT`), top-right context pill
- Center stage alternating kinetic terminal cards, red rubber stamps, real `url_assets/` proof overlays, and `assets/memes/` reaction clips + `assets/mascot/` corner stickers
- Bottom-center condensed bold uppercase Romanized Hinglish captions above `y=1560`
- Audio mastered to `-14 LUFS` / `-1.0 dBTP` with ducked BGM (`-26 dB`) and SFX hits.

## Step 3: Automated Video QA
Run `.agents/skills/generate-reel/scripts/qa_reel.py --video "jobs/<slug>/output/part1_9x16.mp4"` and inspect the generated contact-sheet PNG via `read_file` to verify caption legibility, zero overlap with UI deadzones, and visual crispness.

## Step 4: Vertical Non-AI Thumbnail & Complete Publishing Package
1. Reference thumbnails live in `thumbnail/` (analyzed in `style_bible/thumbnail_examples_notes.md`). **ALWAYS generate vertical Instagram covers (`1080x1920` with center `1:1` safe zone)** — do NOT generate horizontal `1280x720` thumbnails unless `--include-yt-long` is passed for future `16:9` long-form videos. **NEVER mention or display `MaruGujarat` on generated covers!**
2. Run:
   ```powershell
   python .agents/skills/generate-reel/scripts/build_thumbnail.py --job-dir "jobs/<slug>" --part 1
   ```
   Generates `part<N>_cover_ig_1080x1920.png` using official non-MaruGujarat portal screenshots/PDF scans + department-coded colors + bold editorial typography (no plastic AI art).
3. Write `jobs/<slug>/output/publish_package.md` using `youtube-seo-optimize` + `youtube-seo-kostja94` + `youtube-seo-sickn33` containing:
   - YouTube Titles: Shorts (`<= 45 chars`), Search (`<= 60 chars`), and Browse (`<= 70 chars`) variants
   - Instagram Reels Cover Hook (`3–5 words`) + Hinglish Caption (`8–12` hashtags)
   - YouTube Description (Above-fold Line 1 `<= 150 chars`, bullet facts, official links, verification note, `0:00` Key Moments for 16:9, max 3 bottom hashtags)
   - YouTube SEO Tags (`< 500 chars` total, Tag 1 = primary query) verified via `.agents/skills/youtube-seo/scripts/validate_seo_package.py`
   - YouTube Comment: use the **Blogger post link** (not a generic question comment).
   - Blogger Post: append clean fetched official images from `jobs/<slug>/url_assets/images/` **after the HTML content**.
   - **Title Hygiene & API Publish:** Verify zero stray/unrelated hashtags in YouTube titles before upload. Use `indic_tts\.venv\Scripts\python.exe scripts\publish_yt_blogger.py` to publish Blogger (+ official images), upload the Short, auto-sort into the matching playlist(s) (`Gujarat Govt Jobs`, `All-India Jobs`, `Walk-In Interviews`, `Call Letters & Results`), and post/queue the Blogger URL comment — then refresh `scripts\analyze_channel.py --days 28` after `24–72h` to feed live retention/GSC data into the next Reel.
