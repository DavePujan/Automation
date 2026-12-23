#!/usr/bin/env python3
"""Generate vertical 1080x1920 (center 1:1 grid-safe) non-AI Instagram/Shorts covers.
Reference-informed layout (MaruGujarat horizontal refs adapted to 9:16 vertical) with STRICT anti-MaruGujarat guard.
"""
import argparse
import json
import os
import textwrap
import urllib.parse
from PIL import Image, ImageDraw, ImageFont

FORBIDDEN_BRANDS = ("marugujarat", "maru gujarat")


def assert_clean_brand(text: str, field: str) -> str:
    low = (text or "").lower()
    for bad in FORBIDDEN_BRANDS:
        if bad in low:
            raise ValueError(f"Forbidden reference brand '{bad}' detected in {field}: {text!r}")
    return text


def clean_official_domain(url: str) -> str:
    if not url:
        return ""
    host = (urllib.parse.urlparse(url).netloc or "").lower()
    if any(bad in host for bad in FORBIDDEN_BRANDS):
        return ""
    return host.replace("www.", "")


def load_font(fn: str, size: int):
    path = os.path.join("C:/Windows/Fonts", fn)
    return ImageFont.truetype(path, size) if os.path.exists(path) else ImageFont.load_default()


def pick_dept_accent(slug: str) -> tuple[str, str]:
    s = slug.lower()
    if "psi" in s or "police" in s or "gprb" in s:
        return "#0B1F4B", "GPRB / GUJARAT POLICE"
    if "gsssb" in s or "cce" in s:
        return "#8B1E24", "GSSSB GUJARAT"
    if "tet-" in s or "tet1" in s:
        return "#132238", "RAJYA PARIKSHA BOARD"
    if "iffco" in s:
        return "#14532D", "IFFCO INDIA"
    if "aiims" in s:
        return "#0F4C3A", "AIIMS RAJKOT"
    if "nda" in s or "upsc" in s:
        return "#0B2545", "UPSC NDA-I 2027"
    if "dgvcl" in s:
        return "#0369A1", "DGVCL SURAT"
    if "aau" in s:
        return "#14532D", "AAU ANAND"
    if "ippb" in s:
        return "#8B1E24", "INDIA POST PAYMENTS BANK"
    return "#1A1423", "GOVT EXAM UPDATE"


def pick_clean_visual_asset(source: dict, manifest: dict, slug: str) -> str | None:
    """Prefer pure official portal/PDF scans; never composite MaruGujarat-watermarked reference banners."""
    candidates = []
    for p in (manifest.get("url_assets", {}).get("images") or []):
        candidates.append(p)
    for d in source.get("downloaded_images", []):
        candidates.append(d.get("local_path", ""))
    img_dir = os.path.join("jobs", slug, "url_assets", "images")
    if os.path.isdir(img_dir):
        for fn in sorted(os.listdir(img_dir)):
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                candidates.append(os.path.join(img_dir, fn))

    # Priority 1: Official portal screenshots & scanned official PDF pages (non-marugujarat)
    clean_first = [
        p for p in candidates
        if p and os.path.exists(p) and "marugujarat" not in p.lower() and "indgovtjobs" not in p.lower() and (
            any(k in os.path.basename(p).lower() for k in ("portal", "digialm", "notice_p", "official_notice", "syllabus_p"))
        )
    ]
    if clean_first:
        return clean_first[0]
    # Priority 2: Other non-marugujarat local screenshots
    non_mg_webp = [p for p in candidates if p and os.path.exists(p) and "marugujarat" not in p.lower() and p.lower().endswith(".png")]
    return non_mg_webp[0] if non_mg_webp else None


