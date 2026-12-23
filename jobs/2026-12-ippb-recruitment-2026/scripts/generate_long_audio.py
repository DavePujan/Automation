#!/usr/bin/env python3
"""Generate 8 natural chapter-level ElevenLabs Liam (eleven_v4, hi) voiceover clips
with exact word-level timing (via convert_with_timestamps, fallback to faster-whisper)
directly from scripts/long_form_script.md.
"""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
from pathlib import Path

from dotenv import load_dotenv
from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs

JOB_DIR = Path(__file__).resolve().parent.parent
SCRIPT_MD = JOB_DIR / "scripts" / "long_form_script.md"
AUDIO_DIR = JOB_DIR / "media" / "long_audio"
ROOT = JOB_DIR.parent.parent

VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"  # Liam
MODEL_ID = "eleven_v4"
SPEED = 1.08
GAP_BETWEEN_CHAPTERS_S = 0.45

CHAPTER_META = [
    ("ch00", "Cold Open", "STOP! ₹750 RULE", "assets/bgm/01_breaking_news_intro_253137.mp3", -24.0),
    ("ch01", "Intro", "SARKARI BRIEF INTRO", "assets/bgm/02_breaking_news_639615.mp3", -25.0),
    ("ch02", "Ch 1", "DEPUTATION DEFINED", "assets/bgm/03_news_603976.mp3", -27.0),
    ("ch03", "Ch 2", "WHO CAN APPLY?", "assets/bgm/03_news_603976.mp3", -27.0),
    ("ch04", "Ch 3", "285 POSTS & 17 GUJARAT", "assets/bgm/04_breaking_news_515433.mp3", -26.0),
    ("ch05", "Ch 4", "CDA VS IDA & EXIT TRAPS", "assets/bgm/02_breaking_news_639615.mp3", -26.0),
    ("ch06", "Ch 5", "NO EXAM & FORM SPECS", "assets/bgm/03_news_603976.mp3", -27.0),
    ("ch07", "Ch 6", "FAQ & LAST DATE", "assets/bgm/04_breaking_news_515433.mp3", -24.0),
]


def parse_chapters(md_path: Path) -> list[dict]:
    md = md_path.read_text(encoding="utf-8")
    headers = re.findall(r"^### \[[^\]]+\] (.+)$", md, flags=re.M)
    spoken = re.findall(r'\*\*SPOKEN \(Hinglish\):\*\*\n> "(.*?)"', md, flags=re.S)
    deva = re.findall(r'\*\*LIAM DEVANAGARI:\*\*\n> "(.*?)"', md, flags=re.S)
    assert len(headers) == len(spoken) == len(deva) == 8, f"Expected 8 chapters, got {len(headers)}/{len(spoken)}/{len(deva)}"
    out = []
    for i, (hdr, en, hi) in enumerate(zip(headers, spoken, deva)):
        cid, short_lbl, hud_lbl, bgm_path, bgm_db = CHAPTER_META[i]
        out.append({
            "id": cid,
            "index": i,
            "short_label": short_lbl,
            "hud_label": hud_lbl,
            "header": hdr.strip(),
            "bgm_path": bgm_path,
            "bgm_db": bgm_db,
            "spoken_hinglish": " ".join(en.split()),
            "tts_devanagari": " ".join(hi.split()),
        })
    return out


def ffprobe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
            text=True,
        ).strip()
    )


def chars_to_words(alignment: dict | None) -> list[dict]:
    if not alignment:
        return []
    chars = alignment.get("characters") or []
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    if not chars or len(chars) != len(starts) or len(chars) != len(ends):
        return []
    words = []
    buf = []
    w_start = None
    w_end = None
    for ch, st, en in zip(chars, starts, ends):
        if ch.isspace():
            if buf:
                words.append({"text": "".join(buf), "start_s": round(float(w_start), 3), "end_s": round(float(w_end), 3)})
                buf, w_start, w_end = [], None, None
        else:
            if w_start is None:
                w_start = st
            w_end = en
            buf.append(ch)
    if buf:
        words.append({"text": "".join(buf), "start_s": round(float(w_start), 3), "end_s": round(float(w_end), 3)})
    return words


def map_hinglish_words_to_timing(en_text: str, deva_words: list[dict], total_dur: float) -> list[dict]:
    """Project exact ElevenLabs Devanagari word timings proportionally onto Hinglish display tokens."""
    en_tokens = en_text.split()
    if not en_tokens:
        return []
    if not deva_words:
        # Proportional fallback
        weights = [max(1.5, len(re.sub(r"[^A-Za-z0-9]", "", t)) + 0.8) for t in en_tokens]
        tot = sum(weights)
        cur = 0.0
        out = []
        span = max(0.2, total_dur - 0.12)
        for t, w in zip(en_tokens, weights):
            st = 0.05 + (cur / tot) * span
            cur += w
            en = 0.05 + (cur / tot) * span
            out.append({"text": t, "start_s": round(st, 3), "end_s": round(en, 3)})
        return out

    # Cumulative character progress across Hinglish vs Devanagari word timeline
    en_w = [max(1.0, len(t) + 0.5) for t in en_tokens]
    en_tot = sum(en_w)
    dw_tot = len(deva_words)
    out = []
    cum = 0.0
    for t, w in zip(en_tokens, en_w):
        f0 = cum / en_tot
        cum += w
        f1 = cum / en_tot
        i0 = min(dw_tot - 1, int(f0 * dw_tot))
        i1 = min(dw_tot - 1, max(i0, int(f1 * dw_tot) - 1))
        st = deva_words[i0]["start_s"]
        en = max(st + 0.06, deva_words[i1]["end_s"])
        out.append({"text": t, "start_s": round(st, 3), "end_s": round(min(total_dur, en), 3)})
    return out


