# IPPB Recruitment 2026–27 — 16:9 Long-Form YouTube Script (7–8 Min Complete Guide — v2 Audited)

> **Status:** SCRIPT & BLUEPRINT ONLY — **NOT rendered, NOT uploaded.**
> **Target Video:** `1920×1080 @ 30fps` (16:9 Horizontal YouTube Long-Form)
> **Estimated Runtime (Audio-First Rule):**
> - At **Liam native `1.08×`** (`~135` Devanagari WPM measured from live IPPB Short): **~7:35–7:55 min** (including ~`25s` chapter/meme breathers).
> - At **Liam `1.15×`** (`~158` Devanagari WPM): **~6:35–6:55 min**.
> - **Re-sync Rule:** Always run TTS first and anchor final BGM crossfades, meme hits, and YouTube Key Moments strictly to `timings.json` durations.
> **Voice:** `liam` (ElevenLabs `eleven_v4`, `language_code="hi"`, **0 `"part"` / 0 `"baar"`** words!)
> **Verified Domains (Pages 1 & 11):** Portal intentionally uses `ippbonline.bank.in`; query email intentionally uses `careers@ippbonline.in` (both confirmed verbatim in official PDF `IPPB/CO/HR/RECT/2026-27/03`, dated `15.12.2026`).
> **Apply Window:** `21 Dec 2026` → **`10 Jan 2027`** (`ACTIVE`, 18 days left from `23 Dec 2026`).

---

## 1. Changing BGM Cue Sheet (Aligned 1:1 With Script Chapters — Zero-CID Tracks)

> Placeholder timestamps below are calculated from each chapter's actual Devanagari word count at Liam `1.08×` (`135 WPM`) + brief beat breathers; lock exact ms values from `timings.json` at render time.

| Est. Time | Section | Track (Local File — `youtube_content_id: false`) | Mood & Energy | Mix Level |
|---|---|---|---|---|
| `0:00 – 0:39` | Cold Open — Triple Hook | `assets/bgm/01_breaking_news_intro_253137.mp3` *(Luis_Humanoide, 30.4s loop)* | Urgent broadcast tension | `-24 dB` (hard-duck `0.3s` before meme hits) |
| `0:39 – 1:03` | Intro — Sarkari Brief & Roadmap | `assets/bgm/02_breaking_news_639615.mp3` *(AtlasAudio, 131s)* | Confident news bed | `-25 dB` |
| `1:03 – 2:12` | Ch 1: IPPB & Deputation Defined | `assets/bgm/03_news_603976.mp3` *(Monume, 112s)* | Calm documentary explainer | `-27 dB` |
| `2:12 – 2:48` | Ch 2: Who Can Apply? (PSU/PSE/CPSE) | `assets/bgm/03_news_603976.mp3` *(continuous)* | Calm documentary explainer | `-27 dB` |
| `2:48 – 3:56` | Ch 3: 285 Posts, 17 Gujarat & Job Profile | `assets/bgm/04_breaking_news_515433.mp3` *(sta165, 91s)* | Upbeat modern drive | `-26 dB` |
| `3:56 – 5:55` | Ch 4: Eligibility, CDA/IDA & Exit Traps | `assets/bgm/02_breaking_news_639615.mp3` *(crossfade 1.2s)* | Sharp investigative caution | `-26 dB` |
| `5:55 – 7:23` | Ch 5: No-Exam Selection, NOC & Form Specs | `assets/bgm/03_news_603976.mp3` *(crossfade 1.2s)* | Steady tutorial groove | `-27 dB` |
| `7:23 – 8:10` | Ch 6: Final FAQ, Deadline & Clean Outro | `assets/bgm/04_breaking_news_515433.mp3` → `01_breaking_news_intro_253137.mp3` close | Energetic CTA close | `-24 dB` → swell `-16 dB` last 2.5s → fade |

---

## 2. Verified Meme Plan & Optional Additions

