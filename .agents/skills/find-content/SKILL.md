---
name: find-content
description: >-
  Source, generate, and organize zero-API memes, Indian/global reaction GIFs, consistent 2D
  line-art mascot stickers, CC0/CC-BY SFX & background music (via Openverse & MyInstants/Memes.co.in),
  and real URL evidence assets for Hinglish govt-job Reels/Shorts and future long-form videos.
---

# Find Content (Zero-API Memes, Mascots, SFX & URL Evidence Prep)

Use this skill after `write-script` has created `jobs/<slug>/scripts/scripts_manifest.json` and `jobs/<slug>/url_assets/`.

## Rules
- **NO paid APIs** (no Giphy API key, no Tenor paid key, no ElevenLabs SFX, no Fal/Runway).
- **Attribution & Safety:** Keep `assets/sfx/credits.txt` updated via `openverse-sfx`. Never bypass anti-bot, CAPTCHA, or login gates (e.g., Pinterest login walls — ask the user to drop saved files into `assets/memes/inbox/` instead).
- **Asset Continuity:** Always check `assets/memes/`, `assets/mascot/`, and `jobs/<slug>/url_assets/` first before searching online. Reuse cached local assets!
- **Contextual Meme Rule (ZERO Random Memes):**
  - EVERY downloaded or imported meme/GIF MUST be visually inspected first (`read_file` on image or frame preview sheet) — never index from title/URL alone.
  - Every entry in `assets/memes/index.json` MUST include `visual_description`, `emotion_tags`, `context_keywords`, `when_to_use`, `when_not_to_use_keywords`, and `verified_by_visual_inspection: true`.
  - Match beats strictly via `.agents/skills/find-content/scripts/select_meme_context.py --audit-manifest <path> --apply`. Never insert a random meme; if no contextual meme passes score >= 4.0, keep a kinetic `terminal_card` + `mascot` sticker.

## Step 1: Bootstrap Shared Mascot Stickers & Baseline SFX
Run once (safe to re-run):
```powershell
python .agents/skills/find-content/scripts/prepare_shared_assets.py
```
This ensures:
- `assets/mascot/` has consistent 2D sketchy black-and-white mascot reaction stickers (`thinking.png`, `shocked.png`, `celebrating.png`, `studying.png`, `confused.png`, `alert.png`) matching the reference documentary aesthetic (zero AI avatar).
- `assets/sfx/` has baseline UI/transition SFX ready, and `assets/memes/index.json` is initialized.

## Step 2: Source Real CC0 / CC-BY SFX & Dark Synth/Lofi BGM
Use `.agents/skills/openverse-sfx/scripts/sfx_search.py` and `sfx_fetch.py` (no API key):
```powershell
python .agents/skills/openverse-sfx/scripts/sfx_search.py --query "whoosh" --max-results 6 --max-ms 2500
python .agents/skills/openverse-sfx/scripts/sfx_search.py --query "typewriter click" --max-results 6 --max-ms 1500
python .agents/skills/openverse-sfx/scripts/sfx_search.py --query "stamp thud" --max-results 6 --max-ms 2000
python .agents/skills/openverse-sfx/scripts/sfx_search.py --query "lofi dark ambient beat" --max-results 6 --min-ms 20000
```
Fetch chosen tracks with `sfx_fetch.py` into `assets/sfx/` or `assets/bgm/` so `credits.txt` logs attribution automatically.

## Step 3: Source Indian & Global Reaction Memes / GIFs
For each `[MEME_CUT]` beat in `scripts_manifest.json`:
1. Check `assets/memes/index.json` for an existing local match (`shocked_pikachu`, `jethalal_happy`, `hera_pheri_joke`, `confused_math`, `the_rock_eyebrow`, `fry_squinting`, `typing_fast`, `waiting_skeleton`).
2. When downloading new memes, use `.agents/skills/video-studio/scripts/media_sourcing.py` (`--sources memes-co-in mixkit-video commons-video archive-video --allow-network`) or `yt-dlp` on short fair-use meme reaction templates, trimming to `1.3–2.5s` via FFmpeg and normalizing resolution (`720x720` or `960x720`, `30fps`, `yuv420p`) into `assets/memes/`.
3. Record each file in `assets/memes/index.json` with `tags`, `mood`, `source`, `duration_sec`.

## Step 4: Prepare Authentic URL Assets (`url_assets/`)
For every `[URL_ASSET]` beat in `scripts_manifest.json`:
1. Inspect `jobs/<slug>/url_assets/images/` and `jobs/<slug>/url_assets/pdfs/`.
2. Convert `.webp` banners to `.png`, crop key notification tables/highlights, or take a clean `1280x720` / `960x960` local Playwright screenshot of the official Apply / Mock Test portal (`ojast`, `gsssb`, `quizgujarat.com`, `careers.iffco-recruitments.in`)!
3. Write `jobs/<slug>/media/media_manifest.json` linking every `beat_id` to verified local files (visual + SFX + mascot).
