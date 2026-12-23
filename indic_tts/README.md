# Indic Parler-TTS Local Setup (`ai4bharat/indic-parler-tts`)

Self-contained local Hindi / Hinglish TTS runtime for RTX 2050 (`4 GB VRAM`, `torch.float16`, `sdpa` attention).

## Speaker Configured
- **Rohit (`rohit`)** — Male crisp Hindi/Hinglish explainer voice (exclusive channel voice; all other speakers removed).
- **Universal Word & Acronym Normalization:** `hinglish_normalizer.py` automatically spells unknown uppercase acronyms letter-by-letter (`GSSEB` -> `जी एस एस ई बी`) and maps English words via offline `cmudict` ARPAbet -> Devanagari + Hindi phonetic rules.

## Usage
```powershell
# Single clip test
indic_tts\.venv\Scripts\python.exe indic_tts\speak.py --voice rohit --text "GSSEB exam pattern aur eligibility check karo!" --out indic_tts\test.wav

# Synthesize a reel part via generate_tts.py (automatically bridges into indic_tts\.venv)
python .agents\skills\generate-reel\scripts\generate_tts.py --manifest "jobs/<slug>/scripts/scripts_manifest.json" --part 1 --engine indic_parler --voice rohit
```
