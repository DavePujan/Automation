#!/usr/bin/env python3
"""Batch-synthesize an entire scripts_manifest.json part using AI4Bharat Indic Parler-TTS (Rohit only),
align word-level timestamps via local faster-whisper (cpu int8 after freeing CUDA),
and write timings.json, voiceover.wav, captions.srt, and karaoke captions.ass.
"""
import argparse
import gc
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import torch
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from speak import load_indic_parler, synth_text
from hinglish_normalizer import clean_hinglish_text, hinglish_to_devanagari

FFMPEG_DIR_FALLBACK = r"C:\Users\ASUS\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"


def resolve_bin(name: str) -> str:
    return shutil.which(name) or os.path.join(FFMPEG_DIR_FALLBACK, f"{name}.exe")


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


def fmt_ass_time(sec: float) -> str:
    cs = int(round(sec * 100))
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def pick_speaker_for_part(slug: str, part_num: int, mode: str) -> str:
    return "rohit"


def pick_beat_speaker_and_emotion(beat: dict, base_speaker: str, idx: int, total_beats: int, mode: str) -> tuple[str, str]:
    speaker = "rohit"

    sfx = (beat.get("sfx") or "").lower()
    mood = (beat.get("mascot_mood") or "").lower()
    if sfx in ("vine_boom", "stamp", "alert_beep") or beat.get("visual_type") == "red_stamp" or mood == "alert":
        emo = "urgent"
    elif mood == "celebrating" or sfx in ("cash_ding", "pop"):
        emo = "excited"
    else:
        emo = "neutral"
    return speaker, emo


def align_words_to_speech(display_text: str, total_dur: float, whisper_words: list[tuple[float, float, str]]) -> list[dict]:
    """Map real Whisper acoustic word timings monotonically onto exact script caption words."""
    tokens = [t for t in display_text.split() if t.strip()]
    if not tokens:
        return []
    weights = [max(1.5, len(re.sub(r"[^A-Za-z0-9]", "", t)) + 0.8) for t in tokens]
    total_w = sum(weights)

    if whisper_words:
        # Clamp audio active window and interpolate piecewise across recognized Whisper spans
        w_spans = [(max(0.0, float(s)), max(float(s) + 0.04, float(e)), txt) for s, e, txt in whisper_words]
        speech_start = w_spans[0][0]
        speech_end = min(total_dur - 0.02, max(w_spans[-1][1], speech_start + 0.35))
        anchors_t = [speech_start]
        anchors_u = [0.0]
        span_lens = [max(1.0, len(re.sub(r"\s+", "", txt))) for _, _, txt in w_spans]
        tot_wl = sum(span_lens) or 1.0
        acc_u = 0.0
        for (ws, we, _), wl in zip(w_spans, span_lens):
            acc_u += wl / tot_wl
            anchors_t.append(min(speech_end, we))
            anchors_u.append(acc_u)
    else:
        speech_start = min(0.05, total_dur * 0.04)
        speech_end = max(speech_start + 0.25, total_dur - 0.08)
        anchors_t = [speech_start, speech_end]
        anchors_u = [0.0, 1.0]

    def interp_t(u: float) -> float:
        u = max(0.0, min(1.0, u))
        for k in range(1, len(anchors_u)):
            if u <= anchors_u[k] or k == len(anchors_u) - 1:
                u0, u1 = anchors_u[k - 1], anchors_u[k]
                t0, t1 = anchors_t[k - 1], anchors_t[k]
                frac = (u - u0) / max(1e-6, u1 - u0)
                return t0 + frac * (t1 - t0)
        return speech_end

    out = []
    cum = 0.0
    for idx, (tok, wt) in enumerate(zip(tokens, weights)):
        u0 = cum / total_w
        cum += wt
        u1 = cum / total_w
        st = round(interp_t(u0), 3)
        en = round(max(st + 0.06, interp_t(u1)), 3)
        out.append({
            "text": tok,
            "offset_s": st,
            "duration_s": round(en - st, 3),
        })
    return out


