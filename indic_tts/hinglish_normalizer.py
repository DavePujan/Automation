#!/usr/bin/env python3
"""Universal Romanized Hinglish + English + Acronym -> natural Devanagari converter for AI4Bharat Indic Parler-TTS (Rohit),
keeping display caption tokens 100% verbatim with what TTS speaks.

4-tier deterministic word pronunciation pipeline (zero paid APIs, 100% offline):
  1. Structured patterns: currency (Rs/₹), numbers, decimals, fractions, ratios, ranges, ordinals, dates, URLs/emails.
  2. Curated domain & Hinglish lexicon (WORD_MAP) + explicit acronym rules (spoken-word vs letter-spelled).
  3. Automatic Acronym/Initialism detector: ANY unseen uppercase code (e.g. GSSEB, GSRTC, GPSSB, UGVCL)
     or dotted initialism (D.El.Ed, Ph.D, M.Sc) is spelled cleanly letter-by-letter ("जी एस एस ई बी").
  4. Offline 126k-word English ARPAbet dictionary (cmudict -> Indian-English Devanagari) +
     improved Hindi Romanized phonetic transliterator for unseen Hindi/Gujarati words.
"""
import re

try:
    import cmudict as _cmudict_mod
    _CMU_DICT = _cmudict_mod.dict()
except Exception:
    _CMU_DICT = {}

# Spaced acronyms sometimes present in legacy scripts -> clean readable caption words
SPACED_ACRONYM_FIXES = [
    (r"\bG\s+S\s+S\s+E\s+B\b", "GSSEB"),
    (r"\bG\s+S\s+S\s+S\s+B\b", "GSSSB"),
    (r"\bG\s+S\s+E\s+B\b", "GSEB"),
    (r"\bU\s+P\s+S\s+C\b", "UPSC"),
    (r"\bG\s+P\s+S\s+C\b", "GPSC"),
    (r"\bG\s+P\s+S\s+S\s+B\b", "GPSSB"),
    (r"\bG\s+P\s+R\s+B\b", "GPRB"),
    (r"\bG\s+S\s+R\s+T\s+C\b", "GSRTC"),
    (r"\bN\s+D\s+A\b", "NDA"),
    (r"\bS\s+S\s+B\b", "SSB"),
    (r"\bP\s+C\s+M\b", "PCM"),
    (r"\bU\s+R\s+N\b", "URN"),
    (r"\bC\s+P\s+S\s+S\b", "CPSS"),
    (r"\bN\s+P\s+A\b", "NPA"),
    (r"\bI\s+N\s+I\b", "INI"),
    (r"\bP\s+D\s+Fs\b", "PDFs"),
    (r"\bP\s+D\s+F\b", "PDF"),
    (r"\bO\s+J\s+A\s+S\b", "OJAS"),
    (r"\bO\s+T\s+R\b", "OTR"),
    (r"\bC\s+B\s+R\s+T\b", "CBRT"),
    (r"\bDigi\s+A\s+L\s+M\b", "DigiALM"),
    (r"\bD\s+O\s+B\b", "DOB"),
    (r"\bK\s+B\b", "KB"),
    (r"\bJ\s+P\s+G\b", "JPG"),
    (r"\bM\s+C\s+Qs\b", "MCQs"),
    (r"\bM\s+C\s+Q\b", "MCQ"),
    (r"\bC\s+A\b", "CA"),
    (r"\bS\s+A\s+P\b", "SAP"),
    (r"\bD\s+V\b", "DV"),
    (r"\bG\s+K\b", "GK"),
    (r"\bS\s+C,\s*S\s+T\b", "SC, ST"),
    (r"\bS\s+C\b", "SC"),
    (r"\bS\s+T\b", "ST"),
    (r"\bO\s+B\s+C\b", "OBC"),
    (r"\bS\s+E\s+B\s+C\b", "SEBC"),
    (r"\bE\s+W\s+S\b", "EWS"),
    (r"\bP\s+H\b", "PH"),
    (r"\bD\s+El\s+Ed\b", "D.El.Ed"),
    (r"\bB\s+El\s+Ed\b", "B.El.Ed"),
    (r"\bzero point five zero\b", "0.50"),
    (r"\bzero point two five\b", "0.25"),
    (r"\b1 to 6 ratio\b", "1:6 ratio"),
    (r"\b80 20 ratio\b", "80:20 ratio"),
    (r"\b0 7 9,\s*2 3 2 5 8 9 1 6\b", "079-23258916"),
]

LETTER_NAMES = {
    "a": "ए", "b": "बी", "c": "सी", "d": "डी", "e": "ई", "f": "एफ़",
    "g": "जी", "h": "एच", "i": "आई", "j": "जे", "k": "के", "l": "एल",
    "m": "एम", "n": "एन", "o": "ओ", "p": "पी", "q": "क्यू", "r": "आर",
    "s": "एस", "t": "टी", "u": "यू", "v": "वी", "w": "डब्ल्यू", "x": "एक्स",
    "y": "वाई", "z": "ज़ेड",
}

# Acronyms that Indians pronounce as single words rather than letter-by-letter
SPOKEN_AS_WORD_ACRONYMS = {
    "aiims": "एम्स", "ojas": "ओजस", "iffco": "इफ़्को", "getco": "गेटको",
    "amul": "अमूल", "isro": "इसरो", "nato": "नाटो", "nasa": "नासा",
    "neet": "नीट", "gate": "गेट", "clat": "क्लैट", "tet": "टेट",
    "tat": "टैट", "htat": "एच टैट", "ptet": "पी टेट", "ayush": "आयुष",
    "bhel": "भेल", "gail": "गेल", "sail": "सेल", "nabard": "नाबार्ड",
    "sebi": "सेबी", "sidbi": "सिडबी", "nimhans": "निम्हान्स",
    "digialm": "डिजी आल्म", "swayam": "स्वयं", "diksha": "दीक्षा",
    "samarth": "समर्थ", "udise": "यूडाइस", "niti": "नीति", "kisan": "किसान",
}

