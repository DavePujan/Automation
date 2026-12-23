#!/usr/bin/env python3
"""Create consistent 2D sketchy line-art mascot stickers, baseline directories, and meme/SFX indexes."""
import json
import math
import os
import struct
import wave
from PIL import Image, ImageDraw


def draw_mascot(mood: str, out_path: str, size: int = 420) -> None:
    """Draw a clean, bold black-and-white sketchy mascot reaction card (no AI plastic look)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Rounded sticker badge
    pad = 14
    d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=42, fill=(250, 250, 248, 255), outline=(20, 20, 22, 255), width=8)

    cx, cy = size // 2, size // 2 + 18
    # Messy hair spikes (consistent character silhouette)
    spikes = [
        (cx - 58, cy - 82), (cx - 48, cy - 135), (cx - 24, cy - 102),
        (cx - 8, cy - 155), (cx + 10, cy - 106), (cx + 34, cy - 148),
        (cx + 48, cy - 98), (cx + 68, cy - 122), (cx + 58, cy - 80),
    ]
    d.polygon(spikes, fill=(24, 24, 28, 255))

    # Head outline
    d.ellipse([cx - 72, cy - 86, cx + 72, cy + 74], fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=7)
    # Ears
    d.arc([cx - 88, cy - 26, cx - 58, cy + 16], 90, 270, fill=(20, 20, 22, 255), width=6)
    d.arc([cx + 58, cy - 26, cx + 88, cy + 16], 270, 90, fill=(20, 20, 22, 255), width=6)

    # Shoulders / collar
    d.arc([cx - 88, cy + 62, cx + 88, cy + 160], 180, 360, fill=(20, 20, 22, 255), width=7)

    # Expressions by mood
    if mood == "shocked":
        for ex in (cx - 28, cx + 28):
            d.ellipse([ex - 16, cy - 34, ex + 16, cy + 2], fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=5)
            d.ellipse([ex - 5, cy - 21, ex + 5, cy - 11], fill=(20, 20, 22, 255))
        d.ellipse([cx - 18, cy + 16, cx + 18, cy + 54], fill=(220, 40, 50, 255), outline=(20, 20, 22, 255), width=5)
        d.text((cx + 76, cy - 128), "!!", fill=(255, 46, 59, 255))
    elif mood == "thinking":
        d.line([cx - 44, cy - 32, cx - 12, cy - 26], fill=(20, 20, 22, 255), width=6)
        d.line([cx + 12, cy - 34, cx + 44, cy - 34], fill=(20, 20, 22, 255), width=6)
        for ex in (cx - 28, cx + 28):
            d.ellipse([ex - 12, cy - 20, ex + 12, cy - 2], fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=4)
            d.ellipse([ex + 2, cy - 15, ex + 9, cy - 7], fill=(20, 20, 22, 255))
        d.line([cx - 16, cy + 28, cx + 22, cy + 24], fill=(20, 20, 22, 255), width=6)
        # Hand on chin
        d.rounded_rectangle([cx - 8, cy + 48, cx + 28, cy + 78], radius=10, fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=5)
    elif mood == "celebrating":
        d.arc([cx - 44, cy - 30, cx - 12, cy - 6], 180, 360, fill=(20, 20, 22, 255), width=6)
        d.arc([cx + 12, cy - 30, cx + 44, cy - 6], 180, 360, fill=(20, 20, 22, 255), width=6)
        d.chord([cx - 32, cy + 8, cx + 32, cy + 48], 0, 180, fill=(255, 230, 0, 255), outline=(20, 20, 22, 255), width=5)
        # Sparkles
        for sx, sy in [(cx - 95, cy - 95), (cx + 92, cy - 90)]:
            d.line([sx - 12, sy, sx + 12, sy], fill=(57, 255, 20, 255), width=5)
            d.line([sx, sy - 12, sx, sy + 12], fill=(57, 255, 20, 255), width=5)
    elif mood == "confused":
        d.ellipse([cx - 42, cy - 32, cx - 14, cy - 4], fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=5)
        d.ellipse([cx + 16, cy - 26, cx + 40, cy - 8], fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=5)
        d.ellipse([cx - 31, cy - 21, cx - 23, cy - 13], fill=(20, 20, 22, 255))
        d.ellipse([cx + 25, cy - 20, cx + 32, cy - 13], fill=(20, 20, 22, 255))
        d.line([cx - 24, cy + 28, cx - 8, cy + 20, cx + 8, cy + 30, cx + 26, cy + 20], fill=(20, 20, 22, 255), width=5)
    elif mood == "studying":
        # Glasses + focused eyes
        d.rectangle([cx - 50, cy - 30, cx - 8, cy - 4], outline=(20, 20, 22, 255), width=5)
        d.rectangle([cx + 8, cy - 30, cx + 50, cy - 4], outline=(20, 20, 22, 255), width=5)
        d.line([cx - 8, cy - 18, cx + 8, cy - 18], fill=(20, 20, 22, 255), width=5)
        d.ellipse([cx - 33, cy - 20, cx - 23, cy - 10], fill=(20, 20, 22, 255))
        d.ellipse([cx + 23, cy - 20, cx + 33, cy - 10], fill=(20, 20, 22, 255))
        d.line([cx - 14, cy + 26, cx + 16, cy + 26], fill=(20, 20, 22, 255), width=5)
    else:  # alert
        for ex in (cx - 28, cx + 28):
            d.ellipse([ex - 14, cy - 30, ex + 14, cy - 2], fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=5)
            d.ellipse([ex - 4, cy - 20, ex + 4, cy - 12], fill=(255, 46, 59, 255))
        d.line([cx - 44, cy - 44, cx - 12, cy - 34], fill=(20, 20, 22, 255), width=6)
        d.line([cx + 44, cy - 44, cx + 12, cy - 34], fill=(20, 20, 22, 255), width=6)
        d.arc([cx - 24, cy + 18, cx + 24, cy + 44], 180, 360, fill=(20, 20, 22, 255), width=5)

    img.save(out_path)


def write_fallback_sfx(sfx_dir: str) -> None:
    """Write minimal clean offline fallback UI SFX WAVs (use openverse-sfx real recordings whenever online)."""
    os.makedirs(sfx_dir, exist_ok=True)
    sr = 44100

    def save_wav(name: str, samples: list[float]):
        p = os.path.join(sfx_dir, f"{name}.wav")
        if os.path.exists(p):
            return
        with wave.open(p, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            raw = b"".join(struct.pack("<h", max(-32767, min(32767, int(s * 32767)))) for s in samples)
            wf.writeframes(raw)

    # Short crisp pop (60ms)
    n_pop = int(sr * 0.065)
    save_wav("fallback_pop", [0.45 * math.exp(-i / (sr * 0.014)) * math.sin(2 * math.pi * (520 - 260 * (i / n_pop)) * i / sr) for i in range(n_pop)])
    # Crisp click (25ms)
    n_clk = int(sr * 0.025)
    save_wav("fallback_click", [0.4 * math.exp(-i / (sr * 0.005)) * math.sin(2 * math.pi * 1450 * i / sr) for i in range(n_clk)])
    # Stamp thud (140ms)
    n_thm = int(sr * 0.14)
    save_wav("fallback_stamp", [0.65 * math.exp(-i / (sr * 0.032)) * math.sin(2 * math.pi * (160 - 90 * (i / n_thm)) * i / sr) for i in range(n_thm)])
    # Ding chime (280ms)
    n_dng = int(sr * 0.28)
    save_wav("fallback_ding", [0.4 * math.exp(-i / (sr * 0.09)) * (0.7 * math.sin(2 * math.pi * 1046.5 * i / sr) + 0.3 * math.sin(2 * math.pi * 1567.9 * i / sr)) for i in range(n_dng)])


def main():
    os.makedirs("assets/mascot", exist_ok=True)
    os.makedirs("assets/memes/inbox", exist_ok=True)
    os.makedirs("assets/sfx", exist_ok=True)
    os.makedirs("assets/bgm", exist_ok=True)

    moods = ["thinking", "shocked", "celebrating", "confused", "studying", "alert"]
    for m in moods:
        draw_mascot(m, os.path.join("assets", "mascot", f"{m}.png"))

    write_fallback_sfx("assets/sfx")

    meme_idx = os.path.join("assets", "memes", "index.json")
    if not os.path.exists(meme_idx):
        with open(meme_idx, "w", encoding="utf-8") as f:
            json.dump({"memes": []}, f, indent=2)

    print("Prepared mascot stickers:", moods)
    print("Prepared fallback SFX + assets/memes/index.json")


if __name__ == "__main__":
    main()
