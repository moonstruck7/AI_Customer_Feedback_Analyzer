"""Language detection (Day 3, extended Day 8 for short code-mixed text).

detect_language(text) -> (lang, confidence)

Codes: "en", "hi" (Devanagari Hindi), "mr" (Marathi, Devanagari),
       "hi-Latn" (romanised Hindi / Hinglish), "mr-Latn" (romanised Marathi),
       "und" (no letters, e.g. emoji only), otherwise an ISO 639-1 code from langdetect (e.g. "it").

Rules, in order:
 1. No letters                                   -> ("und", 0.0)
 2. Mostly Devanagari script                     -> "mr" if Marathi marker words, else "hi"
 3. ASCII text with romanised Marathi markers    -> "mr-Latn"
 4. ASCII text with several Hinglish markers     -> "hi-Latn"
 5. Short ASCII text (<= 6 words) with a strong Hinglish marker and no English stopword -> "hi-Latn"
 6. ASCII text with many English stopwords       -> "en"
 7. ASCII text of up to 6 words                  -> ("en", 0.5)  [too short for langdetect to be reliable]
 8. Otherwise langdetect (seeded, so results are repeatable)

Rules 3 and 5 were added on Day 8: a hold-out Marathi review written in Latin letters
("mast ahye") used to be treated as English and never reached the LLM fallback.
The marker lists are small and hand-made, so recall for slang and SMS spelling is limited.

Dependency: pip install langdetect  (pure Python)
"""
import re

from langdetect import DetectorFactory, detect_langs
from langdetect.lang_detect_exception import LangDetectException

DetectorFactory.seed = 0

_DEVANAGARI = re.compile(r"[\u0900-\u097F]")
_LETTER = re.compile(r"[^\W\d_]")
_WORD = re.compile(r"[a-z]+")

_MARATHI = {"आहे", "नाही", "आणि", "मला", "तुम्ही", "होते", "आहेत", "खूप", "चांगले", "सेवा", "पण"}

# romanised Marathi (Latin letters)
_MARATHI_LATN = {"aahe", "ahe", "ahye", "aahet", "khup", "khoop", "chhan", "tumhi", "aamhi",
                 "majha", "majhya", "zakas", "bhari"}

_HINGLISH = {
    "bahut", "bohot", "bahot", "bht", "bhot", "bhut", "achcha", "accha", "acha", "achha", "nahi", "nhi",
    "hai", "hain", "kya", "kyu", "kyun", "bhai", "mera", "meri", "mere", "aapka", "aap", "apka",
    "tum", "bakwas", "kharab", "bekar", "ghatiya", "paisa", "paise", "wala", "wali", "karo", "karna",
    "kar", "kr", "krte", "bilkul", "sabse", "zyada", "jyada", "thoda", "lekin", "magar", "toh",
    "hota", "hoga", "raha", "rahi", "gaya", "gya", "gayi", "diya", "liya", "mujhe", "humko",
    "unka", "uska", "kuch", "sab", "khud", "jata", "lene", "mai", "hua", "hue",
    "ka", "ki", "ke", "aur", "yeh", "ye", "woh", "wo", "badhiya", "sahi", "mast",
}
# Words that are also common English words or too ambiguous alone are kept out ("to", "hi", "me", "mat", "is").

# Strong markers: one of these is enough to call a SHORT text Hinglish.
_STRONG = {"bahut", "bohot", "bahot", "bht", "bhot", "bhut", "achcha", "accha", "acha", "achha", "nahi",
           "nhi", "hai", "hain", "kya", "kyu", "kyun", "bakwas", "kharab", "bekar", "ghatiya", "badhiya",
           "mast", "aapka", "apka", "khud"}

_EN_STOP = {
    "the", "a", "an", "and", "is", "are", "was", "were", "it", "this", "that", "i", "my", "me",
    "you", "your", "to", "of", "in", "on", "for", "with", "not", "but", "have", "has", "had",
    "be", "so", "very", "we", "they", "he", "she", "at", "as", "if", "or", "can", "will", "do",
    "no", "all", "just", "from", "get", "got", "would", "there", "what", "when", "how",
}


def detect_language(text):
    if not isinstance(text, str):
        return "und", 0.0
    letters = _LETTER.findall(text)
    if not letters:
        return "und", 0.0

    dev = len(_DEVANAGARI.findall(text))
    if dev / len(letters) > 0.3:
        words = set(re.findall(r"[\u0900-\u097F]+", text))
        return ("mr", 0.8) if words & _MARATHI else ("hi", 0.8)

    ascii_only = all(ord(c) < 128 for c in letters)
    tokens = _WORD.findall(text.lower())

    if ascii_only and tokens:
        n = len(tokens)
        stop = sum(t in _EN_STOP for t in tokens)
        mr_hits = sum(t in _MARATHI_LATN for t in tokens)
        hits = sum(t in _HINGLISH for t in tokens)
        strong = sum(t in _STRONG for t in tokens)

        if mr_hits >= 1 and stop / n < 0.2:
            return "mr-Latn", 0.7
        if hits >= 2 and hits / n >= 0.2:
            return "hi-Latn", 0.7
        if strong >= 1 and stop == 0 and n <= 6:
            return "hi-Latn", 0.6
        if n >= 3 and stop / n >= 0.2:
            return "en", 0.9
        if n <= 6:
            # langdetect is unreliable on very short text ("superb service" -> Romanian 0.99,
            # "delivers, whenever u need" -> Dutch), so short ASCII text without Hinglish/Marathi
            # markers is treated as English at low confidence. Short non-English text in Latin
            # letters (e.g. Spanish) will therefore be missed; accepted for an India-focused tool.
            return "en", 0.5

    try:
        best = detect_langs(text)[0]
        return best.lang, round(best.prob, 3)
    except LangDetectException:
        return "und", 0.0


def is_english(text, min_conf=0.5):
    lang, conf = detect_language(text)
    return lang == "en" and conf >= min_conf