# Dotted/special initialisms & known acronyms (works in ANY case: lowercase or uppercase)
EXPLICIT_ACRONYM_MAP = {
    "gsseb": "जी एस एस ई बी", "gsssb": "जी एस एस एस बी", "gseb": "जी एस ई बी",
    "gpsc": "जी पी एस सी", "gpssb": "जी पी एस एस बी", "gprb": "जी पी आर बी",
    "gsrtc": "जी एस आर टी सी", "dgvcl": "डी जी वी सी एल", "mgvcl": "एम जी वी सी एल",
    "ugvcl": "यू जी वी सी एल", "pgvcl": "पी जी वी सी एल", "gsecl": "जी एस ई सी एल",
    "upsc": "यू पी एस सी", "ssc": "एस एस सी", "nda": "एन डी ए", "ssb": "एस एस बी",
    "gat": "जी ए टी", "pcm": "पी सी एम", "pcb": "पी सी बी", "urn": "यू आर एन",
    "cpss": "सी पी एस एस", "npa": "एन पी ए", "ini": "आई एन आई", "coas": "सी ओ ए एस",
    "msp": "एम एस पी", "oir": "ओ आई आर", "ppdt": "पी पी डी टी", "pp&dt": "पी पी एंड डी टी",
    "rrb": "आर आर बी", "ibps": "आई बी पी एस", "sbi": "एस बी आई", "rbi": "आर बी आई",
    "lic": "एल आई सी", "psu": "पी एस यू", "cbse": "सी बी एस ई", "icse": "आई सी एस ई",
    "ncvt": "एन सी वी टी", "scvt": "एस सी वी टी", "aicte": "ए आई सी टी ई",
    "ncte": "एन सी टी ई", "nmc": "एन एम सी", "dci": "डी सी आई", "ugc": "यू जी सी",
    "icai": "आई सी ए आई", "drdo": "डी आर डी ओ", "ongc": "ओ एन जी सी",
    "ntpc": "एन टी पी सी", "bsnl": "बी एस एन एल", "crpf": "सी आर पी एफ़",
    "cisf": "सी आई एस एफ़", "bsf": "बी एस एफ़", "itbp": "आई टी बी पी",
    "lrd": "एल आर डी", "psi": "पी एस आई", "asi": "ए एस आई", "pi": "पी आई",
    "cce": "सी सी ई", "cbrt": "सी बी आर टी", "otr": "ओ टी आर", "dob": "डी ओ बी",
    "pdf": "पी डी एफ़", "pdfs": "पी डी एफ़्स", "jpg": "जे पी जी", "png": "पी एन जी",
    "kb": "के बी", "mb": "एम बी", "gb": "जी बी", "mcq": "एम सी क्यू", "mcqs": "एम सी क्यूज़",
    "ca": "सी ए", "cs": "सी एस", "cma": "सी एम ए", "sap": "एस ए पी", "erp": "ई आर पी",
    "dv": "डी वी", "gk": "जी के", "gs": "जी एस", "sc": "एस सी", "st": "एस टी",
    "obc": "ओ बी सी", "obc-ncl": "ओ बी सी एन सी एल", "sebc": "एस ई बी सी",
    "ews": "ई डब्ल्यू एस", "ur": "यू आर", "ph": "पी एच", "pwbd": "पी डब्ल्यू बी डी",
    "ex-sm": "एक्स एस एम", "gst": "जी एस टी", "jco": "जे सी ओ", "nco": "एन सी ओ",
    "ors": "ओ आर एस", "noc": "एन ओ सी", "fmge": "एफ़ एम जी ई", "mt": "एम टी",
    "md": "एम डी", "ms": "एम एस", "dnb": "डी एन बी", "mds": "एम डी एस",
    "mch": "एम सी एच", "dm": "डी एम", "mbbs": "एम बी बी एस", "bds": "बी डी एस",
    "bams": "बी ए एम एस", "bhms": "बी एच एम एस", "msc": "एम एस सी", "m.sc": "एम एस सी",
    "bsc": "बी एस सी", "b.sc": "बी एस सी", "phd": "पी एच डी", "ph.d": "पी एच डी",
    "bcom": "बी कॉम", "b.com": "बी कॉम", "mcom": "एम कॉम", "m.com": "एम कॉम",
    "bca": "बी सी ए", "mca": "एम सी ए", "bba": "बी बी ए", "mba": "एम बी ए",
    "ba": "बी ए", "ma": "एम ए", "iti": "आई टी आई", "ptc": "पी टी सी",
    "d.el.ed": "डी एल एड", "b.el.ed": "बी एल एड", "b.ed": "बी एड", "m.ed": "एम एड",
    "ll.b": "एल एल बी", "llb": "एल एल बी", "cpc": "सी पी सी", "dd": "डी डी",
    "upi": "यू पी आई", "pan": "पैन", "atm": "ए टी एम", "tv": "टी वी",
    "ai": "ए आई", "it": "आई टी", "hr": "एच आर", "id": "आई डी", "ok": "ओके",
    "na": "एन ए", "afa": "ए एफ़ ए", "ima": "आई एम ए", "ina": "आई एन ए",
    "inac": "आई एन ए सी", "gto": "जी टी ओ", "io": "आई ओ", "ent": "ई एन टी",
    "icu": "आई सी यू", "opd": "ओ पी डी", "ta": "टी ए", "da": "डी ए", "hra": "एच आर ए",
}

