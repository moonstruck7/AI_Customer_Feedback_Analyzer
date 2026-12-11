"""Day 3 - language detection.

detect_language(text) -> (lang, confidence)

Codes: "en", "hi" (Devanagari Hindi), "mr" (Marathi, Devanagari),
       "hi-Latn" (romanised Hindi / Hinglish), "und" (no letters, e.g. emoji only),
       otherwise an ISO 639-1 code from langdetect (e.g. "it").

Rules, in order:
 1. No letters                       -> ("und", 0.0)
 2. Mostly Devanagari script         -> "mr" if Marathi marker words, else "hi"
 3. Latin text with Hinglish markers -> "hi-Latn"
 4. ASCII text with many English stopwords -> "en"
 5. ASCII text under 3 words ("superb", "good app") -> ("en", 0.5)  [too short to detect]
 6. Otherwise langdetect (seeded, so results are repeatable)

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

_HINGLISH = {
    "bahut", "bohot", "bahot", "achcha", "accha", "acha", "achha", "nahi", "nhi", "hai", "hain",
    "kya", "kyu", "kyun", "bhai", "mera", "meri", "mere", "aapka", "aap", "apka", "ap", "tum",
    "bakwas", "kharab", "bekar", "ghatiya", "paisa", "paise", "wala", "wali", "karo", "karna",
    "kar", "kr", "krte", "bilkul", "sabse", "zyada", "jyada", "thoda", "lekin", "magar", "toh",
    "hota", "hoga", "raha", "rahi", "gaya", "gya", "gayi", "diya", "liya", "mujhe", "humko",
    "unka", "uska", "kuch", "sab", "khud", "jata", "lene", "mai", "hua", "hue", "se", "ko",
    "ka", "ki", "ke", "aur", "or", "yeh", "ye", "woh", "wo", "bahot", "badhiya", "sahi",
}
# words that are also common English words are excluded above ("to", "hi", "me", "mat", "is")
_HINGLISH -= {"or", "se", "ko", "ap"}  # too ambiguous alone; kept out of the marker set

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
        hits = sum(t in _HINGLISH for t in tokens)
        if hits >= 2 and hits / len(tokens) >= 0.2:
            return "hi-Latn", 0.7
        stop = sum(t in _EN_STOP for t in tokens)
        if len(tokens) >= 3 and stop / len(tokens) >= 0.2:
            return "en", 0.9
        if len(tokens) < 3:
            return "en", 0.5

    try:
        best = detect_langs(text)[0]
        return best.lang, round(best.prob, 3)
    except LangDetectException:
        return "und", 0.0


def is_english(text, min_conf=0.5):
    lang, conf = detect_language(text)
    return lang == "en" and conf >= min_conf