- **Active Script Uses:** **18 distinct visually verified meme IDs** from `assets/memes/index.json` (100% policy-compliant — every low-res/static GIF flagged with compositor rules; zero SFX/meme confusion!).
- **Real Local SFX Files Only (`assets/sfx/`):** `sfx_vine_boom.wav`, `sfx_whoosh.wav`, `sfx_whoosh_swipe.wav`, `sfx_alert_beep.wav`, `sfx_cash_ding.wav`, `sfx_typewriter.wav`, `sfx_pop.wav`, `sfx_bubble_pop.wav`, `sfx_click.wav`, `sfx_stamp.wav`, `sfx_thud_med.wav`, `sfx_boom_impact.wav`.
- **5 Optional New Memes to Drop into `assets/memes/inbox/` Before Rendering** *(removed redundant cash-rain duplicate since `paisa_hi_paisa` exists & PDF lists no fixed rupee pay)*:
  1. `indian_office_govt_employee` — Govt office file-stamp humor for *NOC / Vigilance Clearance*.
  2. `handwriting_doctor_meme` — Messy handwriting gag for *English-only Handwritten Declaration*.
  3. `passport_photo_struggle` — Flash/ID-photo reaction for *Live Webcam + QR Mobile Photo Capture*.
  4. `no_exam_celebration` — Relief clip for *Zero Written Exam*.
  5. `deadline_server_down` — Loading spinner rage for *Last-Day Server Congestion*.

---

## 3. Complete Word-For-Word Script (Zero `"part"` / `"baar"`, Verified Official Facts)

### [0:00 – 0:39] COLD OPEN — Triple Hook (Save Viewers From ₹750 Mistake!)
- **BGM:** `01_breaking_news_intro_253137.mp3`
- **Visual:** Rapid 1.5s kinetic montage: `IPPB 285 POSTS` → official stamped `ippb_official_notice_p01.png` → red stamp `RS 750 NON-REFUNDABLE` → `FRESHERS ALLOWED?`.
- **SFX:** `sfx_vine_boom.wav` → `sfx_whoosh.wav` → `sfx_alert_beep.wav`
- **Meme #1:** `baburao_confused_glasses` (`498×498`, 44f) — trap warning on ₹750 fresher mistake.
- **Meme #2:** `shocked_pikachu` (`498×289`, **1 static frame**) — **compositor note: add punch-in scale `1.0 → 1.18` + `±6px` camera shake tween** on *"17 Gujarat seats, zero written exam!"*.

**SPOKEN (Hinglish):**
> "Ruko! IPPB ki 285 posts dekh kar 750 rupaye fee bharne se pehle agle 25 seconds sun lo — warna paisa waste ho jaayega! Yeh recruitment freshers ke liye nahi hai. Sirf regular govt aur PSU employees deputation par apply kar sakte hain! Par ruko — agar family mein koi govt employee hai, toh unhe yeh video share zaroor karna: Gujarat ki 17 seats hain, zero written exam, aur sirf 100 marks ka interview!"

**LIAM DEVANAGARI:**
> "रुको! आई पी पी बी की दो सौ पचासी पोस्ट्स देख कर सात सौ पचास रुपये फ़ीस भरने से पहले अगले पच्चीस सेकंड्स सुन लो — वरना पैसा वेस्ट हो जाएगा! ये रिक्रूटमेंट फ्रेशर्स के लिए नहीं है। सिर्फ़ रेगुलर गवर्नमेंट और पी एस यू एम्प्लॉयीज़ डेप्युटेशन पर अप्लाई कर सकते हैं! पर रुको — अगर फ़ैमिली में कोई गवर्नमेंट एम्प्लॉयी है, तो उन्हें ये वीडियो शेयर ज़रूर करना: गुजरात की सत्रह सीट्स हैं, ज़ीरो रिटन एग्ज़ाम, और सिर्फ़ सौ मार्क्स का इंटरव्यू!"

---

