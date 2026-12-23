#!/usr/bin/env python3
"""Local RTX 2050 (4GB VRAM FP16-safe) CLI wrapper for AI4Bharat Indic Parler-TTS."""
import argparse
import os
import sys
import torch
import soundfile as sf
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hinglish_normalizer import hinglish_to_devanagari

REPO = "ai4bharat/indic-parler-tts"

VOICE_DESCRIPTIONS = {
    "rohit": {
        "neutral": "Rohit speaks in a crisp, energetic, clear Hindi narration style at a slightly fast pace in a studio environment with very clear audio and no background noise.",
        "excited": "Rohit speaks in an expressive, energetic, positive Hindi narration style at a slightly fast pace in a close recording with very clear audio and no background noise.",
        "urgent": "Rohit speaks in an urgent, authoritative news-anchor style at a slightly fast pace in a close studio recording with very clear audio and no background noise.",
        "calm": "Rohit speaks in a warm, steady, clear Hindi explainer style at a moderate pace in a quiet room with very clear audio and no background noise.",
    },
}


def resolve_model_source() -> str:
    local_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model")
    if os.path.isdir(local_dir) and (
        os.path.exists(os.path.join(local_dir, "model.safetensors"))
        or os.path.exists(os.path.join(local_dir, "model.safetensors.index.json"))
    ):
        return local_dir
    return REPO


def load_indic_parler(device: str = "cuda:0", dtype=torch.float16):
    src = resolve_model_source()
    use_cuda = device.startswith("cuda") and torch.cuda.is_available()
    dev = device if use_cuda else "cpu"
    dt = dtype if use_cuda else torch.float32
    model = ParlerTTSForConditionalGeneration.from_pretrained(
        src, torch_dtype=dt, attn_implementation="eager"
    ).to(dev)
    model.eval()
    prompt_tok = AutoTokenizer.from_pretrained(src)
    desc_tok_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "desc_tokenizer")
    desc_src = desc_tok_dir if os.path.exists(os.path.join(desc_tok_dir, "tokenizer_config.json")) else model.config.text_encoder._name_or_path
    desc_tok = AutoTokenizer.from_pretrained(desc_src, local_files_only=(desc_src == desc_tok_dir))
    return model, prompt_tok, desc_tok, dev


def synth_text(model, prompt_tok, desc_tok, device: str, text: str, voice: str = "rohit", emotion: str = "neutral", raw_text: bool = False):
    vkey = "rohit"
    ekey = emotion if emotion in VOICE_DESCRIPTIONS[vkey] else "neutral"
    desc = VOICE_DESCRIPTIONS[vkey][ekey]
    spoken_prompt = text if raw_text else hinglish_to_devanagari(text)

    desc_inputs = desc_tok(desc, return_tensors="pt").to(device)
    prompt_inputs = prompt_tok(spoken_prompt, return_tensors="pt").to(device)
    with torch.inference_mode():
        gen = model.generate(
            input_ids=desc_inputs.input_ids,
            attention_mask=desc_inputs.attention_mask,
            prompt_input_ids=prompt_inputs.input_ids,
            prompt_attention_mask=prompt_inputs.attention_mask,
        )
    audio = gen.float().cpu().numpy().squeeze()
    return audio, model.config.sampling_rate, spoken_prompt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True, help="Hindi (Devanagari) or Hinglish text to speak")
    ap.add_argument("--voice", choices=["rohit"], default="rohit")
    ap.add_argument("--emotion", choices=["neutral", "excited", "urgent", "calm"], default="neutral")
    ap.add_argument("--raw", action="store_true", help="Skip Hinglish->Devanagari normalization and pass --text raw")
    ap.add_argument("--out", default="indic_tts/sample_out.wav")
    args = ap.parse_args()

    model, ptok, dtok, dev = load_indic_parler()
    audio, sr, prompt_used = synth_text(model, ptok, dtok, dev, args.text, voice=args.voice, emotion=args.emotion, raw_text=args.raw)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    sf.write(args.out, audio, sr)
    print(f"Saved {args.out} ({len(audio)/sr:.2f}s @ {sr}Hz) | speaker={args.voice} | prompt={prompt_used}")


if __name__ == "__main__":
    main()