# Common uppercase plain words (do NOT spell letter-by-letter even in ALL-CAPS captions)
UPPER_PLAIN_WORDS = {
    "OK", "NO", "YES", "OR", "TO", "IN", "ON", "AT", "BY", "FOR", "OF", "AND", "THE", "IS",
    "FREE", "MAX", "MIN", "ONLY", "ALL", "NEW", "TOP", "HOT", "LIVE", "SAVE", "BEST",
    "JOB", "JOBS", "PAY", "FEE", "FEES", "AGE", "PART", "WAIT", "ALERT", "LAST", "DATE",
    "APPLY", "OUT", "NOW", "POST", "POSTS", "SEAT", "SEATS", "TEST", "EXAM", "RANK",
    "RULE", "RULES", "PASS", "FAIL", "HIGH", "LOW", "FULL", "FORM", "LINK", "HARD", "COPY",
    "BANNED", "MALE", "FEMALE", "BOTH", "ARMY", "NAVY", "AIR", "FORCE", "YEAR", "YEARS",
    "MONTH", "DAYS", "DAY", "CHECK", "TRAP", "GOOD", "NEWS", "WATCH", "NEXT", "SHARE",
    "MORE", "INFO", "NOT", "YET", "DIRECT", "WRITTEN", "FINAL", "MERIT", "PAGE",
}