### [0:39 – 1:03] INTRO — Sarkari Brief + Clean Roadmap (No Meme Clutter!)
- **BGM:** Crossfade → `02_breaking_news_639615.mp3`
- **Visual:** Clean **Sarkari Brief** badge (`assets/brand/sarkari_brief_badge.png`) + 6-chip roadmap strip + Advt. No. `IPPB/CO/HR/RECT/2026-27/03`. *(Removed `smart_tapping_head` here per policy — moved to Ch 5 pro-tip!)*
- **SFX:** `sfx_cash_ding.wav` → `sfx_typewriter.wav`

**SPOKEN (Hinglish):**
> "Swagat hai Sarkari Brief mein — jahan poora 30-page PDF seedhe Hinglish mein clear hota hai! Aaj dekhenge: Deputation, CDA-IDA pay scale, 17 Gujarat seats, short-form meanings, NOC, aur exact form upload specs — step by step!"

**LIAM DEVANAGARI:**
> "स्वागत है सरकारी ब्रीफ़ में — जहाँ पूरा तीस पेज पी डी एफ़ सीधे हिंग्लिश में क्लियर होता है! आज देखेंगे: डेप्युटेशन, सी डी ए, आई डी ए पे स्केल, सत्रह गुजरात सीट्स, शॉर्ट फ़ॉर्म मीनिंग्स, एन ओ सी, और एग्ज़ैक्ट फ़ॉर्म अपलोड स्पेक्स — स्टेप बाय स्टेप!"

---

### [1:03 – 2:12] CHAPTER 1 — IPPB Kya Hai & "Deputation / Foreign Service" Definition
- **BGM:** Crossfade → `03_news_603976.mp3`
- **Visual:** `ippb_official_notice_p01.png` zoomed to `1.65 lakh post offices, 650 branches, 3 lakh Postmen/GDS` → diagram: `PERMANENT JOB` vs `DEPUTATION (3–5 yrs)` vs `ABSORPTION (NO!)`.
- **SFX:** `sfx_whoosh.wav`, `sfx_pop.wav`, `sfx_alert_beep.wav`
- **Meme #3:** `confused_math` (`498×318`, 45f) — *Deputation vs Foreign Service vs Absorption*.
- **Meme #4:** `excuse_me_shock` (`220×220`, 56f) — **compositor note: cap inside `≤280px` framed PiP card on 1080p** — *no absorption + 2-year cooling-off*.

**SPOKEN (Hinglish):**
> "Pehle basics: IPPB, yaani India Post Payments Bank, Dept. of Posts ki Govt of India company hai — 1.65 lakh post offices, 650 branches, aur 3 lakh Postmen-GDS se judi hui! Ab samjho Deputation ya Foreign Service ka matlab: yeh temporary transfer hai! Aap apni permanent govt job chhodte nahi ho — sirf kuch saal IPPB mein kaam karke apni parent organization, yaani apne original department, laut jaate ho. Yaad rakhna, regular absorption bilkul nahi hoga! Initial tenure 3 saal hai, aur performance achchi hui toh year-to-year max 5 saal extend ho sakta hai. Par agar har saal review mein performance weak rahi, toh 1 month notice par wapas bhej diya jaata hai. Aur pehle IPPB deputation par reh chuke ho, toh mandatory 2 saal ka cooling-off period zaroori hai!"

