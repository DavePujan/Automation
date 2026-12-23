<!-- BEGIN agents-video-editing-skills (managed) -->
## Video editing skills

For any video creation or editing task, start with `video-editing-router`, then read the
matching skill file below before acting. Probe inputs first, never overwrite sources, and
run `video-qa` before delivering.

| Skill | Use when | File |
|---|---|---|
| `audio-mixing` | Mix voiceover, background music and sound effects for video - ducking music under speech, fades, loudness normalization (LUFS), noise... | `.agents/skills/audio-mixing/SKILL.md` |
| `captions-subtitles` | Create, edit, translate and burn in captions and subtitles - transcribe speech with Whisper, write SRT/VTT/ASS files, style them, and... | `.agents/skills/captions-subtitles/SKILL.md` |
| `ffmpeg-essentials` | Core FFmpeg and ffprobe recipes for trimming, joining, converting, resizing, compressing, speed changes, fades, audio extraction and GIF... | `.agents/skills/ffmpeg-essentials/SKILL.md` |
| `motion-design-craft` | Motion design rules for programmatic and edited video - durations, easing, springs, staggering, read time for on-screen text, beat... | `.agents/skills/motion-design-craft/SKILL.md` |
| `moviepy-python-video` | Compose and edit video in pure Python with moviepy 2.x - overlay text, lower thirds and captions on footage, cut and join clips, add... | `.agents/skills/moviepy-python-video/SKILL.md` |
| `platform-export` | Export a finished master video for YouTube, YouTube Shorts, X/Twitter, LinkedIn, Instagram, TikTok, or website embeds with correct... | `.agents/skills/platform-export/SKILL.md` |
| `remotion-programmatic-video` | Build videos as React code with Remotion - compositions, sequences, springs, interpolation, audio sync, data-driven props, studio... | `.agents/skills/remotion-programmatic-video/SKILL.md` |
| `screen-recording-demos` | Record clean product and web app demos - scripted browser recording with Playwright, cursor and zoom polish, speed ramps, trimming dead... | `.agents/skills/screen-recording-demos/SKILL.md` |
| `thumbnails` | Create video thumbnails, cover images, contact sheets and poster frames - extract the best frame with FFmpeg, composite text and logo,... | `.agents/skills/thumbnails/SKILL.md` |
| `vertical-shorts` | Turn video into 9:16 vertical clips for YouTube Shorts, Instagram Reels and TikTok - smart reframing, blurred-background fill, safe... | `.agents/skills/vertical-shorts/SKILL.md` |
| `video-editing-router` | Entry point for any video creation or editing request. Use first when the user wants to make, edit, cut, caption, dub, resize, export,... | `.agents/skills/video-editing-router/SKILL.md` |
| `video-planning` | Plan a video before building it - brief, script, scene list, voiceover timing, asset checklist. Use when starting a new video from an... | `.agents/skills/video-planning/SKILL.md` |
| `video-qa` | Quality-check a rendered video before delivery - probe resolution, fps, duration, codecs, loudness and clipping, detect black frames and... | `.agents/skills/video-qa/SKILL.md` |
| `voiceover-tts` | Generate and time narration with text-to-speech (ElevenLabs, OpenAI TTS, Kokoro, Piper) or prepare a recorded voice - script prep,... | `.agents/skills/voiceover-tts/SKILL.md` |

<!-- END agents-video-editing-skills (managed) -->

---

## Permanent Channel Automation Rules (Gujarat & India Govt Jobs)

These rules override any generic skill defaults (such as paid TTS or cloud video API suggestions in external skills):

1. **Zero Paid APIs — Local & Free Only:**
   - NEVER use paid APIs or API-key-gated cloud services (NO ElevenLabs, NO OpenAI TTS/Image/Whisper API, NO HeyGen Cloud API, NO fal.ai, NO paid stock/GIF APIs).
   - Voiceover MUST use **Rohit** (`indic_tts/`, AI4Bharat Indic Parler-TTS on RTX 2050 FP16 CUDA, `--voice rohit`) as the free local default with universal acronym/English G2P normalization (`indic_tts/hinglish_normalizer.py`), and `edge-tts` (`en-IN-PrabhatNeural`), `kokoro-tts`, `sherpa-onnx-tts`, or `piper-tts` as free fallbacks. **Second Voice (`liam`):** When the user asks to use **`liam`** voice, use ElevenLabs Hindi (`voice_id: TX3LPaxmHKxFdv7VOQHJ`, `model_id: eleven_v4`, `language_code: hi`, `ELEVENLABS_API_KEY` from `.env`) via `--voice liam`. **Third Voice (`fish` / `narration`):** When the user asks to use **`fish`** or **`narration`** voice, use Fish Audio **Narration** (`reference_id: 0de8162a9e384545a0106046b57488a7`, default model `s3-pro-free` via `FISH_TTS_MODEL`, `FISH_API_KEY` from `.env`, raw Romanized Hinglish) via `--voice fish` (or `--voice narration`).
   - Video rendering MUST run locally via `FFmpeg`, `Remotion`, `HyperFrames`, `Pillow`, `Lottie`, or `MoviePy`.

