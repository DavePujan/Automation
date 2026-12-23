#!/usr/bin/env python3
"""Generate zero-API Hinglish voiceover + word-level timestamps using local Indic Parler-TTS (Rohit only)
or Edge-TTS fallback with retries & offline Windows SAPI5 fallback.
"""
import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys

FFMPEG_DIR_FALLBACK = r"C:\Users\ASUS\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"
INDIC_VENV_PY = os.path.abspath(os.path.join("indic_tts", ".venv", "Scripts", "python.exe"))
INDIC_SYNTH_SCRIPT = os.path.abspath(os.path.join("indic_tts", "synth_manifest.py"))

sys.path.insert(0, os.path.abspath("indic_tts"))
try:
    from hinglish_normalizer import clean_hinglish_text, hinglish_to_devanagari
except Exception:
    def clean_hinglish_text(s: str) -> str:
        return s.strip()

    def hinglish_to_devanagari(s: str) -> str:
        return s.strip()


def resolve_bin(name: str) -> str:
    return shutil.which(name) or os.path.join(FFMPEG_DIR_FALLBACK, f"{name}.exe")


def offline_sapi_synth(text: str, out_wav_tmp: str) -> None:
    """Zero-network Windows SAPI5 fallback if Edge-TTS websocket fails repeatedly."""
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.SetOutputToWaveFile('{out_wav_tmp.replace(chr(39), chr(39)*2)}'); "
        f"$s.Speak('{text.replace(chr(39), chr(39)*2)}'); "
        "$s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