**LIAM DEVANAGARI:**
> "पहले बेसिक्स: आई पी पी बी, यानी इंडिया पोस्ट पेमेंट्स बैंक, डिपार्टमेंट ऑफ़ पोस्ट्स की गवर्नमेंट ऑफ़ इंडिया कंपनी है — एक लाख पैंसठ हज़ार पोस्ट ऑफ़िसेज़, छह सौ पचास ब्रांचेज़, और तीन लाख पोस्टमैन जी डी एस से जुड़ी हुई! अब समझो डेप्युटेशन या फ़ॉरेन सर्विस का मतलब: ये टेम्परेरी ट्रांसफ़र है! आप अपनी परमानेंट गवर्नमेंट जॉब छोड़ते नहीं हो — सिर्फ़ कुछ साल आई पी पी बी में काम करके अपनी पैरेंट ऑर्गनाइज़ेशन, यानी अपने ओरिजिनल डिपार्टमेंट, लौट जाते हो। याद रखना, रेगुलर एब्सॉर्प्शन बिल्कुल नहीं होगा! इनिशियल टेन्योर तीन साल है, और परफ़ॉर्मेंस अच्छी हुई तो ईयर टू ईयर मैक्स पाँच साल एक्सटेंड हो सकता है। पर अगर हर साल रिव्यू में परफ़ॉर्मेंस वीक रही, तो एक मंथ नोटिस पर वापस भेज दिया जाता है। और पहले आई पी पी बी डेप्युटेशन पर रह चुके हो, तो मैंडेटरी दो साल का कूलिंग ऑफ़ पीरियड ज़रूरी है!"

---

### [2:12 – 2:48] CHAPTER 2 — Who Can Apply? (PSE, CPSE, PSU, Autonomous Body Defined!)
- **BGM:** Continue `03_news_603976.mp3`
- **Visual:** 4-pill card defining `CENTRAL/STATE GOVT`, `PSU/PSE/CPSE`, `AUTONOMOUS BODY`, `PRIVATE/FRESHER = NO`.
- **SFX:** `sfx_pop.wav`, `sfx_typewriter.wav`
- **Meme #5:** `ten_no_yes` (`498×498`, 22f) — confirming regular Govt/PSU/Autonomous eligibility (*exact policy match!*).
- **Meme #6:** `disappointed_cricket_fan` (`498×280`, 27f) — freshers & private employees excluded.

**SPOKEN (Hinglish):**
> "Ab jaano kaun apply kar sakta hai: Central ya State Govt staff, PSE yaani Public Sector Enterprise, CPSE yaani Central Public Sector Enterprise, aur PSU — jaise BSNL, ONGC, NTPC, ya state electricity boards. Chautha: Autonomous Bodies — govt-funded independent institutes jaise IIT ya AIIMS. Regular permanent ho toh eligible! Private, contract, aur freshers eligible nahi hain."

**LIAM DEVANAGARI:**
> "अब जानो कौन अप्लाई कर सकता है: सेंट्रल या स्टेट गवर्नमेंट स्टाफ़, पी एस ई यानी पब्लिक सेक्टर एंटरप्राइज़, सी पी एस ई यानी सेंट्रल पब्लिक सेक्टर एंटरप्राइज़, और पी एस यू — जैसे बी एस एन एल, ओ एन जी सी, एन टी पी सी, या स्टेट इलेक्ट्रिसिटी बोर्ड्स। चौथा: ऑटोनोमस बॉडीज़ — गवर्नमेंट फ़ंडेड इंडिपेंडेंट इंस्टिट्यूट्स जैसे आई आई टी या एम्स। रेगुलर परमानेंट हो तो एलिजिबल! प्राइवेट, कॉन्ट्रैक्ट, और फ्रेशर्स एलिजिबल नहीं हैं।"

---

### [2:48 – 3:56] CHAPTER 3 — 285 Vacancies, 17 Gujarat Cities & Real Job Profile
- **BGM:** Crossfade → `04_breaking_news_515433.mp3`
- **Visual:** `ippb_official_notice_p12.png`, `p13.png`, `p17.png`, `p18.png` zoomed on Gujarat rows + animated city pins + glossary card for `GPO / HO / SO / MDG / CASA / BC-IBC / FLC / MIS`.
- **SFX:** `sfx_whoosh.wav`, `sfx_pop.wav`, `sfx_cash_ding.wav`
- **Meme #7:** `jethalal_happy_dance` (`498×359`, 80f) — celebrating 17 Gujarat cities.
- **Meme #8:** `ind_pk_aamir_confused` (`268×268`, 21f, **cap PiP `≤300px`**) — *"Acha!? Desk job nahi — field sales + camps!"* *(swapped from `mind_blown` for exact policy match!)*.