2. **Style Bible & Reference Aesthetic:**
   - Always follow `style_bible/STYLE_BIBLE.md`, `style_bible/brand_tokens.json`, and `style_bible/channel_rules.md`.
   - Format is **faceless AI-edited motion + meme documentary** (NO talking-head AI avatars): dark-red grid canvas (`#0D090A` + `#3D0E12`), **Sarkari Brief** brand logo badge (`assets/brand/sarkari_brief_badge.png`) in the top HUD and vertical covers, kinetic pixel/terminal callout cards, red rubber stamps, real URL evidence screenshots/PDFs, bottom-center Romanized Hinglish condensed captions, and cut-every-1.2-to-2.5s Indian/global meme & reaction GIFs + consistent 2D mascot stickers.
   - Design timelines cleanly in `scripts_manifest.json` so **9:16 Reels/Shorts** work now and **16:9 Long-Form** videos reuse the same style tokens later.

3. **Language Mandate — Hinglish:**
   - All scripts, voiceovers, captions, and Instagram/YT hooks MUST be in natural **Romanized Hinglish** (conversational Hindi + English technical/govt terms). Keep spoken numbers natural (`"65 hazaar rupaye"`) while displaying crisp formatted text on screen (`"RS 65,000/MO"`).

4. **Intelligent Split Rule (3-Part vs 1-Part vs Expired):**
   - **3 separate videos** ONLY for full New Recruitments / Exam Notifications with Vacancy + Eligibility + Syllabus/Pattern depth (`Part 1: Announcement & Pay`, `Part 2: Eligibility/Age/Fees/Vacancies/Apply`, `Part 3: Syllabus/Pattern/Prep/Documents`).
   - **1 urgent video** for Call Letters / Admit Cards, Results / Marks Declared, Answer Keys, Rejection Lists, Study Notes / Mock Tests, or tiny 1-post notices.
   - **Date Check:** Always check `Last Date` / `Exam Date` / `Walk-In Date` against the current system date. Clearly warn the user if a notice is already `[EXPIRED]`.

5. **Strict Factuality — Zero Fake Details:**
   - NEVER invent vacancies, age limits, fees, marks, negative marking, dates, or URLs.
   - Scrape the given URL + inspect linked official PDFs/images + search verified official portals if details are missing.
   - If any key field is still missing or undisclosed, explicitly tell the user and mark `[MISSING - NOT DISCLOSED]`.

6. **URL Asset Reuse & Separate `style_bible` Storage:**
   - Always harvest images, official PDFs, rendered PDF pages, and official portal/apply links from the given URL into `jobs/<slug>/url_assets/` AND register them in `style_bible/asset_catalog.json`. Use those real assets directly inside the video!