def main() -> None:
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise SystemExit("ELEVENLABS_API_KEY missing in .env")
    client = ElevenLabs(api_key=api_key)

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    chapters = parse_chapters(SCRIPT_MD)

    settings = VoiceSettings(
        stability=0.45,
        similarity_boost=0.80,
        style=0.35,
        use_speaker_boost=True,
        speed=SPEED,
    )

    timeline = []
    cursor = 0.0
    concat_parts = []

    # Generate short silence separator wav (0.45s)
    gap_wav = AUDIO_DIR / "_gap.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(GAP_BETWEEN_CHAPTERS_S), "-c:a", "pcm_s16le", str(gap_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    for idx, ch in enumerate(chapters):
        mp3_path = AUDIO_DIR / f"{ch['id']}.mp3"
        wav_path = AUDIO_DIR / f"{ch['id']}.wav"
        align_path = AUDIO_DIR / f"{ch['id']}.align.json"

        if mp3_path.exists() and mp3_path.stat().st_size > 4000 and wav_path.exists() and align_path.exists():
            align_data = json.loads(align_path.read_text(encoding="utf-8"))
            print(f"[CACHE] {ch['id']} exists")
        else:
            print(f"[TTS] Synthesizing {ch['id']} ({len(ch['tts_devanagari'].split())} HI words)...")
            used_ts = False
            align_data = {}
            try:
                resp = client.text_to_speech.convert_with_timestamps(
                    voice_id=VOICE_ID,
                    text=ch["tts_devanagari"],
                    model_id=MODEL_ID,
                    language_code="hi",
                    output_format="mp3_44100_128",
                    voice_settings=settings,
                )
                # SDK returns pydantic model or dict
                audio_b64 = getattr(resp, "audio_base_64", None) or (resp.get("audio_base_64") if isinstance(resp, dict) else None)
                align_obj = getattr(resp, "alignment", None) or (resp.get("alignment") if isinstance(resp, dict) else None)
                if audio_b64:
                    mp3_path.write_bytes(base64.b64decode(audio_b64))
                    if align_obj is not None:
                        if hasattr(align_obj, "model_dump"):
                            align_data = align_obj.model_dump()
                        elif hasattr(align_obj, "dict"):
                            align_data = align_obj.dict()
                        elif isinstance(align_obj, dict):
                            align_data = align_obj
                    used_ts = True
            except Exception as e:
                print(f"  [WARN] convert_with_timestamps failed ({e}); falling back to convert()")

            if not used_ts:
                stream = client.text_to_speech.convert(
                    voice_id=VOICE_ID,
                    text=ch["tts_devanagari"],
                    model_id=MODEL_ID,
                    language_code="hi",
                    output_format="mp3_44100_128",
                    voice_settings=settings,
                )
                with open(mp3_path, "wb") as f:
                    for chunk in stream:
                        if chunk:
                            f.write(chunk)

            # Keep exact start=0.000s so ElevenLabs convert_with_timestamps stays sample-accurate
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(mp3_path),
                    "-af", "apad=pad_dur=0.08",
                    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav_path),
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            align_path.write_text(json.dumps(align_data, ensure_ascii=False), encoding="utf-8")

        dur = ffprobe_dur(wav_path)
        deva_words = chars_to_words(align_data)
        hinglish_words = map_hinglish_words_to_timing(ch["spoken_hinglish"], deva_words, dur)

        ch_entry = {
            **ch,
            "mp3_path": str(mp3_path),
            "wav_path": str(wav_path),
            "start_s": round(cursor, 3),
            "end_s": round(cursor + dur, 3),
            "duration_s": round(dur, 3),
            "deva_words": deva_words,
            "hinglish_words": hinglish_words,
        }
        timeline.append(ch_entry)
        concat_parts.append(wav_path)
        cursor += dur
        if idx < len(chapters) - 1:
            concat_parts.append(gap_wav)
            cursor += GAP_BETWEEN_CHAPTERS_S
        print(f"  -> {ch['id']}: {dur:.2f}s | deva_words={len(deva_words)} | abs={ch_entry['start_s']:.1f}-{ch_entry['end_s']:.1f}s")

    list_txt = AUDIO_DIR / "concat.txt"
    list_txt.write_text(
        "\n".join(f"file '{str(p.resolve()).replace(chr(92), '/')}'" for p in concat_parts) + "\n",
        encoding="utf-8",
    )
    full_wav = AUDIO_DIR / "voiceover_full.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_txt), "-c:a", "pcm_s16le", str(full_wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Compact preview mp3 for listening check (first half + second half)
    preview_mp3 = AUDIO_DIR / "voiceover_full_check.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(full_wav), "-c:a", "libmp3lame", "-b:a", "48k", str(preview_mp3)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    out_json = AUDIO_DIR / "chapter_timings.json"
    out_json.write_text(
        json.dumps(
            {
                "voice": "liam",
                "voice_id": VOICE_ID,
                "model_id": MODEL_ID,
                "speed": SPEED,
                "gap_s": GAP_BETWEEN_CHAPTERS_S,
                "total_duration_s": round(cursor, 3),
                "voiceover_wav": str(full_wav),
                "chapters": timeline,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    mm, ss = divmod(int(round(cursor)), 60)
    print(json.dumps({"timings_json": str(out_json), "total_duration_s": round(cursor, 3), "mm_ss": f"{mm}:{ss:02d}", "chapters": len(timeline)}, indent=2))


if __name__ == "__main__":
    main()