def prepare_part_context(manifest_path: str, part_num: int, voice_mode: str, force: bool) -> dict:
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    parts = [p for p in manifest["parts"] if p["part_number"] == part_num]
    if not parts:
        raise SystemExit(f"Part {part_num} not found in {manifest_path}")
    part = parts[0]

    job_dir = os.path.dirname(os.path.dirname(os.path.abspath(manifest_path)))
    audio_dir = os.path.join(job_dir, "media", f"part{part_num}_audio")
    os.makedirs(audio_dir, exist_ok=True)
    base_speaker = pick_speaker_for_part(manifest["slug"], part_num, voice_mode)
    total_beats = len(part["beats"])

    need_synth = []
    meta_beats = []
    for idx, beat in enumerate(part["beats"], 1):
        wav_path = os.path.join(audio_dir, f"beat_{idx:02d}.wav")
        raw_wav = os.path.join(audio_dir, f"beat_{idx:02d}_raw.wav")
        wjson_path = os.path.join(audio_dir, f"beat_{idx:02d}.words.json")
        spk, emo = pick_beat_speaker_and_emotion(beat, base_speaker, idx, total_beats, voice_mode)
        clean_disp = clean_hinglish_text(beat["tts_text"])
        dev_prompt = beat.get("tts_devanagari") or hinglish_to_devanagari(clean_disp)
        meta_beats.append((idx, beat, wav_path, raw_wav, wjson_path, spk, emo, clean_disp, dev_prompt))
        if force or not (os.path.exists(wav_path) and os.path.getsize(wav_path) > 4096):
            need_synth.append(idx)

    return {
        "slug": manifest["slug"],
        "part_num": part_num,
        "voice_mode": voice_mode,
        "part": part,
        "audio_dir": audio_dir,
        "base_speaker": base_speaker,
        "total_beats": total_beats,
        "meta_beats": meta_beats,
        "need_synth": need_synth,
    }


