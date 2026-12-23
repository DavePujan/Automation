#!/usr/bin/env python3
"""Render a pro-edited, style-bible compliant 9:16 Reel/Short (or 16:9 future long-form) at 30fps:
- Real-time 1Hz ticking countdown HUD + smooth 30fps progress bar
- Pro beat-to-beat transitions (slide_left, slide_up, zoom_punch, wipe_reveal, flash_cut, cross_dissolve)
- Inside-beat motion choreography (Ken Burns + proof scan bar, spring pop-in, stamp slam + shake, looping GIF/MP4 memes, transparent die-cut bobbing mascot)
- Verbatim word-synced karaoke captions matching 100% what TTS is speaking
- Real Openverse CC0 SFX + sidechain-ducked non-CID BGM mastered to -14 LUFS
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageSequence

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "find-content", "scripts")))
from select_meme_context import select_meme_for_beat

FFMPEG_DIR_FALLBACK = r"C:\Users\ASUS\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"


def resolve_bin(name: str) -> str:
    return shutil.which(name) or os.path.join(FFMPEG_DIR_FALLBACK, f"{name}.exe")


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ease_out_cubic(p: float) -> float:
    p = max(0.0, min(1.0, p))
    return 1.0 - (1.0 - p) ** 3


def ease_out_back(p: float, overshoot: float = 1.45) -> float:
    p = max(0.0, min(1.0, p))
    return 1.0 + (overshoot + 1.0) * ((p - 1.0) ** 3) + overshoot * ((p - 1.0) ** 2)


def load_font(candidates: list[str], size: int):
    win_fonts = "C:/Windows/Fonts"
    mapping = {
        "Impact": "impact.ttf",
        "Arial Black": "ariblk.ttf",
        "Consolas Bold": "consolab.ttf",
        "Courier New Bold": "courbd.ttf",
        "Segoe UI Bold": "segoeuib.ttf",
    }
    for name in candidates + ["Arial Black", "Consolas Bold", "Segoe UI Bold"]:
        fn = mapping.get(name, name)
        path = os.path.join(win_fonts, fn) if not os.path.isabs(fn) else fn
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def pick_bgm_for_job(manifest: dict, bgm_arg: str | None) -> str | None:
    if bgm_arg == "none":
        return None
    if bgm_arg and os.path.exists(bgm_arg):
        return bgm_arg
    idx_p = os.path.join("assets", "bgm", "index.json")
    if not os.path.exists(idx_p):
        return None
    tracks = [t for t in json.load(open(idx_p, encoding="utf-8")).get("tracks", []) if os.path.exists(t.get("file_path", ""))]
    if not tracks:
        return None
    no_cid = [t for t in tracks if not t.get("youtube_content_id")]
    pool = no_cid or tracks
    ntype = (manifest.get("notice_type") or "").upper()
    if ntype in ("CALL_LETTER", "RESULT_OR_MARKS"):
        urgent = [t for t in pool if "urgent" in (t.get("when_to_use") or "").lower() or t.get("duration_s", 0) <= 95]
        return (urgent or pool)[0]["file_path"]
    steady = [t for t in pool if t.get("duration_s", 0) >= 85]
    return (steady or pool)[0]["file_path"]


def draw_grid_bg(w: int, h: int, bg_hex: str, grid_hex: str, step: int) -> Image.Image:
    img = Image.new("RGB", (w, h), bg_hex)
    d = ImageDraw.Draw(img)
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=grid_hex, width=2)
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=grid_hex, width=2)
    # Subtle top & bottom dark radial vignette so HUD and captions stay punchy
    arr = np.asarray(img, dtype=np.float32)
    yy, xx = np.ogrid[:h, :w]
    dist = np.sqrt(((xx - w / 2.0) / (w * 0.6)) ** 2 + ((yy - h / 2.0) / (h * 0.58)) ** 2)
    vig = np.clip(1.0 - 0.34 * (dist ** 2), 0.55, 1.0)[:, :, None]
    return Image.fromarray(np.clip(arr * vig, 0, 255).astype(np.uint8))


def rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return m


def load_meme_frames(meme_path: str, sw: int, sh: int) -> list[Image.Image]:
    """Decode GIF/MP4 meme into clean rounded dark-framed RGBA stage images."""
    ext = os.path.splitext(meme_path)[1].lower()
    raw_frames = []
    if ext == ".gif":
        im = Image.open(meme_path)
        for idx, fr in enumerate(ImageSequence.Iterator(im)):
            if idx >= 120:
                break
            raw_frames.append(fr.convert("RGB"))
    else:
        ffprobe = resolve_bin("ffprobe")
        ffmpeg = resolve_bin("ffmpeg")
        out = subprocess.check_output([
            ffmpeg, "-y", "-i", meme_path, "-vf", f"fps=30,scale={sw - 16}:{sh - 16}:force_original_aspect_ratio=decrease",
            "-vframes", "120", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
        ], stderr=subprocess.DEVNULL)
        probe = json.loads(subprocess.check_output([
            ffprobe, "-v", "quiet", "-print_format", "json", "-show_streams", meme_path
        ], text=True))
        vs = next(s for s in probe["streams"] if s["codec_type"] == "video")
        iw, ih = vs["width"], vs["height"]
        sc = min((sw - 16) / max(1, iw), (sh - 16) / max(1, ih))
        fw, fh = max(2, int(iw * sc) & ~1), max(2, int(ih * sc) & ~1)
        fbytes = fw * fh * 3
        for pos in range(0, len(out) - fbytes + 1, fbytes):
            raw_frames.append(Image.frombytes("RGB", (fw, fh), out[pos:pos + fbytes]))

    if not raw_frames:
        return []

    rmask = rounded_mask(sw, sh, 24)
    framed = []
    for fr in raw_frames:
        stage = Image.new("RGB", (sw, sh), "#141013")
        f_copy = fr.copy()
        f_copy.thumbnail((sw - 16, sh - 16), Image.LANCZOS)
        ax = (sw - f_copy.width) // 2
        ay = (sh - f_copy.height) // 2
        stage.paste(f_copy, (ax, ay))
        d = ImageDraw.Draw(stage)
        d.rounded_rectangle([2, 2, sw - 3, sh - 3], radius=24, outline="#FF2E3B", width=4)
        rgba = stage.convert("RGBA")
        rgba.putalpha(rmask)
        framed.append(rgba)
    return framed


def pick_transition_style(beat: dict, idx: int) -> str:
    explicit = (beat.get("transition") or "").lower().strip()
    if explicit:
        return explicit
    if idx == 1:
        return "zoom_punch"
    sfx = (beat.get("sfx") or "").lower()
    vt = (beat.get("visual_type") or "").lower()
    if vt == "red_stamp" or sfx == "stamp":
        return "flash_cut"
    if sfx == "vine_boom":
        return "zoom_punch"
    if vt == "url_asset":
        return "slide_up"
    if sfx == "whoosh":
        return "slide_left"
    cycle = ["slide_left", "wipe_reveal", "slide_up", "cross_dissolve"]
    return cycle[idx % len(cycle)]


def transition_blend(prev_rgb: np.ndarray, next_rgb: np.ndarray, style: str, p: float, accent_rgb: tuple[int, int, int]) -> np.ndarray:
    """Apply crisp 30fps pro-editor transitions cleanly inside stage region."""
    h, w, _ = next_rgb.shape
    ep = ease_out_cubic(p)
    if style == "slide_left":
        out = np.zeros_like(next_rgb)
        in_x = int(round((1.0 - ep) * w))
        out_shift = int(round(ep * w * 0.35))
        # Darken outgoing slightly for depth
        out_dim = (prev_rgb.astype(np.float32) * (1.0 - 0.35 * ep)).astype(np.uint8)
        if out_shift < w:
            out[:, :w - out_shift] = out_dim[:, out_shift:]
        if in_x < w:
            out[:, in_x:] = next_rgb[:, :w - in_x]
        if 3 < in_x < w - 3:
            out[:, in_x - 3:in_x + 3] = accent_rgb
        return out
    elif style == "slide_up":
        out = np.zeros_like(next_rgb)
        in_y = int(round((1.0 - ep) * h))
        out_shift = int(round(ep * h * 0.25))
        out_dim = (prev_rgb.astype(np.float32) * (1.0 - 0.30 * ep)).astype(np.uint8)
        if out_shift < h:
            out[:h - out_shift, :] = out_dim[out_shift:, :]
        if in_y < h:
            out[in_y:, :] = next_rgb[:h - in_y, :]
        if 3 < in_y < h - 3:
            out[in_y - 3:in_y + 3, :] = accent_rgb
        return out
    elif style == "wipe_reveal":
        cut_x = max(0, min(w, int(round(ep * w))))
        out = prev_rgb.copy()
        if cut_x > 0:
            out[:, :cut_x] = next_rgb[:, :cut_x]
        if 3 < cut_x < w - 3:
            out[:, cut_x - 3:cut_x + 3] = accent_rgb
        return out
    elif style == "flash_cut":
        base = next_rgb if p >= 0.32 else prev_rgb
        flash_amp = max(0.0, 1.0 - abs(p - 0.32) / 0.32) * 0.58
        if flash_amp <= 0.01:
            return base
        return np.clip(base.astype(np.float32) * (1.0 - flash_amp) + 255.0 * flash_amp, 0, 255).astype(np.uint8)
    elif style == "zoom_punch":
        # Quick incoming scale snap + subtle brightness flash at start
        if p < 0.35:
            # Blend quick dissolve
            a = p / 0.35
            mix = (prev_rgb.astype(np.float32) * (1 - a) + next_rgb.astype(np.float32) * a)
        else:
            mix = next_rgb.astype(np.float32)
        sc = 1.0 + (1.0 - ep) * 0.14
        nw, nh = max(1, int(w / sc)), max(1, int(h / sc))
        x0, y0 = (w - nw) // 2, (h - nh) // 2
        crop = Image.fromarray(np.clip(mix, 0, 255).astype(np.uint8)).crop((x0, y0, x0 + nw, y0 + nh)).resize((w, h), Image.BILINEAR)
        arr = np.asarray(crop, dtype=np.float32)
        flash = max(0.0, 1.0 - abs(p - 0.25) / 0.25) * 0.30
        return np.clip(arr * (1.0 - flash) + 255.0 * flash, 0, 255).astype(np.uint8)
    else:  # cross_dissolve
        return np.clip(prev_rgb.astype(np.float32) * (1.0 - ep) + next_rgb.astype(np.float32) * ep, 0, 255).astype(np.uint8)


def fit_wrapped_font(draw: ImageDraw.ImageDraw, text: str, candidates: list[str], start_size: int, wrap_w: int, max_w: int):
    """Wrap text and shrink font size cleanly if wide capital glyphs exceed stage padding."""
    wrapped = "\n".join(textwrap.wrap(text.upper(), width=wrap_w))
    for sz in range(start_size, 36, -4):
        fnt = load_font(candidates, sz)
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=fnt, align="center")
        if (bbox[2] - bbox[0]) <= max_w:
            return wrapped, fnt
    return wrapped, load_font(candidates, 36)


def build_stage_asset(beat: dict, tokens: dict, aspect: str, sb: dict):
    """Build reusable stage renderer for one beat (returns callable(beat_f, n_frames) -> RGB stage + mascot metadata)."""
    sw, sh = sb["w"], sb["h"]
    pal = tokens["palette"]
    vtype = beat.get("visual_type", "terminal_card")
    vspec = beat.get("visual_spec") or {}
    tag_font = load_font(tokens["typography"]["hud_font_candidates"], 30 if aspect == "9:16" else 24)
    head_cands = tokens["typography"]["card_headline_font_candidates"]
    head_base_sz = 84 if aspect == "9:16" else 74
    card_big = load_font(head_cands, head_base_sz)
    card_sub = load_font(tokens["typography"]["hud_font_candidates"], 38 if aspect == "9:16" else 32)

    if vtype == "meme_cut":
        mp = vspec.get("meme_path", "")
        if not mp or not os.path.exists(mp):
            matched = select_meme_for_beat(beat)
            if matched:
                mp = matched["file_path"]
        if mp and os.path.exists(mp):
            mframes = load_meme_frames(mp, sw, sh)
            if mframes:
                def render_meme(bf: int, n_f: int, grid_stage_rgb: np.ndarray) -> np.ndarray:
                    fr = mframes[bf % len(mframes)]
                    # Spring scale pop-in over first 6 frames
                    if bf < 6:
                        sc = min(1.04, ease_out_back(bf / 5.0, overshoot=0.9))
                        nw, nh = max(2, int(sw * sc)), max(2, int(sh * sc))
                        fr_s = fr.resize((nw, nh), Image.BILINEAR)
                        bg = Image.fromarray(grid_stage_rgb).convert("RGBA")
                        bg.paste(fr_s, ((sw - nw) // 2, (sh - nh) // 2), fr_s)
                        return np.asarray(bg.convert("RGB"))
                    bg = Image.fromarray(grid_stage_rgb).convert("RGBA")
                    bg.paste(fr, (0, 0), fr)
                    return np.asarray(bg.convert("RGB"))
                return "meme_cut", render_meme

    if vtype == "url_asset" and vspec.get("asset_path") and os.path.exists(vspec["asset_path"]):
        src_orig = Image.open(vspec["asset_path"]).convert("RGB")
        box_w, box_h = sw - 48, sh - 130
        # Fit base image once at 1.08x resolution so Ken Burns zoom stays tack-sharp
        if src_orig.height > src_orig.width * 1.15:
            base_scale = (box_w * 1.08) / max(1, src_orig.width)
        else:
            base_scale = min((box_w * 1.08) / max(1, src_orig.width), (box_h * 1.08) / max(1, src_orig.height))
        hi_w = max(box_w, int(src_orig.width * base_scale))
        hi_h = max(1, int(src_orig.height * base_scale))
        hi_img = src_orig.resize((hi_w, hi_h), Image.LANCZOS)
        lbl = (vspec.get("highlight_label") or "OFFICIAL PORTAL PROOF").upper()[:44]

        # Frame shell + bottom footer bar pre-rendered
        shell = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shell)
        sd.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=24, fill="#141013", outline=pal["metric_blue"], width=4)
        sd.rectangle([24, sh - 84, sw - 24, sh - 18], fill="#0E1B24", outline=pal["metric_blue"], width=2)
        sd.text((sw // 2, sh - 51), lbl, font=tag_font, fill=pal["impact_yellow"], anchor="mm")
        rmask = rounded_mask(sw, sh, 24)

        def render_url(bf: int, n_f: int, grid_stage_rgb: np.ndarray) -> np.ndarray:
            u = bf / max(1, n_f - 1)
            zoom = 1.0 + 0.065 * u
            vis_w, vis_h = min(hi_w, box_w), min(hi_h, box_h)
            crop_w = max(2, int(vis_w / zoom))
            crop_h = max(2, int(vis_h / zoom))
            # Gentle vertical scan on tall official PDFs + centered zoom
            max_y = max(0, min(hi_h - crop_h, int((hi_h - crop_h) * 0.25 * u)))
            cx0 = max(0, (hi_w - crop_w) // 2)
            cy0 = max_y
            patch = hi_img.crop((cx0, cy0, cx0 + crop_w, cy0 + crop_h)).resize((vis_w, vis_h), Image.BILINEAR)

            frame_im = shell.copy()
            ax = (sw - vis_w) // 2
            ay = 20 + (box_h - vis_h) // 2
            frame_im.paste(patch, (ax, ay))
            # Subtle glowing yellow scan highlight sweep across document (frames 8..36)
            if 6 <= bf <= min(n_f - 4, 42):
                sp = (bf - 6) / 36.0
                sy = ay + int(sp * (vis_h - 44))
                ov = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
                ImageDraw.Draw(ov).rectangle([ax + 12, sy, ax + vis_w - 12, sy + 40], fill=(255, 230, 0, 44), outline=(255, 230, 0, 140), width=2)
                frame_im = Image.alpha_composite(frame_im, ov)
            frame_im.putalpha(rmask)
            bg = Image.fromarray(grid_stage_rgb).convert("RGBA")
            bg.paste(frame_im, (0, 0), frame_im)
            return np.asarray(bg.convert("RGB"))
        return "url_asset", render_url

    if vtype == "red_stamp":
        stamp_card = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp_card)
        sd.rounded_rectangle([34, 210, sw - 34, sh - 210], radius=28, fill=(28, 10, 14, 245), outline=pal["stamp_red"], width=12)
        sd.rounded_rectangle([54, 230, sw - 54, sh - 230], radius=20, outline=pal["stamp_red"], width=3)
        headline = vspec.get("headline") or beat.get("caption_text", "")
        txt, stamp_fnt = fit_wrapped_font(sd, headline, head_cands, head_base_sz, 14, sw - 160)
        sd.multiline_text((sw // 2, sh // 2), txt, font=stamp_fnt, fill=pal["stamp_red"], anchor="mm", align="center")
        stamp_tilted = stamp_card.rotate(4, resample=Image.BICUBIC)
        shake_seq = [(10, -8), (-9, 7), (6, -5), (-3, 2)]

        def render_stamp(bf: int, n_f: int, grid_stage_rgb: np.ndarray) -> np.ndarray:
            bg = Image.fromarray(grid_stage_rgb).convert("RGBA")
            if bf < 5:
                sc = 1.60 - 0.60 * ease_out_cubic(bf / 4.0)
                nw, nh = int(sw * sc), int(sh * sc)
                st = stamp_tilted.resize((nw, nh), Image.BILINEAR)
                bg.paste(st, ((sw - nw) // 2, (sh - nh) // 2), st)
            else:
                dx, dy = shake_seq[bf - 5] if bf - 5 < len(shake_seq) else (0, 0)
                bg.paste(stamp_tilted, (dx, dy), stamp_tilted)
            return np.asarray(bg.convert("RGB"))
        return "red_stamp", render_stamp

    # Default: kinetic terminal_card
    accent_key = vspec.get("accent", "impact_yellow")
    accent = pal.get(accent_key, pal["impact_yellow"])
    headline_raw = (vspec.get("headline") or beat.get("tag") or beat["caption_text"]).upper()
    sub_raw = (vspec.get("subline") or "").upper()
    card = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([0, 76, sw - 1, sh - 76], radius=26, fill=(18, 16, 20, 248), outline="#332026", width=4)
    # Crisp top accent bar inside terminal card
    cd.rounded_rectangle([24, 96, sw - 24, 108], radius=6, fill=accent)
    headline, head_fnt = fit_wrapped_font(cd, headline_raw, head_cands, head_base_sz, 16, sw - 96)
    sub = "\n".join(textwrap.wrap(sub_raw, width=28))
    cd.multiline_text((sw // 2, sh // 2 - 48), headline, font=head_fnt, fill=accent, anchor="mm", align="center")
    if sub:
        cd.multiline_text((sw // 2, sh // 2 + 125), sub, font=card_sub, fill="#E0E0E8", anchor="mm", align="center")

    def render_card(bf: int, n_f: int, grid_stage_rgb: np.ndarray) -> np.ndarray:
        bg = Image.fromarray(grid_stage_rgb).convert("RGBA")
        if bf < 7:
            ep = ease_out_back(bf / 6.0, overshoot=1.15)
            dy = int(round((1.0 - min(1.02, ep)) * 68))
            sc = 0.90 + 0.10 * ep
            nw, nh = max(2, int(sw * sc)), max(2, int(sh * sc))
            cs = card.resize((nw, nh), Image.BILINEAR)
            bg.paste(cs, ((sw - nw) // 2, (sh - nh) // 2 + dy), cs)
        else:
            bg.paste(card, (0, 0), card)
        return np.asarray(bg.convert("RGB"))
    return "terminal_card", render_card


def build_karaoke_chunks(words: list[dict], beat_start: float, beat_end: float, fallback_text: str, max_words: int = 4) -> list[dict]:
    """Build rolling 2-to-4 word karaoke chunks synced to word boundaries (fallback proportional if missing)."""
    if not words:
        toks = [t for t in fallback_text.split() if t.strip()]
        dur = max(0.3, beat_end - beat_start)
        if not toks:
            return []
        wstep = dur / len(toks)
        words = [{"text": t, "offset_s": i * wstep, "duration_s": wstep} for i, t in enumerate(toks)]

    chunks = []
    cur = []
    cur_len = 0
    for wi, w in enumerate(words):
        txt = w["text"].upper()
        if cur and (len(cur) >= max_words or cur_len + len(txt) + 1 > 28):
            chunks.append(cur)
            cur = []
            cur_len = 0
        cur.append({
            "text": txt,
            "abs_start": beat_start + float(w.get("offset_s", 0.0)),
            "abs_end": beat_start + float(w.get("offset_s", 0.0)) + max(0.06, float(w.get("duration_s", 0.2))),
        })
        cur_len += len(txt) + 1
    if cur:
        chunks.append(cur)

    # Make chunks contiguous across beat duration so captions never flash off cleanly between words
    out = []
    for ci, ch in enumerate(chunks):
        c_start = beat_start if ci == 0 else ch[0]["abs_start"]
        c_end = beat_end if ci == len(chunks) - 1 else chunks[ci + 1][0]["abs_start"]
        out.append({"start_s": c_start, "end_s": max(c_start + 0.05, c_end), "words": ch})
    return out


def render_caption_pill(chunk_words: list[dict], active_idx: int, cb: dict, pal: dict, cap_font, stroke_px: int) -> Image.Image:
    """Render pixel-measured verbatim karaoke caption box (<=2 lines) with active word highlight."""
    cw, ch = cb["w"], cb["h"]
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    font = cap_font
    max_line_px = cw - 88
    # Fit words into <= 2 balanced lines; step font down slightly only if needed to fit pixel bounds cleanly
    for sz_try in (font.size, int(font.size * 0.88), int(font.size * 0.78)):
        try:
            f_test = ImageFont.truetype(font.path, sz_try) if hasattr(font, "path") else font
        except Exception:
            f_test = font
        space_w = int(d.textlength(" ", font=f_test))
        lines: list[list[tuple[int, str]]] = [[]]
        cur_px = 0
        for i, w in enumerate(chunk_words):
            t = w["text"]
            tw = int(d.textlength(t, font=f_test))
            split_mid = len(lines) == 1 and len(chunk_words) >= 3 and i >= (len(chunk_words) + 1) // 2
            if lines[-1] and (cur_px + space_w + tw > max_line_px or split_mid):
                lines.append([])
                cur_px = 0
            lines[-1].append((i, t))
            cur_px += tw + (space_w if len(lines[-1]) > 1 else 0)
        line_h = int(f_test.size * 1.10)
        tot_h = line_h * len(lines) + 20
        widest = max(sum(int(d.textlength(tok, font=f_test)) for _, tok in ln) + space_w * max(0, len(ln) - 1) for ln in lines)
        if widest <= max_line_px and tot_h <= ch - 4 and len(lines) <= 2:
            font = f_test
            break

    space_w = int(d.textlength(" ", font=font))
    line_h = int(font.size * 1.10)
    line_metrics = []
    max_lw = 0
    for ln in lines:
        widths = [int(d.textlength(tok, font=font)) for _, tok in ln]
        lw = sum(widths) + space_w * max(0, len(ln) - 1)
        max_lw = max(max_lw, lw)
        line_metrics.append((ln, widths, lw))

    tot_h = min(ch - 4, line_h * len(lines) + 20)
    pad_x = 32
    bx0 = max(4, cw // 2 - max_lw // 2 - pad_x)
    bx1 = min(cw - 4, cw // 2 + max_lw // 2 + pad_x)
    by0 = max(2, ch // 2 - tot_h // 2)
    by1 = min(ch - 2, ch // 2 + tot_h // 2)
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=22, fill=(13, 9, 10, 220), outline=(61, 14, 18, 225), width=3)

    y_cur = by0 + max(6, (tot_h - line_h * len(lines)) // 2)
    for ln, widths, lw in line_metrics:
        x_cur = (cw - lw) // 2
        for (orig_idx, tok), tw in zip(ln, widths):
            color = pal["impact_yellow"] if orig_idx == active_idx else pal["caption_white"]
            d.text((x_cur, y_cur), tok, font=font, fill=color, stroke_width=stroke_px, stroke_fill=pal["caption_stroke"])
            x_cur += tw + space_w
        y_cur += line_h
    return im


def pick_encoder(ffmpeg_bin: str, allow_nvenc: bool) -> list[str]:
    if allow_nvenc:
        try:
            test = subprocess.run([
                ffmpeg_bin, "-y", "-f", "lavfi", "-i", "color=black:s=128x128:d=0.1",
                "-c:v", "h264_nvenc", "-f", "null", "-"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
            if test.returncode == 0:
                return ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "20", "-pix_fmt", "yuv420p"]
        except Exception:
            pass
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job-dir", required=True)
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16")
    ap.add_argument("--bgm", default=None)
    ap.add_argument("--bgm-vol", type=float, default=None)
    ap.add_argument("--sfx-vol", type=float, default=None)
    ap.add_argument("--no-nvenc", action="store_true")
    args = ap.parse_args()

    ffmpeg_bin = resolve_bin("ffmpeg")
    tokens = json.load(open("style_bible/brand_tokens.json", encoding="utf-8"))
    manifest = json.load(open(os.path.join(args.job_dir, "scripts", "scripts_manifest.json"), encoding="utf-8"))
    timings = json.load(open(os.path.join(args.job_dir, "media", f"part{args.part}_audio", "timings.json"), encoding="utf-8"))
    part = [p for p in manifest["parts"] if p["part_number"] == args.part][0]

    fmt = tokens["formats"]["shorts_reels" if args.aspect == "9:16" else "long_form_future"]
    w, h, fps = fmt["width"], fmt["height"], int(fmt.get("fps", 30))
    pal = tokens["palette"]
    sb = fmt["safe_zone"]["center_stage_box"]
    cb = fmt["safe_zone"]["caption_box"]

    build_dir = os.path.join(args.job_dir, "media", f"part{args.part}_render")
    os.makedirs(build_dir, exist_ok=True)
    total_dur = float(timings["total_duration_s"])
    total_frames = max(fps, int(round(total_dur * fps)))

    bg_pil = draw_grid_bg(w, h, pal["canvas_bg"], pal["grid_line"], pal["grid_size_px"])
    bg_arr = np.asarray(bg_pil, dtype=np.uint8)
    grid_stage_rgb = bg_arr[sb["y"]:sb["y"] + sb["h"], sb["x"]:sb["x"] + sb["w"]].copy()

    # Pre-cache 1Hz HUD timer boxes & Top-Right Tag pills
    hud_font = load_font(tokens["typography"]["hud_font_candidates"], 34 if args.aspect == "9:16" else 28)
    tag_font = load_font(tokens["typography"]["hud_font_candidates"], 30 if args.aspect == "9:16" else 24)
    cap_font = load_font(tokens["typography"]["caption_font_candidates"], tokens["typography"]["caption_size_9x16" if args.aspect == "9:16" else "caption_size_16x9"])
    hud_y = 145 if args.aspect == "9:16" else 42

    hud_cache = {}
    for sec_left in range(0, math.ceil(total_dur) + 3):
        box = Image.new("RGB", (245, 72), "#141013")
        hd = ImageDraw.Draw(box)
        hd.rectangle([0, 0, 244, 71], outline="#FF2E3B", width=3)
        # Blinking live red indicator dot on even seconds for authentic live timer vibe
        dot_c = "#FF2E3B" if sec_left % 2 == 0 else "#FFE600"
        hd.ellipse([14, 27, 30, 43], fill=dot_c)
        mm, ss = divmod(sec_left, 60)
        hd.text((42, 16), f"{mm:02d}:{ss:02d} LEFT", font=hud_font, fill="#FFFFFF")
        hud_cache[sec_left] = np.asarray(box, dtype=np.uint8)

    tag_cache = {}
    for beat in part["beats"]:
        tag = (beat.get("tag") or "GOVT JOB").upper()[:18]
        if tag in tag_cache:
            continue
        tw = max(180, len(tag) * 20 + 48)
        tb = Image.new("RGB", (tw, 72), "#111C13")
        td = ImageDraw.Draw(tb)
        td.rectangle([0, 0, tw - 1, 71], outline=pal["terminal_green"], width=3)
        td.text((tw // 2, 36), tag, font=tag_font, fill=pal["terminal_green"], anchor="mm")
        tag_cache[tag] = (w - 56 - tw, np.asarray(tb, dtype=np.uint8))

    # Pre-cache Sarkari Brief brand logo badge for top-center HUD
    brand_logo = None
    brand_logo_path = os.path.join("assets", "brand", "sarkari_brief_badge.png")
    if os.path.exists(brand_logo_path):
        brand_logo = Image.open(brand_logo_path).convert("RGBA").resize((72, 72), Image.LANCZOS)

    # Pre-cache die-cut transparent mascot stickers
    mascot_cache = {}
    for mood in {"alert", "celebrating", "confused", "shocked", "studying", "thinking"}:
        mp = os.path.join("assets", "mascot", f"{mood}.png")
        if os.path.exists(mp):
            mascot_cache[mood] = Image.open(mp).convert("RGBA").resize((185, 185), Image.LANCZOS)

    # Pre-build beat stage renderers, frame spans, transitions, and karaoke chunks
    beat_entries = []
    karaoke_timeline = []
    for idx, (beat, t_info) in enumerate(zip(part["beats"], timings["beats"]), 1):
        sf = int(round(t_info["start_s"] * fps))
        ef = total_frames if idx == len(part["beats"]) else int(round(t_info["end_s"] * fps))
        ef = max(sf + 1, ef)
        vkind, stage_fn = build_stage_asset(beat, tokens, args.aspect, sb)
        tstyle = pick_transition_style(beat, idx)
        t_accent = hex_to_rgb(pal.get((beat.get("visual_spec") or {}).get("accent", "impact_yellow"), pal["impact_yellow"]))
        tag = (beat.get("tag") or "GOVT JOB").upper()[:18]
        beat_entries.append({
            "idx": idx,
            "beat": beat,
            "sf": sf,
            "ef": ef,
            "stage_fn": stage_fn,
            "tstyle": tstyle,
            "t_accent": t_accent,
            "tag": tag,
            "mood": beat.get("mascot_mood", "none"),
        })
        chunks = build_karaoke_chunks(t_info.get("words", []), t_info["start_s"], t_info["end_s"], beat["caption_text"])
        karaoke_timeline.extend(chunks)

    cap_cache = {}
    raw_vid = os.path.join(build_dir, "video_only.mp4")
    enc_args = pick_encoder(ffmpeg_bin, allow_nvenc=(not args.no_nvenc))
    ff_cmd = [
        ffmpeg_bin, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-an", *enc_args, "-movflags", "+faststart", raw_vid,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    TRANS_FRAMES = 7  # 0.233s crisp pro transition seam
    cur_bi = 0
    prev_last_stage = None
    bar_y0, bar_y1 = hud_y + 84, hud_y + 92
    bar_x0, bar_w = 56, w - 112

    for f in range(total_frames):
        t = f / fps
        while cur_bi + 1 < len(beat_entries) and f >= beat_entries[cur_bi]["ef"]:
            # Capture last stage frame of outgoing beat for seamless overlap transition
            prev_ent = beat_entries[cur_bi]
            prev_last_stage = prev_ent["stage_fn"](max(0, prev_ent["ef"] - prev_ent["sf"] - 1), max(1, prev_ent["ef"] - prev_ent["sf"]), grid_stage_rgb)
            cur_bi += 1

        ent = beat_entries[cur_bi]
        bf = f - ent["sf"]
        bn = max(1, ent["ef"] - ent["sf"])
        stage_rgb = ent["stage_fn"](bf, bn, grid_stage_rgb)

        if bf < TRANS_FRAMES:
            p = (bf + 1) / float(TRANS_FRAMES)
            out_ref = prev_last_stage if prev_last_stage is not None else grid_stage_rgb
            stage_rgb = transition_blend(out_ref, stage_rgb, ent["tstyle"], p, ent["t_accent"])

        frame = bg_arr.copy()
        frame[sb["y"]:sb["y"] + sb["h"], sb["x"]:sb["x"] + sb["w"]] = stage_rgb

        # Top-Left Real-Time Countdown Timer + 30fps Smooth Progress Sweep
        sec_left = max(0, math.ceil(total_dur - t))
        hud_box = hud_cache.get(sec_left, hud_cache[0])
        frame[hud_y:hud_y + 72, 56:56 + 245] = hud_box

        # Progress bar track & live neon sweep
        frame[bar_y0:bar_y1, bar_x0:bar_x0 + bar_w] = (38, 18, 22)
        fill_w = max(0, min(bar_w, int(round(bar_w * (1.0 - t / total_dur)))))
        if fill_w > 0:
            frame[bar_y0:bar_y1, bar_x0:bar_x0 + fill_w] = (255, 46, 59) if sec_left <= 8 else (57, 255, 20)

        # Top-Right Context Tag
        tx1, tag_box = tag_cache[ent["tag"]]
        frame[hud_y:hud_y + 72, tx1:tx1 + tag_box.shape[1]] = tag_box

        # Top-Center Sarkari Brief Brand Logo Badge
        if brand_logo is not None:
            lx = (w - brand_logo.width) // 2
            l_patch = Image.fromarray(frame[hud_y:hud_y + 72, lx:lx + 72]).convert("RGBA")
            l_patch.paste(brand_logo, (0, 0), brand_logo)
            frame[hud_y:hud_y + 72, lx:lx + 72] = np.asarray(l_patch.convert("RGB"))

        # Alpha composite die-cut mascot + verbatim karaoke caption chunk
        # Only convert/composite regions rather than full-canvas PIL work for speed!
        mood = ent["mood"]
        if mood in mascot_cache:
            ms = mascot_cache[mood]
            bob_y = int(round(math.sin(t * 2.0 * math.pi * 1.4) * 6.0))
            mx = sb["x"] + sb["w"] - ms.width - 14
            my = sb["y"] + sb["h"] - ms.height - 14 + bob_y
            patch = Image.fromarray(frame[my:my + ms.height, mx:mx + ms.width]).convert("RGBA")
            patch.paste(ms, (0, 0), ms)
            frame[my:my + ms.height, mx:mx + ms.width] = np.asarray(patch.convert("RGB"))

        # Locate active verbatim karaoke chunk + active word index
        active_ci, active_wi = -1, -1
        for ci, ch in enumerate(karaoke_timeline):
            if ch["start_s"] - 1e-4 <= t <= ch["end_s"] + 1e-4:
                active_ci = ci
                for wi, winfo in enumerate(ch["words"]):
                    if winfo["abs_start"] <= t <= winfo["abs_end"]:
                        active_wi = wi
                        break
                if active_wi == -1:
                    # Pick latest started word inside chunk
                    started = [wi for wi, winfo in enumerate(ch["words"]) if winfo["abs_start"] <= t]
                    active_wi = started[-1] if started else 0
                break
        if active_ci == -1 and karaoke_timeline:
            active_ci = len(karaoke_timeline) - 1
            active_wi = len(karaoke_timeline[-1]["words"]) - 1

        if active_ci >= 0:
            ckey = (active_ci, active_wi)
            if ckey not in cap_cache:
                cap_cache[ckey] = render_caption_pill(
                    karaoke_timeline[active_ci]["words"],
                    active_wi, cb, pal, cap_font, tokens["typography"]["caption_stroke_px"]
                )
            cap_rgba = cap_cache[ckey]
            cx0, cy0 = cb["x"], cb["y"]
            patch_c = Image.fromarray(frame[cy0:cy0 + cb["h"], cx0:cx0 + cb["w"]]).convert("RGBA")
            patch_c.paste(cap_rgba, (0, 0), cap_rgba)
            frame[cy0:cy0 + cb["h"], cx0:cx0 + cb["w"]] = np.asarray(patch_c.convert("RGB"))

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    _, err = proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg video encode failed: {err.decode('utf-8', errors='ignore')}")

    # Step 2: Audio Mix with real Openverse CC0 SFX + Ducked Non-CID BGM + -14 LUFS mastering
    out_name = f"part{args.part}_{'9x16' if args.aspect == '9:16' else '16x9'}.mp4"
    out_mp4 = os.path.join(args.job_dir, "output", out_name)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)

    bgm_path = pick_bgm_for_job(manifest, args.bgm)
    bgm_vol = args.bgm_vol if args.bgm_vol is not None else float(tokens.get("audio", {}).get("bgm_base_volume", 0.085))
    sfx_vol = args.sfx_vol if args.sfx_vol is not None else float(tokens.get("audio", {}).get("sfx_volume", 0.30))

    sfx_map = {
        "typewriter": os.path.join("assets", "sfx", "sfx_typewriter.wav"),
        "stamp": os.path.join("assets", "sfx", "sfx_stamp.wav"),
        "vine_boom": os.path.join("assets", "sfx", "sfx_vine_boom.wav"),
        "alert_beep": os.path.join("assets", "sfx", "sfx_alert_beep.wav"),
        "cash_ding": os.path.join("assets", "sfx", "sfx_cash_ding.wav"),
        "pop": os.path.join("assets", "sfx", "sfx_pop.wav"),
        "whoosh": os.path.join("assets", "sfx", "sfx_whoosh.wav"),
    }
    sfx_events = []
    for bi, (beat, t_info) in enumerate(zip(part["beats"], timings["beats"]), 1):
        sfx_name = (beat.get("sfx") or "").lower()
        sp = sfx_map.get(sfx_name, "")
        if not sp or not os.path.exists(sp):
            fb = os.path.join("assets", "sfx", "fallback_pop.wav")
            sp = fb if os.path.exists(fb) else ""
        if sp:
            sfx_events.append((sp, int(round(t_info["start_s"] * 1000)), sfx_vol))
        # Subtle swipe whoosh right on non-impact directional transitions
        if bi > 1 and sfx_name not in ("whoosh", "stamp", "vine_boom"):
            swipe_p = os.path.join("assets", "sfx", "sfx_whoosh_swipe.wav")
            if os.path.exists(swipe_p):
                sfx_events.append((swipe_p, max(0, int(round(t_info["start_s"] * 1000)) - 60), sfx_vol * 0.45))

    cmd = [ffmpeg_bin, "-y", "-i", raw_vid, "-i", timings["voiceover_wav"]]
    next_idx = 2
    filter_parts = ["[1:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][sc]"]
    mix_labels = ["[vo]"]

    if bgm_path and os.path.exists(bgm_path):
        cmd += ["-stream_loop", "-1", "-i", bgm_path]
        bgm_i = next_idx
        next_idx += 1
        fade_in = float(tokens.get("audio", {}).get("bgm_fade_in_s", 0.6))
        fade_out = float(tokens.get("audio", {}).get("bgm_fade_out_s", 1.5))
        fade_start = max(0.0, round(total_dur - fade_out, 2))
        filter_parts.append(
            f"[{bgm_i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={bgm_vol},"
            f"afade=t=in:st=0:d={fade_in},afade=t=out:st={fade_start}:d={fade_out}[bgm]"
        )
        filter_parts.append("[bgm][sc]sidechaincompress=threshold=0.025:ratio=7:attack=15:release=350[duck]")
        mix_labels.append("[duck]")

    for si, (sp, delay_ms, sv) in enumerate(sfx_events):
        cmd += ["-i", sp]
        in_i = next_idx
        next_idx += 1
        lbl = f"[sfx{si}]"
        filter_parts.append(
            f"[{in_i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={sv:.3f},"
            f"adelay={delay_ms}|{delay_ms}{lbl}"
        )
        mix_labels.append(lbl)

    filter_parts.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,apad=pad_dur=0.05[aout]")
    cmd += [
        "-filter_complex", ";".join(filter_parts),
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(json.dumps({
        "rendered_mp4": out_mp4,
        "duration_s": total_dur,
        "fps": fps,
        "aspect": args.aspect,
        "encoder": enc_args[1],
        "bgm_used": bgm_path,
        "bgm_base_volume": bgm_vol,
        "sfx_hits_mixed": len(sfx_events),
        "real_time_timer": True,
        "verbatim_karaoke_captions": True,
        "transitions_enabled": True,
    }, indent=2))


if __name__ == "__main__":
    main()
