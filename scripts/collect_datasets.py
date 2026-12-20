"""Day 1 (Shreya): collect feedback datasets into one unified CSV.

Install:  pip install datasets pandas google-play-scraper
Run:      python collect_datasets.py
Output:   data/raw/*.csv  and  data/feedback_all.csv
Columns:  text, source, rating, created_at
"""
import os
import pandas as pd
from datasets import load_dataset

os.makedirs("data/raw", exist_ok=True)
N = 1500  # rows per source; raise later if needed
frames = []


def save(df, name):
    df = df[["text", "source", "rating", "created_at"]].dropna(subset=["text"])
    df.to_csv(f"data/raw/{name}.csv", index=False)
    frames.append(df)
    print(f"{name}: {len(df)} rows")


# 1) Yelp reviews (rating 1-5)
try:
    ds = load_dataset("Yelp/yelp_review_full", split=f"train[:{N}]")
    df = pd.DataFrame({"text": ds["text"], "rating": [x + 1 for x in ds["label"]]})
    df["source"], df["created_at"] = "yelp", None
    save(df, "yelp")
except Exception as e:
    print("Yelp failed:", e)

# 2) Amazon reviews (polarity only: 1 = negative, 5 = positive)
try:
    ds = load_dataset("fancyzhx/amazon_polarity", split=f"train[:{N}]")
    text = [f"{t}. {c}" for t, c in zip(ds["title"], ds["content"])]
    df = pd.DataFrame({"text": text, "rating": [5 if x == 1 else 1 for x in ds["label"]]})
    df["source"], df["created_at"] = "amazon", None
    save(df, "amazon")
except Exception as e:
    print("Amazon failed:", e)

# 3) Play Store reviews (real, with dates) - change app ids if needed
try:
    from google_play_scraper import reviews
    rows = []
    for app in ["in.swiggy.android", "com.application.zomato", "net.one97.paytm"]:
        res, _ = reviews(app, lang="en", country="in", count=500)
        rows += [{"text": r["content"], "rating": r["score"],
                  "created_at": r["at"].isoformat(), "source": "playstore"} for r in res]
    save(pd.DataFrame(rows), "playstore")
except Exception as e:
    print("Play Store failed:", e)

# 4) Support-ticket style text (no ratings)
try:
    ds = load_dataset("bitext/Bitext-customer-support-llm-chatbot-training-dataset",
                      split="train[:6000]")  # many near-duplicates, so take more
    df = pd.DataFrame({"text": ds["instruction"]}).drop_duplicates().head(N)
    df["source"], df["rating"], df["created_at"] = "ticket", None, None
    save(df, "tickets")
except Exception as e:
    print("Tickets failed:", e)

if frames:
    all_df = pd.concat(frames, ignore_index=True).drop_duplicates(subset="text")
    all_df.to_csv("data/feedback_all.csv", index=False)
    print("TOTAL:", len(all_df))
    print(all_df["source"].value_counts())