7. **Vertical Instagram Non-AI Thumbnails, YouTube SEO & Full Publishing Package:**
   - Check `thumbnail/` for analyzed reference designs (`style_bible/thumbnail_examples_notes.md`). **ALWAYS generate thumbnails in Vertical Instagram format (`1080x1920`, center `1:1` `1080x1080` grid-safe)** — do NOT generate horizontal thumbnails unless explicitly producing a future 16:9 long-form video.
   - **STRICT ANTI-MARUGUJARAT RULE:** NEVER write, stamp, watermark, or display the name `"MaruGujarat"`, `marugujarat.in`, `marugujarat.co.in`, or its logo inside generated thumbnails, covers, or videos. Use `thumbnail/` files strictly as layout references and credit ONLY official govt portals (`ojas.gujarat.gov.in`, `gsssb.gujarat.gov.in`, `careers.iffco-recruitments.in`, etc.).
   - Thumbnails must NEVER look like plastic AI-generated art: use clean editorial typography + official emblems/PDF scans/portal screenshots + authentic meme reaction cutouts.
   - Apply the installed YouTube SEO suite (`youtube-seo`, `youtube-seo-optimize`, `youtube-seo-kostja94`, `youtube-seo-sickn33`) on every video: provide Shorts (`<=45 chars`), Search (`<=60 chars`), and Browse (`<=70 chars`) titles matching thumbnail without verbatim repetition, above-the-fold Line 1 (`<=150 chars`), tags strictly `<500 chars` (Tag 1 = exact primary query), max 3 YouTube bottom hashtags, and Key Moments `0:00` chapters for 16:9.
   - **YouTube Comment Rule:** The user comments the **Blogger post URL** directly on YouTube (do NOT generate generic question-style pinned comments in place of the Blogger link).
   - **Blogger Images Rule:** Always append the clean fetched official images from `jobs/<slug>/url_assets/images/` (deduplicated, zero MaruGujarat/third-party watermarks) **after the HTML content** of `blogger_post.html`. Use `scripts/publish_yt_blogger.py` to publish Blogger + YouTube via Google OAuth (`token.json` / `.env`, Instagram excluded for now).
   - Every video output must ship with a complete `publish_package.md` (Insta & YT titles, descriptions, SEO tags, hashtags, official links, Blogger URL comment slot, and vertical thumbnail/cover file).

8. **Custom Workflow Skills:**
   - `write-script`: `.agents/skills/write-script/SKILL.md`
   - `find-content`: `.agents/skills/find-content/SKILL.md`
   - `generate-reel`: `.agents/skills/generate-reel/SKILL.md`

9. **Contextual Meme & GIF Rule (ZERO Random Memes):**
   - NEVER pick or insert a random meme, GIF, or SFX. Every downloaded or imported meme MUST be visually inspected first and cataloged in `assets/memes/index.json` with `visual_description`, `emotion_tags`, `context_keywords`, `when_to_use`, `when_not_to_use_keywords`, and `verified_by_visual_inspection: true`.
   - Every `[MEME_CUT]` beat MUST match an explicit contextual beat intent (`select_meme_context.py`). If no verified meme matches confidently, fall back to a kinetic `terminal_card` + `mascot` reaction instead of forcing an off-context GIF.

10. **Pro-Editor Polish, Real-Time Timer & Verbatim Captions:**
    - Top-left HUD countdown (`MM:SS LEFT`) MUST update every second in real time (`ceil(total_dur - t)`) alongside a live depleting timeline bar (`countdown-video` rule — NEVER freeze static per beat).
    - Bottom-center captions MUST display **verbatim what TTS is speaking** (`caption_text` == spoken `tts_text` words in rolling 2–4 word karaoke chunks with active yellow word highlight synced to word timestamps).
    - Every beat cut MUST use deliberate NLE motion & transitions (`video-transitions`, `motion-design-craft`, `cutting-rhythm`: `slide_left`, `slide_up`, `zoom_punch`, `wipe_reveal`, `flash_cut`, `cross_dissolve`, Ken Burns scan, spring pop-in, die-cut transparent mascot) + real Openverse CC0 SFX (`assets/sfx/`) + clean YouTube/IG descriptions with ZERO `Source Details` / `MaruGujarat` mentions.

11. **Live API Intelligence Loop (All 4 Connected APIs):**
    - Before creating any new Reel/Short or script, ALWAYS read `style_bible/ANALYTICS_REPORT.md` and `style_bible/analytics_insights.json` (refreshing with `indic_tts\.venv\Scripts\python.exe scripts\analyze_channel.py --days 28` if stale or after new uploads).
    - Apply live **YouTube Analytics API** + **Google Search Console API** insights directly to hooks, pacing, titles, tags, and Blogger SEO:
      - Fix the real retention drop window (`10%→25%`, ~5s–12s): deliver the highest-stakes fact, trap, or payoff right after the hook (no slow filler before value).
      - Mirror proven search-query intent (`form fill up`, `apply online`, `last date`, `syllabus`, `eligibility`) in titles, Line 1 descriptions, tags, and Blogger headings (since `YT_SEARCH` drives ~42% of views).
      - Use **YouTube Data API** live stats + voice/format performance (1-reel complete summary vs 3-part) and ensure every video avoids stray/mismatched hashtags in titles.
    - On publish, use `scripts/publish_yt_blogger.py` to: publish Blogger (+ clean official images after HTML), upload the Short, auto-sort into the right playlist(s) (`Gujarat Govt Jobs`, `All-India Jobs`, `Walk-In Interviews`, `Call Letters & Results`), and post/queue the Blogger URL comment.