# Hindi / Hinglish vocabulary & tricky loanwords (checked BEFORE cmudict so Hindi words like "mein"/"par"/"din" never hit English)
WORD_MAP = {
    "mein": "में", "me": "में", "par": "पर", "pe": "पे", "hai": "है", "hain": "हैं",
    "ho": "हो", "hoga": "होगा", "hogi": "होगी", "honge": "होंगे", "hu": "हूँ", "hoon": "हूँ",
    "aur": "और", "ya": "या", "ki": "की", "ka": "का", "ke": "के", "ko": "को", "se": "से",
    "tak": "तक", "liye": "लिए", "liya": "लिया", "abhi": "अभी", "aaj": "आज", "kal": "कल",
    "pehle": "पहले", "baad": "बाद", "dono": "दोनों", "sab": "सब", "sabhi": "सभी", "sabse": "सबसे",
    "badi": "बड़ी", "bada": "बड़ा", "bade": "बड़े", "chhota": "छोटा", "nayi": "नई", "naya": "नया",
    "bharti": "भर्ती", "naukri": "नौकरी", "nikli": "निकली", "nikla": "निकला", "jaari": "जारी",
    "hua": "हुआ", "hui": "हुई", "huye": "हुए", "rahe": "रहे", "raha": "रहा", "rahi": "रही",
    "rahenge": "रहेंगे", "rakhna": "रखना", "rakho": "रखो", "rakha": "रखा", "sambhal": "संभाल",
    "bina": "बिना", "sirf": "सिर्फ़", "bilkul": "बिल्कुल", "mil": "मिल", "milega": "मिलेगा",
    "milegi": "मिलेगी", "milenge": "मिलेंगे", "sakte": "सकते", "sakti": "सकती", "chahiye": "चाहिए",
    "zaroori": "ज़रूरी", "zaroor": "ज़रूर", "karo": "करो", "karna": "करना", "karne": "करने",
    "karke": "करके", "karte": "करते", "karein": "करें", "kiya": "किया", "kiye": "किए",
    "kya": "क्या", "kaise": "कैसे", "kitne": "कितने", "kab": "कब", "kahan": "कहाँ", "jahan": "जहाँ",
    "wahan": "वहाँ", "yahan": "यहाँ", "yeh": "यह", "ye": "यह", "woh": "वह", "is": "इस", "us": "उस",
    "ismein": "इसमें", "usmein": "उसमें", "inmein": "इनमें", "unmein": "उनमें",
    "uski": "उसकी", "uske": "उसके", "apna": "अपना", "apne": "अपने", "apni": "अपनी", "aap": "आप",
    "aapke": "आपके", "aapki": "आपकी", "aapko": "आपको", "koi": "कोई", "kuch": "कुछ",
    "ek": "एक", "do": "दो", "teen": "तीन", "teenon": "तीनों", "chaar": "चार", "paanch": "पाँच",
    "kul": "कुल", "poore": "पूरे", "poora": "पूरा", "puri": "पूरी", "pura": "पूरा",
    "saal": "साल", "din": "दिन", "dino": "दिनों", "ghante": "घंटे", "baje": "बजे", "shaam": "शाम",
    "subah": "सुबह", "dopahar": "दोपहर", "raat": "रात", "waqt": "वक़्त", "dhyan": "ध्यान",
    "suno": "सुनो", "dekho": "देखो", "dekhte": "देखते", "batao": "बताओ", "bataun": "बताऊँ",
    "batayein": "बताएँ", "sach": "सच", "galti": "ग़लती", "mat": "मत", "nahi": "नहीं", "na": "ना",
    "toh": "तो", "hi": "ही", "bhi": "भी", "lag": "लग", "jao": "जाओ", "gaya": "गया", "gayi": "गई",
    "gaye": "गए", "aaya": "आया", "aaye": "आए", "aati": "आती", "aa": "आ", "aayi": "आई",
    "lakh": "लाख", "hazaar": "हज़ार", "karod": "करोड़", "rupaye": "रुपये", "rupya": "रुपया",
    "paise": "पैसे", "sahit": "सहित", "milakar": "मिलाकर", "alag": "अलग", "bharne": "भरने",
    "bhar": "भर", "bharo": "भरो", "bharna": "भरना", "bharoge": "भरोगे", "bhare": "भरे",
    "jayenge": "जाएँगे", "jayega": "जाएगा", "jaoge": "जाओगे", "bhej": "भेज", "bheje": "भेजे",
    "bhejni": "भेजनी", "bhejo": "भेजो", "chhodna": "छोड़ना", "chhodo": "छोड़ो", "band": "बंद",
    "tezi": "तेज़ी", "tez": "तेज़", "dikh": "दिख", "dikhta": "दिखता", "dikhaya": "दिखाया",
    "likhi": "लिखी", "likha": "लिखा", "likho": "लिखो", "diya": "दिया", "diye": "दिए",
    "dena": "देना", "dene": "देने", "lena": "लेना", "lene": "लेने", "chhoot": "छूट",
    "hota": "होता", "hoti": "होती", "hote": "होते", "baaki": "बाक़ी", "alawa": "अलावा",
    "zyada": "ज़्यादा", "kam": "कम", "paas": "पास", "hisaab": "हिसाब", "yani": "यानी",
    "kaafi": "काफ़ी", "khushkhabri": "ख़ुशख़बरी", "sunkar": "सुनकर", "sunke": "सुनके",
    "mazaa": "मज़ा", "maange": "माँगे", "savdhaan": "सावधान", "dimaag": "दिमाग़",
    "ghoom": "घूम", "jaata": "जाता", "atak": "अटक", "jaaye": "जाए", "atke": "अटके",
    "atko": "अटको", "pahunch": "पहुँच", "jaana": "जाना", "taiyari": "तैयारी", "laana": "लाना",
    "banne": "बनने", "banana": "बनाना", "banegi": "बनेगी", "banao": "बनाओ", "sthagit": "स्थगित",
    "dikhayi": "दिखाई", "dubara": "दुबारा", "jawab": "जवाब", "galat": "ग़लत", "lagein": "लगें",
    "lagega": "लगेगा", "lagenge": "लगेंगे", "kategi": "कटेगी", "lagao": "लगाओ",
    "chalegi": "चलेगी", "chalega": "चलेगा", "milti": "मिलती", "mile": "मिले", "saath": "साथ",
    "swagat": "स्वागत", "filhal": "फ़िलहाल", "samjho": "समझो", "samjhaya": "समझाया",
    "jaao": "जाओ", "bata": "बता", "baat": "बात", "wale": "वाले", "wala": "वाला",
    "wali": "वाली", "kaisa": "कैसा", "aisa": "ऐसा", "jaisa": "जैसा", "isliye": "इसलिए",
    "kyunki": "क्योंकि", "lekin": "लेकिन", "magar": "मगर", "har": "हर", "ekdam": "एकदम",
    "seedha": "सीधा", "pichhli": "पिछली", "hum": "हम", "humne": "हमने", "maine": "मैंने",
    "tum": "तुम", "dosto": "दोस्तों", "doston": "दोस्तों", "bhai": "भाई", "haan": "हाँ",
    "agar": "अगर", "bas": "बस", "phir": "फिर", "kisi": "किसी", "kar": "कर", "karta": "करता",
    "ne": "ने", "naam": "नाम", "tha": "था", "thi": "थी", "the": "थे", "khatam": "ख़त्म",
    "shaadi": "शादी", "varna": "वरना", "warna": "वरना", "chuno": "चुनो", "kara": "करा",
    "jaldi": "जल्दी", "milta": "मिलता", "toh": "तो", "padhai": "पढ़ाई", "pariksha": "परीक्षा",
    "yojana": "योजना", "sahayata": "सहायता", "vidhyasahayak": "विद्यासहायक",
    "vidyut": "विद्युत", "sahayak": "सहायक", "vyakaran": "व्याकरण", "rajya": "राज्य",
    "gujarat": "गुजरात", "gujarati": "गुजराती", "gandhinagar": "गांधीनगर",
    "ahmedabad": "अहमदाबाद", "vadodara": "वडोदरा", "rajkot": "राजकोट", "surat": "सूरत",
    "bhavnagar": "भावनगर", "jamnagar": "जामनगर", "junagadh": "जूनागढ़",
    "bharuch": "बड़ौच", "anand": "आनंद", "mehsana": "मेहसाणा", "patan": "पाटण",
    "quizgujarat": "क्विज़ गुजरात", "upsconline": "यू पी एस सी ऑनलाइन",
    "eshiksa": "ई शिक्षा", "digialm": "डिजी आल्म", "marugujarat": "मरु गुजरात",
    "vs": "वर्सेस", "rs": "रुपये", "etc": "आदि", "hrs": "आवर्स",
    "jan": "जनवरी", "feb": "फ़रवरी", "mar": "मार्च", "apr": "अप्रैल", "aug": "अगस्त",
    "sep": "सितंबर", "sept": "सितंबर", "oct": "अक्टूबर", "nov": "नवंबर", "dec": "दिसंबर",
        "notification": "नोटिफ़िकेशन", "qualification": "क्वालिफ़िकेशन", "qualifications": "क्वालिफ़िकेशंस",
    "police": "पुलिस", "constable": "कॉन्स्टेबल", "superintendent": "सुपरिटेंडेंट",
    "certificate": "सर्टिफ़िकेट", "certificates": "सर्टिफ़िकेट्स", "provisional": "प्रोविज़नल",
    "autonomous": "ऑटोनॉमस", "university": "यूनिवर्सिटी", "scholarship": "स्कॉलरशिप",
    "official": "ऑफ़िशियल", "website": "वेबसाइट", "portal": "पोर्टल", "syllabus": "सिलेबस",
    "eligible": "एलिजिबल", "eligibility": "एलिजिबिलिटी", "limit": "लिमिट", "negative": "नेगेटिव",
    "marking": "मार्किंग", "fee": "फ़ी", "fees": "फ़ीस", "before": "बिफ़ोर", "last": "लास्ट",
    "pass": "पास", "year": "ईयर", "years": "ईयर्स", "course": "कोर्स", "apprentice": "अप्रेंटिस",
    "conductor": "कंडक्टर", "recruitment": "रिक्रूटमेंट", "recruitments": "रिक्रूटमेंट्स",
    "exam": "एग्ज़ाम", "exams": "एग्ज़ाम्स", "result": "रिज़ल्ट", "results": "रिज़ल्ट्स",
    "apply": "अप्लाई", "online": "ऑनलाइन", "at": "एट", "date": "डेट", "out": "आउट", "check": "चेक",
    "dot": "डॉट", "slash": "स्लैश", "gov": "जी ओ वी", "nic": "एन आई सी", "edu": "ई डी यू",
    "com": "कॉम", "org": "ऑर्ग", "in": "इन", "net": "नेट", "co": "सी ओ", "ac": "ए सी",
    "ab": "अब", "baar": "बार", "part": "पार्ट", "parts": "पार्ट्स", "marks": "मार्क्स", "mark": "मार्क",
    "maths": "मैथ्स", "share": "शेयर", "and": "एंड", "nikale": "निकाले", "december": "दिसंबर", "january": "जनवरी",
    "samasya": "समस्या", "pariksha": "परीक्षा", "padhai": "पढ़ाई", "tayari": "तैयारी", "aani": "आनी",
    "ex-apprentice": "एक्स अप्रेंटिस", "full-length": "फ़ुल लेंथ", "biochem": "बायोकेमिस्ट्री",
    "physio": "फ़िज़ियोलॉजी", "dept": "डिपार्टमेंट", "depts": "डिपार्टमेंट्स",
    "cert": "सर्टिफ़िकेट", "reg": "रजिस्ट्रेशन", "notif": "नोटिफ़िकेशन",
}