def make_vertical_cover(
    slug: str,
    badge: str,
    headline: str,
    sub: str,
    official_domain: str,
    proof_img_path: str | None,
    out_path: str,
):
    w, h = 1080, 1920
    for val, fld in [(badge, "badge"), (headline, "headline"), (sub, "sub"), (official_domain, "official_domain")]:
        assert_clean_brand(val, fld)

    dept_hex, dept_label = pick_dept_accent(slug)
    canvas = Image.new("RGB", (w, h), "#0D090A")
    d = ImageDraw.Draw(canvas)
    for x in range(0, w, 54):
        d.line([(x, 0), (x, h)], fill="#3D0E12", width=2)
    for y in range(0, h, 54):
        d.line([(0, y), (w, y)], fill="#3D0E12", width=2)

    # Center 1:1 IG profile-grid safe zone: y = 420..1500
    card_x1, card_y1, card_x2, card_y2 = 64, 425, w - 64, 1495
    d.rounded_rectangle([card_x1, card_y1, card_x2, card_y2], radius=34, fill="#131014", outline="#2E1B20", width=5)
    # Department-coded top header bar inside the 1:1 safe box
    d.rounded_rectangle([card_x1 + 4, card_y1 + 4, card_x2 - 4, card_y1 + 112], radius=28, fill=dept_hex)

    f_dept = load_font("segoeuib.ttf", 34)
    f_badge = load_font("consolab.ttf", 34)
    f_head = load_font("impact.ttf", 92)
    f_sub = load_font("segoeuib.ttf", 38)
    f_dom = load_font("consolab.ttf", 30)

    d.text((card_x1 + 36, card_y1 + 38), dept_label, font=f_dept, fill="#FFFFFF")
    bw = len(badge) * 20 + 44
    d.rounded_rectangle([card_x2 - bw - 24, card_y1 + 26, card_x2 - 24, card_y1 + 92], radius=14, fill="#FF2E3B")
    d.text((card_x2 - bw - 4, card_y1 + 40), badge.upper(), font=f_badge, fill="#FFFFFF")

    # Official Proof Image Slot (center upper inside 1:1 safe box)
    proof_y1, proof_y2 = card_y1 + 135, card_y1 + 520
    d.rounded_rectangle([card_x1 + 36, proof_y1, card_x2 - 36, proof_y2], radius=20, fill="#1A171C", outline="#22A7F0", width=4)
    if proof_img_path and os.path.exists(proof_img_path):
        asset = Image.open(proof_img_path).convert("RGB")
        box_w, box_h = (card_x2 - card_x1 - 84), (proof_y2 - proof_y1 - 16)
        # Scale to fill box width, then crop top-to-middle hero slice if tall portal/PDF scan
        scale = max(box_w / max(1, asset.width), box_h / max(1, asset.height))
        if asset.height > asset.width * 1.15:
            scale = box_w / max(1, asset.width)
        nw, nh = max(1, int(asset.width * scale)), max(1, int(asset.height * scale))
        asset = asset.resize((nw, nh), Image.LANCZOS)
        if nh > box_h:
            asset = asset.crop((0, 0, min(nw, box_w), box_h))
        elif nw > box_w:
            lx = (nw - box_w) // 2
            asset = asset.crop((lx, 0, lx + box_w, nh))
        ax = (w - asset.width) // 2
        ay = proof_y1 + (proof_y2 - proof_y1 - asset.height) // 2
        canvas.paste(asset, (ax, ay))
    else:
        d.text((w // 2, (proof_y1 + proof_y2) // 2), "OFFICIAL NOTICE VERIFIED", font=f_sub, fill="#22A7F0", anchor="mm")

    # High-Contrast Editorial Headline (Impact + Yellow Metric Pill Look)
    wrapped = "\n".join(textwrap.wrap(headline.upper(), width=17))
    d.multiline_text((w // 2, proof_y2 + 160), wrapped, font=f_head, fill="#FFE600", stroke_width=6, stroke_fill="#000000", anchor="mm", align="center")

    # Subline / Action Pill inside 1:1 safe box
    d.rounded_rectangle([card_x1 + 44, card_y2 - 190, card_x2 - 44, card_y2 - 102], radius=16, fill="#102514", outline="#39FF14", width=3)
    d.text((w // 2, card_y2 - 146), sub[:36].upper(), font=f_sub, fill="#39FF14", anchor="mm")

    # Bottom Official Portal Strip (NEVER MaruGujarat!)
    footer = f"OFFICIAL: {official_domain.upper()}" if official_domain else "VERIFIED GOVT UPDATE"
    d.text((w // 2, card_y2 - 48), footer[:40], font=f_dom, fill="#D8D8E2", anchor="mm")

    # Sarkari Brief Brand Logo Badge (inside 1:1 grid safe zone + top header)
    brand_path = os.path.join("assets", "brand", "sarkari_brief_badge.png")
    if os.path.exists(brand_path):
        logo_sm = Image.open(brand_path).convert("RGBA").resize((66, 66), Image.LANCZOS)
        canvas.paste(logo_sm, (card_x2 - 86, card_y2 - 82), logo_sm)
        logo_top = Image.open(brand_path).convert("RGBA").resize((92, 92), Image.LANCZOS)
        canvas.paste(logo_top, (64, 295), logo_top)
        d.text((174, 341), "SARKARI BRIEF", font=load_font("impact.ttf", 44), fill="#FFE600", anchor="lm")

    canvas.save(out_path, quality=95)


def make_horizontal_long_thumb(badge: str, headline: str, sub: str, proof_img_path: str | None, out_path: str):
    """Optional 1280x720 output used ONLY when rendering future 16:9 long-form YouTube videos."""
    w, h = 1280, 720
    assert_clean_brand(badge, "badge")
    assert_clean_brand(headline, "headline")
    assert_clean_brand(sub, "sub")
    canvas = Image.new("RGB", (w, h), "#0D090A")
    d = ImageDraw.Draw(canvas)
    for x in range(0, w, 54):
        d.line([(x, 0), (x, h)], fill="#3D0E12", width=2)
    for y in range(0, h, 54):
        d.line([(0, y), (w, y)], fill="#3D0E12", width=2)
    if proof_img_path and os.path.exists(proof_img_path):
        asset = Image.open(proof_img_path).convert("RGB")
        asset.thumbnail((540, 500))
        ax, ay = w - asset.width - 48, (h - asset.height) // 2
        d.rounded_rectangle([ax - 8, ay - 8, ax + asset.width + 8, ay + asset.height + 8], radius=16, outline="#22A7F0", width=5)
        canvas.paste(asset, (ax, ay))
    f_badge, f_head, f_sub = load_font("consolab.ttf", 38), load_font("impact.ttf", 96), load_font("segoeuib.ttf", 38)
    d.rounded_rectangle([56, 68, 56 + len(badge) * 24 + 48, 138], radius=12, fill="#FF2E3B")
    d.text((80, 84), badge.upper(), font=f_badge, fill="#FFFFFF")
    d.multiline_text((56, 200), "\n".join(textwrap.wrap(headline.upper(), width=14)), font=f_head, fill="#FFE600", stroke_width=6, stroke_fill="#000000")
    d.text((56, h - 105), sub.upper()[:36], font=f_sub, fill="#39FF14")
    canvas.save(out_path, quality=95)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job-dir", required=True)
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--include-yt-long", action="store_true", help="Also write 1280x720 horizontal thumb ONLY for 16:9 long-form")
    args = ap.parse_args()

    ref_dir = "thumbnail"
    user_refs = [f for f in os.listdir(ref_dir) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))] if os.path.isdir(ref_dir) else []
    manifest = json.load(open(os.path.join(args.job_dir, "scripts", "scripts_manifest.json"), encoding="utf-8"))
    source = json.load(open(os.path.join(args.job_dir, "source.json"), encoding="utf-8"))
    part = [p for p in manifest["parts"] if p["part_number"] == args.part][0]

    slug = manifest["slug"]
    proof_img = pick_clean_visual_asset(source, manifest, slug)
    official_url = manifest.get("official_portal_url") or (manifest.get("official_urls") or {}).get("website", "")
    official_domain = clean_official_domain(official_url)

    out_dir = os.path.join(args.job_dir, "output")
    os.makedirs(out_dir, exist_ok=True)
    ig_out = os.path.join(out_dir, f"part{args.part}_cover_ig_1080x1920.png")

    badge = part.get("thumbnail_badge", source["classification"]["notice_type"].replace("_", " "))
    head = part.get("thumbnail_headline", part["title"][:28])
    sub = part.get("thumbnail_subline", "OFFICIAL UPDATE + LINK")

    make_vertical_cover(slug, badge, head, sub, official_domain, proof_img, ig_out)
    res = {
        "reference_thumbnails_in_folder": len(user_refs),
        "vertical_cover_1080x1920": ig_out,
        "proof_asset_used": proof_img,
        "official_domain_shown": official_domain,
    }
    if args.include_yt_long:
        yt_out = os.path.join(out_dir, f"part{args.part}_thumbnail_yt_1280x720.png")
        make_horizontal_long_thumb(badge, head, sub, proof_img, yt_out)
        res["horizontal_long_thumbnail_1280x720"] = yt_out

    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
