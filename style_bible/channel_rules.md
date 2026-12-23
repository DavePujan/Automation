# Channel Editorial, Split, Fact-Verification & Packaging Rules

## 1. Intelligent Video Split Decision Matrix

When given a job/exam URL, ALWAYS classify the notice first before writing scripts:

| Notice Type | Examples | Videos Needed | Rationale |
|---|---|---|---|
| **New Full Recruitment / Vacancy** | IFFCO MT (F&A), Police Constable, Talati, Junior Clerk | **3 Parts** | High detail: (1) Vacancy Hook & Pay, (2) Eligibility/Fees/Apply, (3) Pattern/Syllabus/Prep |
| **New Exam Notification + Syllabus** | TET-I 2027, GPSC Class 1-2 Advt | **3 Parts** | Viewers search separately for Notification Dates, Eligibility/Fees, and Full Syllabus/Pattern |
| **Call Letter / Admit Card Out** | GSSSB CCE Group A & B Call Letter | **1 Urgent Video** | Time-critical utility: exam window, login steps, negative marking, ID rules |
| **Result / Marks / Answer Key / Rejection List** | DGVCL Lineman Result, PSI Paper-2 Marks | **1 Urgent Video** | Immediate check + actionable next step (e.g., rechecking DD deadline) |
| **Study Material / Mock Test / Prep Notes** | GSSSB CCE 2.0 Notes & Mock Test | **1 Prep Video** | Quick breakdown of free quiz/notes, subject list, marks/time pattern & link |
| **Micro Walk-In (1 post, minimal rules)** | 1-post Municipality contractual walk-in | **1 Video** (or **FLAG EXPIRED** if date passed!) | Doesn't justify 3 parts; check deadline first! |

---

## 2. Strict Fact-Checking & Anti-Hallucination Protocol

1. **Zero Fabrication:** NEVER invent or guess vacancy counts, age limits, fees, exam marks, negative marking, dates, pay scales, or URLs.
2. **Primary Verification Chain:**
   - Step A: Parse full HTML, tables, images, and every link on the user-provided URL.
   - Step B: Download and extract text/tables from any linked official PDF or official notification image (using `pypdf` or visual reading for scanned JPG/PDF!).
   - Step C: If critical fields are still missing (e.g., total vacancies, category fee, detailed syllabus), search official portals (`ojas.gujarat.gov.in`, `gsssb.gujarat.gov.in`, `gpsc.gujarat.gov.in`, `gprb.gujarat.gov.in`, `iffco.in`, etc.) and reputable real news/job portals.
   - Step D: If a field is STILL unconfirmed or not publicly disclosed by the board, explicitly label it `[MISSING - NOT DISCLOSED IN OFFICIAL NOTICE]` in `source.json` and `scripts/`, and tell the user directly. NEVER fill it in with guesses!
3. **Date Sanity Check:** Always check `Today's Date` against `Last Date`, `Walk-In Date`, `Exam Date`, and `Rechecking Last Date`. Mark `ACTIVE`, `CLOSING_SOON (<=3 days)`, or `EXPIRED`.

---

## 3. URL Asset Reuse Mandate (CRITICAL)

Every given URL contains valuable authentic assets — DO NOT ignore them:
- Download banner/featured images (`*.webp`, `*.jpg`, `*.png`) into `jobs/<slug>/url_assets/`.
- Download linked official PDFs/images into `jobs/<slug>/url_assets/` and render key pages (first page, vacancy table, fee table, syllabus table) to PNGs so the video shows real official proof!
- Extract all official Apply / Download / Notification / Mock Test URLs into `jobs/<slug>/source.json` AND `style_bible/asset_catalog.json` AND include them cleanly in `publish_package.md`!

---

## 4. Full Publishing Package Requirements (IG Reels + YT Shorts & YouTube SEO)

Every generated video deliverable MUST follow `youtube-seo-optimize`, `youtube-seo-kostja94`, and `youtube-seo-sickn33`, and ship `publish_package.md`:
1. **3 YouTube Title Variants (`<= 70 chars` max; Shorts `<= 45`, Search `<= 60`, Browse `<= 70`):**
   - Primary keyword front-loaded cleanly in Search variant (`char 1–60`); Shorts variant uses visceral outcome/urgency hook; Browse variant complements thumbnail without repeating thumbnail words verbatim.
2. **Instagram Reels Hook Title / Cover Headline** (`3–5 words`).
3. **Instagram Caption** (Hinglish hook + bulleted key dates/eligibility + official link callout + 8–12 targeted hashtags).
4. **YouTube Description (Plain Text, Meta-Optimized):**
   - Line 1 (`<= 150 chars`): exact primary keyword + concrete outcome above `"Show more"` fold.
   - Body: verified numeric facts + official Apply/PDF links (`2–5` word labels) + explicit `[MISSING / NOT DISCLOSED]` notes + Part-series / Related Video funnel + exact **3 bottom hashtags** (`#Primary #ExamCode #Shorts`).
   - Long-form `16:9` additions: `>= 3` ascending Key Moments timestamps starting at `0:00` (`>= 10s` apart).
5. **YouTube SEO Tags (`<= 500 chars` total strictly enforced via `validate_seo_package.py`):**
   - Tag 1 = exact primary query; mix of English + Hinglish + Gujarati + Official Advt/Exam Codes (`10–15` tags).