ONES = ["शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
        "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस"]
TENS_WORDS = {
    20: "बीस", 21: "इक्कीस", 22: "बाईस", 23: "तेईस", 24: "चौबीस", 25: "पच्चीस", 26: "छब्बीस",
    27: "सत्ताईस", 28: "अट्ठाईस", 29: "उनतीस", 30: "तीस", 31: "इकतीस", 32: "बत्तीस", 33: "तैंतीस",
    34: "चौंतीस", 35: "पैंतीस", 36: "छत्तीस", 37: "सैंतीस", 38: "अड़तीस", 39: "उनतालीस", 40: "चालीस",
    41: "इकतालीस", 42: "बयालीस", 43: "तैंतालीस", 44: "चवालीस", 45: "पैंतालीस", 46: "छियालीस",
    47: "सैंतालीस", 48: "अड़तालीस", 49: "उनचास", 50: "पचास", 51: "इक्यावन", 52: "बावन", 53: "तिरेपन",
    54: "चौवन", 55: "पचपन", 56: "छप्पन", 57: "सत्तावन", 58: "अट्ठावन", 59: "उनसठ", 60: "साठ",
    61: "इकसठ", 62: "बासठ", 63: "तिरेसठ", 64: "चौंसठ", 65: "पैंसठ", 66: "छियासठ", 67: "सड़सठ",
    68: "अड़सठ", 69: "उनहत्तर", 70: "सत्तर", 71: "इकहत्तर", 72: "बहत्तर", 73: "तिहत्तर", 74: "चौहत्तर",
    75: "पचहत्तर", 76: "छिहत्तर", 77: "सतहत्तर", 78: "अठहत्तर", 79: "उन्यासी", 80: "अस्सी", 81: "इक्यासी",
    82: "बयासी", 83: "तिरासी", 84: "चौरासी", 85: "पचासी", 86: "छियासी", 87: "सत्तासी", 88: "अट्ठासी",
    89: "नवासी", 90: "नब्बे", 91: "इक्यानबे", 92: "बानवे", 93: "तिरानवे", 94: "चौरानवे", 95: "पचानवे",
    96: "छियानवे", 97: "सत्तानवे", 98: "अट्ठानवे", 99: "निन्यानवे",
}

ORDINAL_SPECIAL = {
    1: "फ़र्स्ट", 2: "सेकंड", 3: "थर्ड", 4: "फ़ोर्थ", 5: "फ़िफ़्थ", 6: "सिक्स्थ",
    7: "सेवंथ", 8: "एट्थ", 9: "नाइंथ", 10: "टेंथ", 11: "इलेवंथ", 12: "ट्वेल्थ",
}

# ARPAbet -> Indian-English Devanagari mapper
ARPABET_CONS = {
    "P": "प", "B": "ब", "T": "ट", "D": "ड", "K": "क", "G": "ग",
    "CH": "च", "JH": "ज", "F": "फ़", "V": "व", "TH": "थ", "DH": "द",
    "S": "स", "Z": "ज़", "SH": "श", "ZH": "ज़", "HH": "ह",
    "M": "म", "N": "न", "NG": "ंग", "L": "ल", "R": "र", "W": "व", "Y": "य",
}
# (independent_vowel, matra_after_consonant)
ARPABET_VOWELS = {
    "AA": ("ऑ", "ॉ"),
    "AE": ("ऐ", "ै"),
    "AH": ("अ", ""),
    "AO": ("ऑ", "ॉ"),
    "AW": ("आउ", "ाउ"),
    "AY": ("आइ", "ाइ"),
    "EH": ("ए", "े"),
    "ER": ("अर", "र"),
    "EY": ("ए", "े"),
    "IH": ("इ", "ि"),
    "IY": ("ई", "ी"),
    "OW": ("ओ", "ो"),
    "OY": ("ऑय", "ॉय"),
    "UH": ("उ", "ु"),
    "UW": ("ऊ", "ू"),
}


