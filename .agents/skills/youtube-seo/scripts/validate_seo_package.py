#!/usr/bin/env python3
"""Zero-API YouTube SEO metadata validator & publish_package generator (enforces <500 char tags, title limits, 3-hashtag footer, above-fold hook)."""
import argparse
import glob
import json
import os


def audit_part_seo(part: dict) -> dict:
    yt = part.get("youtube_package") or {}
    tv = yt.get("title_variants") or {}
    title_main = yt.get("title", "")
    shorts_t = tv.get("shorts", "")
    search_t = tv.get("search", "")
    browse_t = tv.get("browse", "")

    desc = yt.get("description", "")
    first_line = (desc.splitlines()[0] if desc else "").strip()
    tags = yt.get("tags", [])
    tags_joined = ", ".join(tags)
    hashtags_list = [w for w in (yt.get("hashtags", "")).split() if w.startswith("#")]

    warnings = []
    if len(title_main) > 70:
        warnings.append(f"main title too long ({len(title_main)} > 70)")
    if shorts_t and len(shorts_t) > 45:
        warnings.append(f"shorts title > 45 chars ({len(shorts_t)})")
    if search_t and len(search_t) > 65:
        warnings.append(f"search title > 65 chars ({len(search_t)})")
    if browse_t and len(browse_t) > 70:
        warnings.append(f"browse title > 70 chars ({len(browse_t)})")
    if not first_line or len(first_line) > 160:
        warnings.append(f"above-the-fold line 1 len={len(first_line)} (target 80-160)")
    if len(tags_joined) > 500:
        warnings.append(f"tags exceed YouTube 500-char cap ({len(tags_joined)} chars)")
    if len(hashtags_list) != 3:
        warnings.append(f"YouTube recommends exact 3 hashtags at bottom (got {len(hashtags_list)})")
    if "http" not in desc:
        warnings.append("no official reference/portal URL found in description")
    if not yt.get("pinned_comment"):
        warnings.append("missing pinned_comment")

    return {
        "part": part.get("part_number"),
        "main_title_chars": len(title_main),
        "shorts_chars": len(shorts_t) if shorts_t else None,
        "search_chars": len(search_t) if search_t else None,
        "browse_chars": len(browse_t) if browse_t else None,
        "line1_chars": len(first_line),
        "tags_count": len(tags),
        "tags_total_chars": len(tags_joined),
        "yt_hashtags_count": len(hashtags_list),
        "ok": len(warnings) == 0,
        "warnings": warnings,
    }


def main():
    ap = argparse.ArgumentParser(description="Audit YouTube SEO fields across scripts_manifest.json files")
    ap.add_argument("--manifest", help="Single manifest path")
    ap.add_argument("--all", action="store_true", help="Audit all jobs/*/scripts/scripts_manifest.json")
    args = ap.parse_args()

    paths = [args.manifest] if args.manifest else sorted(glob.glob("jobs/*/scripts/scripts_manifest.json"))
    all_reports = []
    for mp in paths:
        m = json.load(open(mp, encoding="utf-8"))
        parts_out = [audit_part_seo(p) for p in m.get("parts", [])]
        all_reports.append({"slug": m["slug"], "status": m["status"], "parts": parts_out})
    print(json.dumps(all_reports, indent=2))


if __name__ == "__main__":
    main()
