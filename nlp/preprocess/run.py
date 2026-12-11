"""One call that runs the whole preprocessing stage (what the worker pipeline calls).

preprocess(raw_text) -> dict with:
    clean_text   cleaned AND PII-masked text (this is what gets stored / analysed)
    text_hash    de-dup key (computed on the cleaned text BEFORE masking)
    language     "en", "hi", "hi-Latn", "mr", "it", "und", ...
    lang_conf    0..1
    pii          {"EMAIL": 1, ...} counts of what was masked

CLI: python -m nlp.preprocess.run data/feedback_all.csv data/feedback_processed.csv
"""
import sys

from .cleaning import clean_text, text_hash
from .language import detect_language
from .pii import mask_pii


def preprocess(raw_text, use_ner=False) -> dict:
    cleaned = clean_text(raw_text)
    if not cleaned:
        return {"clean_text": "", "text_hash": None, "language": "und", "lang_conf": 0.0, "pii": {}}
    h = text_hash(cleaned)
    lang, conf = detect_language(cleaned)
    masked, counts = mask_pii(cleaned, use_ner=use_ner)
    return {"clean_text": masked, "text_hash": h, "language": lang, "lang_conf": conf, "pii": counts}


def main():
    import pandas as pd
    src = sys.argv[1] if len(sys.argv) > 1 else "data/feedback_all.csv"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data/feedback_processed.csv"
    df = pd.read_csv(src)
    res = pd.DataFrame([preprocess(t) for t in df["text"]])
    out = pd.concat([df, res.drop(columns=["pii"])], axis=1)
    out["pii_found"] = res["pii"].map(lambda d: ",".join(f"{k}:{v}" for k, v in d.items()))
    before = len(out)
    out = out[out["clean_text"] != ""].drop_duplicates(subset="text_hash")
    out.to_csv(dst, index=False)
    print(f"{before} -> {len(out)} rows after cleaning and de-dup")
    print("\nLanguage by source:")
    print(pd.crosstab(out["source"], out["language"]))
    flagged = out[out["pii_found"] != ""]
    print(f"\nRows with PII masked: {len(flagged)}")
    print(flagged[["source", "pii_found"]].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