def arpabet_to_devanagari(phones: list[str]) -> str:
    """Convert CMUdict ARPAbet phoneme sequence into natural Indian-English Devanagari."""
    out: list[str] = []
    i = 0
    n = len(phones)
    while i < n:
        raw_p = phones[i]
        stress = raw_p[-1] if raw_p[-1].isdigit() else ""
        p = raw_p[:-1] if stress else raw_p

        if p in ARPABET_VOWELS:
            indep, matra = ARPABET_VOWELS[p]
            nxt_c = re.sub(r"\d$", "", phones[i + 1]) if (i + 1 < n) else ""
            if p == "AA" and stress == "1" and i == 0:
                indep = "आ"
            elif p == "AA" and nxt_c == "R":
                indep, matra = ("आ", "ा")
            elif p == "AE" and nxt_c in ("S", "F", "TH"):
                indep, matra = ("आ", "ा")
            elif p == "AO" and nxt_c == "R":
                indep, matra = ("ओ", "ो")
            if p == "ER":
                # Syllabic ER between consonants: 'र्ट', 'र्स', 'र्ड' vs final 'र'
                has_prev_cons = out and out[-1] in ARPABET_CONS.values()
                has_next_cons = (i + 1 < n) and (re.sub(r"\d$", "", phones[i + 1]) in ARPABET_CONS)
                if has_prev_cons and has_next_cons:
                    out.append("र")
                elif has_prev_cons:
                    out.append("र")
                else:
                    out.append("अर")
                i += 1
                continue

            if out and out[-1] in ARPABET_CONS.values():
                out.append(matra)
            else:
                out.append(indep)
            i += 1
            continue

        # Consonant
        if p == "NG":
            has_next = i + 1 < n
            nxt = re.sub(r"\d$", "", phones[i + 1]) if has_next else ""
            if nxt in ("K", "G"):
                out.append("ं")
            elif not has_next:
                out.append("ंग")
            else:
                out.append("ंग")
            i += 1
            continue

        if p == "N" and i + 1 < n:
            nxt = re.sub(r"\d$", "", phones[i + 1])
            if nxt in ("T", "D", "CH", "JH", "S", "Z", "TH", "DH"):
                # Nasalized consonant cluster (e.g., center -> सेंटर, grand -> ग्रैंड)
                if out and out[-1] not in ("ं", "्"):
                    out.append("ं")
                    i += 1
                    continue

        dev_c = ARPABET_CONS.get(p, "")
        if not dev_c:
            i += 1
            continue

        # Look ahead for consonant-consonant halant linking
        if i + 1 < n:
            nxt = re.sub(r"\d$", "", phones[i + 1])
            if nxt in ARPABET_CONS and nxt != "NG":
                out.append(dev_c + "्")
            else:
                out.append(dev_c)
        else:
            out.append(dev_c)
        i += 1

    res = "".join(out)
    # Clean stray trailing halant or double halant edge cases
    res = res.replace("्ं", "ं").replace("््", "्")
    if res.endswith("्"):
        res = res[:-1]
    return res


def english_cmudict_to_devanagari(word: str) -> str | None:
    if not _CMU_DICT:
        return None
    low = word.lower()
    entries = _CMU_DICT.get(low)
    if entries:
        return arpabet_to_devanagari(entries[0])
    # Try common inflections if root is in CMUdict (e.g., plural -s, -ed, -ing)
    for suf, suf_dev in (("ies", "ईज़"), ("s", "्स"), ("ed", "्ड"), ("ing", "िंग")):
        if low.endswith(suf) and len(low) > len(suf) + 2:
            stem = low[:-len(suf)] + ("y" if suf == "ies" else "")
            if stem in _CMU_DICT:
                base = arpabet_to_devanagari(_CMU_DICT[stem][0])
                return base + suf_dev
    return None