6. **YouTube Comment (`Blogger Post URL`):** Post the **live Blogger article URL** in YouTube comments (do NOT replace it with a generic question comment). Pinning still takes 1 click in YouTube Studio.
7. **Blogger Post & Official Images:** Append all clean, deduplicated fetched official notice images from `jobs/<slug>/url_assets/images/` (zero MaruGujarat/third-party watermarks) **after the HTML content**. Publish via `scripts/publish_yt_blogger.py` (YouTube + Blogger OAuth; Instagram excluded for now).
8. **Vertical Non-AI Instagram Cover / Shorts Thumbnail (`cover_ig_1080x1920.png` ONLY by default)** + `GENAI DISCLOSURE` check (`No` unless realistic cloned/synthetic people appear; documentary motion cards do not impersonate real people). Align key visual elements inside the centered `1080x1080` (`y=425..1495`) IG profile-grid safe zone; NEVER generate horizontal `1280x720` thumbnails unless explicitly rendering a 16:9 long-form video (`--include-yt-long`); and **NEVER use `"MaruGujarat"`, `marugujarat.in`, or MaruGujarat logos** on any generated thumbnail or cover.

---

## 5. Contextual Meme & GIF Governance (Zero Random Memes)

1. **Visual Verification Before Indexing:** Never catalog or guess a meme/GIF from filename alone. Always inspect frames (`read_file` on image or frame sheet) and record exact `visual_description`, `emotion_tags`, `context_keywords`, `when_to_use`, and `when_not_to_use_keywords` inside `assets/memes/index.json`.
2. **Hard Tone Exclusions (`when_not_to_use_keywords`):** Celebratory / money memes MUST be blocked on deadline-missed, rejected-list, negative-marking warning, or heartbreak beats; stressed/crying memes MUST be blocked on good-news/zero-fee beats.
3. **Deterministic Context Scoring:** Both `find-content` (`select_meme_context.py`) and `generate-reel` (`render_reel.py`) only bind a GIF/clip when its context score passes the threshold (`>= 4.0`). If no matching meme exists, omit the meme and render a kinetic `terminal_card` + `mascot` reaction instead.
4. **Never Bypass Login/CAPTCHA Gates:** If a reference board (like Pinterest without login) blocks scrolling or asset extraction behind a login gate, stop and ask the user to drop exported GIFs/MP4s into `assets/memes/inbox/` or use open zero-API sources (`Tenor`, `Imgflip`, `Wikimedia Commons`, `Mixkit`).

---

## 6. High-Retention Shorts Hook & Packaging Rules (Analytics-Backed)

Based on **Part 1 outperforming Parts 2 & 3** on Reels/Shorts:
1. **Every Part Must Work Standalone (`0–3s` Mass Hook):** Cold feed viewers have NOT seen Part 1. Never open Part 2 or Part 3 with dry rule/syllabus jargon alone — anchor the first 3 seconds with a broad trigger (**Post/Exam Name + Qualification + Payoff/Urgency**, e.g., `"12th Pass Officer Job: ₹56,100 salary — par yeh 1 age rule miss mat karna!"`).
2. **Put Salary / Qualification on Part 2 & 3 Covers & Titles Too:** `12TH PASS`, `GRADUATE`, `RS 56,100`, `394 POSTS` drive far higher CTR/thumb-stop than abstract labels like `DOB & PCM` or `900 + 900`.
3. **Reward Before Rules (`Payoff -> Twist -> Rule`):** Place an exciting payoff (`12th Appearing Allowed`, `Zero Fee`, `No Interview`, `₹56,100 Stipend`) in the first `12s` before warnings or negative marking.
4. **No Momentum-Killer Beats:** Never spend a full `3–5s` video beat saying *"details not disclosed in PDF"* — keep `[MISSING - NOT DISCLOSED]` flags in descriptions/scripts so video pacing never stalls.
5. **Part Number & Continuity Rule (Multi-Part Series):**
   - Always clearly state the **current part number** (e.g., `Part 1`, `Part 2`, `Part 3`).
   - If a **previous part exists (`Part > 1`)**, open the intro with a crisp 1-line recap of what was covered in the previous part alongside the standalone hook.
   - If a **next part exists**, close the outro by previewing what viewers will see in the next part.

---

## 7. Live API Intelligence Pre-Flight & Post-Publish Loop

Always feed insights from the 4 connected APIs (`YouTube Data`, `YouTube Analytics`, `Blogger`, `Google Search Console` — cataloged in `zzz-project-api.txt`) into every new Reel/Short:
1. **Pre-Flight Data Read:** Before scripting, read `style_bible/ANALYTICS_REPORT.md` & `style_bible/analytics_insights.json` (run `indic_tts\.venv\Scripts\python.exe scripts\analyze_channel.py --days 28` if older than ~24–48 hrs or missing).
2. **Retention Guardrail (`5s–12s` Bridge):** Put the highest-stakes number, trap, or eligibility payoff immediately in seconds `5–12` (our biggest observed drop-off window between `10%→25%`). Never stall after the hook with filler.
3. **Search-Intent Packaging:** Incorporate live winning **YT Search** and **Search Console** query patterns (e.g., `"form fill up"`, `"apply online"`, `"last date"`, `"eligibility"`, `"syllabus"`) into titles, Line 1 descriptions, tags, and Blogger headings — double-checking **zero stray/unrelated hashtags** in titles.
4. **Post-Publish Automation (`scripts/publish_yt_blogger.py`):** Publish Blogger (`LIVE` or `DRAFT` with clean official images appended after HTML) → upload YouTube Short → auto-sort into the right playlist(s) (`Gujarat Govt Jobs`, `All-India Jobs`, `Walk-In Interviews`, `Call Letters & Results`) → post or queue the live **Blogger post URL** comment.
