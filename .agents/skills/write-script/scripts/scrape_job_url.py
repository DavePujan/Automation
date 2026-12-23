#!/usr/bin/env python3
"""Scrape a govt-job / exam URL, download authentic images & PDFs, extract text, and update style_bible/asset_catalog.json."""
import argparse
import datetime
import hashlib
import json
import os
import re
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup
from pypdf import PdfReader


HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def slug_from_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(parts) >= 3 and parts[0].isdigit() and parts[1].isdigit():
        raw = f"{parts[0]}-{parts[1]}-{parts[-1]}"
    elif parts:
        raw = parts[-1]
    else:
        raw = hashlib.sha1(url.encode()).hexdigest()[:12]
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", raw).strip("-").lower()


def download_binary(url: str, out_dir: str, preferred_stem: str | None = None) -> dict | None:
    os.makedirs(out_dir, exist_ok=True)
    parsed = urllib.parse.urlparse(url)
    base_name = os.path.basename(parsed.path) or (preferred_stem or "asset")
    base_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", base_name)
    if preferred_stem and ("ViewFile" in url or "." not in base_name):
        base_name = preferred_stem
    dest = os.path.join(out_dir, base_name)
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=25) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            data = resp.read()
        if not data:
            return None
        if "." not in os.path.basename(dest):
            if "pdf" in ctype or data[:4] == b"%PDF":
                dest += ".pdf"
            elif "webp" in ctype:
                dest += ".webp"
            elif "png" in ctype:
                dest += ".png"
            elif "jpeg" in ctype or "jpg" in ctype:
                dest += ".jpg"
        with open(dest, "wb") as f:
            f.write(data)
        return {"url": url, "local_path": dest, "bytes": len(data), "content_type": ctype}
    except Exception as e:
        return {"url": url, "error": str(e)}


def extract_pdf_text(pdf_path: str) -> dict:
    try:
        reader = PdfReader(pdf_path)
        pages = []
        for idx, page in enumerate(reader.pages[:15]):
            pages.append(f"--- PAGE {idx+1} ---\n" + (page.extract_text() or "").strip())
        full_txt = "\n".join(pages).strip()
        txt_path = pdf_path + ".txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(full_txt)
        return {"page_count": len(reader.pages), "text_chars": len(full_txt), "text_path": txt_path, "preview": full_txt[:1500]}
    except Exception as e:
        return {"error": str(e)}