def int_to_hindi(n: int) -> str:
    if n < 0:
        return "माइनस " + int_to_hindi(-n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS_WORDS[n]
    if 2000 <= n <= 2099:
        rem = n % 100
        return "दो हज़ार " + int_to_hindi(rem) if rem else "दो हज़ार"
    parts = []
    if n >= 10000000:
        cr, n = divmod(n, 10000000)
        parts.append(int_to_hindi(cr) + " करोड़")
    if n >= 100000:
        lakh, n = divmod(n, 100000)
        parts.append(int_to_hindi(lakh) + " लाख")
    if n >= 1000:
        th, n = divmod(n, 1000)
        parts.append(int_to_hindi(th) + " हज़ार")
    if n >= 100:
        hun, n = divmod(n, 100)
        parts.append(int_to_hindi(hun) + " सौ")
    if n > 0:
        parts.append(int_to_hindi(n))
    return " ".join(parts)


def roman_hindi_to_devanagari(word: str) -> str:
    """Context-aware Romanized Hindi transliterator (used only for unseen non-English Hindi/local words)."""
    w = word.lower()
    if w in WORD_MAP:
        return WORD_MAP[w]

    vowels_indep = {"aa": "आ", "ee": "ई", "oo": "ऊ", "ai": "ऐ", "au": "औ", "a": "अ", "i": "इ", "u": "उ", "e": "ए", "o": "ओ"}
    vowels_matra = {"aa": "ा", "ee": "ी", "oo": "ू", "ai": "ै", "au": "ौ", "a": "", "i": "ि", "u": "ु", "e": "े", "o": "ो"}
    cons = [
        ("ksh", "क्ष"), ("chh", "छ"), ("gya", "ग्य"), ("sh", "श"), ("ch", "च"),
        ("bh", "भ"), ("dh", "ध"), ("gh", "घ"), ("jh", "झ"), ("kh", "ख"), ("ph", "फ"), ("th", "थ"),
        ("b", "ब"), ("c", "क"), ("d", "द"), ("f", "फ़"), ("g", "ग"), ("h", "ह"),
        ("j", "ज"), ("k", "क"), ("l", "ल"), ("m", "म"), ("n", "न"), ("p", "प"),
        ("q", "क"), ("r", "र"), ("s", "स"), ("t", "त"), ("v", "व"), ("w", "व"),
        ("x", "क्स"), ("y", "य"), ("z", "ज़"),
    ]
    out: list[str] = []
    i = 0
    prev_was_cons = False
    while i < len(w):
        # Nasal 'n' before consonant -> anusvara
        if w[i] == "n" and i + 1 < len(w) and w[i + 1] not in "aeiouy" and out:
            out.append("ं")
            i += 1
            prev_was_cons = False
            continue
        matched_v = None
        for vk in ("aa", "ee", "oo", "ai", "au", "a", "i", "u", "e", "o"):
            if w.startswith(vk, i):
                matched_v = vk
                break
        if matched_v:
            if prev_was_cons:
                # Word-final 'a' after consonant -> 'आ' ("bata" -> बता, "hua" handled in map)
                out.append("ा" if (matched_v == "a" and i + 1 == len(w)) else ("ी" if (matched_v == "i" and i + 1 == len(w) and len(w) >= 3) else vowels_matra[matched_v]))
            else:
                out.append(vowels_indep[matched_v])
            i += len(matched_v)
            prev_was_cons = False
            continue

        matched_c = None
        for ck, cdev in cons:
            if w.startswith(ck, i):
                matched_c = (ck, cdev)
                break
        if matched_c:
            ck, cdev = matched_c
            out.append(cdev)
            i += len(ck)
            prev_was_cons = True
            continue
        out.append(w[i])
        i += 1
        prev_was_cons = False
    return "".join(out)


def clean_hinglish_text(text: str) -> str:
    s = text.strip()
    for pat, rep in SPACED_ACRONYM_FIXES:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def spell_letters(code: str) -> str:
    """Spell an acronym/initialism letter-by-letter using natural English letter sounds in Devanagari."""
    plural = False
    core = code
    if len(core) >= 3 and core.endswith("s") and core[:-1].isupper():
        core = core[:-1]
        plural = True
    parts = [LETTER_NAMES[ch] for ch in core.lower() if ch in LETTER_NAMES]
    if not parts:
        return code
    if plural:
        parts[-1] = parts[-1] + "ज़"
    return " ".join(parts)


def number_token_to_hindi(tok: str) -> str | None:
    clean = tok.replace(",", "")
    if re.fullmatch(r"\d+", clean):
        if len(clean) >= 7:
            return " ".join(ONES[int(ch)] for ch in clean)
        return int_to_hindi(int(clean))
    m_ord = re.fullmatch(r"(\d+)(st|nd|rd|th)", clean, flags=re.I)
    if m_ord:
        num = int(m_ord.group(1))
        if num in ORDINAL_SPECIAL:
            return ORDINAL_SPECIAL[num]
        return int_to_hindi(num) + "वीं"
    m_k = re.fullmatch(r"(\d+(?:\.\d+)?)k", clean, flags=re.I)
    if m_k:
        val = float(m_k.group(1))
        return int_to_hindi(int(round(val))) + " के"
    m_frac = re.fullmatch(r"(\d+)/(\d+)(st|nd|rd|th)?", clean, flags=re.I)
    if m_frac:
        a, b = int(m_frac.group(1)), int(m_frac.group(2))
        if a == 1 and b == 3:
            return "वन थर्ड"
        if a == 1 and b == 4:
            return "वन फ़ोर्थ"
        if a == 1 and b == 2:
            return "हाफ़"
        return f"{int_to_hindi(a)} बाई {int_to_hindi(b)}"
    m_dec = re.fullmatch(r"(-?\d+)\.(\d+)", clean)
    if m_dec:
        whole, frac = int(m_dec.group(1)), m_dec.group(2)
        frac_spoken = " ".join(ONES[int(ch)] for ch in frac)
        return f"{int_to_hindi(whole)} पॉइंट {frac_spoken}"
    m_ratio = re.fullmatch(r"(\d+):(\d+)", clean)
    if m_ratio:
        a, b = int(m_ratio.group(1)), int(m_ratio.group(2))
        return f"{int_to_hindi(a)} इज़ टू {int_to_hindi(b)}" if a == 1 else f"{int_to_hindi(a)} {int_to_hindi(b)}"
    m_plus = re.fullmatch(r"(\d+)\+", clean)
    if m_plus:
        return int_to_hindi(int(m_plus.group(1))) + " प्लस"
    return None


def _looks_like_acronym(tok: str, sentence_all_caps: bool) -> bool:
    """Detect whether a token should be spelled letter-by-letter (e.g., GSSEB, GSRTC, D.El.Ed, PSU)."""
    low = tok.lower()
    if low in SPOKEN_AS_WORD_ACRONYMS:
        return False
    if low in EXPLICIT_ACRONYM_MAP:
        return True
    # URLs/domains ending with TLDs (.in, .com, .gov, .nic, .org, .edu, .net) are NOT initialisms
    tld_segs = [s.lower() for s in tok.split(".") if s]
    if len(tld_segs) >= 2 and tld_segs[-1] in {"in", "com", "gov", "nic", "org", "edu", "net", "co", "ac", "info"}:
        return False
    # Dotted initialism like Ph.D, M.Sc, D.El.Ed, B.Ed (short segments <= 4 chars)
    if "." in tok and re.fullmatch(r"[A-Za-z]{1,4}(?:\.[A-Za-z]{1,4})+\.?", tok):
        return True
    stem = tok[:-1] if (len(tok) >= 3 and tok.endswith("s") and tok[:-1].isupper()) else tok
    if not (stem.isupper() and stem.isalpha() and 2 <= len(stem) <= 8):
        return False
    if tok.upper() in UPPER_PLAIN_WORDS:
        return False
    # If the word is NOT an English dictionary word or Hinglish word (e.g. GSSEB, GMDC, GIDC), always spell letters!
    if stem.lower() not in WORD_MAP and stem.lower() not in _CMU_DICT:
        return True
    # In mixed-case sentences (not ALL-CAPS captions), short uppercase tokens like "IAS", "IPS", "AIR" are acronyms
    if not sentence_all_caps and len(stem) <= 5 and stem.lower() not in WORD_MAP:
        return True
    return False


def convert_single_word(tok: str, sentence_all_caps: bool = False) -> str:
    low = tok.lower()
    if low in SPOKEN_AS_WORD_ACRONYMS:
        return SPOKEN_AS_WORD_ACRONYMS[low]
    if low in EXPLICIT_ACRONYM_MAP:
        return EXPLICIT_ACRONYM_MAP[low]
    if low in WORD_MAP:
        return WORD_MAP[low]

    num_h = number_token_to_hindi(tok)
    if num_h is not None:
        return num_h

    if _looks_like_acronym(tok, sentence_all_caps):
        if "." in tok:
            segs = [seg for seg in tok.split(".") if seg]
            out_s = []
            for seg in segs:
                if seg.lower() in WORD_MAP:
                    out_s.append(WORD_MAP[seg.lower()])
                elif len(seg) <= 2 and seg.lower() in LETTER_NAMES:
                    out_s.append(LETTER_NAMES[seg.lower()])
                elif len(seg) <= 2:
                    out_s.append(spell_letters(seg.upper()))
                else:
                    out_s.append(english_cmudict_to_devanagari(seg) or roman_hindi_to_devanagari(seg))
            return " ".join(out_s)
        return spell_letters(tok)

    # URL / domain / email like upsconline.nic.in or ojas.gujarat.gov.in
    if ("." in tok or "@" in tok) and re.search(r"[A-Za-z]", tok):
        norm_url = tok.replace("@", " at ").replace("/", " slash ").replace(".", " dot ")
        parts = [convert_single_word(p, sentence_all_caps) for p in norm_url.split() if p]
        return " ".join(parts)

    # Hyphenated / slashed compounds (e.g., SSC-CGL, non-DM/MCh)
    if "-" in tok or "/" in tok:
        segs = re.split(r"[-/]", tok)
        return " ".join(convert_single_word(p, sentence_all_caps) for p in segs if p)

    # Known English word in 126k-word CMU Pronouncing Dictionary -> natural Indian-English Devanagari!
    eng = english_cmudict_to_devanagari(tok)
    if eng:
        return eng

    # Fallback for unseen Hindi/Gujarati Romanized words (or consonant-cluster code without vowels)
    if len(tok) >= 2 and not re.search(r"[aeiouy]", low):
        return spell_letters(tok.upper())
    return roman_hindi_to_devanagari(tok)


def hinglish_to_devanagari(text: str) -> str:
    """Convert any Hinglish/English/acronym text into natural Devanagari for Indic Parler-TTS (Rohit)."""
    s = clean_hinglish_text(text)
    s = s.replace("—", ", ").replace("->", " टू ").replace("&", " एंड ")
    # Currency prefixes before numbers (Rs. 1,180/- or ₹56,100)
    s = re.sub(r"(?:₹|\bRs\.?)\s*([\d,]+)(?:/-)?", lambda m: f"{m.group(1)} रुपये", s, flags=re.I)
    # Hyphenated phones & number ranges
    s = re.sub(r"\b(\d{3,4})-(\d{6,9})\b", lambda m: f"{m.group(1)} {m.group(2)}", s)
    s = re.sub(r"\b(\d+)\s*[-–]\s*(\d+)\b", lambda m: f"{int_to_hindi(int(m.group(1)))} से {int_to_hindi(int(m.group(2)))}", s)
    # Time like 16:00 or 6:00
    s = re.sub(r"\b(\d{1,2}):00\b", lambda m: int_to_hindi(int(m.group(1))), s)

    word_tokens = re.findall(r"[A-Za-z]+", s)
    sentence_all_caps = len(word_tokens) >= 3 and sum(1 for w in word_tokens if w.isupper()) >= len(word_tokens) * 0.75

    tokens = re.findall(r"[A-Za-z0-9]+(?:[@.,:/-][A-Za-z0-9]+)*\+?|\s+|[^\sA-Za-z0-9]+", s)
    out = []
    for tok in tokens:
        if tok.isspace() or not re.search(r"[A-Za-z0-9]", tok):
            out.append("।" if tok == "." else tok)
            continue
        out.append(convert_single_word(tok, sentence_all_caps))
    return " ".join("".join(out).split())
