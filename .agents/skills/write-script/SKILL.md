---
name: write-script
description: >-
  Scrape a Gujarat or India government job/exam/result/call-letter URL, harvest all authentic
  page assets (images, official PDFs, official portal links) into jobs/<slug>/url_assets/ and
  style_bible/asset_catalog.json, classify whether the notice needs 3 videos or 1 urgent video,
  verify any missing facts from real official web sources without fabricating, and write
  Hinglish Reels/Shorts scripts matching style_bible/STYLE_BIBLE.md.
---

# Write Script (URL -> Verified Facts + Assets + Hinglish Scripts)

Use this skill whenever the user supplies one or more job/exam/call-letter/result/prep URLs and wants Hinglish scripts prepared before video generation.

## Prerequisites & Rules
- Read `style_bible/STYLE_BIBLE.md`, `style_bible/channel_rules.md`, and `style_bible/brand_tokens.json` first.
- **API Intelligence Pre-Flight (REQUIRED):** Read `style_bible/ANALYTICS_REPORT.md` and `style_bible/analytics_insights.json` before writing scripts (refresh with `indic_tts\.venv\Scripts\python.exe scripts\analyze_channel.py --days 28` if stale/missing). Use real **YT Analytics** retention drop-offs (deliver highest-stakes fact/trap/payoff right in seconds `5–12`), **YT Search** terms + **Search Console** queries (`form fill up`, `apply online`, `last date`, etc.), and live **YT Data API** performance (1-reel vs 3-part) to shape hooks, titles, tags, and Blogger headings.
- **Zero paid APIs.** Use local Python (`scrape_job_url.py`, `pypdf`) and web verification only.
- **Zero fabrication.** Never invent vacancy counts, age limits, fees, exam marks, negative marking, dates, or links. If missing after PDF + real web search, mark `[MISSING - NOT DISCLOSED IN NOTICE]` and tell the user clearly.

## Step 1: Scrape the URL & Harvest Real Assets
Run the deterministic scraper on the target URL:
```powershell
python .agents/skills/write-script/scripts/scrape_job_url.py --url "<URL>"
```
This creates `jobs/<slug>/`:
- `raw_page.html`
- `source.json` (tables, structured text, extracted links, expiry status, suggested split count)
- `url_assets/images/` (downloaded banners, logos, notification JPGs)
- `url_assets/pdfs/` (downloaded official PDFs + extracted `.txt` via `pypdf`)
And updates `style_bible/asset_catalog.json`.

> **Visual asset check:** If any downloaded notification asset is a scanned image (`.jpg`/`.webp`/`.png`) or scanned PDF (empty `pypdf` text), inspect it directly with `read_file` to extract exact dates, vacancies, age limit, and fees!

## Step 2: Intelligent Split & Expiry Classification

Check `today` vs dates in `source.json`:
1. **Expired check:** If the main application last date or walk-in interview date is in the past, flag **`[EXPIRED]`** prominently and warn the user before producing scripts.
2. **Video count decision (`channel_rules.md`):**
   - **3 Videos** ONLY for full New Recruitments or Exam Notifications with rich syllabus/eligibility depth:
     - `Part 1`: Vacancy Hook, Post, Pay Scale/Stipend & Dates (`35–50s`)
     - `Part 2`: Eligibility, Qualification, Age Limit, Fees, Vacancies & Apply Steps (`40–55s`)
     - `Part 3`: Exam Pattern, Syllabus, Passing Criteria, Required Documents & Prep Tips (`40–58s`)
   - **1 Video** for Call Letters / Admit Cards, Results / Marks Declared, Answer Keys, Rejection Lists, Study Notes / Mock Tests, or 1-post short notices (`30–50s`).

## Step 3: Fact Audit & Real Internet Verification
Audit these fields before scripting:
- Organization & Advt No.
- Post Name & Total Vacancies
- Salary / Stipend / Pay Scale
- Qualification & Percentage/Course requirements
- Age Limit & Category Relaxations
- Application Fee (General vs Reserved)
- Start Date, Last Date, Exam Date / Rechecking Date
- Selection Stages, Exam Marks, Duration, Negative Marking
- Official Website / Apply / Download / Mock Test URL