def classify_notice(title: str, url: str, text: str) -> dict:
    blob = (title + " " + url).lower()
    if any(k in blob for k in ["call-letter", "call letter", "admit-card", "admit card", "hall-ticket"]):
        return {"notice_type": "CALL_LETTER", "recommended_videos": 1, "reason": "Call letter / admit card update needs 1 urgent action video."}
    if any(k in blob for k in ["result", "marks-declared", "marks declared", "score-card", "merit-list", "answer-key", "rejected-application"]):
        return {"notice_type": "RESULT_OR_MARKS", "recommended_videos": 1, "reason": "Result / marks / key update needs 1 urgent check + next-step video."}
    if any(k in blob for k in ["preparation", "mock-test", "mock test", "notes", "question-paper", "quiz"]):
        return {"notice_type": "STUDY_NOTES_MOCK", "recommended_videos": 1, "reason": "Study notes / mock test resource needs 1 focused prep video."}
    if any(k in blob for k in ["syllabus", "notification", "tet-", "gpsc", "gsssb", "recruitment", "trainee", "bharti", "vacancy"]):
        low_text = text.lower()
        if "walk-in" in low_text and "syllabus" not in blob and (
            "1 (one)" in low_text or re.search(r"total vacancies\s*:?\s*1\b", low_text) or "11-month" in low_text or "11 months" in low_text
        ):
            return {"notice_type": "WALK_IN_MICRO", "recommended_videos": 1, "reason": "Single-vacancy or short contractual walk-in notice fits 1 concise video."}
        return {"notice_type": "NEW_RECRUITMENT", "recommended_videos": 3, "reason": "Full recruitment / exam notification fits 3-part series (Announcement, Eligibility/Apply, Syllabus/Prep)."}
    return {"notice_type": "GENERAL_UPDATE", "recommended_videos": 1, "reason": "Default 1 concise video unless rich recruitment + syllabus depth warrants 3."}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--jobs-root", default="jobs")
    ap.add_argument("--catalog", default="style_bible/asset_catalog.json")
    args = ap.parse_args()

    slug = slug_from_url(args.url)
    job_dir = os.path.join(args.jobs_root, slug)
    img_dir = os.path.join(job_dir, "url_assets", "images")
    pdf_dir = os.path.join(job_dir, "url_assets", "pdfs")
    for sub in ["scripts", "media", "output", "url_assets/images", "url_assets/pdfs"]:
        os.makedirs(os.path.join(job_dir, sub), exist_ok=True)

    req = urllib.request.Request(args.url, headers=HEADERS)
    raw_html = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    with open(os.path.join(job_dir, "raw_page.html"), "w", encoding="utf-8") as f:
        f.write(raw_html)

    soup = BeautifulSoup(raw_html, "lxml")
    title = soup.title.get_text(" ", strip=True) if soup.title else slug
    art = soup.find("article") or soup.find("div", class_="entry-content") or soup
    content = art.find("div", class_="entry-content") or art

    # Extract tables cleanly
    tables = []
    for tbl in content.find_all("table"):
        rows = []
        for tr in tbl.find_all("tr"):
            cells = [" ".join(td.get_text(" ", strip=True).split()) for td in tr.find_all(["th", "td"])]
            if any(cells):
                rows.append(cells)
        if rows:
            tables.append(rows)

    # Extract article images
    downloaded_images = []
    seen_imgs = set()
    for img in content.find_all("img"):
        src = (img.get("data-src") or img.get("data-lazy-src") or img.get("src") or "").strip()
        if not src or src in seen_imgs or "gravatar" in src or src.startswith("data:"):
            continue
        seen_imgs.add(src)
        res = download_binary(src, img_dir)
        if res:
            res["alt"] = img.get("alt", "")
            downloaded_images.append(res)

    # Extract outbound useful links & download linked PDFs/notice scans
    links = []
    downloaded_docs = []
    seen_links = set()
    skip_domains = ["whatsapp.com", "t.me/", "telegram.me", "play.google.com", "marugujarat.com.co/whatsapplink",
                    "facebook.com", "twitter.com", "addtoany"]
    skip_paths = ["/category/", "/tag/", "/author/", "/call-letters/", "/results/", "/gujarat-state-jobs/"]
    for a in content.find_all("a", href=True):
        href = a["href"].strip()
        txt = " ".join(a.get_text(" ", strip=True).split())
        if not href or href.startswith("#") or href in seen_links:
            continue
        low = href.lower()
        if any(d in low for d in skip_domains) or any(p in low for p in skip_paths):
            continue
        if href.rstrip("/") == "https://www.marugujarat.in" or "marugujarat.in/20" in low:
            continue
        seen_links.add(href)
        links.append({"text": txt, "href": href})
        if low.endswith(".pdf") or "viewfile" in low or low.endswith((".jpg", ".jpeg", ".png", ".webp")):
            doc_res = download_binary(href, pdf_dir, preferred_stem=f"{slug}_doc_{len(downloaded_docs)+1}")
            if doc_res and "local_path" in doc_res:
                if doc_res["local_path"].lower().endswith(".pdf"):
                    doc_res["pdf_extract"] = extract_pdf_text(doc_res["local_path"])
                downloaded_docs.append(doc_res)

    # Extract clean text
    for bad in content(["script", "style"]):
        bad.decompose()
    clean_text = re.sub(r"\n\s*\n+", "\n", content.get_text("\n", strip=True))

    classification = classify_notice(title, args.url, clean_text)
    source_data = {
        "scraped_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "source_url": args.url,
        "slug": slug,
        "title": title,
        "classification": classification,
        "tables": tables,
        "official_links": links,
        "downloaded_images": downloaded_images,
        "downloaded_docs": downloaded_docs,
        "clean_text": clean_text[:18000],
    }
    source_path = os.path.join(job_dir, "source.json")
    with open(source_path, "w", encoding="utf-8") as f:
        json.dump(source_data, f, indent=2, ensure_ascii=False)

    # Update style_bible/asset_catalog.json
    if os.path.exists(args.catalog):
        catalog = json.load(open(args.catalog, encoding="utf-8"))
    else:
        catalog = {"jobs": {}}
    catalog.setdefault("jobs", {})[slug] = {
        "source_url": args.url,
        "title": title,
        "notice_type": classification["notice_type"],
        "images": [d.get("local_path") for d in downloaded_images if "local_path" in d],
        "docs": [d.get("local_path") for d in downloaded_docs if "local_path" in d],
        "official_links": links,
    }
    catalog["updated_at"] = datetime.date.today().isoformat()
    with open(args.catalog, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)

    print(json.dumps({
        "slug": slug,
        "notice_type": classification["notice_type"],
        "recommended_videos": classification["recommended_videos"],
        "images_saved": len([d for d in downloaded_images if "local_path" in d]),
        "docs_saved": len(downloaded_docs),
        "links_found": len(links),
        "source_json": source_path,
    }, indent=2))


if __name__ == "__main__":
    main()
