# Channel Style Bible — Gujarat & India Govt Jobs (Reels, Shorts & Future Long-Form)

> **Single Source of Truth** for scripting, asset sourcing, video rendering, captions, audio mixing, and non-AI thumbnails.

---

## 1. Channel Identity & Creative Mandate

- **Format:** Faceless, high-retention **AI-edited motion explainer + meme documentary** (NO talking-head AI character avatars).
- **Language:** Natural **Romanized Hinglish** (Hindi sentence structure + English official terms like `Call Letter`, `Vacancy`, `Eligibility`, `Negative Marking`, `Stipend`, `Last Date`). Never pure formal Shuddh Hindi, never stiff textbook English, never Devanagari script in captions unless quoting a Gujarati/Hindi board title.
- **Cost & Tooling Rule:** **100% Free & Local**. Zero paid APIs (no ElevenLabs, OpenAI TTS, HeyGen API, Flux API, Pexels/Giphy paid keys). Voiceover via local/zero-API TTS (`edge-tts`, `kokoro-tts`, `sherpa-onnx-tts`), visuals via `Remotion` / `HyperFrames` / `FFmpeg` / `Pillow` / `D3` / `Lottie`, audio mastering via `FFmpeg`.
- **Factuality Rule:** Every number, age limit, date, fee, exam mark, and URL MUST come verbatim from the source URL, its linked official PDF/portal, or verified official search. Missing data MUST be flagged (`[MISSING / NOT DISCLOSED IN NOTICE]`) — NEVER fabricated.

---

## 2. Smart Video Split Policy (Shorts/Reels vs Long-Form)

### A. Full New Recruitment / Exam Notification (3-Part Shorts Series)
Use **3 separate Reels/Shorts** ONLY when the notice has substantial recruitment + eligibility + syllabus/exam details:
1. **Part 1 — Vacancy Hook & Opportunity Overview (`35–50s`):** Who is hiring, post name, why it matters, salary/stipend/pay scale, key start/end dates, hook CTA to Part 2.
2. **Part 2 — Eligibility, Fees, Vacancies & How to Apply (`40–55s`):** Exact age limit & relaxations, qualification/marks %, category-wise fees, vacancy breakdown (or note if undisclosed), bond/selection stages, official portal steps.
3. **Part 3 — Exam Pattern, Syllabus, Documents & Prep (`40–58s`):** Exam marks/duration/negative marking, section-wise syllabus, passing cutoff, required documents for form/exam day, high-yield prep tips + official PDF/link reminder.

### B. Single-Update Notices (1 Urgent Reel/Short ONLY — Do NOT Force 3 Parts!)
Use **1 crisp high-urgency Reel/Short (`30–50s`)** for:
- **Call Letter / Admit Card Out** (e.g., GSSSB CCE Call Letter): Exam dates, download start time, login credentials needed, negative marking/reporting rule, official link.
- **Result / Marks / Merit List Declared** (e.g., DGVCL Result, PSI Paper-2 Marks): Total qualified / status, how to check PDF by seat/roll number, urgent action like **rechecking deadline & DD fee**!
- **Study Notes / Mock Test / Preparation Resource** (e.g., GSSSB CCE 2.0 Free Mock Tests): What's free, exact pattern (`150 Qs / 120m / -0.25`), subjects covered, direct quiz link.
- **Exam Date Change / Rejection List / Short Walk-In (1 post)**: Concise action-oriented brief.

### C. Expired / Past-Deadline Safeguard
- Always compare event/last dates against the current local date (`Today`).
- If the deadline or walk-in date has **ALREADY PASSED**, immediately flag `[EXPIRED / DEADLINE PASSED]` and ask the user before generating videos (or reframe strictly as retrospective/archive only if explicitly requested).

### D. Future 16:9 Long-Form (`8–18 min`) Compatibility
- Every `scripts_manifest.json` stores `beats[]` cleanly so Parts 1 + 2 + 3 (plus deep PDF walkthroughs & PYQ breakdowns) can merge seamlessly into a `1920x1080` horizontal timeline using the exact same `brand_tokens.json` tokens!

---

## 3. Visual Layout & Editing Grammar

### 9:16 Vertical Canvas (`1080 × 1920 @ 30fps`)
- **Layer 0 (Background):** `#0D090A` deep obsidian with `#3D0E12` `54px` square grid + subtle dark radial vignette.
- **Layer 1 (Top HUD, `y = 140–220`):**
  - Top-Left: Retro pixel countdown badge (`0:42 LEFT` ticking down each second).
  - Top-Center: **Sarkari Brief** rounded brand logo badge (`assets/brand/sarkari_brief_badge.png`, `72×72px`).
  - Top-Right: Context pill (`NEW JOB`, `PAY SCALE`, `ELIGIBILITY`, `SYLLABUS`, `CALL LETTER`, `RESULT OUT`, `OFFICIAL PDF`).
- **Layer 2 (Center Stage, `x: 60..1020, y: 320..1300`):**
  Every `1.2–2.5 seconds`, alternate cleanly between:
  1. **Kinetic Terminal Cards:** Monospace/pixel typography (`#39FF14` green labels, `#FFE600` yellow numbers, `#22A7F0` blue stats, tilted `#FF2E3B` red rubber stamps like `NO NEGATIVE MARKING`, `LAST DATE: 25 DEC`).
  2. **URL Asset Evidence Showcase (MANDATORY):** Display the actual harvested banner image, official board logo, cropped PDF notification table, or official portal screenshot (`marugujarat.in`, `ojas.gujarat.gov.in`, `gsssb.gujarat.gov.in`, `gprb.gujarat.gov.in`, etc.) with animated highlight boxes & zoom/pan.
  3. **Meme / Reaction GIF Cuts (Strict Contextual Pairing Only):** Indian & global memes (`Hera Pheri / Babu Rao`, `Jethalal`, `Math Lady`, `Roll Safe`, `Jordan Peele`, `Cat Typing`, `Mr Bean`, `Disappointed Cricket Fan`) matched strictly by emotion & `when_to_use` context via `assets/memes/index.json` + `select_meme_context.py` (NEVER random; drop custom Pinterest/local saves into `assets/memes/inbox/` for visual indexing).
  4. **Mascot Reaction Stickers:** Consistent sketchy black-and-white aspirant character in bottom-right corner (`x: 780..1000, y: 1020..1260`) reacting to PDF facts without blocking text.