For every missing field:
1. Check `url_assets/pdfs/*.txt` or read notification JPGs.
2. Check official linked portal (use Playwright/browser if JS-rendered SPA).
3. Search verified official/reputable web sources (`search_web`).
4. Anything still unconfirmed MUST be marked `[MISSING - NOT DISCLOSED]` and listed in a **Verification & Missing Info** table for the user.

## Step 4: Write Hinglish Scripts & `scripts_manifest.json`
Follow `style_bible/reference_analysis.md` and `style_bible/channel_rules.md` Section 6:
- **Hook (`0–2.5s`) — Standalone Mass Appeal + Part Continuity on EVERY Part**: Immediate aspirant-relevant hook (no *"Hello dosto"* filler). Always state the **current part number**; for `Part > 1`, include a crisp 1-line recap of the previous part alongside a Qualification/Salary hook, and if a next part exists, preview it in the outro. Never waste a full video beat on `"missing/undisclosed"` disclaimers (put those in descriptions).
- **Romanized Hinglish + Verbatim Captions + Devanagari TTS Prep**: Crisp conversational lines (`4–9 words/beat`). Keep spoken text natural without spaced-letter hacks (`PDF`, `OJAS`, `SC, ST`, `1,180`) so **`caption_text` matches verbatim what TTS speaks**. `tts_devanagari` holds clean phonetic Devanagari via `indic_tts/hinglish_normalizer.py` for Indic Parler-TTS (`Rohit` only). Put short 2–5 word visual titles inside `visual_spec.headline` / `visual_spec.subline`, NOT inside `caption_text`!
- **Descriptions Rule:** NEVER put `Source Details: https://www.marugujarat.in/...` or `MaruGujarat` links inside YouTube/IG descriptions or pinned comments. Cite only verified official government/portal URLs.
- **Beat Rhythm (`1.2–2.5s/beat`)**: Every beat specifies:
  - `beat_id`, `duration_hint_sec`, `tts_text`, `tts_devanagari`, `caption_text` (exact uppercase `tts_text`)
  - `visual_type`: `terminal_card` | `url_asset` | `meme_cut` | `red_stamp` | `split_compare`
  - `transition`: `slide_left` | `slide_up` | `zoom_punch` | `wipe_reveal` | `flash_cut` | `cross_dissolve`
  - `visual_spec`: exact text/colors (`#39FF14` green, `#FFE600` yellow, `#22A7F0` blue, `#FF2E3B` red) OR relative path to `url_assets/...` OR contextual meme intent (`emotion`, `meme_context`, `meme_query`) — NEVER assign memes randomly!
  - `mascot_mood`: `none` | `shocked` | `thinking` | `celebrating` | `studying` | `alert`
  - `sfx`: `typewriter` | `stamp` | `whoosh` | `pop` | `cash_ding` | `vine_boom` | `alert_beep`
- Save human-readable markdown scripts (`jobs/<slug>/scripts/script_part1.md`.. or `script.md`) AND machine-readable `jobs/<slug>/scripts/scripts_manifest.json` (with `long_form_chapter` tags for future 16:9 compilation!).
- Populate `youtube_package` per `youtube-seo-optimize`, `youtube-seo-kostja94`, and `youtube-seo-sickn33`: include `title` (default Shorts/Search pick `<= 60-70 chars`), `title_variants` (`shorts <= 45`, `search <= 60`, `browse <= 70`), `description` (Line 1 `<= 150 chars` primary KW + entity bullets + official links + exactly 3 hashtags), `tags` (`< 500 chars` joined, Tag 1 = primary query), and `pinned_comment` (with official link + engagement question). Validate with `.agents/skills/youtube-seo/scripts/validate_seo_package.py`.