def synth_part_beats(ctx: dict, model, ptok, dtok, dev: str, ffmpeg_bin: str) -> None:
    if not ctx["need_synth"]:
        return
    need = set(ctx["need_synth"])
    total_beats = ctx["total_beats"]
    print(f"=== [{ctx['slug']} part {ctx['part_num']}] Synthesizing {len(need)}/{total_beats} beats (primary={ctx['base_speaker']}) ===", flush=True)
    for idx, beat, wav_path, raw_wav, wjson_path, spk, emo, clean_disp, dev_prompt in ctx["meta_beats"]:
        if idx not in need:
            continue
        audio, sr, prompt_used = synth_text(model, ptok, dtok, dev, dev_prompt, voice=spk, emotion=emo, raw_text=True)
        sf.write(raw_wav, audio, sr)
        subprocess.run(
            [ffmpeg_bin, "-y", "-i", raw_wav,
             "-af", "silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,apad=pad_dur=0.09,loudnorm=I=-16:TP=-2.0:LRA=9",
             "-ar", "48000", "-ac", "2", wav_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        print(f"[IndicParler] {ctx['slug']} p{ctx['part_num']} beat {idx:02d}/{total_beats} | speaker={spk} ({emo}) | {ffprobe_duration(wav_path):.2f}s", flush=True)


def finalize_part_audio(ctx: dict, w_model, ffmpeg_bin: str, force: bool) -> dict:
    audio_dir = ctx["audio_dir"]
    timeline = []
    cursor = 0.0
    beat_files = []

    for idx, beat, wav_path, raw_wav, wjson_path, spk, emo, clean_disp, dev_prompt in ctx["meta_beats"]:
        dur = ffprobe_duration(wav_path)
        if not force and os.path.exists(wjson_path) and os.path.getsize(wjson_path) > 10:
            words = json.load(open(wjson_path, encoding="utf-8"))
        else:
            wh_words = []
            if w_model is not None:
                try:
                    segs, _ = w_model.transcribe(wav_path, language="hi", word_timestamps=True, vad_filter=False, beam_size=1)
                    for seg in segs:
                        for w in (seg.words or []):
                            wh_words.append((w.start, w.end, w.word))
                except Exception:
                    wh_words = []
            words = align_words_to_speech(clean_disp.upper(), dur, wh_words)
            with open(wjson_path, "w", encoding="utf-8") as wf:
                json.dump(words, wf, ensure_ascii=False)

        beat_files.append(wav_path)
        timeline.append({
            "beat_id": beat.get("beat_id", f"b{idx:02d}"),
            "speaker": spk,
            "emotion": emo,
            "start_s": round(cursor, 3),
            "end_s": round(cursor + dur, 3),
            "duration_s": round(dur, 3),
            "caption_text": clean_disp.upper(),
            "tts_text": clean_disp,
            "tts_devanagari": dev_prompt,
            "words": words,
            "audio_wav": wav_path,
        })
        cursor += dur

    list_txt = os.path.join(audio_dir, "concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for bf in beat_files:
            f.write(f"file '{os.path.abspath(bf).replace(chr(92), '/')}'\n")
    master_wav = os.path.join(audio_dir, "voiceover.wav")
    subprocess.run(
        [ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "pcm_s16le", master_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    srt_path = os.path.join(audio_dir, "captions.srt")
    ass_path = os.path.join(audio_dir, "captions.ass")
    ass_lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        "Style: Default,Impact,74,&H00FFFFFF,&H0000E6FF,&H00000000,&H990D090A,-1,0,0,0,100,100,0,0,1,5,0,2,60,60,390,1",
        "",
        "[Events]",
        "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
    ]

    with open(srt_path, "w", encoding="utf-8") as fsrt:
        cue_n = 1
        for item in timeline:
            words = item["words"]
            b_start = item["start_s"]
            for ci in range(0, len(words), 4):
                grp = words[ci:ci + 4]
                if not grp:
                    continue
                g_start = b_start + grp[0]["offset_s"]
                g_end = b_start + grp[-1]["offset_s"] + grp[-1]["duration_s"]
                g_text = " ".join(w["text"] for w in grp)
                fsrt.write(f"{cue_n}\n{fmt_srt_time(g_start)} --> {fmt_srt_time(g_end)}\n{g_text}\n\n")
                kara = "".join(f"{{\\k{max(5, int(round(w['duration_s'] * 100)))}}}{w['text']} " for w in grp).strip()
                ass_lines.append(f"Dialogue: 0,{fmt_ass_time(g_start)},{fmt_ass_time(g_end)},Default,,0,0,0,,{kara}")
                cue_n += 1

    with open(ass_path, "w", encoding="utf-8") as fass:
        fass.write("\n".join(ass_lines) + "\n")

    out_json = os.path.join(audio_dir, "timings.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({
            "part": ctx["part_num"],
            "engine": "indic-parler-tts",
            "voice": ctx["base_speaker"] if ctx["voice_mode"] == "auto" else ctx["voice_mode"],
            "total_duration_s": round(cursor, 3),
            "voiceover_wav": master_wav,
            "srt": srt_path,
            "ass": ass_path,
            "beats": timeline,
        }, f, indent=2, ensure_ascii=False)

    summary = {
        "slug": ctx["slug"],
        "part": ctx["part_num"],
        "timings_json": out_json,
        "engine": "indic-parler-tts",
        "primary_voice": ctx["base_speaker"],
        "total_duration_s": round(cursor, 3),
        "beats": len(timeline),
        "words_total": sum(len(b["words"]) for b in timeline),
    }
    print(json.dumps(summary, indent=2), flush=True)
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", help="Single scripts_manifest.json path")
    ap.add_argument("--part", type=int, default=1)
    ap.add_argument("--batch-targets", nargs="+", help="List of manifest.json:part pairs for single model-load batch synthesis")
    ap.add_argument("--voice", choices=["rohit"], default="rohit")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-whisper", action="store_true", help="Skip Whisper alignment and use proportional timing")
    args = ap.parse_args()

    if args.batch_targets:
        targets = []
        for t in args.batch_targets:
            mpath, pstr = t.rsplit(":", 1)
            targets.append((mpath, int(pstr)))
    elif args.manifest:
        targets = [(args.manifest, args.part)]
    else:
        raise SystemExit("Provide --manifest or --batch-targets")

    ffmpeg_bin = resolve_bin("ffmpeg")
    contexts = [prepare_part_context(mp, pn, args.voice, args.force) for mp, pn in targets]

    if any(c["need_synth"] for c in contexts):
        model, ptok, dtok, dev = load_indic_parler()
        for ctx in contexts:
            synth_part_beats(ctx, model, ptok, dtok, dev, ffmpeg_bin)
        del model, ptok, dtok
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    w_model = None
    if not args.no_whisper:
        need_align = any(
            args.force or not os.path.exists(m[4]) or os.path.getsize(m[4]) < 10
            for ctx in contexts for m in ctx["meta_beats"]
        )
        if need_align:
            try:
                from faster_whisper import WhisperModel
                w_model = WhisperModel("small", device="cpu", compute_type="int8")
            except Exception as e:
                print(f"[WARN] faster-whisper unavailable ({e}); using weighted script alignment.", flush=True)

    for ctx in contexts:
        finalize_part_audio(ctx, w_model, ffmpeg_bin, args.force)


if __name__ == "__main__":
    main()