**SPOKEN (Hinglish):**
> "Total 285 posts hain: 176 Junior Associate (No Scale) aur 109 Assistant Manager (Scale-One). Gujarat mein total 17 seats! Junior Associate 10: Ahmedabad GPO, Bardoli, Bhavnagar, Bhuj, Godhra, Palanpur, Patan, Rajkot, Surendranagar, Vadodara. Assistant Manager 7: Amreli, Bharuch, Bhuj, Dwarka, Morbi, Nadiad, Surat! Short forms clear: GPO General Post Office, HO Head Office, SO Sub Office, MDG Mukhya Dak Ghar. Aur kaam desk job nahi — Junior Associate ko field sales, CASA yaani Current aur Savings Account, merchant accounts, devices-SIM onboarding, BC-IBC Business Correspondent network, aur FLC yaani Financial Literacy Camps chalane honge. Wahin Assistant Manager ko apne area ke HO-SO-BO ka MIS review, regulatory audits, DoP staff ki training, aur sales targets lead karne honge!"

**LIAM DEVANAGARI:**
> "टोटल दो सौ पचासी पोस्ट्स हैं: एक सौ छिहत्तर जूनियर एसोसिएट नो स्केल और एक सौ नौ असिस्टेंट मैनेजर स्केल वन। गुजरात में टोटल सत्रह सीट्स! जूनियर एसोसिएट दस: अहमदाबाद जी पी ओ, बारडोली, भावनगर, भुज, गोधरा, पालनपुर, पाटन, राजकोट, सुरेंद्रनगर, वडोदरा। असिस्टेंट मैनेजर सात: अमरेली, भरूच, भुज, द्वारका, मोरबी, नडियाद, सूरत! शॉर्ट फ़ॉर्म्स क्लियर: जी पी ओ जनरल पोस्ट ऑफ़िस, एच ओ हेड ऑफ़िस, एस ओ सब ऑफ़िस, एम डी जी मुख्य डाक घर। और काम डेस्क जॉब नहीं — जूनियर एसोसिएट को फ़ील्ड सेल्स, कासा यानी करेंट और सेविंग्स अकाउंट, मर्चेंट अकाउंट्स, डिवाइसेज़ सिम ऑनबोर्डिंग, बी सी, आई बी सी बिज़नेस कॉरेस्पोंडेंट नेटवर्क, और एफ़ एल सी यानी फ़ाइनेंशियल लिटरेसी कैम्प्स चलाने होंगे। वहीं असिस्टेंट मैनेजर को अपने एरिया के एच ओ, एस ओ, और बी ओ का एम आई एस रिव्यू, रेगुलेटरी ऑडिट्स, डी ओ पी स्टाफ़ की ट्रेनिंग, और सेल्स टारगेट्स लीड करने होंगे!"

---

### [3:56 – 5:55] CHAPTER 4 — Eligibility, CDA vs IDA Pay Scales & Hidden Exit Traps
- **BGM:** Crossfade → `02_breaking_news_639615.mp3`
- **Visual:** `ippb_official_notice_p05.png` + split comparison `CDA (7th CPC L4–L8)` vs `IDA (PSU W4–W6 / E0–E1)` + red callout `ALL DoP STAFF: AM = NOT ELIGIBLE` + exit-rule timeline.
- **SFX:** `sfx_typewriter.wav`, `sfx_stamp.wav`, `sfx_alert_beep.wav`, `sfx_cash_ding.wav`
- **Meme #9:** `nervous_sweating` (`400×400`, 21f — JSON broadened for exit traps/service conditions!) — 1-month notice / non-transferable B.O. tension.
- **Meme #10:** `ind_govinda_wink` (`480×480`, 16f) — hidden perk: `>=200 km` station → up to **5 days Joining Time**! *(moved to exact `hidden benefit` policy match!)*.
- **Meme #11:** `leonardo_clapping` (`300×300`, 34f) — parent leave, pension & gratuity protected! *(exact `official benefit` policy match!)*.

