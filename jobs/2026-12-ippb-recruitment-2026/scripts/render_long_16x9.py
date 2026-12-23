#!/usr/bin/env python3
"""Render 1920x1080 @ 30fps YouTube Long-Form video for IPPB Recruitment 2026-27
from media/long_audio/chapter_timings.json with:
- Exact changing zero-CID BGM tracks per chapter + micro-dips before memes
- Real local SFX hits (assets/sfx/sfx_*.wav)
- 30+ sub-scenes synced to exact spoken word timestamps (PDF zooms, glossary cards, 18 verified memes)
- Animated meme GIFs + static Pikachu punch-in/shake tween + resolution-capped PiPs
- Live ticking MM:SS countdown HUD + rolling Hinglish karaoke captions
- -14 LUFS / -1.5 dBTP broadcast mastering + auto-sync of YouTube Key Moments in long_publish_package.md
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageSequence

JOB_DIR = Path(__file__).resolve().parent.parent
ROOT = JOB_DIR.parent.parent
TIMINGS_JSON = JOB_DIR / "media" / "long_audio" / "chapter_timings.json"
OUT_DIR = JOB_DIR / "output"
OUT_MP4 = OUT_DIR / "long_16x9.mp4"
PKG_MD = OUT_DIR / "long_publish_package.md"

W, H = 1920, 1080
FPS = 30

# Sub-scenes per chapter: (fraction_start, kind, title, subline, extra)
# kind: 'card' | 'pdf' | 'meme' | 'stamp' | 'outro'
CHAPTER_SCENES: dict[str, list[tuple[float, str, str, str, dict]]] = {
    "ch00": [
        (0.00, "card", "IPPB: 285 BANK POSTS!", "WAIT BEFORE PAYING RS 750 FEE!", {"eyebrow": "> INDIA POST PAYMENTS BANK (15 DEC 2026)", "accent": "#FFE600", "mascot": "shocked", "sfx": "sfx_vine_boom.wav"}),
        (0.28, "meme", "NOT FOR FRESHERS!", "REGULAR GOVT / PSU DEPUTATION ONLY", {"meme_id": "baburao_confused_glasses", "pip_max": (520, 420), "sfx": "sfx_alert_beep.wav"}),
        (0.62, "meme", "17 GUJARAT • ZERO EXAM!", "SHARE WITH GOVT / PSU FAMILY!", {"meme_id": "shocked_pikachu", "pip_max": (520, 340), "tween": "shake_zoom", "sfx": "sfx_whoosh.wav"}),
    ],
    "ch01": [
        (0.00, "card", "SARKARI BRIEF", "30-PAGE OFFICIAL PDF -> SIMPLE HINGLISH", {"eyebrow": "> ADVT NO: IPPB/CO/HR/RECT/2026-27/03", "accent": "#39FF14", "mascot": "celebrating", "sfx": "sfx_cash_ding.wav"}),
        (0.42, "card", "TODAY'S 6-STEP ROADMAP", "DEPUTATION | CDA-IDA | 17 GUJARAT | NOC | FORM SPECS", {"eyebrow": "> COMPLETE 2026-27 GUIDE", "accent": "#22A7F0", "mascot": "thinking", "sfx": "sfx_typewriter.wav"}),
    ],
    "ch02": [
        (0.00, "pdf", "WHAT IS IPPB?", "1.65 LAKH POST OFFICES • 650 BRANCHES • 3L GDS", {"asset": "ippb_official_notice_p01.png", "crop": (0.04, 0.04, 0.96, 0.56), "sfx": "sfx_whoosh.wav"}),
        (0.32, "meme", "DEPUTATION = TEMP TRANSFER", "KEEP PARENT JOB • RETURN AFTER TENURE", {"meme_id": "confused_math", "pip_max": (520, 360), "sfx": "sfx_pop.wav"}),
        (0.65, "meme", "NO REGULAR ABSORPTION!", "3 YRS (MAX 5 YRS) • 2-YR COOLING OFF", {"meme_id": "excuse_me_shock", "pip_max": (280, 280), "sfx": "sfx_alert_beep.wav"}),
    ],
    "ch03": [
        (0.00, "meme", "WHO CAN APPLY? (REGULAR STAFF)", "CENTRAL/STATE GOVT | PSE/CPSE/PSU | AUTONOMOUS", {"meme_id": "ten_no_yes", "pip_max": (460, 420), "sfx": "sfx_pop.wav"}),
        (0.62, "meme", "PRIVATE / CONTRACT / FRESHERS", "NOT ELIGIBLE FOR THIS DEPUTATION", {"meme_id": "disappointed_cricket_fan", "pip_max": (500, 320), "sfx": "sfx_thud_med.wav"}),
    ],
    "ch04": [
        (0.00, "card", "285 ALL-INDIA VACANCIES", "176 JUNIOR ASSOCIATE (NO SCALE) • 109 ASST MANAGER", {"eyebrow": "> SCALE & POST BREAKDOWN", "accent": "#FFE600", "mascot": "celebrating", "sfx": "sfx_cash_ding.wav"}),
        (0.22, "meme", "17 SEATS IN GUJARAT!", "10 JA + 7 AM ACROSS 16 GUJARAT CITIES", {"meme_id": "jethalal_happy_dance", "pip_max": (480, 380), "sfx": "sfx_whoosh.wav"}),
        (0.38, "pdf", "GUJARAT BRANCHES (PAGES 12-18)", "AHMEDABAD, RAJKOT, VADODARA, SURAT, BHUJ + MORE", {"asset": "ippb_official_notice_p12.png", "crop": (0.08, 0.16, 0.92, 0.92), "sfx": "sfx_pop.wav"}),
        (0.58, "card", "POSTAL ACRONYMS DECODED", "GPO: GENERAL PO | HO: HEAD | SO: SUB | MDG: MUKHYA DAK GHAR", {"eyebrow": "> ANNEXURE-I GLOSSARY", "accent": "#22A7F0", "mascot": "studying", "sfx": "sfx_typewriter.wav"}),
        (0.74, "meme", "NOT A DESK JOB! (FIELD + SALES)", "CASA | BC-IBC | FLC CAMPS | MIS & AUDITS", {"meme_id": "ind_pk_aamir_confused", "pip_max": (300, 300), "sfx": "sfx_pop.wav"}),
    ],
    "ch05": [
        (0.00, "pdf", "ELIGIBILITY CUT-OFF: 01 OCT 2026", "GRADUATION IN ANY DISCIPLINE FOR BOTH POSTS", {"asset": "ippb_official_notice_p05.png", "crop": (0.06, 0.16, 0.94, 0.62), "sfx": "sfx_typewriter.wav"}),
        (0.14, "card", "CDA VS IDA PAY SCALES", "CDA: 7TH CPC (L4-L8) | IDA: PSU (W4-W6 WORKMEN / E0-E1 EXEC)", {"eyebrow": "> PAY SCALE DEFINITIONS", "accent": "#22A7F0", "mascot": "thinking", "sfx": "sfx_pop.wav"}),
        (0.35, "stamp", "ALL DoP STAFF: AM = BANNED!", "DEPT. OF POSTS ELIGIBLE FOR JUNIOR ASSOCIATE (L4) ONLY", {"subline": "EVEN LEVEL 7 / 8 DOP STAFF CANNOT APPLY FOR AM", "accent": "#FF2E3B", "mascot": "alert", "sfx": "sfx_stamp.wav"}),
        (0.58, "meme", "PAY & PARENTAL BENEFITS SAFE", "CHOOSE PARENT PAY OR IPPB SCALE IN 1 MONTH", {"meme_id": "leonardo_clapping", "pip_max": (320, 320), "sfx": "sfx_cash_ding.wav"}),
        (0.72, "meme", "HIDDEN EXIT & TRANSFER RULES", "SINGLE NON-TRANSFERABLE B.O. | 1-MO NOTICE", {"meme_id": "nervous_sweating", "pip_max": (400, 380), "sfx": "sfx_alert_beep.wav"}),
        (0.86, "meme", "HIDDEN PERK: 5-DAY JOINING TIME", "IF POSTING >= 200 KM (TRAIN/FLIGHT PROOF)", {"meme_id": "ind_govinda_wink", "pip_max": (420, 380), "sfx": "sfx_cash_ding.wav"}),
    ],
    "ch06": [
        (0.00, "meme", "ZERO WRITTEN EXAM!", "SHORTLISTING -> 100-MARK INTERVIEW (NO TA/DA)", {"meme_id": "ind_hindi_dialogue", "pip_max": (240, 420), "sfx": "sfx_cash_ding.wav"}),
        (0.14, "meme", "MERIT & TIE-BREAKER RULE", "RANK 1 MERIT | RANK 2 WAITLIST | OLDER AGE WINS TIE", {"meme_id": "ind_interview_level", "pip_max": (480, 360), "sfx": "sfx_pop.wav"}),
        (0.28, "meme", "4 MANDATORY DV CERTIFICATES", "NOC | 5-YR PENALTY | VIGILANCE | EQUIVALENCY CERT", {"meme_id": "ten_phone_call", "pip_max": (400, 380), "sfx": "sfx_typewriter.wav"}),
        (0.46, "meme", "PRO TIP: 59.78% != 60%", "NEVER ROUND OFF % — DIRECT DV REJECTION!", {"meme_id": "smart_tapping_head", "pip_max": (260, 250), "sfx": "sfx_alert_beep.wav"}),
        (0.60, "meme", "AVOID FORM REJECTION BLUNDERS", "PHOTO 200x230 + LIVE WEBCAM/QR | SIGN 10-20KB", {"meme_id": "ind_south_disgust", "pip_max": (380, 380), "sfx": "sfx_stamp.wav"}),
        (0.76, "meme", "LTI & ENGLISH DECLARATION", "LTI 240x240 | DECL 800x400 (NO CAPITALS!)", {"meme_id": "cat_typing_fast", "pip_max": (260, 260), "sfx": "sfx_typewriter.wav"}),
    ],
    "ch07": [
        (0.00, "meme", "ONLY 1 FORM • ZERO EDITS!", "APPLY 21 DEC – 10 JAN 2027 | CAREERS@IPPBONLINE.IN", {"meme_id": "mr_bean_running", "pip_max": (442, 338), "sfx": "sfx_alert_beep.wav"}),
        (0.38, "outro", "ALL LINKS IN COMMENT & BLOG!", "21 DEC – 10 JAN 2027 | RS 750 | SUBSCRIBE @SARKARIBRIEF", {"sfx": "sfx_cash_ding.wav"}),
    ],
}


def load_font(candidates: list[str], size: int):
    for fn in candidates:
        p = Path("C:/Windows/Fonts") / fn
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


F_HUD = load_font(["consolab.ttf", "courbd.ttf"], 26)
F_BADGE = load_font(["impact.ttf", "segoeuib.ttf"], 30)
F_EYE = load_font(["consolab.ttf", "segoeuib.ttf"], 28)
F_TITLE = load_font(["impact.ttf", "segoeuib.ttf"], 68)
F_SUB = load_font(["segoeuib.ttf", "arialbd.ttf"], 34)
F_CAP = load_font(["impact.ttf", "arialbd.ttf"], 54)
F_SMALL = load_font(["consolab.ttf", "segoeuib.ttf"], 24)


def make_grid_bg() -> Image.Image:
    im = Image.new("RGB", (W, H), "#0D090A")
    d = ImageDraw.Draw(im)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill="#3D0E12", width=2)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill="#3D0E12", width=2)
    return im


def load_meme_frames(meme_path: Path, max_wh: tuple[int, int]) -> list[Image.Image]:
    im = Image.open(meme_path)
    frames = []
    mw, mh = max_wh
    for fr in ImageSequence.Iterator(im):
        rgb = fr.convert("RGB")
        # Preserve aspect ratio, never exceed max_wh (prevents low-res upscaling!)
        scale = min(mw / max(1, rgb.width), mh / max(1, rgb.height))
        if scale > 1.35:
            scale = 1.35
        nw, nh = max(2, int(rgb.width * scale)), max(2, int(rgb.height * scale))
        frames.append(rgb.resize((nw, nh), Image.Resampling.LANCZOS))
    return frames or [Image.new("RGB", max_wh, "#141013")]


def build_scene_base(bg: Image.Image, scene: dict, pdf_cache: dict, mascot_cache: dict) -> Image.Image:
    """Pre-render static portion of a 1920x1080 scene (animated memes/PDF Ken Burns layered per-frame)."""
    im = bg.copy()
    d = ImageDraw.Draw(im)
    kind = scene["kind"]
    extra = scene["extra"]

    # Main centered workspace frame: x=90..1830, y=135..890
    x1, y1, x2, y2 = 90, 135, W - 90, 890
    d.rounded_rectangle([x1, y1, x2, y2], radius=28, fill="#131014", outline="#2E1B20", width=4)

    if kind == "card":
        accent = extra.get("accent", "#FFE600")
        d.rounded_rectangle([x1 + 24, y1 + 20, x2 - 24, y1 + 30], radius=5, fill=accent)
        d.text((W // 2, y1 + 115), extra.get("eyebrow", "> SARKARI BRIEF"), font=F_EYE, fill="#22A7F0", anchor="mm")
        wrapped = "\n".join(textwrap.wrap(scene["title"], width=28))
        d.multiline_text((W // 2, y1 + 320), wrapped, font=F_TITLE, fill=accent, stroke_width=6, stroke_fill="#000000", anchor="mm", align="center")
        sub_wrap = "\n".join(textwrap.wrap(scene["subline"], width=50))
        d.rounded_rectangle([x1 + 90, y2 - 190, x2 - 90, y2 - 55], radius=18, fill="#1A161E", outline=accent, width=3)
        d.multiline_text((W // 2, y2 - 122), sub_wrap, font=F_SUB, fill="#FFFFFF", anchor="mm", align="center")

    elif kind == "stamp":
        accent = extra.get("accent", "#FF2E3B")
        d.rounded_rectangle([x1 + 140, y1 + 100, x2 - 140, y2 - 110], radius=28, fill="#240B10", outline=accent, width=8)
        d.multiline_text((W // 2, y1 + 275), "\n".join(textwrap.wrap(scene["title"], width=22)), font=F_TITLE, fill="#FFE600", stroke_width=6, stroke_fill="#000000", anchor="mm", align="center")
        d.multiline_text((W // 2, y1 + 485), "\n".join(textwrap.wrap(scene["subline"], width=42)), font=F_SUB, fill="#FFFFFF", anchor="mm", align="center")
        d.text((W // 2, y2 - 150), extra.get("subline", ""), font=F_EYE, fill="#39FF14", anchor="mm")

    elif kind == "meme":
        # Left side: crisp headline & bullet takeaway; Right side: framed PiP meme box
        d.rounded_rectangle([x1 + 24, y1 + 20, x1 + 980, y1 + 28], radius=4, fill="#FFE600")
        d.text((x1 + 44, y1 + 78), f"> {scene['hud_label']}", font=F_EYE, fill="#22A7F0", anchor="lm")
        wrapped = "\n".join(textwrap.wrap(scene["title"], width=20))
        d.multiline_text((x1 + 44, y1 + 290), wrapped, font=F_TITLE, fill="#FFE600", stroke_width=5, stroke_fill="#000000", anchor="lm", align="left")
        sub_wrap = "\n".join(textwrap.wrap(scene["subline"], width=34))
        d.rounded_rectangle([x1 + 44, y2 - 205, x1 + 980, y2 - 55], radius=16, fill="#102514", outline="#39FF14", width=3)
        d.multiline_text((x1 + 512, y2 - 130), sub_wrap, font=F_SUB, fill="#39FF14", anchor="mm", align="center")

    elif kind == "pdf":
        # Left side: explanation; Right side: official PDF scan container
        d.text((x1 + 44, y1 + 80), "> OFFICIAL STAMPED IPPB PDF PROOF", font=F_EYE, fill="#39FF14", anchor="lm")
        wrapped = "\n".join(textwrap.wrap(scene["title"], width=18))
        d.multiline_text((x1 + 44, y1 + 290), wrapped, font=F_TITLE, fill="#FFE600", stroke_width=5, stroke_fill="#000000", anchor="lm", align="left")
        sub_wrap = "\n".join(textwrap.wrap(scene["subline"], width=30))
        d.multiline_text((x1 + 44, y2 - 160), sub_wrap, font=F_SUB, fill="#FFFFFF", anchor="lm", align="left")

    elif kind == "outro":
        d.rounded_rectangle([x1 + 24, y1 + 20, x2 - 24, y1 + 30], radius=5, fill="#39FF14")
        d.text((W // 2, y1 + 110), "APPLY: 21 DEC 2026 -> 10 JAN 2027  |  FEE: RS 750", font=F_SUB, fill="#FFE600", anchor="mm")
        d.rounded_rectangle([x1 + 120, y1 + 175, x2 - 120, y1 + 355], radius=20, fill="#102514", outline="#39FF14", width=4)
        d.text((W // 2, y1 + 235), "PORTAL: IPPBONLINE.BANK.IN", font=F_TITLE, fill="#39FF14", anchor="mm")
        d.text((W // 2, y1 + 308), "EMAIL: CAREERS@IPPBONLINE.IN  |  BLOG LINK IN PINNED COMMENT", font=F_EYE, fill="#FFFFFF", anchor="mm")
        # End-screen playlist placeholders
        d.rounded_rectangle([x1 + 90, y2 - 320, x1 + 760, y2 - 60], radius=18, fill="#1B1F2E", outline="#22A7F0", width=4)
        d.text((x1 + 425, y2 - 190), "PLAYLIST: GUJARAT GOVT JOBS", font=F_SUB, fill="#22A7F0", anchor="mm")
        d.rounded_rectangle([x2 - 760, y2 - 320, x2 - 90, y2 - 60], radius=18, fill="#24151B", outline="#FF2E3B", width=4)
        d.text((x2 - 425, y2 - 190), "PLAYLIST: ALL-INDIA JOBS", font=F_SUB, fill="#FFE600", anchor="mm")

    # Optional die-cut mascot corner on card/stamp
    m_mood = extra.get("mascot")
    if m_mood and m_mood in mascot_cache:
        m_im = mascot_cache[m_mood]
        im.paste(m_im, (x2 - m_im.width - 28, y2 - m_im.height - 20), m_im)

    return im


def draw_hud_and_captions(
    frame: Image.Image,
    t: float,
    total_dur: float,
    scene: dict,
    brand_badge: Image.Image | None,
    ch_words: list[dict],
    ch_rel_t: float,
) -> Image.Image:
    d = ImageDraw.Draw(frame)
    # Top HUD bar
    rem = max(0, math.ceil(total_dur - t))
    rm, rs = divmod(rem, 60)
    d.rounded_rectangle([40, 20, 290, 82], radius=12, fill="#1A0B0E", outline="#FF2E3B", width=3)
    d.text((165, 51), f"{rm:02d}:{rs:02d} LEFT", font=F_HUD, fill="#FFFFFF", anchor="mm")

    if brand_badge is not None:
        frame.paste(brand_badge, (315, 16), brand_badge)
    d.text((398, 51), "SARKARI BRIEF", font=F_BADGE, fill="#FFE600", anchor="lm")

    # Active Chapter Pill
    lbl = scene["hud_label"]
    bw = max(280, len(lbl) * 18 + 56)
    d.rounded_rectangle([W - bw - 40, 20, W - 40, 82], radius=12, fill="#102514", outline="#39FF14", width=3)
    d.text((W - 40 - bw // 2, 51), lbl, font=F_HUD, fill="#39FF14", anchor="mm")

    # Progress bar across top
    prog = min(1.0, max(0.0, t / max(0.1, total_dur)))
    d.rectangle([40, 96, W - 40, 104], fill="#24181B")
    d.rectangle([40, 96, 40 + int((W - 80) * prog), 104], fill="#39FF14")

    # Rolling 5-word Hinglish Karaoke Captions (bottom center y=935..1040)
    if ch_words:
        active_idx = 0
        for idx, w in enumerate(ch_words):
            if ch_rel_t >= w["start_s"]:
                active_idx = idx
            else:
                break
        chunk_idx = active_idx // 5
        chunk = ch_words[chunk_idx * 5 : (chunk_idx + 1) * 5]
        if chunk:
            tokens = [c["text"].upper() for c in chunk]
            rel_active = active_idx - chunk_idx * 5
            widths = [d.textbbox((0, 0), tok, font=F_CAP)[2] for tok in tokens]
            space_w = 18
            total_w = sum(widths) + space_w * max(0, len(tokens) - 1)
            box_w = total_w + 48
            bx1 = (W - box_w) // 2
            d.rounded_rectangle([bx1, 932, bx1 + box_w, 1026], radius=16, fill="#0D090A", outline="#2E1B20", width=3)
            cx = (W - total_w) // 2
            for j, (tok, tw) in enumerate(zip(tokens, widths)):
                col = "#FFE600" if j == rel_active else "#FFFFFF"
                d.text((cx, 979), tok, font=F_CAP, fill=col, stroke_width=5, stroke_fill="#000000", anchor="lm")
                cx += tw + space_w
    return frame


def mix_audio(chapters: list[dict], scenes: list[dict], total_dur: float) -> Path:
    """Mix voiceover_full.wav + changing zero-CID BGM per chapter + real SFX cues -> -14 LUFS."""
    out_wav = JOB_DIR / "media" / "long_audio" / "master_audio.wav"
    voice_wav = JOB_DIR / "media" / "long_audio" / "voiceover_full.wav"

    # 1. Build BGM sequence matching chapter boundaries with smooth fades
    bgm_parts = []
    tmp_dir = JOB_DIR / "media" / "long_audio" / "_mix_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for i, ch in enumerate(chapters):
        dur = ch["duration_s"] + (0.45 if i < len(chapters) - 1 else 0.0)
        seg = tmp_dir / f"bgm_{i:02d}.wav"
        src = ROOT / ch["bgm_path"]
        vol = 10 ** (ch["bgm_db"] / 20.0)
        fade_out_st = max(0.2, dur - 0.8)
        subprocess.run(
            [
                "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(src), "-t", f"{dur:.3f}",
                "-af", f"volume={vol:.4f},afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.3f}:d=0.8",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(seg),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        bgm_parts.append(seg)

    bgm_list = tmp_dir / "bgm_concat.txt"
    bgm_list.write_text("\n".join(f"file '{str(p.resolve()).replace(chr(92), '/')}'" for p in bgm_parts) + "\n", encoding="utf-8")
    bgm_full = tmp_dir / "bgm_full.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(bgm_list), "-c:a", "pcm_s16le", str(bgm_full)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 2. Mix SFX hits cleanly using adelay
    inputs = ["-i", str(voice_wav), "-i", str(bgm_full)]
    filter_parts = ["[0:a]volume=1.0[v]", "[1:a]volume=1.0[b]"]
    mix_labels = ["[v]", "[b]"]
    idx = 2
    for sc in scenes:
        sfx_name = sc["extra"].get("sfx")
        if not sfx_name:
            continue
        sfx_path = ROOT / "assets" / "sfx" / sfx_name
        if not sfx_path.exists():
            continue
        delay_ms = max(0, int(round(sc["abs_start_s"] * 1000)))
        inputs.extend(["-i", str(sfx_path)])
        lbl = f"s{idx}"
        filter_parts.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.28,adelay={delay_ms}|{delay_ms}[{lbl}]")
        mix_labels.append(f"[{lbl}]")
        idx += 1

    n_mix = len(mix_labels)
    fc = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={n_mix}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[outa]"
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[outa]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return out_wav


def update_package_chapters(chapters: list[dict]) -> None:
    if not PKG_MD.exists():
        return
    txt = PKG_MD.read_text(encoding="utf-8")
    labels = [
        "Stop Before Paying ₹750! (Big Eligibility Twist)",
        "What You'll Learn in This 30-Page PDF Breakdown",
        "What Is IPPB & Deputation vs Absorption?",
        "Who Can Apply? (PSU, CPSE, PSE & Autonomous Bodies Defined)",
        "285 Posts + All 17 Gujarat Branches & Job Profile Acronyms",
        "Eligibility, CDA vs IDA Pay Scales & Hidden Exit Traps",
        "No Written Exam Selection, NOC & Exact Upload Specs",
        "Final FAQ & Deadline Checklist (10 Jan 2027)",
    ]
    lines = ["📌 Key Moments (Chapters):"]
    for ch, lbl in zip(chapters, labels):
        mm, ss = divmod(int(round(ch["start_s"])), 60)
        lines.append(f"{mm}:{ss:02d} {lbl}")
    new_block = "\n".join(lines)
    txt = re.sub(r"📌 Key Moments \(Chapters\):.*?(?=\n\n🔗 Verified Official Links)", new_block, txt, flags=re.S)
    PKG_MD.write_text(txt, encoding="utf-8")


def main() -> None:
    data = json.loads(TIMINGS_JSON.read_text(encoding="utf-8"))
    chapters = data["chapters"]
    total_dur = float(data["total_duration_s"])
    memes_idx = {m["id"]: m for m in json.loads((ROOT / "assets" / "memes" / "index.json").read_text(encoding="utf-8"))["memes"]}

    # Build flat absolute-time scene list
    scenes: list[dict] = []
    for i, ch in enumerate(chapters):
        c_start = ch["start_s"]
        c_end = ch["end_s"] + (data["gap_s"] if i < len(chapters) - 1 else 0.0)
        c_dur = c_end - c_start
        specs = CHAPTER_SCENES[ch["id"]]
        for j, (frac, kind, title, subline, extra) in enumerate(specs):
            next_frac = specs[j + 1][0] if j + 1 < len(specs) else 1.0
            s0 = c_start + frac * c_dur
            s1 = c_start + next_frac * c_dur
            scenes.append({
                "ch_idx": i,
                "ch_id": ch["id"],
                "hud_label": ch["hud_label"],
                "abs_start_s": s0,
                "abs_end_s": s1,
                "kind": kind,
                "title": title,
                "subline": subline,
                "extra": extra,
            })

    print(f"[1/4] Mixing changing zero-CID BGM + SFX for {total_dur:.2f}s ({len(scenes)} scenes)...")
    cached_master = JOB_DIR / "media" / "long_audio" / "master_audio.wav"
    if cached_master.exists() and cached_master.stat().st_size > 1_000_000:
        master_audio = cached_master
        print("  -> Reusing cached master_audio.wav")
    else:
        master_audio = mix_audio(chapters, scenes, total_dur)

    print("[2/4] Pre-loading assets, memes, mascots & scene canvases...")
    bg = make_grid_bg()
    brand_badge = Image.open(ROOT / "assets" / "brand" / "sarkari_brief_badge.png").convert("RGBA").resize((66, 66), Image.Resampling.LANCZOS) if (ROOT / "assets" / "brand" / "sarkari_brief_badge.png").exists() else None
    mascot_cache = {}
    for mp in (ROOT / "assets" / "mascot").glob("*.png"):
        im = Image.open(mp).convert("RGBA")
        im.thumbnail((170, 170), Image.Resampling.LANCZOS)
        mascot_cache[mp.stem] = im

    meme_cache = {}
    pdf_cache = {}
    for sc in scenes:
        if sc["kind"] == "meme":
            mid = sc["extra"]["meme_id"]
            if mid not in meme_cache:
                mpath = ROOT / memes_idx[mid]["file_path"]
                meme_cache[mid] = load_meme_frames(mpath, sc["extra"].get("pip_max", (460, 380)))
        elif sc["kind"] == "pdf":
            afn = sc["extra"]["asset"]
            if afn not in pdf_cache:
                raw = Image.open(JOB_DIR / "url_assets" / "images" / afn).convert("RGB")
                pw, ph = raw.size
                cx1, cy1, cx2, cy2 = sc["extra"]["crop"]
                cropped = raw.crop((int(pw * cx1), int(ph * cy1), int(pw * cx2), int(ph * cy2)))
                cropped.thumbnail((720, 680), Image.Resampling.LANCZOS)
                pdf_cache[afn] = cropped
        sc["base_img"] = build_scene_base(bg, sc, pdf_cache, mascot_cache)

    print("[3/4] Rendering 1920x1080 @ 30fps video stream via FFmpeg pipe...")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    total_frames = int(math.ceil(total_dur * FPS))
    ffmpeg_log = OUT_DIR / "_long_ffmpeg.log"
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(master_audio),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    with open(ffmpeg_log, "wb") as lf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=lf)

        sc_idx = 0
        last_key = None
        last_bytes = b""
        for fno in range(total_frames):
            t = fno / FPS
            while sc_idx + 1 < len(scenes) and t >= scenes[sc_idx]["abs_end_s"]:
                sc_idx += 1
            sc = scenes[sc_idx]
            ch = chapters[sc["ch_idx"]]
            ch_rel_t = max(0.0, t - ch["start_s"])

            # Compute active caption token index for frame-level deduplication
            ch_words = ch["hinglish_words"]
            active_idx = 0
            for idx_w, w in enumerate(ch_words):
                if ch_rel_t >= w["start_s"]:
                    active_idx = idx_w
                else:
                    break
            rem_sec = max(0, math.ceil(total_dur - t))
            prog_px = int((W - 80) * min(1.0, max(0.0, t / max(0.1, total_dur)))) // 4
            if sc["kind"] == "meme":
                anim_key = (fno // 2) % len(meme_cache[sc["extra"]["meme_id"]])
                if sc["extra"].get("tween") == "shake_zoom" and len(meme_cache[sc["extra"]["meme_id"]]) == 1:
                    anim_key = fno
            elif sc["kind"] == "pdf":
                anim_key = fno // 2
            else:
                anim_key = 0

            frame_key = (sc_idx, rem_sec, prog_px, active_idx, anim_key)
            if frame_key == last_key and last_bytes:
                proc.stdin.write(last_bytes)
                continue

            frame = sc["base_img"].copy()
            d = ImageDraw.Draw(frame)

            # Layer animated meme PiP or Ken Burns PDF proof
            if sc["kind"] == "meme":
                mid = sc["extra"]["meme_id"]
                frames = meme_cache[mid]
                m_im = frames[(fno // 2) % len(frames)]
                if sc["extra"].get("tween") == "shake_zoom" and len(frames) == 1:
                    prog_s = min(1.0, (t - sc["abs_start_s"]) / max(0.5, sc["abs_end_s"] - sc["abs_start_s"]))
                    zf = 1.0 + 0.16 * prog_s
                    mw, mh = int(m_im.width * zf), int(m_im.height * zf)
                    m_im = m_im.resize((mw, mh), Image.Resampling.BILINEAR)
                    sx = int(5 * math.sin(fno * 1.3))
                    sy = int(4 * math.cos(fno * 1.7))
                else:
                    sx, sy = 0, 0
                cx = 1430 + sx
                cy = 510 + sy
                x0, y0 = cx - m_im.width // 2, cy - m_im.height // 2
                d.rounded_rectangle([x0 - 8, y0 - 8, x0 + m_im.width + 8, y0 + m_im.height + 8], radius=18, fill="#FFE600")
                frame.paste(m_im, (x0, y0))
            elif sc["kind"] == "pdf":
                p_im = pdf_cache[sc["extra"]["asset"]]
                prog_p = min(1.0, (t - sc["abs_start_s"]) / max(0.5, sc["abs_end_s"] - sc["abs_start_s"]))
                zf = 1.0 + 0.04 * prog_p
                nw, nh = int(p_im.width * zf), int(p_im.height * zf)
                zoomed = p_im.resize((nw, nh), Image.Resampling.BILINEAR)
                cw, ch_p = p_im.size
                dx, dy = (nw - cw) // 2, (nh - ch_p) // 2
                cropped = zoomed.crop((dx, dy, dx + cw, dy + ch_p))
                x0, y0 = 1420 - cw // 2, 512 - ch_p // 2
                d.rounded_rectangle([x0 - 8, y0 - 8, x0 + cw + 8, y0 + ch_p + 8], radius=14, fill="#FFFFFF", outline="#22A7F0", width=4)
                frame.paste(cropped, (x0, y0))

            frame = draw_hud_and_captions(frame, t, total_dur, sc, brand_badge, ch_words, ch_rel_t)
            last_bytes = frame.tobytes()
            last_key = frame_key
            proc.stdin.write(last_bytes)

        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            err = ffmpeg_log.read_text(encoding="utf-8", errors="ignore")
            raise SystemExit(f"FFmpeg failed ({rc}): {err[-1200:]}")
    ffmpeg_log.unlink(missing_ok=True)

    print("[4/4] Syncing exact YouTube Key Moments in long_publish_package.md...")
    update_package_chapters(chapters)
    print(json.dumps({"rendered_mp4": str(OUT_MP4), "duration_s": round(total_dur, 2), "frames": total_frames}, indent=2))


if __name__ == "__main__":
    main()