async def synth_beat(text: str, voice: str, rate: str, out_mp3: str) -> list[dict]:
    import edge_tts
    tmp_mp3 = out_mp3 + ".tmp"
    delays = [1.2, 2.5, 4.5, 8.0]
    last_err = None
    for attempt in range(len(delays) + 1):
        try:
            communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
            words = []
            with open(tmp_mp3, "wb") as f:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        words.append({
                            "text": chunk["text"],
                            "offset_s": round(chunk["offset"] / 10_000_000, 3),
                            "duration_s": round(chunk["duration"] / 10_000_000, 3),
                        })
            if os.path.exists(tmp_mp3) and os.path.getsize(tmp_mp3) > 800:
                os.replace(tmp_mp3, out_mp3)
                return words
            raise RuntimeError("Empty audio received from edge-tts")
        except Exception as e:
            last_err = e
            if os.path.exists(tmp_mp3):
                os.remove(tmp_mp3)
            if attempt < len(delays):
                await asyncio.sleep(delays[attempt])

    sapi_wav = out_mp3 + ".sapi.wav"
    offline_sapi_synth(text, sapi_wav)
    subprocess.run([resolve_bin("ffmpeg"), "-y", "-i", sapi_wav, "-c:a", "libmp3lame", "-b:a", "128k", out_mp3], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(sapi_wav):
        os.remove(sapi_wav)
    print(f"[WARN] Edge-TTS failed ({last_err}); used offline Windows SAPI fallback for {os.path.basename(out_mp3)}")
    return []


def ffprobe_duration(path: str) -> float:
    out = subprocess.check_output(
        [resolve_bin("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        text=True,
    ).strip()
    return float(out)


def fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_weighted_words(display_text: str, total_dur: float) -> list[dict]:
    tokens = [t for t in display_text.split() if t.strip()]
    if not tokens:
        return []
    weights = [max(1.5, len(re.sub(r"[^A-Za-z0-9]", "", t)) + 0.8) for t in tokens]
    tot = sum(weights)
    s0, s1 = min(0.05, total_dur * 0.04), max(0.15, total_dur - 0.08)
    span = max(0.1, s1 - s0)
    out = []
    cum = 0.0
    for tok, w in zip(tokens, weights):
        st = s0 + (cum / tot) * span
        cum += w
        en = s0 + (cum / tot) * span
        out.append({"text": tok, "offset_s": round(st, 3), "duration_s": round(max(0.06, en - st), 3)})
    return out


async def run_edge_async(args):
    manifest = json.load(open(args.manifest, encoding="utf-8"))
    parts = [p for p in manifest["parts"] if p["part_number"] == args.part]
    if not parts:
        raise SystemExit(f"Part {args.part} not found in {args.manifest}")
    part = parts[0]

    job_dir = os.path.dirname(os.path.dirname(os.path.abspath(args.manifest)))
    audio_dir = os.path.join(job_dir, "media", f"part{args.part}_audio")
    os.makedirs(audio_dir, exist_ok=True)

    timeline = []
    cursor = 0.0
    beat_files = []
    voice_name = args.edge_voice or "en-IN-PrabhatNeural"

    for idx, beat in enumerate(part["beats"], 1):
        mp3_path = os.path.join(audio_dir, f"beat_{idx:02d}.mp3")
        wav_path = os.path.join(audio_dir, f"beat_{idx:02d}.wav")
        wjson_path = os.path.join(audio_dir, f"beat_{idx:02d}.words.json")
        clean_disp = clean_hinglish_text(beat["tts_text"])

        if not args.force and os.path.exists(wav_path) and os.path.getsize(wav_path) > 2048 and os.path.exists(wjson_path):
            words = json.load(open(wjson_path, encoding="utf-8"))
            dur = ffprobe_duration(wav_path)
        else:
            raw_words = await synth_beat(beat["tts_text"], voice_name, args.rate, mp3_path)
            subprocess.run(
                [resolve_bin("ffmpeg"), "-y", "-i", mp3_path, "-af", "silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,apad=pad_dur=0.08", "-ar", "48000", "-ac", "2", wav_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            dur = ffprobe_duration(wav_path)
            words = raw_words if (raw_words and len(raw_words) == len(clean_disp.split())) else build_weighted_words(clean_disp.upper(), dur)
            with open(wjson_path, "w", encoding="utf-8") as wf:
                json.dump(words, wf, ensure_ascii=False)
            await asyncio.sleep(0.45)

        beat_files.append(wav_path)
        timeline.append({
            "beat_id": beat.get("beat_id", f"b{idx:02d}"),
            "speaker": voice_name,
            "start_s": round(cursor, 3),
            "end_s": round(cursor + dur, 3),
            "duration_s": round(dur, 3),
            "caption_text": clean_disp.upper(),
            "tts_text": clean_disp,
            "words": words,
            "audio_wav": wav_path,
        })
        cursor += dur

    list_txt = os.path.join(audio_dir, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for bf in beat_files:
            f.write(f"file '{bf.replace(chr(92), '/')}'\n")
    master_wav = os.path.join(audio_dir, "voiceover.wav")
    subprocess.run(
        [resolve_bin("ffmpeg"), "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", master_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    srt_path = os.path.join(audio_dir, "captions.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, item in enumerate(timeline, 1):
            f.write(f"{i}\n{fmt_srt_time(item['start_s'])} --> {fmt_srt_time(item['end_s'])}\n{item['caption_text']}\n\n")

    out_json = os.path.join(audio_dir, "timings.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"part": args.part, "engine": "edge-tts", "voice": voice_name, "total_duration_s": round(cursor, 3), "voiceover_wav": master_wav, "srt": srt_path, "beats": timeline}, f, indent=2, ensure_ascii=False)

    print(json.dumps({"timings_json": out_json, "engine": "edge-tts", "total_duration_s": round(cursor, 3), "beats": len(timeline)}, indent=2))


ELEVENLABS_VOICES = {
    "liam": "TX3LPaxmHKxFdv7VOQHJ",
}

FISH_VOICES = {
    "fish": "0de8162a9e384545a0106046b57488a7",       # Narration (Prakash yadav) — #1 ranked pure Hindi
    "narration": "0de8162a9e384545a0106046b57488a7",  # Alias for --voice narration
}


def sanitize_for_fish_hinglish(text: str) -> str:
    """Fix the 3 small Fish Audio pronunciation quirks heard during listening QA."""
    s = text.strip()
    s = re.sub(r"\b(\d+)\s*KB\b", r"\1 kilobytes", s, flags=re.IGNORECASE)
    s = re.sub(r"\bPSUs\b", "PSU", s)
    s = re.sub(r"\b(\d+)\s+by\s+(\d+)\b", r"\1x\2", s, flags=re.IGNORECASE)
    return s


def run_fish_voice(args):
    """Synthesize raw Romanized Hinglish beats via Fish Audio API (default: s3-pro-free, Narration)."""
    import urllib.request
    from dotenv import load_dotenv

    load_dotenv()
    api_key = os.getenv("FISH_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("FISH_API_KEY missing in environment or .env")

    voice_name = args.voice if args.voice in FISH_VOICES else "fish"
    ref_id = FISH_VOICES[voice_name]
    model = os.getenv("FISH_TTS_MODEL", "s3-pro-free").strip() or "s3-pro-free"

    manifest = json.load(open(args.manifest, encoding="utf-8"))
    parts = [p for p in manifest["parts"] if p["part_number"] == args.part]
    if not parts:
        raise SystemExit(f"Part {args.part} not found in {args.manifest}")
    part = parts[0]

    job_dir = os.path.dirname(os.path.dirname(os.path.abspath(args.manifest)))
    audio_dir = os.path.join(job_dir, "media", f"part{args.part}_audio")
    os.makedirs(audio_dir, exist_ok=True)

    timeline = []
    cursor = 0.0
    beat_files = []

    for idx, beat in enumerate(part["beats"], 1):
        mp3_path = os.path.join(audio_dir, f"beat_{idx:02d}.mp3")
        wav_path = os.path.join(audio_dir, f"beat_{idx:02d}.wav")
        wjson_path = os.path.join(audio_dir, f"beat_{idx:02d}.words.json")
        clean_disp = clean_hinglish_text(beat["tts_text"])
        fish_text = sanitize_for_fish_hinglish(clean_disp)

        if not args.force and os.path.exists(wav_path) and os.path.getsize(wav_path) > 2048 and os.path.exists(wjson_path):
            words = json.load(open(wjson_path, encoding="utf-8"))
            dur = ffprobe_duration(wav_path)
        else:
            payload = json.dumps({"text": fish_text, "reference_id": ref_id, "format": "mp3"}).encode("utf-8")
            req = urllib.request.Request(
                "https://api.fish.audio/v1/tts",
                data=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                    "model": model,
                    "User-Agent": "Mozilla/5.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=90) as resp:
                audio_bytes = resp.read()
            if len(audio_bytes) < 1000:
                raise RuntimeError(f"Empty audio from Fish Audio for beat {idx}")
            with open(mp3_path, "wb") as f:
                f.write(audio_bytes)
            subprocess.run(
                [resolve_bin("ffmpeg"), "-y", "-i", mp3_path, "-af", "silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,apad=pad_dur=0.06", "-ar", "48000", "-ac", "2", wav_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            dur = ffprobe_duration(wav_path)
            words = build_weighted_words(clean_disp.upper(), dur)
            with open(wjson_path, "w", encoding="utf-8") as wf:
                json.dump(words, wf, ensure_ascii=False)

        beat_files.append(wav_path)
        timeline.append({
            "beat_id": beat.get("beat_id", f"b{idx:02d}"),
            "speaker": "fish_narration",
            "start_s": round(cursor, 3),
            "end_s": round(cursor + dur, 3),
            "duration_s": round(dur, 3),
            "caption_text": clean_disp.upper(),
            "tts_text": clean_disp,
            "fish_text": fish_text,
            "words": words,
            "audio_wav": wav_path,
        })
        cursor += dur

    list_txt = os.path.join(audio_dir, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for bf in beat_files:
            f.write(f"file '{bf.replace(chr(92), '/')}'\n")
    master_wav = os.path.join(audio_dir, "voiceover.wav")
    subprocess.run(
        [resolve_bin("ffmpeg"), "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", master_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    srt_path = os.path.join(audio_dir, "captions.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, item in enumerate(timeline, 1):
            f.write(f"{i}\n{fmt_srt_time(item['start_s'])} --> {fmt_srt_time(item['end_s'])}\n{item['caption_text']}\n\n")

    out_json = os.path.join(audio_dir, "timings.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"part": args.part, "engine": "fish-audio", "model": model, "voice": "fish_narration", "reference_id": ref_id, "total_duration_s": round(cursor, 3), "voiceover_wav": master_wav, "srt": srt_path, "beats": timeline}, f, indent=2, ensure_ascii=False)

    print(json.dumps({"timings_json": out_json, "engine": "fish-audio", "model": model, "voice": "fish_narration", "total_duration_s": round(cursor, 3), "beats": len(timeline)}, indent=2))


def run_elevenlabs_voice(args):
    """Synthesize Hindi/Hinglish beats using ElevenLabs (e.g., Liam TX3LPaxmHKxFdv7VOQHJ)."""
    from dotenv import load_dotenv
    from elevenlabs import VoiceSettings
    from elevenlabs.client import ElevenLabs

    load_dotenv()
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise SystemExit("ELEVENLABS_API_KEY missing in environment or .env")

    client = ElevenLabs(api_key=api_key)
    voice_name = args.voice if args.voice in ELEVENLABS_VOICES else "liam"
    voice_id = ELEVENLABS_VOICES[voice_name]

    manifest = json.load(open(args.manifest, encoding="utf-8"))
    parts = [p for p in manifest["parts"] if p["part_number"] == args.part]
    if not parts:
        raise SystemExit(f"Part {args.part} not found in {args.manifest}")
    part = parts[0]

    job_dir = os.path.dirname(os.path.dirname(os.path.abspath(args.manifest)))
    audio_dir = os.path.join(job_dir, "media", f"part{args.part}_audio")
    os.makedirs(audio_dir, exist_ok=True)

    timeline = []
    cursor = 0.0
    beat_files = []

    for idx, beat in enumerate(part["beats"], 1):
        mp3_path = os.path.join(audio_dir, f"beat_{idx:02d}.mp3")
        wav_path = os.path.join(audio_dir, f"beat_{idx:02d}.wav")
        wjson_path = os.path.join(audio_dir, f"beat_{idx:02d}.words.json")
        clean_disp = clean_hinglish_text(beat["tts_text"])
        spoken_hi = beat.get("tts_devanagari") or hinglish_to_devanagari(clean_disp)

        if not args.force and os.path.exists(wav_path) and os.path.getsize(wav_path) > 2048 and os.path.exists(wjson_path):
            words = json.load(open(wjson_path, encoding="utf-8"))
            dur = ffprobe_duration(wav_path)
        else:
            audio_stream = client.text_to_speech.convert(
                voice_id=voice_id,
                text=spoken_hi,
                model_id="eleven_v4",
                language_code="hi",
                output_format="mp3_44100_128",
                voice_settings=VoiceSettings(
                    stability=0.45,
                    similarity_boost=0.80,
                    style=0.35,
                    use_speaker_boost=True,
                    speed=1.08,
                ),
            )
            with open(mp3_path, "wb") as f:
                for chunk in audio_stream:
                    if chunk:
                        f.write(chunk)
            subprocess.run(
                [resolve_bin("ffmpeg"), "-y", "-i", mp3_path, "-af", "silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,apad=pad_dur=0.06", "-ar", "48000", "-ac", "2", wav_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            dur = ffprobe_duration(wav_path)
            words = build_weighted_words(clean_disp.upper(), dur)
            with open(wjson_path, "w", encoding="utf-8") as wf:
                json.dump(words, wf, ensure_ascii=False)

        beat_files.append(wav_path)
        timeline.append({
            "beat_id": beat.get("beat_id", f"b{idx:02d}"),
            "speaker": voice_name,
            "start_s": round(cursor, 3),
            "end_s": round(cursor + dur, 3),
            "duration_s": round(dur, 3),
            "caption_text": clean_disp.upper(),
            "tts_text": clean_disp,
            "tts_devanagari": spoken_hi,
            "words": words,
            "audio_wav": wav_path,
        })
        cursor += dur

    list_txt = os.path.join(audio_dir, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for bf in beat_files:
            f.write(f"file '{bf.replace(chr(92), '/')}'\n")
    master_wav = os.path.join(audio_dir, "voiceover.wav")
    subprocess.run(
        [resolve_bin("ffmpeg"), "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", master_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    srt_path = os.path.join(audio_dir, "captions.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, item in enumerate(timeline, 1):
            f.write(f"{i}\n{fmt_srt_time(item['start_s'])} --> {fmt_srt_time(item['end_s'])}\n{item['caption_text']}\n\n")

    out_json = os.path.join(audio_dir, "timings.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"part": args.part, "engine": "elevenlabs", "voice": voice_name, "voice_id": voice_id, "total_duration_s": round(cursor, 3), "voiceover_wav": master_wav, "srt": srt_path, "beats": timeline}, f, indent=2, ensure_ascii=False)

    print(json.dumps({"timings_json": out_json, "engine": "elevenlabs", "voice": voice_name, "total_duration_s": round(cursor, 3), "beats": len(timeline)}, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--engine", choices=["indic_parler", "edge", "elevenlabs", "fish"], default="indic_parler")
    ap.add_argument("--voice", choices=["rohit", "liam", "fish", "narration"], default="rohit", help="Channel voices: rohit (local default), liam (ElevenLabs Hindi), fish/narration (Fish Audio Narration #1 Hindi)")
    ap.add_argument("--edge-voice", default="en-IN-PrabhatNeural")
    ap.add_argument("--rate", default="+14%")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if args.voice in FISH_VOICES or args.engine == "fish":
        vname = args.voice if args.voice in FISH_VOICES else "fish"
        if os.path.abspath(sys.executable).lower() != INDIC_VENV_PY.lower() and os.path.exists(INDIC_VENV_PY):
            cmd = [INDIC_VENV_PY, os.path.abspath(__file__), "--manifest", args.manifest, "--part", str(args.part), "--engine", "fish", "--voice", vname]
            if args.force:
                cmd.append("--force")
            subprocess.run(cmd, check=True)
        else:
            run_fish_voice(args)
    elif args.voice == "liam" or args.engine == "elevenlabs":
        vname = "liam" if args.voice not in ELEVENLABS_VOICES else args.voice
        if os.path.abspath(sys.executable).lower() != INDIC_VENV_PY.lower() and os.path.exists(INDIC_VENV_PY):
            cmd = [INDIC_VENV_PY, os.path.abspath(__file__), "--manifest", args.manifest, "--part", str(args.part), "--engine", "elevenlabs", "--voice", vname]
            if args.force:
                cmd.append("--force")
            subprocess.run(cmd, check=True)
        else:
            run_elevenlabs_voice(args)
    elif args.engine == "indic_parler" and os.path.exists(INDIC_VENV_PY) and os.path.exists(INDIC_SYNTH_SCRIPT):
        cmd = [INDIC_VENV_PY, INDIC_SYNTH_SCRIPT, "--manifest", args.manifest, "--part", str(args.part), "--voice", args.voice]
        if args.force:
            cmd.append("--force")
        subprocess.run(cmd, check=True)
    else:
        asyncio.run(run_edge_async(args))


if __name__ == "__main__":
    main()