- **Layer 3 (Captions, `y = 1350..1530` — ABOVE bottom UI deadzone `1580+`):**
  - Uppercase condensed bold (`Impact` / `Anton` / `Oswald Bold`, `76px`, white `#FFFFFF` with `6px` `#000000` stroke).
  - 2–5 Romanized Hinglish words per beat, highlighted keyword color (`#FFE600` or `#39FF14`) optional on emphasized number/word.

---

## 4. Audio & Voiceover Rules

- **Primary Voice:** Local GPU **AI4Bharat Indic Parler-TTS** (`indic_tts/`, **Rohit** Hindi/Hinglish voice only) normalized via `indic_tts/hinglish_normalizer.py`; fallback `edge-tts` (`en-IN-PrabhatNeural`), `kokoro-tts`, or `sherpa-onnx-tts` for offline mode.
- **Pronunciation Guide:** Automatic universal rules in `hinglish_normalizer.py` handle ANY acronym letter-by-letter (`GSSEB` -> `"जी एस एस ई बी"`, `GSSSB` -> `"जी एस एस एस बी"`, while keeping spoken acronyms like `AIIMS` -> `"एम्स"`, `OJAS` -> `"ओजस"`), English vocabulary via offline `cmudict` -> Indian Devanagari, URLs/domains (`upsconline.nic.in`), and natural spoken numbers (`"65 hazaar rupaye"` while displaying `"RS 65,000"`).
- **Loudness & Mix:**
  - Final MP4 integrated loudness: `-14 LUFS` (`±1 LU`), True Peak `<= -1.0 dBTP` (verified via `ffmpeg -af ebur128`).
  - Background music (dark lofi / minimal investigative synth loop, CC0/royalty-free): ducked under voice (`-26 dB` to `-28 dB`).
  - SFX cues on every card/stamp/meme cut (`typewriter click`, `stamp slam`, `whoosh`, `pop`, `notification ding`, `cash chime`).

---

## 5. Vertical Non-AI Thumbnail Standard (`1080×1920`, Reference Analysis in `thumbnail/`)

- **Orientation Mandate (Vertical First):** Always generate covers/thumbnails in **Vertical Instagram format (`1080×1920`, `9:16`)** ONLY! Do NOT generate horizontal `1280×720` covers by default (use `--include-yt-long` ONLY for future `16:9` long-form uploads).
- **Instagram Profile Grid Safe Zone (`1:1` Center Crop):** Keep all essential org headers, yellow metric highlight pills, main display text, and red action pills inside the centered **`1080×1080` box (`y = 420..1500`)** so zero text clips on IG Reels feeds OR 1:1 profile grids.
- **Anti-MaruGujarat Branding Mandate (STRICT):** NEVER put `"MaruGujarat"`, `marugujarat.in`, `marugujarat.co.in`, or MaruGujarat logos/watermarks in any generated thumbnail or cover. Inspect `thumbnail/ref_*.png` solely as structural reference (`style_bible/thumbnail_examples_notes.md`); for visual anchors inside covers, use clean non-watermarked official portal screenshots, official scanned PDF pages, or clean govt/department visuals + bold editorial typography.
- **Strictly NO glossy/plastic AI-generated faces or fake gibberish text!**
- **Reference-Informed Editorial Design:**
  - Base: Dark obsidian `#0D090A` + `#3D0E12` grid with subtle department-coded header accent (Navy `#0B1F4B` for Police, Maroon `#8B1E24` for GSSSB, Forest Green `#14532D` for IFFCO/PSU, Slate/Gold `#132238` for TET/Exams).
  - Hierarchy: Top Org Pill -> Center Proof Frame (official portal/PDF) -> Massive Bold Headline (`#FFFFFF` + `#FFE600` highlight pill, `2–4` words) -> Red Urgency CTA (`#FF2E3B`) -> Official govt portal domain strip (NO third-party aggregator names).

---

## 6. Asset & Folder Storage Layout

- `style_bible/` — Creative specs, brand tokens, reference analysis, and `asset_catalog.json` (index of all URL-extracted assets & reusable memes/SFX).
- `thumbnail/` — User's reference thumbnail examples (user will drop images here later).
- `assets/memes/` — Reusable local meme clips & GIFs + `assets/mascot/` sketchy reaction PNGs.
- `assets/sfx/` & `assets/bgm/` — Licensed CC0/CC-BY SFX & BGM + mandatory `credits.txt`.
- `jobs/<job-slug>/` — Per-URL self-contained workspace:
  - `raw_page.html`, `source.json`
  - `url_assets/` (downloaded official banner images, notification PDFs, rendered PDF page PNGs, portal screenshots)
  - `scripts/` (`script_part1.md`.. or `script.md` + `scripts_manifest.json`)
  - `media/` (matched memes/B-roll, per-scene TTS audio, word timestamps)
  - `output/` (final `.mp4`, thumbnail `.png`/`.jpg`, `publish_package.md`)
