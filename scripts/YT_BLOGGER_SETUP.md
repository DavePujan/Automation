# YouTube Data API v3 + Blogger API v3 Setup (One-Time, Free)

This connects **YouTube Shorts** and **Blogger** (`publish_yt_blogger.py`) using a single free Google Cloud OAuth 2.0 desktop credential. **Instagram is intentionally excluded for now.**

## Step 1: Create Google Cloud Project & Enable APIs (3 min)
1. Open https://console.cloud.google.com/ and create/select a project (e.g., `Sarkari Brief Publisher`).
2. Go to **APIs & Services -> Library** and enable:
   - **YouTube Data API v3**
   - **Blogger API v3**
   - *(Optional)* **Google Drive API** — only if you plan to use `--drive-images` instead of inline compressed base64 images.

## Step 2: Create OAuth 2.0 Desktop Client (`client_secrets.json`)
1. Go to **APIs & Services -> OAuth consent screen** (or **Google Auth platform**):
   - User Type: **External**
   - Fill App Name (`Sarkari Brief Publisher`) and your email
   - Under **Test users**, add your YouTube/Blogger Google email address (`business.sarkarinbrief@gmail.com` or whichever owns `@sarkaribrief` and your Blogger blog)
2. Go to **Credentials -> Create Credentials -> OAuth client ID**:
   - Application type: **Desktop app**
   - Download the JSON file and save it at:
     `c:\zz_ALL\Content Creation\Automation\client_secrets.json` *(already in `.gitignore`)*

## Step 3: Add Your Blogger Numeric Blog ID to `.env`
1. Open https://www.blogger.com -> select your **Sarkari Brief** blog.
2. Copy the numeric ID from the browser URL bar:
   `https://www.blogger.com/blog/posts/<BLOG_ID>`
3. Paste it into `.env`:
   ```env
   BLOGGER_BLOG_ID=<YOUR_NUMERIC_ID>
   ```

## Step 4: One-Time Login
Run:
```powershell
& "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --auth-only
```
This opens your browser once and saves `token.json` locally *(already in `.gitignore`)*.

## Step 5: Daily Usage Commands
- **Dry-run preview (no API calls, builds `blogger_post_with_images.html`):**
  ```powershell
  & "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --job-dir "jobs/<slug>" --part 1 --dry-run
  ```
- **Safe draft mode (Blogger DRAFT + YouTube PRIVATE):**
  ```powershell
  & "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --job-dir "jobs/<slug>" --part 1
  ```
- **Publish Blogger LIVE + Schedule YouTube Short (e.g., 7:00 PM IST = `13:30:00Z` UTC):**
  ```powershell
  & "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --job-dir "jobs/<slug>" --part 1 --blogger-live --publish-at "2026-12-19T13:30:00Z"
  ```
- **Post queued Blogger-URL comments after scheduled/private Shorts go live:**
  ```powershell
  & "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --job-dir "jobs/<slug>" --post-pending-comments
  ```

## Notes
- **YouTube Comment:** Always posts **the Blogger post URL** (not generic prompt comments). Pinning the comment takes 1 click in YouTube Studio (not exposed in YouTube Data API v3).
- **Blogger Images:** Automatically appends clean fetched official images from `jobs/<slug>/url_assets/images/` **after the HTML content** (deduplicated, zero MaruGujarat/third-party watermarks, compressed to `<= 1000px` JPEG).
- **Public YouTube Uploads:** Unaudited Google Cloud OAuth apps lock uploads to `private` until Google approves your API compliance review; you can still upload safely as `private` drafts and publish/schedule in 1 click inside YouTube Studio.

---

## Analytics & SEO Feedback (`YouTube Analytics API` + `Google Search Console API`)
1. In **Google Cloud Console → APIs & Services → Library**, enable:
   - **YouTube Analytics API**
   - **Google Search Console API**
2. Make sure `https://sarkaribrief1.blogspot.com/` is added & verified in **Google Search Console** (`https://search.google.com/search-console`, auto-verifies via your Blogger Google account!).
3. Re-authorize once (picks up the 3 new read-only scopes: `youtube.readonly`, `yt-analytics.readonly`, `webmasters.readonly`):
   ```powershell
   & "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --auth-only
   ```
4. Pull live stats, retention checkpoints, traffic sources, and top YouTube + Google queries into `style_bible/ANALYTICS_REPORT.md` & `style_bible/analytics_insights.json`:
   ```powershell
   & "indic_tts\.venv\Scripts\python.exe" scripts\analyze_channel.py --days 28
   ```

---

## Auto-Playlist Sorting (`playlistItems.insert` — Already Enabled!)
The 4 core playlists are cached in `style_bible/yt_playlists.json`:
- `Gujarat Govt Jobs`
- `All-India Jobs`
- `Walk-In Interviews`
- `Call Letters & Results`

Every upload via `publish_yt_blogger.py` automatically sorts into up to 2 matching playlists (idempotent, never duplicates). Useful flags:
```powershell
# Create/sync the 4 playlists:
& "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --ensure-playlists

# Sort all existing channel uploads into the 4 playlists:
& "indic_tts\.venv\Scripts\python.exe" scripts\publish_yt_blogger.py --sort-existing

# Optional upload overrides:
#   --playlist "Gujarat Govt Jobs"
#   --single-playlist
#   --no-playlist
```