**SPOKEN (Hinglish):**
> "Cut-off date 1 October 2026, dono posts mein Graduation zaroori. Ab CDA vs IDA samjho: CDA yaani Central Dearness Allowance, normal 7th CPC matrix Level 4 se 8. IDA yaani Industrial Dearness Allowance, PSU scale — jahan W4-W6 workmen aur E0-E1 executive officer level hai. Junior Associate: age 20 se 32, CDA Level 4 se 6 ya IDA W4 se W6. Assistant Manager: age 20 se 35, Level 7 mein 5 saal ya Level 8 mein 3 saal, ya IDA E1-E0 mein 3 saal! Quick examples se check karo: Postal Level 4 staff ho? Junior Associate YES! Par bada rule: Dept. of Posts ke employees sirf Junior Associate ke liye apply kar sakte hain, Assistant Manager ke liye bilkul nahi — chahe Level 7 ya 8 hi kyun na ho! State Govt Level 7 mein 5 saal hain? Assistant Manager YES! PSU IDA E0 mein 3 saal? YES! Pay exact figure PDF mein nahi hai — par 1 month ke andar parent basic pay ya IPPB scale choose kar sakte ho, aur leave, pension, gratuity parent rules se safe rehti hai. Aur teen rules: single branch preference non-transferable hai, jaldi lautna ho toh 1 month notice ya salary, aur 200 km door posting par train-flight proof se 5 din ka Joining Time milta hai!"

**LIAM DEVANAGARI:**
> "कट ऑफ़ डेट एक अक्टूबर दो हज़ार छब्बीस, दोनों पोस्ट्स में ग्रेजुएशन ज़रूरी। अब सी डी ए वर्सेज़ आई डी ए समझो: सी डी ए यानी सेंट्रल डियरनेस अलाउंस, नॉर्मल सेवेंथ सी पी सी मैट्रिक्स लेवल चार से आठ। आई डी ए यानी इंडस्ट्रियल डियरनेस अलाउंस, पी एस यू स्केल — जहाँ डब्ल्यू चार से डब्ल्यू छह वर्कमैन और ई ज़ीरो, ई वन एग्ज़ीक्यूटिव ऑफ़िसर लेवल है। जूनियर एसोसिएट: एज बीस से बत्तीस, सी डी ए लेवल चार से छह या आई डी ए डब्ल्यू चार से डब्ल्यू छह। असिस्टेंट मैनेजर: एज बीस से पैंतीस, लेवल सात में पाँच साल या लेवल आठ में तीन साल, या आई डी ए ई वन, ई ज़ीरो में तीन साल! क्विक एग्ज़ाम्पल्स से चेक करो: पोस्टल लेवल चार स्टाफ़ हो? जूनियर एसोसिएट येस! पर बड़ा रूल: डिपार्टमेंट ऑफ़ पोस्ट्स के एम्प्लॉयीज़ सिर्फ़ जूनियर एसोसिएट के लिए अप्लाई कर सकते हैं, असिस्टेंट मैनेजर के लिए बिल्कुल नहीं — चाहे लेवल सात या आठ ही क्यों न हो! स्टेट गवर्नमेंट लेवल सात में पाँच साल हैं? असिस्टेंट मैनेजर येस! पी एस यू आई डी ए ई ज़ीरो में तीन साल? येस! पे एग्ज़ैक्ट फ़िगर पी डी एफ़ में नहीं है — पर एक मंथ के अंदर पैरेंट बेसिक पे या आई पी पी बी स्केल चूज़ कर सकते हो, और लीव, पेंशन, ग्रेच्युटी पैरेंट रूल्स से सेफ़ रहती है। और तीन रूल्स: सिंगल ब्रांच प्रेफ़रेंस नॉन ट्रांसफ़रेबल है, जल्दी लौटना हो तो एक मंथ नोटिस या सैलरी, और दो सौ किलोमीटर दूर पोस्टिंग पर ट्रेन फ़्लाइट प्रूफ़ से पाँच दिन का जॉइनिंग टाइम मिलता है!"

