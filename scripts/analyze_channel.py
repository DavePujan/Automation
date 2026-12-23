#!/usr/bin/env python3
"""Pull live YouTube Data API stats, YouTube Analytics API retention/traffic/search queries,
and Google Search Console API query/page performance for Sarkari Brief.

Writes:
  - style_bible/analytics_insights.json
  - style_bible/ANALYTICS_REPORT.md

Usage:
  & "indic_tts\\.venv\\Scripts\\python.exe" scripts\\analyze_channel.py --days 28
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from publish_yt_blogger import get_credentials, load_env_paths


def parse_iso_duration(iso_str: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso_str or "")
    if not m:
        return 0
    h, mn, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mn * 60 + s


def build_local_video_map() -> dict[str, dict]:
    """Map published YouTube video_id -> local slug/part/voice metadata if available."""
    mapping: dict[str, dict] = {}
    jobs_dir = ROOT / "jobs"
    if not jobs_dir.exists():
        return mapping
    for state_file in jobs_dir.glob("*/output/published_state.json"):
        try:
            st = json.loads(state_file.read_text(encoding="utf-8"))
            job_dir = state_file.parent.parent
            for part_key, vinfo in (st.get("videos") or {}).items():
                vid = vinfo.get("video_id")
                if not vid:
                    continue
                voice = ""
                tjson = job_dir / "media" / f"{part_key}_audio" / "timings.json"
                if tjson.exists():
                    tj = json.loads(tjson.read_text(encoding="utf-8"))
                    voice = tj.get("voice") or tj.get("primary_voice") or ""
                mapping[vid] = {"slug": job_dir.name, "part": part_key, "voice": voice}
        except Exception:
            continue
    return mapping


def fetch_youtube_live_videos(yt_svc, max_results: int = 50) -> tuple[dict, list[dict]]:
    ch_resp = yt_svc.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()
    items = ch_resp.get("items", [])
    if not items:
        return {}, []
    ch = items[0]
    channel_info = {
        "id": ch["id"],
        "title": ch["snippet"].get("title", ""),
        "handle": ch["snippet"].get("customUrl", ""),
        "subscribers": int(ch["statistics"].get("subscriberCount", 0)),
        "total_views": int(ch["statistics"].get("viewCount", 0)),
        "video_count": int(ch["statistics"].get("videoCount", 0)),
    }
    uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    video_ids: list[str] = []
    page_token = None
    while len(video_ids) < max_results:
        pl = yt_svc.playlistItems().list(
            part="contentDetails",
            playlistId=uploads_pl,
            maxResults=min(50, max_results - len(video_ids)),
            pageToken=page_token,
        ).execute()
        for it in pl.get("items", []):
            vid = it["contentDetails"].get("videoId")
            if vid:
                video_ids.append(vid)
        page_token = pl.get("nextPageToken")
        if not page_token:
            break

    videos: list[dict] = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i : i + 50]
        vr = yt_svc.videos().list(part="snippet,statistics,contentDetails,status", id=",".join(batch)).execute()
        for v in vr.get("items", []):
            st = v.get("statistics", {})
            videos.append({
                "video_id": v["id"],
                "title": v["snippet"].get("title", ""),
                "published_at": v["snippet"].get("publishedAt", ""),
                "privacy": v.get("status", {}).get("privacyStatus", ""),
                "duration_s": parse_iso_duration(v.get("contentDetails", {}).get("duration", "")),
                "views": int(st.get("viewCount", 0)),
                "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)),
            })
    videos.sort(key=lambda x: x["views"], reverse=True)
    return channel_info, videos


def safe_yta_query(yta_svc, retries: int = 3, **kwargs) -> list[dict]:
    import time
    from googleapiclient.errors import HttpError

    last_err = None
    for attempt in range(retries):
        try:
            resp = yta_svc.reports().query(**kwargs).execute()
            headers = [h["name"] for h in resp.get("columnHeaders", [])]
            return [dict(zip(headers, row)) for row in resp.get("rows", [])]
        except HttpError as e:
            last_err = e
            if e.resp.status in (429, 500, 503) and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    raise last_err  # pragma: no cover


def fetch_youtube_analytics(yta_svc, start_date: str, end_date: str, top_video_ids: list[str], top_retention: int = 5) -> dict:
    out: dict = {"date_range": {"start": start_date, "end": end_date}}
    # 1. Channel summary
    summary_rows = safe_yta_query(
        yta_svc,
        ids="channel==MINE",
        startDate=start_date,
        endDate=end_date,
        metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained,subscribersLost",
    )
    out["summary"] = summary_rows[0] if summary_rows else {}

    # 2. Per-video performance
    out["videos"] = safe_yta_query(
        yta_svc,
        ids="channel==MINE",
        startDate=start_date,
        endDate=end_date,
        dimensions="video",
        metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained",
        sort="-views",
        maxResults=25,
    )

    # 3. Traffic sources
    out["traffic_sources"] = safe_yta_query(
        yta_svc,
        ids="channel==MINE",
        startDate=start_date,
        endDate=end_date,
        dimensions="insightTrafficSourceType",
        metrics="views,estimatedMinutesWatched",
        sort="-views",
    )

    # 4. Top YouTube search terms
    try:
        out["search_terms"] = safe_yta_query(
            yta_svc,
            ids="channel==MINE",
            startDate=start_date,
            endDate=end_date,
            dimensions="insightTrafficSourceDetail",
            filters="insightTrafficSourceType==YT_SEARCH",
            metrics="views,estimatedMinutesWatched",
            sort="-views",
            maxResults=20,
        )
    except Exception as e:
        out["search_terms"] = []
        out["search_terms_note"] = str(e)

    # 5. Audience retention curves for top videos
    retention: dict[str, dict] = {}
    for vid in top_video_ids[:top_retention]:
        try:
            rows = safe_yta_query(
                yta_svc,
                ids="channel==MINE",
                startDate=start_date,
                endDate=end_date,
                dimensions="elapsedVideoTimeRatio",
                filters=f"video=={vid}",
                metrics="audienceWatchRatio,relativeRetentionPerformance",
                sort="elapsedVideoTimeRatio",
            )
            if rows:
                # Key checkpoints: ~10% (hook), ~25%, ~50%, ~75%, ~95%
                def nearest(ratio: float):
                    return min(rows, key=lambda r: abs(float(r["elapsedVideoTimeRatio"]) - ratio))

                retention[vid] = {
                    "points_count": len(rows),
                    "checkpoints": {
                        "10%": round(float(nearest(0.10)["audienceWatchRatio"]) * 100, 1),
                        "25%": round(float(nearest(0.25)["audienceWatchRatio"]) * 100, 1),
                        "50%": round(float(nearest(0.50)["audienceWatchRatio"]) * 100, 1),
                        "75%": round(float(nearest(0.75)["audienceWatchRatio"]) * 100, 1),
                        "95%": round(float(nearest(0.95)["audienceWatchRatio"]) * 100, 1),
                    },
                }
        except Exception:
            continue
    out["retention_curves"] = retention
    return out


def fetch_search_console(gsc_svc, preferred_site: str, start_date: str, end_date: str) -> dict:
    sites_resp = gsc_svc.sites().list().execute()
    entries = sites_resp.get("siteEntry", [])
    available = [e["siteUrl"] for e in entries]
    if not available:
        return {
            "status": "no_verified_sites",
            "message": "No verified properties found in Google Search Console for this Google account. Add & verify https://sarkaribrief1.blogspot.com/ at https://search.google.com/search-console",
            "available_sites": [],
        }

    chosen = ""
    if preferred_site:
        for s in available:
            if preferred_site.rstrip("/").lower() in s.rstrip("/").lower() or s.rstrip("/").lower() in preferred_site.rstrip("/").lower():
                chosen = s
                break
    if not chosen:
        chosen = available[0]

    def query_gsc(dims: list[str], row_limit: int = 20) -> list[dict]:
        resp = gsc_svc.searchanalytics().query(
            siteUrl=chosen,
            body={
                "startDate": start_date,
                "endDate": end_date,
                "dimensions": dims,
                "rowLimit": row_limit,
            },
        ).execute()
        rows_out = []
        for r in resp.get("rows", []):
            rows_out.append({
                dims[0]: r["keys"][0],
                "clicks": r.get("clicks", 0),
                "impressions": r.get("impressions", 0),
                "ctr_pct": round(r.get("ctr", 0.0) * 100, 2),
                "position": round(r.get("position", 0.0), 1),
            })
        return rows_out

    return {
        "status": "ok",
        "site_url": chosen,
        "available_sites": available,
        "date_range": {"start": start_date, "end": end_date},
        "top_queries": query_gsc(["query"], 25),
        "top_pages": query_gsc(["page"], 20),
    }


def render_markdown_report(data: dict) -> str:
    ch = data.get("youtube_live", {}).get("channel", {})
    videos = data.get("youtube_live", {}).get("videos", [])
    yta = data.get("youtube_analytics", {})
    gsc = data.get("search_console", {})
    dr = data.get("date_range", {})

    lines = [
        f"# Sarkari Brief — Analytics Report ({dr.get('start')} to {dr.get('end')})",
        "",
        f"- **Generated:** `{data.get('generated_at')}`",
        f"- **Channel:** `{ch.get('title', 'Sarkari Brief')}` ({ch.get('handle', '@sarkaribrief')}) — **{ch.get('subscribers', 0)}** subs | **{ch.get('total_views', 0)}** views | **{ch.get('video_count', 0)}** videos",
        "",
        "## 1. YouTube Analytics Summary *(24–72 hr lag)*",
    ]
    if yta.get("error"):
        lines.append(f"- ⚠️ Error: `{yta['error']}`")
    else:
        sm = yta.get("summary") or {}
        if sm:
            lines.extend([
                f"- Views: **{sm.get('views', 0)}** | Watch Minutes: **{sm.get('estimatedMinutesWatched', 0)}**",
                f"- Avg View Duration: **{sm.get('averageViewDuration', 0)}s** | Avg View %: **{sm.get('averageViewPercentage', 0)}%**",
                f"- Likes: **{sm.get('likes', 0)}** | Comments: **{sm.get('comments', 0)}** | Shares: **{sm.get('shares', 0)}** | Subs Gained: **{sm.get('subscribersGained', 0)}**",
            ])
        else:
            lines.append("- No analytics rows returned yet (normal for newly uploaded videos inside the 24–72 hr lag window).")

        lines.extend(["", "### Traffic Sources"])
        for ts in yta.get("traffic_sources") or []:
            lines.append(f"- `{ts.get('insightTrafficSourceType')}`: **{ts.get('views', 0)}** views ({ts.get('estimatedMinutesWatched', 0)} min)")

        lines.extend(["", "### Top YouTube Search Terms"])
        terms = yta.get("search_terms") or []
        if terms:
            for t in terms[:15]:
                lines.append(f"- `{t.get('insightTrafficSourceDetail')}` — **{t.get('views', 0)}** views")
        else:
            lines.append("- *(No search term rows yet)*")

        ret = yta.get("retention_curves") or {}
        if ret:
            lines.extend(["", "### Audience Retention Checkpoints (Top Videos)"])
            for vid, rdata in ret.items():
                cp = rdata["checkpoints"]
                lines.append(f"- `{vid}`: 10%=**{cp['10%']}%** | 25%=**{cp['25%']}%** | 50%=**{cp['50%']}%** | 75%=**{cp['75%']}%** | 95%=**{cp['95%']}%**")

    lines.extend(["", "## 2. Live YouTube Video Stats *(Instant)*"])
    if videos:
        lines.append("| Views | Likes | Comments | Dur (s) | Voice | Title |")
        lines.append("|---:|---:|---:|---:|---|---|")
        for v in videos[:20]:
            voice = (v.get("local_meta") or {}).get("voice") or "-"
            lines.append(f"| {v['views']} | {v['likes']} | {v['comments']} | {v['duration_s']} | {voice} | {v['title'][:55]} |")
    else:
        lines.append("- *(No videos returned yet)*")

    lines.extend(["", "## 3. Google Search Console (`sarkaribrief1.blogspot.com`)"])
    if gsc.get("error"):
        lines.append(f"- ⚠️ Error: `{gsc['error']}`")
    elif gsc.get("status") != "ok":
        lines.append(f"- Status: `{gsc.get('status')}` — {gsc.get('message', '')}")
    else:
        lines.append(f"- Property: `{gsc.get('site_url')}`")
        lines.extend(["", "### Top Google Search Queries"])
        qrows = gsc.get("top_queries") or []
        if qrows:
            lines.append("| Query | Clicks | Impressions | CTR % | Avg Pos |")
            lines.append("|---|---:|---:|---:|---:|")
            for q in qrows[:15]:
                lines.append(f"| {q['query']} | {q['clicks']} | {q['impressions']} | {q['ctr_pct']}% | {q['position']} |")
        else:
            lines.append("- *(No Search Console query rows yet — data appears a few days after indexing)*")

        lines.extend(["", "### Top Blog Pages"])
        prows = gsc.get("top_pages") or []
        if prows:
            for pg in prows[:10]:
                lines.append(f"- `{pg['page']}` — **{pg['clicks']}** clicks / **{pg['impressions']}** impr (pos {pg['position']})")
        else:
            lines.append("- *(No page rows yet)*")

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Pull YouTube Data/Analytics + Google Search Console insights.")
    ap.add_argument("--days", type=int, default=28, help="Lookback window in days (default: 28)")
    ap.add_argument("--site-url", default="", help="Override GSC_SITE_URL from .env")
    ap.add_argument("--top-retention", type=int, default=5, help="Max top videos to fetch retention curves for")
    ap.add_argument("--skip-yt", action="store_true")
    ap.add_argument("--skip-gsc", action="store_true")
    args = ap.parse_args()

    _, secrets_path, token_path = load_env_paths()
    gsc_site = args.site_url.strip() or os.getenv("GSC_SITE_URL", "https://sarkaribrief1.blogspot.com/").strip()

    end_d = dt.date.today()
    start_d = end_d - dt.timedelta(days=max(1, args.days))
    start_s, end_s = start_d.isoformat(), end_d.isoformat()

    from googleapiclient.discovery import build

    creds = get_credentials(secrets_path, token_path, include_drive=False)
    local_map = build_local_video_map()

    report: dict = {
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "date_range": {"start": start_s, "end": end_s, "days": args.days},
        "youtube_live": {},
        "youtube_analytics": {},
        "search_console": {},
    }

    top_ids: list[str] = []
    if not args.skip_yt:
        try:
            yt_svc = build("youtube", "v3", credentials=creds)
            ch_info, videos = fetch_youtube_live_videos(yt_svc)
            for v in videos:
                if v["video_id"] in local_map:
                    v["local_meta"] = local_map[v["video_id"]]
            top_ids = [v["video_id"] for v in videos]
            report["youtube_live"] = {"channel": ch_info, "videos": videos}
        except Exception as e:
            report["youtube_live"] = {"error": str(e)}

        try:
            yta_svc = build("youtubeAnalytics", "v2", credentials=creds)
            report["youtube_analytics"] = fetch_youtube_analytics(
                yta_svc, start_s, end_s, top_ids, top_retention=args.top_retention
            )
        except Exception as e:
            report["youtube_analytics"] = {"error": str(e)}

    if not args.skip_gsc:
        try:
            gsc_svc = build("searchconsole", "v1", credentials=creds)
            report["search_console"] = fetch_search_console(gsc_svc, gsc_site, start_s, end_s)
        except Exception as e:
            report["search_console"] = {"error": str(e)}

    sb_dir = ROOT / "style_bible"
    sb_dir.mkdir(parents=True, exist_ok=True)
    json_out = sb_dir / "analytics_insights.json"
    md_out = sb_dir / "ANALYTICS_REPORT.md"
    json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md_out.write_text(render_markdown_report(report), encoding="utf-8")

    print(json.dumps({
        "insights_json": str(json_out),
        "report_md": str(md_out),
        "yt_videos_found": len(report.get("youtube_live", {}).get("videos", [])),
        "yt_analytics_status": "error" if report.get("youtube_analytics", {}).get("error") else "ok",
        "gsc_status": report.get("search_console", {}).get("status") or ("error" if report.get("search_console", {}).get("error") else "unknown"),
        "yt_analytics_error": report.get("youtube_analytics", {}).get("error", ""),
        "gsc_error": report.get("search_console", {}).get("error", ""),
    }, indent=2))


if __name__ == "__main__":
    main()
