#!/usr/bin/env python3
"""Export paste-ready output/publish_package.md from scripts_manifest.json + rendered 9:16 cover/video."""
import argparse
import json
import os


def export_package(job_dir: str, part_num: int) -> str:
    manifest = json.load(open(os.path.join(job_dir, "scripts", "scripts_manifest.json"), encoding="utf-8"))
    parts = [p for p in manifest.get("parts", []) if p["part_number"] == part_num]
    if not parts:
        raise SystemExit(f"Part {part_num} not found in {job_dir}")
    p = parts[0]
    yt = p.get("youtube_package") or {}
    tv = yt.get("title_variants") or {}
    ig = p.get("instagram_package") or {}
    out_dir = os.path.join(job_dir, "output")
    os.makedirs(out_dir, exist_ok=True)

    video_p = os.path.join(out_dir, f"part{part_num}_9x16.mp4").replace("\\", "/")
    cover_p = os.path.join(out_dir, f"part{part_num}_cover_ig_1080x1920.png").replace("\\", "/")
    tags_joined = ", ".join(yt.get("tags", []))
    missing = manifest.get("missing_or_undisclosed_fields") or []

    lines = [
        f"# Publishing Package — {p['title']}",
        "",
        f"- **Job Slug:** `{manifest['slug']}` (Part {part_num})",
        f"- **Format / Ratio:** `1080x1920` (`9:16` Vertical Reels & YouTube Shorts)",
        f"- **Rendered Video:** `{video_p}`",
        f"- **Vertical Cover / Thumbnail:** `{cover_p}` *(zero AI look, zero MaruGujarat branding)*",
        f"- **Official Portal Link:** {manifest.get('official_portal_url', '')}",
        "",
        "---",
        "",
        "## YouTube Shorts & Search Metadata",
        f"- **Default Main Title ({len(yt.get('title',''))} chars):** `{yt.get('title', '')}`",
        f"- **Shorts Hook Variant ({len(tv.get('shorts',''))} chars):** `{tv.get('shorts', '')}`",
        f"- **Search Query Variant ({len(tv.get('search',''))} chars):** `{tv.get('search', '')}`",
        f"- **Browse Curiosity Variant ({len(tv.get('browse',''))} chars):** `{tv.get('browse', '')}`",
        f"- **GenAI Altered Content Studio Flag:** `{'Yes' if yt.get('genai_disclosure_required') else 'No'}`",
        "",
        "### YouTube Description (Copy-Paste Ready)",
        "```text",
        yt.get("description", ""),
        "```",
        "",
        f"### YouTube SEO Tags ({len(tags_joined)} / 500 chars)",
        "```text",
        tags_joined,
        "```",
        "",
        "### YouTube Pinned Comment",
        "```text",
        yt.get("pinned_comment", ""),
        "```",
        "",
        "---",
        "",
        "## Instagram Reels Metadata",
        f"- **Cover Hook Text:** `{ig.get('cover_text', '')}`",
        f"- **Non-AI Cover Headline:** `{p.get('thumbnail_headline', '')}` | Subline: `{p.get('thumbnail_subline', '')}`",
        "",
        "### Instagram Caption + Hashtags",
        "```text",
        ig.get("caption", ""),
        "",
        ig.get("hashtags", ""),
        "```",
    ]
    if missing:
        lines += ["", "### Undisclosed / Missing Official Facts Flagged", *[f"- {m}" for m in missing]]

    out_md = os.path.join(out_dir, f"part{part_num}_publish_package.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return out_md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job-dir", required=True)
    ap.add_argument("--part", type=int, default=1)
    args = ap.parse_args()
    out = export_package(args.job_dir, args.part)
    print(json.dumps({"publish_package": out}, indent=2))


if __name__ == "__main__":
    main()
