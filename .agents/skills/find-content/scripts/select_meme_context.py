#!/usr/bin/env python3
"""Deterministic, context-strict meme/GIF selector for Hinglish govt-job Reels & Shorts.
ZERO random selection: every meme must be visually verified in assets/memes/index.json
and pass positive context/emotion scoring without tripping any when_not_to_use exclusion.
"""
import argparse
import glob
import json
import os
import re

DEFAULT_INDEX_PATH = os.path.join("assets", "memes", "index.json")
INBOX_DIR = os.path.join("assets", "memes", "inbox")


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", (text or "").lower()))


def load_meme_index(index_path: str = DEFAULT_INDEX_PATH) -> list[dict]:
    if not os.path.exists(index_path):
        return []
    data = json.load(open(index_path, encoding="utf-8"))
    return [
        m for m in data.get("memes", [])
        if m.get("verified_by_visual_inspection") and os.path.exists(m.get("file_path", ""))
    ]


def score_meme_for_beat(meme: dict, beat: dict) -> tuple[float, list[str]]:
    vspec = beat.get("visual_spec") or {}
    beat_blob = " ".join([
        beat.get("tag", ""),
        beat.get("caption_text", ""),
        beat.get("tts_text", ""),
        beat.get("mascot_mood", ""),
        vspec.get("meme_query", ""),
        vspec.get("meme_context", ""),
        vspec.get("emotion", ""),
        vspec.get("headline", ""),
        vspec.get("subline", ""),
    ]).lower()
    beat_tokens = _tokenize(beat_blob)

    # Hard context exclusion check (never mix happy/money memes with bad news, etc.)
    for excl in meme.get("when_not_to_use_keywords", []):
        excl_l = excl.lower().strip()
        if excl_l and (excl_l in beat_blob or (_tokenize(excl_l) <= beat_tokens and len(_tokenize(excl_l)) >= 1)):
            return -99.0, [f"EXCLUDED:{excl_l}"]

    score = 0.0
    reasons: list[str] = []

    target_emotion = (vspec.get("emotion") or beat.get("mascot_mood") or "").lower()
    for em in meme.get("emotion_tags", []):
        em_l = em.lower()
        if em_l == target_emotion and em_l not in {"", "none"}:
            score += 4.0
            reasons.append(f"emotion:{em_l}(+4)")
        elif em_l in beat_tokens:
            score += 2.5
            reasons.append(f"tag:{em_l}(+2.5)")

    for kw in meme.get("context_keywords", []):
        kw_l = kw.lower().strip()
        if not kw_l:
            continue
        if " " in kw_l and kw_l in beat_blob:
            score += 3.5
            reasons.append(f"phrase:{kw_l}(+3.5)")
        elif kw_l in beat_tokens:
            score += 2.0
            reasons.append(f"kw:{kw_l}(+2)")

    preferred_id = (vspec.get("meme_id") or "").strip().lower()
    if preferred_id and preferred_id == meme.get("id", "").lower():
        score += 5.0
        reasons.append("explicit_meme_id(+5)")

    return round(score, 2), reasons


def select_meme_for_beat(beat: dict, index_path: str = DEFAULT_INDEX_PATH, min_score: float = 4.0) -> dict | None:
    memes = load_meme_index(index_path)
    best = None
    best_score = min_score - 0.01
    best_reasons: list[str] = []

    for m in memes:
        sc, reasons = score_meme_for_beat(m, beat)
        if sc > best_score:
            best_score = sc
            best = m
            best_reasons = reasons

    if best is None:
        return None
    return {
        "meme_id": best["id"],
        "file_path": best["file_path"],
        "score": best_score,
        "reasons": best_reasons,
        "when_to_use": best.get("when_to_use", ""),
    }


def list_unindexed_inbox() -> list[str]:
    if not os.path.isdir(INBOX_DIR):
        return []
    exts = {".gif", ".mp4", ".webp", ".png", ".jpg", ".jpeg"}
    return sorted(
        f for f in glob.glob(os.path.join(INBOX_DIR, "*"))
        if os.path.splitext(f)[1].lower() in exts
    )


def main():
    ap = argparse.ArgumentParser(description="Strict contextual meme selector & manifest auditor")
    ap.add_argument("--index", default=DEFAULT_INDEX_PATH)
    ap.add_argument("--audit-manifest", help="Audit meme_cut beats in a scripts_manifest.json")
    ap.add_argument("--apply", action="store_true", help="Write verified meme_path + meme_id + context_match back into manifest")
    ap.add_argument("--check-inbox", action="store_true", help="List unindexed user memes waiting in assets/memes/inbox/")
    ap.add_argument("--min-score", type=float, default=4.0)
    args = ap.parse_args()

    if args.check_inbox:
        print(json.dumps({"inbox_files_pending_inspection": list_unindexed_inbox()}, indent=2))
        return

    if args.audit_manifest:
        mpath = args.audit_manifest
        manifest = json.load(open(mpath, encoding="utf-8"))
        report = []
        changed = False
        for part in manifest.get("parts", []):
            for beat in part.get("beats", []):
                if beat.get("visual_type") != "meme_cut":
                    continue
                match = select_meme_for_beat(beat, args.index, args.min_score)
                row = {
                    "part": part["part_number"],
                    "beat_id": beat["beat_id"],
                    "caption": beat["caption_text"],
                    "match": match,
                }
                report.append(row)
                if args.apply and match:
                    beat.setdefault("visual_spec", {})["meme_path"] = match["file_path"]
                    beat["visual_spec"]["meme_id"] = match["meme_id"]
                    beat["visual_spec"]["context_match_reason"] = ", ".join(match["reasons"])
                    changed = True
        if changed:
            with open(mpath, "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)
        print(json.dumps({"manifest": mpath, "applied": changed, "meme_beats": report}, indent=2))
        return

    memes = load_meme_index(args.index)
    print(json.dumps({"verified_memes_count": len(memes), "ids": [m["id"] for m in memes]}, indent=2))


if __name__ == "__main__":
    main()