---

### [5:55 – 7:23] CHAPTER 5 — Zero Exam Selection, NOC & Exact Upload Specs
- **BGM:** Crossfade → `03_news_603976.mp3`
- **Visual:** `NO WRITTEN EXAM → 100-MARK INTERVIEW → RANK 1 / WAITLIST 2` → 4 certificate cards (`NOC`, `5-YR PENALTY`, `VIGILANCE CLEARANCE`, `EQUIVALENCY CERT`) → Annexure-III upload table (`PHOTO 200×230 / 20–50KB + LIVE WEBCAM/QR`, `SIGN 140×60 / 10–20KB`, `LTI 240×240 / 20–50KB`, `DECL 800×400 / 50–100KB`, `59.78% ≠ 60%`).
- **SFX:** `sfx_cash_ding.wav`, `sfx_pop.wav`, `sfx_typewriter.wav`, `sfx_alert_beep.wav` *(fixed: real SFX filenames only!)*
- **Meme #12:** `ind_hindi_dialogue` (`270×480`, 39f, **cap vertical PiP width**) — *Zero Written Exam advantage!*
- **Meme #13:** `ind_interview_level` (`480×360`, 28f) — *100-mark Personal Interview!*
- **Meme #14:** `ten_phone_call` (`420×431`, 36f) — pro-tip on requesting *NOC + Vigilance Clearance* early.
- **Meme #15:** `smart_tapping_head` (`220×212`, 10f, **cap PiP `≤260px`**) — *smart form trick: exact `59.78%`, no capitals!* *(moved from Intro — exact policy fit!)*
- **Meme #16:** `ind_south_disgust` (`420×479`, 36f) — *rejecting common DV rejection blunders (rounding `59.78% → 60%` / double form)!*
- **Meme #17:** `cat_typing_fast` (`200×200`, 29f, **cap corner PiP `≤260px`**) — fast KB upload & live QR photo.

**SPOKEN (Hinglish):**
> "Khushkhabri: zero written exam! Shortlisting ke baad 100 marks ka Personal Interview hoga, koi TA ya DA nahi milega — Rank 1 Merit, Rank 2 Waitlist, tie mein older age wins! Chaar docs ready rakho: NOC yaani boss ki permission, 5-year penalty statement, Vigilance Clearance yaani clean record certificate, aur scale match na ho toh Equivalency Certificate. Aur 6 form galtiyan mat karna: Ek — 59.78 percent ko 60 round-off mat karo, warna DV mein reject ho sakta hai! Do — Photo 200 by 230 px, 20 se 50 KB, plus webcam ya QR se LIVE photo! Teen — Black ink sign, no capitals, 10 se 20 KB. Chaar — Left Thumb Impression 240 by 240 px, 20 se 50 KB. Paanch — Handwritten Declaration sirf English mein, 800 by 400 px, 50 se 100 KB, no capitals; haan visually impaired candidates typed declaration ke niche thumb impression de sakte hain! Chhe — payment karte waqt Back ya Refresh mat dabana, aur e-Receipt download hone par hi form successful samajhna!"

