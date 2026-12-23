#!/usr/bin/env python3
"""Publish Sarkari Brief job posts to Blogger API v3 (with fetched official images appended
after the HTML content) and YouTube Data API v3 (uploading the Reel/Short and posting the
Blogger post URL as the comment). Instagram is intentionally NOT included for now.

Usage examples:
  # Dry run (builds blogger_post_with_images.html and previews exact YT/Blogger payload; no API calls):
  python scripts/publish_yt_blogger.py --job-dir "jobs/<slug>" --part 1 --dry-run

  # One-time OAuth login test (opens browser, saves token.json):
  python scripts/publish_yt_blogger.py --auth-only

  # Publish Blogger LIVE + Upload YouTube Short scheduled for 7:00 PM IST (13:30 UTC):
  python scripts/publish_yt_blogger.py --job-dir "jobs/<slug>" --part 1 --blogger-live --publish-at "2026-12-19T13:30:00Z"

  # Safe draft mode (Blogger draft + YouTube private draft):
  python scripts/publish_yt_blogger.py --job-dir "jobs/<slug>" --part 1

  # Post queued Blogger-URL comments once scheduled/private videos go public:
  python scripts/publish_yt_blogger.py --job-dir "jobs/<slug>" --post-pending-comments
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PLAYLISTS_CACHE = ROOT / "style_bible" / "yt_playlists.json"
DEFAULT_PLAYLISTS: list[tuple[str, str]] = [
    (
        "Gujarat Govt Jobs",
        "Verified Gujarat government job alerts, OJAS, GPSC, GSSSB, Gujarat Police, High Court & TET recruitment updates in 60 seconds by Sarkari Brief.",
    ),
    (
        "All-India Jobs",
        "Latest All-India government recruitment notifications covering UPSC, SSC, Railway (RRB), Banking, Defence, CAPF & PSU vacancies by Sarkari Brief.",
    ),
    (
        "Walk-In Interviews",
        "Urgent Gujarat & India government walk-in interview alerts with venue, reporting time, documents & salary details by Sarkari Brief.",
    ),
    (
        "Call Letters & Results",
        "Fast verified updates for admit cards, call letters, exam schedules, answer keys, merit lists & sarkari results by Sarkari Brief.",
    ),
]
BASE_SCOPES = [
    "https://www.googleapis.com/auth/blogger",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/webmasters.readonly",
]
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive.file"

BANNED_IMG_SUBSTRINGS = (
    "marugujarat",
    "indgovtjobs",
    "_qa_sheet",
    "_cover_",
    "timer_transition_strip",
)


def load_env_paths() -> tuple[str, Path, Path]:
    load_dotenv(ROOT / ".env")
    blog_id = os.getenv("BLOGGER_BLOG_ID", "").strip()
    secrets_raw = os.getenv("GOOGLE_CLIENT_SECRETS", "client_secrets.json").strip()
    token_raw = os.getenv("GOOGLE_TOKEN_FILE", "token.json").strip()
    secrets_path = Path(secrets_raw) if Path(secrets_raw).is_absolute() else (ROOT / secrets_raw)
    token_path = Path(token_raw) if Path(token_raw).is_absolute() else (ROOT / token_raw)
    return blog_id, secrets_path, token_path


def get_credentials(secrets_path: Path, token_path: Path, include_drive: bool = False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    scopes = list(BASE_SCOPES) + ([DRIVE_SCOPE] if include_drive else [])
    creds = None
    if token_path.exists():
        saved = json.loads(token_path.read_text(encoding="utf-8"))
        granted = set(saved.get("scopes") or [])
        if set(scopes).issubset(granted):
            creds = Credentials.from_authorized_user_file(str(token_path), scopes)
        else:
            missing = sorted(set(scopes) - granted)
            print(f"[Auth] Token missing new scopes ({', '.join(missing)}); launching re-consent...")
            creds = None

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:
            creds = None

    if not creds or not creds.valid:
        if not secrets_path.exists():
            raise SystemExit(
                f"Missing OAuth client secrets file: {secrets_path}\n"
                "Follow scripts/YT_BLOGGER_SETUP.md to create client_secrets.json."
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(secrets_path), scopes)
        creds = flow.run_local_server(port=0)

    token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds


def collect_clean_images(job_dir: Path) -> list[Path]:
    """Return deduplicated, clean official fetched images (zero MaruGujarat/QA sheets)."""
    img_dir = job_dir / "url_assets" / "images"
    if not img_dir.exists():
        return []
    seen_hashes: set[str] = set()
    kept: list[Path] = []
    for p in sorted(img_dir.iterdir()):
        if not p.is_file() or p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            continue
        low = p.name.lower()
        if any(bad in low for bad in BANNED_IMG_SUBSTRINGS):
            continue
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if digest in seen_hashes:
            continue
        seen_hashes.add(digest)
        kept.append(p)
    return kept


def compress_image_to_jpeg_bytes(img_path: Path, max_width: int = 1000, quality: int = 78) -> bytes:
    """Resize and convert image (handling RGBA safely on white bg) to compact JPEG bytes."""
    with Image.open(img_path) as im:
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            rgba = im.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        if im.width > max_width:
            new_h = max(1, int(round(im.height * (max_width / im.width))))
            im = im.resize((max_width, new_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True)
        return buf.getvalue()


def upload_image_to_drive(drive_svc, jpeg_bytes: bytes, name: str, folder_id: str) -> str:
    """Upload compressed JPEG to Google Drive folder and return public direct image URL."""
    from googleapiclient.http import MediaIoBaseUpload

    media = MediaIoBaseUpload(io.BytesIO(jpeg_bytes), mimetype="image/jpeg", resumable=False)
    meta = {"name": name, "parents": [folder_id]}
    created = drive_svc.files().create(body=meta, media_body=media, fields="id").execute()
    fid = created["id"]
    drive_svc.permissions().create(fileId=fid, body={"type": "anyone", "role": "reader"}).execute()
    return f"https://lh3.googleusercontent.com/d/{fid}"


def ensure_drive_folder(drive_svc, folder_name: str = "Sarkari Brief Blog Images") -> str:
    q = f"name = '{folder_name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    res = drive_svc.files().list(q=q, fields="files(id, name)", pageSize=5).execute()
    files = res.get("files", [])
    if files:
        return files[0]["id"]
    meta = {"name": folder_name, "mimeType": "application/vnd.google-apps.folder"}
    return drive_svc.files().create(body=meta, fields="id").execute()["id"]


def strip_existing_image_section(html: str) -> str:
    """Make image appending idempotent on repeated runs."""
    return re.sub(
        r"\s*(?:<hr\s*/?>\s*)?<!--\s*SARKARI_BRIEF_OFFICIAL_IMAGES_START\s*-->.*?<!--\s*SARKARI_BRIEF_OFFICIAL_IMAGES_END\s*-->\s*",
        "\n",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    ).strip()


def append_official_images_to_html(
    html: str,
    images: list[Path],
    drive_svc=None,
    max_width: int = 1000,
    quality: int = 78,
) -> tuple[str, list[dict]]:
    """Append clean fetched official notice images AFTER the Blogger HTML content."""
    base_html = strip_existing_image_section(html)
    if not images:
        return base_html, []

    folder_id = ensure_drive_folder(drive_svc) if drive_svc is not None else None
    figures: list[str] = []
    meta_out: list[dict] = []

    for idx, img_path in enumerate(images, 1):
        jpeg_bytes = compress_image_to_jpeg_bytes(img_path, max_width=max_width, quality=quality)
        alt_label = img_path.stem.replace("_", " ").replace("-", " ").title()
        if drive_svc is not None and folder_id is not None:
            src = upload_image_to_drive(drive_svc, jpeg_bytes, f"{img_path.stem}.jpg", folder_id)
            mode = "drive_url"
        else:
            b64 = base64.b64encode(jpeg_bytes).decode("ascii")
            src = f"data:image/jpeg;base64,{b64}"
            mode = "base64_inline"

        figures.append(
            f'<figure style="margin:18px 0; text-align:center;">\n'
            f'  <img src="{src}" alt="{alt_label}" loading="lazy" '
            f'style="max-width:100%; height:auto; border:1px solid #d1d5db; border-radius:6px;" />\n'
            f'  <figcaption style="font-size:13px; color:#4b5563; margin-top:6px;">{alt_label}</figcaption>\n'
            f'</figure>'
        )
        meta_out.append({"file": str(img_path.name), "jpeg_bytes": len(jpeg_bytes), "mode": mode, "idx": idx})

    block = (
        "\n\n<!-- SARKARI_BRIEF_OFFICIAL_IMAGES_START -->\n"
        "<hr />\n"
        "<section class=\"official-notice-images\">\n"
        "  <h2>Official Notification Images</h2>\n  "
        + "\n  ".join(figures)
        + "\n</section>\n"
        "<!-- SARKARI_BRIEF_OFFICIAL_IMAGES_END -->\n"
    )
    return base_html + block, meta_out


def extract_code_block_after(section_text: str, heading_pattern: str) -> str:
    m = re.search(
        heading_pattern + r".*?```[a-zA-Z]*\s*\n(.*?)```",
        section_text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return m.group(1).strip() if m else ""


def parse_publish_package(job_dir: Path, part_num: int) -> dict:
    """Extract YT title, description, tags (and Blogger fallbacks) from publish_package.md & manifest."""
    manifest_path = job_dir / "scripts" / "scripts_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    parts = manifest.get("parts", [])
    part_obj = next((p for p in parts if p.get("part_number") == part_num), parts[0] if parts else {})

    pkg_path = job_dir / "output" / f"part{part_num}_publish_package.md"
    if not pkg_path.exists():
        pkg_path = job_dir / "output" / "publish_package.md"

    yt_title = part_obj.get("title") or manifest.get("title") or job_dir.name
    yt_desc = ""
    yt_tags: list[str] = []

    if pkg_path.exists():
        md = pkg_path.read_text(encoding="utf-8")
        # Slice active Part section if multi-part publish_package.md
        part_sec = md
        if re.search(rf"^##\s+Part\s+{part_num}\b", md, flags=re.MULTILINE):
            start_m = re.search(rf"^##\s+Part\s+{part_num}\b.*$", md, flags=re.MULTILINE)
            if start_m:
                rest = md[start_m.start():]
                next_m = re.search(r"^##\s+Part\s+\d+\b", rest[10:], flags=re.MULTILINE)
                part_sec = rest[: next_m.start() + 10] if next_m else rest

        # Prefer Shorts Hook Title, then Search Title (handles markdown bold like **Title (44 chars):** `...`)
        t_match = re.search(
            r"(?:Shorts(?:\s+Hook)?\s+Title|Default\s+Main\s+Title)[^:\n]*:\**\s*`([^`]+)`",
            part_sec,
            flags=re.IGNORECASE,
        )
        if t_match:
            yt_title = t_match.group(1).strip()

        yt_desc = extract_code_block_after(part_sec, r"###\s+YouTube\s+Description")
        raw_tags = extract_code_block_after(part_sec, r"###\s+YouTube\s+(?:SEO\s+)?Tags")
        if raw_tags:
            yt_tags = [t.strip() for t in raw_tags.split(",") if t.strip()]

    # Enforce YouTube API length caps cleanly
    yt_title = yt_title[:100].strip()
    trimmed_tags: list[str] = []
    running = 0
    for t in yt_tags:
        add = len(t) + (2 if " " in t else 0) + (1 if trimmed_tags else 0)
        if running + add > 495:
            break
        trimmed_tags.append(t)
        running += add

    # Blogger labels fallback from YT tags (first 5 title-cased short labels)
    default_labels = []
    for t in trimmed_tags[:5]:
        lbl = t.replace(" 2026", "").replace(" 2027", "").title().strip()
        if lbl and lbl not in default_labels and len(lbl) <= 40:
            default_labels.append(lbl)
    if "Sarkari Brief" not in default_labels:
        default_labels.append("Sarkari Brief")

    return {
        "yt_title": yt_title,
        "yt_description": yt_desc,
        "yt_tags": trimmed_tags,
        "blogger_title": (manifest.get("title") or yt_title)[:150].strip(),
        "blogger_labels": default_labels,
        "pkg_path": str(pkg_path) if pkg_path.exists() else "",
    }


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {"posts": {}, "videos": {}, "pending_comments": []}


def save_state(state_path: Path, state: dict) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def publish_to_blogger(blogger_svc, blog_id: str, title: str, html_content: str, labels: list[str], is_draft: bool) -> dict:
    body = {
        "kind": "blogger#post",
        "title": title,
        "content": html_content,
        "labels": labels,
    }
    created = blogger_svc.posts().insert(blogId=blog_id, body=body, isDraft=is_draft).execute()
    return {
        "post_id": created.get("id", ""),
        "url": created.get("url", ""),
        "status": "DRAFT" if is_draft else created.get("status", "LIVE"),
        "title": created.get("title", title),
    }


def upload_to_youtube(
    yt_svc,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    privacy: str,
    publish_at: str | None,
    category_id: str = "27",
) -> dict:
    from googleapiclient.http import MediaFileUpload

    status_body: dict = {
        "privacyStatus": "private" if publish_at else privacy,
        "selfDeclaredMadeForKids": False,
    }
    if publish_at:
        status_body["publishAt"] = publish_at

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": category_id,
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi",
        },
        "status": status_body,
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
    req = yt_svc.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    return {
        "video_id": vid,
        "url": f"https://youtube.com/shorts/{vid}",
        "privacy": status_body["privacyStatus"],
        "publish_at": publish_at or "",
    }


def post_youtube_comment(yt_svc, video_id: str, comment_text: str) -> dict:
    body = {
        "snippet": {
            "videoId": video_id,
            "topLevelComment": {
                "snippet": {
                    "textOriginal": comment_text,
                }
            },
        }
    }
    resp = yt_svc.commentThreads().insert(part="snippet", body=body).execute()
    return {"comment_id": resp.get("id", ""), "video_id": video_id, "text": comment_text}


def classify_playlists(
    title: str,
    description: str = "",
    slug: str = "",
    tags: str = "",
    single: bool = False,
) -> list[str]:
    """Deterministically assign 1-2 Sarkari Brief playlists using title/slug as primary signal.

    Primary matching (title + slug) prevents false positives from body prose such as
    "bharti se pehle result chahiye", "passing cutoff", or Gujarat exam centres listed
    inside an All-India UPSC/NDA Short description.
    """
    primary = f"{title} {slug.replace('-', ' ').replace('_', ' ')}".lower()
    secondary = f"{description} {tags}".lower()
    chosen: list[str] = []

    is_call_or_result = bool(
        re.search(
            r"\b(?:call\s*letters?|admit\s*cards?|hall\s*tickets?|marks\s+declared|"
            r"results?\s+(?:declared|out|released|202\d)|final\s+results?|written\s+results?|"
            r"merit\s+lists?|answer\s+keys?|rejection\s+lists?|score\s*cards?|"
            r"cut[\s-]?off\s+lists?|provisional\s+lists?|selection\s+lists?|marks\s+202\d)\b",
            primary,
        )
    )
    is_walkin = bool(re.search(r"\b(?:walk[\s-]?in|walkin)\b", primary))

    gujarat_pat = re.compile(
        r"\b(?:gujarat|ojas|gpsc|gsssb|gpssb|gprb|lrb|lrbgujarat|gsrtc|tet[\s-]?1|tet[\s-]?i|tat|htat|"
        r"dgvcl|mgvcl|ugvcl|pgvcl|ahmedabad|surat|rajkot|vadodara|gandhinagar|bjmc|psi\s+cadre|"
        r"lokrakshak|high\s+court\s+of\s+gujarat|gujarat\s+high\s+court|hc[\s-]?ojas|seb|"
        r"rajya\s+pariksha)\b"
    )
    all_india_pat = re.compile(
        r"\b(?:upsc|ssc|rrb|railways?|ibps|sbi|rbi|nda|cds|ssb|bsf|cisf|crpf|itbp|"
        r"iffco|aiims|mha|ministry\s+of\s+home\s+affairs|deputation|all[\s-]?india|"
        r"central\s+govt|sashastra\s+seema\s+bal|afcat|indian\s+(?:army|navy|air\s*force)|"
        r"drdo|isro|ntpc|ongc|bhel|gail)\b"
    )

    is_gujarat_primary = bool(gujarat_pat.search(primary))
    is_all_india_primary = bool(all_india_pat.search(primary))
    is_gujarat_secondary = bool(gujarat_pat.search(secondary))
    is_all_india_secondary = bool(all_india_pat.search(secondary))

    if is_call_or_result:
        chosen.append("Call Letters & Results")
    if is_walkin:
        chosen.append("Walk-In Interviews")

    # Prefer All-India when title/slug explicitly names an All-India body (e.g., UPSC NDA, SSB)
    # even if the description mentions Gujarat exam centres.
    if is_all_india_primary and not is_gujarat_primary:
        chosen.append("All-India Jobs")
    elif is_gujarat_primary:
        chosen.append("Gujarat Govt Jobs")
    elif is_all_india_secondary and not is_gujarat_secondary:
        chosen.append("All-India Jobs")
    elif is_gujarat_secondary:
        chosen.append("Gujarat Govt Jobs")
    elif not chosen:
        chosen.append("All-India Jobs")

    if single:
        return chosen[:1]
    return chosen[:2]


def ensure_playlists(yt_svc) -> dict[str, str]:
    """Fetch existing channel playlists, create any missing default ones, and cache IDs."""
    existing_resp = yt_svc.playlists().list(part="snippet,status", mine=True, maxResults=50).execute()
    by_lower: dict[str, tuple[str, str]] = {}
    for item in existing_resp.get("items", []):
        title = item["snippet"]["title"].strip()
        by_lower[title.lower()] = (title, item["id"])

    mapping: dict[str, str] = {}
    created_now: list[str] = []
    for name, desc in DEFAULT_PLAYLISTS:
        hit = by_lower.get(name.lower())
        if hit:
            mapping[name] = hit[1]
        else:
            body = {
                "snippet": {"title": name, "description": desc, "defaultLanguage": "hi"},
                "status": {"privacyStatus": "public"},
            }
            created = yt_svc.playlists().insert(part="snippet,status", body=body).execute()
            mapping[name] = created["id"]
            created_now.append(name)

    PLAYLISTS_CACHE.parent.mkdir(parents=True, exist_ok=True)
    PLAYLISTS_CACHE.write_text(
        json.dumps({"playlists": mapping, "created_last_run": created_now}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return mapping


def get_playlist_video_ids(yt_svc, playlist_id: str) -> set[str]:
    vids: set[str] = set()
    page_token = None
    while True:
        res = yt_svc.playlistItems().list(
            part="contentDetails",
            playlistId=playlist_id,
            maxResults=50,
            pageToken=page_token,
        ).execute()
        for it in res.get("items", []):
            vid = it["contentDetails"].get("videoId")
            if vid:
                vids.add(vid)
        page_token = res.get("nextPageToken")
        if not page_token:
            break
    return vids


def add_video_to_playlists(yt_svc, video_id: str, target_names: list[str], playlist_map: dict[str, str]) -> list[dict]:
    results: list[dict] = []
    for name in target_names:
        pid = playlist_map.get(name)
        if not pid:
            continue
        existing = get_playlist_video_ids(yt_svc, pid)
        if video_id in existing:
            results.append({"playlist": name, "playlist_id": pid, "status": "already_in_playlist"})
            continue
        body = {
            "snippet": {
                "playlistId": pid,
                "resourceId": {"kind": "youtube#video", "videoId": video_id},
            }
        }
        yt_svc.playlistItems().insert(part="snippet", body=body).execute()
        results.append({"playlist": name, "playlist_id": pid, "status": "added"})
    return results


def sort_existing_uploads(yt_svc, playlist_map: dict[str, str], single: bool = False) -> list[dict]:
    ch = yt_svc.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items: list[dict] = []
    page_token = None
    while True:
        res = yt_svc.playlistItems().list(
            part="snippet", playlistId=uploads_pl, maxResults=50, pageToken=page_token
        ).execute()
        items.extend(res.get("items", []))
        page_token = res.get("nextPageToken")
        if not page_token:
            break

    # Pre-load existing members of each target playlist once to save quota
    members_cache = {name: get_playlist_video_ids(yt_svc, pid) for name, pid in playlist_map.items()}
    summary: list[dict] = []
    for it in items:
        vid = it["snippet"]["resourceId"]["videoId"]
        title = it["snippet"].get("title", "")
        desc = it["snippet"].get("description", "")
        targets = classify_playlists(title=title, description=desc, single=single)
        actions = []
        for name in targets:
            pid = playlist_map.get(name)
            if not pid:
                continue
            if vid in members_cache[name]:
                actions.append({"playlist": name, "status": "already_in_playlist"})
            else:
                body = {
                    "snippet": {
                        "playlistId": pid,
                        "resourceId": {"kind": "youtube#video", "videoId": vid},
                    }
                }
                yt_svc.playlistItems().insert(part="snippet", body=body).execute()
                members_cache[name].add(vid)
                actions.append({"playlist": name, "status": "added"})
        summary.append({"video_id": vid, "title": title, "playlists": actions})
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Publish job post to Blogger (with official images appended) & YouTube Shorts (commenting Blogger URL).")
    ap.add_argument("--job-dir", help="Path to jobs/<slug>")
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--auth-only", action="store_true", help="Run OAuth login once and save token.json")
    ap.add_argument("--dry-run", action="store_true", help="Build blogger_post_with_images.html and preview payloads without API calls")
    ap.add_argument("--drive-images", action="store_true", help="Upload official images to Google Drive instead of inline base64")
    ap.add_argument("--blogger-live", action="store_true", help="Publish Blogger post LIVE (default: safe DRAFT)")
    ap.add_argument("--blogger-title", default="", help="Override Blogger post title")
    ap.add_argument("--blogger-labels", default="", help="Comma-separated Blogger labels override")
    ap.add_argument("--blogger-url", default="", help="Use an existing Blogger URL instead of creating a post")
    ap.add_argument("--skip-blogger", action="store_true")
    ap.add_argument("--skip-yt", action="store_true")
    ap.add_argument("--yt-privacy", choices=["private", "unlisted", "public"], default="private")
    ap.add_argument("--publish-at", default="", help="ISO-8601 UTC schedule time, e.g. 2026-12-19T13:30:00Z")
    ap.add_argument("--comment-prefix", default="", help="Optional prefix before Blogger URL in YT comment (default: URL only)")
    ap.add_argument("--post-pending-comments", action="store_true", help="Post queued Blogger-URL comments once videos are public")
    ap.add_argument("--ensure-playlists", action="store_true", help="Create/sync the 4 Sarkari Brief playlists on YouTube")
    ap.add_argument("--sort-existing", action="store_true", help="Sort existing uploads on @sarkaribrief into the 4 playlists")
    ap.add_argument("--playlist", default="", help="Manual playlist name override on upload (comma-separated allowed)")
    ap.add_argument("--single-playlist", action="store_true", help="Assign only the primary playlist instead of up to 2")
    ap.add_argument("--no-playlist", action="store_true", help="Skip auto-playlist assignment on upload")
    ap.add_argument("--max-img-width", type=int, default=1000)
    args = ap.parse_args()

    blog_id, secrets_path, token_path = load_env_paths()

    if args.auth_only:
        creds = get_credentials(secrets_path, token_path, include_drive=args.drive_images)
        print(json.dumps({"auth_ok": True, "token_file": str(token_path), "valid": creds.valid}, indent=2))
        return

    if args.ensure_playlists or args.sort_existing:
        from googleapiclient.discovery import build

        creds = get_credentials(secrets_path, token_path, include_drive=False)
        yt_svc = build("youtube", "v3", credentials=creds)
        pmap = ensure_playlists(yt_svc)
        out_pl: dict = {"playlists": pmap}
        if args.sort_existing:
            out_pl["sorted_videos"] = sort_existing_uploads(yt_svc, pmap, single=args.single_playlist)
        print(json.dumps(out_pl, indent=2, ensure_ascii=False))
        return

    if not args.job_dir:
        ap.error("--job-dir is required unless --auth-only is specified")

    job_dir = Path(args.job_dir).resolve()
    out_dir = job_dir / "output"
    state_path = out_dir / "published_state.json"
    state = load_state(state_path)

    # Flush queued comments mode
    if args.post_pending_comments:
        from googleapiclient.discovery import build

        creds = get_credentials(secrets_path, token_path, include_drive=False)
        yt_svc = build("youtube", "v3", credentials=creds)
        remaining = []
        posted = []
        for item in state.get("pending_comments", []):
            try:
                res = post_youtube_comment(yt_svc, item["video_id"], item["comment_text"])
                posted.append(res)
            except Exception as e:
                item["last_error"] = str(e)
                remaining.append(item)
        state["pending_comments"] = remaining
        save_state(state_path, state)
        print(json.dumps({"posted": posted, "remaining_pending": len(remaining)}, indent=2))
        return

    meta = parse_publish_package(job_dir, args.part)
    blogger_html_path = out_dir / "blogger_post.html"
    video_path = out_dir / f"part{args.part}_9x16.mp4"
    blogger_title = args.blogger_title.strip() or meta["blogger_title"]
    blogger_labels = [x.strip() for x in args.blogger_labels.split(",") if x.strip()] if args.blogger_labels else meta["blogger_labels"]

    clean_imgs = collect_clean_images(job_dir)
    blogger_out_html_path = out_dir / "blogger_post_with_images.html"

    # Build preview / dry-run HTML with inline base64 official images appended AFTER content
    if args.dry_run:
        if not blogger_html_path.exists():
            raise SystemExit(f"Missing {blogger_html_path}")
        raw_html = blogger_html_path.read_text(encoding="utf-8")
        final_html, img_meta = append_official_images_to_html(
            raw_html, clean_imgs, drive_svc=None, max_width=args.max_img_width
        )
        blogger_out_html_path.write_text(final_html, encoding="utf-8")
        demo_blogger_url = args.blogger_url or state.get("posts", {}).get("main", {}).get("url") or "<BLOGGER_POST_URL>"
        comment_preview = f"{args.comment_prefix}{demo_blogger_url}"
        if args.playlist:
            target_playlists = [x.strip() for x in args.playlist.split(",") if x.strip()]
        else:
            target_playlists = classify_playlists(
                title=meta["yt_title"],
                description=meta["yt_description"],
                slug=job_dir.name,
                tags=" ".join(meta["yt_tags"]),
                single=args.single_playlist,
            )

        print(
            json.dumps(
                {
                    "dry_run": True,
                    "blogger_title": blogger_title,
                    "blogger_labels": blogger_labels,
                    "blogger_mode": "LIVE" if args.blogger_live else "DRAFT",
                    "blogger_html_out": str(blogger_out_html_path),
                    "blogger_html_bytes": len(final_html.encode("utf-8")),
                    "official_images_appended": img_meta,
                    "yt_video": str(video_path),
                    "yt_video_exists": video_path.exists(),
                    "yt_title": meta["yt_title"],
                    "yt_tags_count": len(meta["yt_tags"]),
                    "yt_privacy": "private (scheduled)" if args.publish_at else args.yt_privacy,
                    "yt_publish_at": args.publish_at,
                    "yt_auto_playlists": [] if args.no_playlist else target_playlists,
                    "yt_comment_text": comment_preview,
                    "note": "YouTube Data API posts the comment; pinning still takes 1 click in YouTube Studio.",
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return

    # Live API flow
    from googleapiclient.discovery import build

    creds = get_credentials(secrets_path, token_path, include_drive=args.drive_images)
    drive_svc = build("drive", "v3", credentials=creds) if args.drive_images else None
    result: dict = {}

    blogger_url = args.blogger_url.strip()
    if not args.skip_blogger and not blogger_url:
        if not blog_id:
            raise SystemExit("BLOGGER_BLOG_ID is empty in .env. Add your numeric Blogger Blog ID first.")
        if not blogger_html_path.exists():
            raise SystemExit(f"Missing {blogger_html_path}")
        raw_html = blogger_html_path.read_text(encoding="utf-8")
        final_html, img_meta = append_official_images_to_html(
            raw_html, clean_imgs, drive_svc=drive_svc, max_width=args.max_img_width
        )
        blogger_out_html_path.write_text(final_html, encoding="utf-8")
        blogger_svc = build("blogger", "v3", credentials=creds)
        post_res = publish_to_blogger(
            blogger_svc, blog_id, blogger_title, final_html, blogger_labels, is_draft=(not args.blogger_live)
        )
        post_res["images_appended"] = img_meta
        state.setdefault("posts", {})["main"] = post_res
        save_state(state_path, state)
        blogger_url = post_res["url"]
        result["blogger"] = post_res
    elif not blogger_url:
        blogger_url = state.get("posts", {}).get("main", {}).get("url", "")

    if not args.skip_yt:
        if not video_path.exists():
            raise SystemExit(f"Missing video file: {video_path}")
        yt_svc = build("youtube", "v3", credentials=creds)
        yt_res = upload_to_youtube(
            yt_svc,
            video_path,
            meta["yt_title"],
            meta["yt_description"],
            meta["yt_tags"],
            args.yt_privacy,
            args.publish_at or None,
        )
        # Auto-sort into Sarkari Brief playlists (idempotent, max 2 playlists by default)
        if not args.no_playlist:
            pmap = ensure_playlists(yt_svc)
            if args.playlist:
                target_playlists = [x.strip() for x in args.playlist.split(",") if x.strip()]
            else:
                target_playlists = classify_playlists(
                    title=meta["yt_title"],
                    description=meta["yt_description"],
                    slug=job_dir.name,
                    tags=" ".join(meta["yt_tags"]),
                    single=args.single_playlist,
                )
            yt_res["playlists"] = add_video_to_playlists(yt_svc, yt_res["video_id"], target_playlists, pmap)
        # Comment = Blogger post link ONLY (not generic question comment)
        if blogger_url:
            comment_text = f"{args.comment_prefix}{blogger_url}"
            if yt_res["privacy"] == "public":
                try:
                    c_res = post_youtube_comment(yt_svc, yt_res["video_id"], comment_text)
                    yt_res["comment"] = {"status": "posted", **c_res}
                except Exception as e:
                    state.setdefault("pending_comments", []).append(
                        {"video_id": yt_res["video_id"], "comment_text": comment_text, "last_error": str(e)}
                    )
                    yt_res["comment"] = {"status": "pending_retry", "text": comment_text, "error": str(e)}
            else:
                state.setdefault("pending_comments", []).append(
                    {"video_id": yt_res["video_id"], "comment_text": comment_text}
                )
                yt_res["comment"] = {
                    "status": "pending_until_public",
                    "text": comment_text,
                    "how_to_post_later": f'python scripts/publish_yt_blogger.py --job-dir "{args.job_dir}" --post-pending-comments',
                }
        else:
            yt_res["comment"] = {"status": "skipped_no_blogger_url"}

        state.setdefault("videos", {})[f"part{args.part}"] = yt_res
        save_state(state_path, state)
        result["youtube"] = yt_res

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