**LIAM DEVANAGARI:**
> "ख़ुशख़बरी: ज़ीरो रिटन एग्ज़ाम! शॉर्टलिस्टिंग के बाद सौ मार्क्स का पर्सनल इंटरव्यू होगा, कोई टी ए डी ए नहीं मिलेगा — रैंक वन मेरिट, रैंक टू वेटलिस्ट, टाई में ओल्डर एज विंस! चार डॉक्स रेडी रखो: एन ओ सी यानी बॉस की परमिशन, पाँच साल पेनल्टी स्टेटमेंट, विजिलेंस क्लियरेंस यानी क्लीन रिकॉर्ड सर्टिफ़िकेट, और स्केल मैच न हो तो इक्विवेलेंसी सर्टिफ़िकेट। और छह फ़ॉर्म ग़लतियाँ मत करना: एक — उनसठ पॉइंट सात आठ परसेंट को साठ राउंड ऑफ़ मत करो, वरना डी वी में रिजेक्ट हो सकता है! दो — फ़ोटो दो सौ बाय दो सौ तीस पिक्सल, बीस से पचास के बी, प्लस वेबकैम या क्यू आर से लाइव फ़ोटो! तीन — ब्लैक इंक साइन, नो कैपिटल्स, दस से बीस के बी। चार — लेफ़्ट थंब इम्प्रेशन दो सौ चालीस बाय दो सौ चालीस पिक्सल, बीस से पचास के बी। पाँच — हैंडरिटन डिक्लेरेशन सिर्फ़ इंग्लिश में, आठ सौ बाय चार सौ पिक्सल, पचास से सौ के बी, नो कैपिटल्स; हाँ विज़ुअली इम्पेयर्ड कैंडिडेट्स टाइप्ड डिक्लेरेशन के नीचे थंब इम्प्रेशन दे सकते हैं! छह — पेमेंट करते वक़्त बैक या रिफ़्रेश मत दबाना, और ई रिसीट डाउनलोड होने पर ही फ़ॉर्म सक्सेसफ़ुल समझना!"

---

### [7:23 – 8:10] CHAPTER 6 — Quick FAQ, Deadline & Clean Outro (1 Meme Only!)
- **BGM:** Crossfade → `04_breaking_news_515433.mp3` → swell `01_breaking_news_intro_253137.mp3` last 2.5s
- **Visual:** Clean readable end-summary card (`21 DEC 2026 – 10 JAN 2027` | `RS 750` | `ippbonline.bank.in` | `careers@ippbonline.in` | Blogger URL). End-screen cards (`7:20–7:40`) point to **`Gujarat Govt Jobs`** & **`All-India Jobs`**. *(Removed `ten_no_yes` & `leonardo_clapping` from outro so viewers can read links clearly!)*
- **SFX:** `sfx_alert_beep.wav` → `sfx_whoosh.wav` → `sfx_cash_ding.wav` *(fixed: real SFX filenames only!)*
- **Meme #18:** `mr_bean_running` (`442×338`, 128f) — deadline rush warning before `10 Jan 2027` (`6:55–7:10`, leaves `7:10–7:40` completely clean for end-card readability!).

**SPOKEN (Hinglish):**
> "Final quick FAQ: ek se zyada application mat bharna warna reject; submit ke baad zero correction allowed; aur koi query ho toh careers at ippbonline dot in par email karo! Registration 21 December se 10 January 2027 tak — 750 fee non-refundable hai, last din server risk mat lo. Direct apply link, 17 Gujarat branches, aur handwritten declaration text comment ke Sarkari Brief blog mein hai. Apne govt ya PSU doston ko share karo, doubt comment karo, aur Sarkari Brief subscribe karo. Milte hain agle update mein!"

**LIAM DEVANAGARI:**
> "फ़ाइनल क्विक एफ़ ए क्यू: एक से ज़्यादा एप्लीकेशन मत भरना वरना रिजेक्ट; सबमिट के बाद ज़ीरो करेक्शन अलाउड; और कोई क्वेरी हो तो करियर्स ऐट आई पी पी बी ऑनलाइन डॉट इन पर ईमेल करो! रजिस्ट्रेशन इक्कीस दिसंबर से दस जनवरी दो हज़ार सत्ताईस तक — सात सौ पचास फ़ीस नॉन रिफ़ंडेबल है, लास्ट दिन सर्वर रिस्क मत लो। डायरेक्ट अप्लाई लिंक, सत्रह गुजरात ब्रांचेज़, और हैंडरिटन डिक्लेरेशन टेक्स्ट कॉमेंट के सरकारी ब्रीफ़ ब्लॉग में है। अपने गवर्नमेंट या पी एस यू दोस्तों को शेयर करो, डाउट कॉमेंट करो, और सरकारी ब्रीफ़ सब्सक्राइब करो। मिलते हैं अगले अपडेट में!"
