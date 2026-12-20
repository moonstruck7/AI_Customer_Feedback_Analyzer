# Sentiment pipeline results (NLP cascade)

Recorded 2026-12-20. Numbers are copied from the printed output of `scripts/score_gold.py`,
`scripts/score_gold_cascade.py` and `scripts/confidence_check.py`.

## Setup

- Local model: `cardiffnlp/twitter-roberta-base-sentiment-latest`, score S = P(pos) - P(neg),
  label positive if S >= 0.25, negative if S <= -0.25, otherwise neutral.
- Confidence = highest class probability (not calibrated).
- Cascade: item goes to the LLM if it is empty, language is not English, or confidence < 0.70.
- LLM fallback: Gemini free tier (model: gemini-helium), 10 texts per request,
  cached, daily cap 100 requests.
- Data: Yelp, Amazon, Play Store (live scrape) and synthetic support tickets (Bitext).

## Evaluation sets

| Set | File | Rows | Notes |
|---|---|---|---|
| Development | `data/gold_labels.csv` | 100 | Used to choose the 0.70 threshold and to write the LLM prompt, so results are optimistic |
| Hold-out | `data/holdout_labelled.csv` | 100 | Not used for any tuning. Labels drafted with AI assistance, then reviewed by a team member |

Labelling rules: label from the text only; mixed reviews are neutral unless one side clearly dominates;
plain support requests are neutral; statements that something failed ("cannot", "issue", "trouble") are negative.

## Headline result (hold-out set)

| | Accuracy | Macro-F1 |
|---|---|---|
| Local model only | 80.0% | 0.788 |
| Cascade (local + LLM) | 88.0% | not computed |

- 25 of 100 items were sent to the LLM (3 API requests).
- The LLM fixed 10 wrong answers and broke 2 correct ones.
- On the routed items only: local 56.0% -> cascade 88.0%.
- Rough uncertainty: 88/100 is about 80-93% at 95% confidence (small sample).

Hold-out accuracy by source:

| Source | Local only | Cascade |
|---|---|---|
| amazon | 0.88 | 0.92 |
| playstore | 0.80 | 0.96 |
| ticket | 0.68 | 0.80 |
| yelp | 0.84 | 0.84 |

Local-only confusion matrix (rows = our label, columns = model):

| | negative | neutral | positive |
|---|---|---|---|
| negative | 31 | 2 | 1 |
| neutral | 8 | 18 | 5 |
| positive | 0 | 4 | 31 |

## Development set (optimistic)

| | Accuracy | Macro-F1 |
|---|---|---|
| Local model only | 76.0% | 0.748 |
| Cascade | 92.0% | not computed |

- 31 of 100 items routed (4 requests); LLM fixed 16, broke 0.
- By source (local -> cascade): amazon 0.84 -> 1.00, playstore 0.88 -> 1.00, ticket 0.80 -> 0.96, yelp 0.52 -> 0.72.

Local-only confusion matrix (development set):

| | negative | neutral | positive |
|---|---|---|---|
| negative | 30 | 6 | 4 |
| neutral | 7 | 16 | 3 |
| positive | 2 | 2 | 30 |

## Why the threshold is 0.70 (development set, local model)

Accuracy by confidence bucket:

| Confidence | Rows | Accuracy |
|---|---|---|
| < 0.5 | 7 | 0% |
| 0.5 - 0.6 | 6 | 50% |
| 0.6 - 0.7 | 16 | 50% |
| 0.7 - 0.8 | 16 | 81% |
| 0.8 - 0.9 | 24 | 92% |
| >= 0.9 | 31 | 97% |

Routing cost and benefit (with the non-English rule on):

| Threshold | Rows sent to LLM | Errors sent (of 24) | Accuracy of rows kept local |
|---|---|---|---|
| 0.60 | 19% | 13 (54%) | 86.4% |
| 0.70 | 31% | 20 (83%) | 94.2% |
| 0.80 | 45% | 21 (88%) | 94.5% |

## Remaining errors (hold-out, after cascade)

- Ticket labelling convention (152, 164): the LLM broke two correct answers because the prompt treats
  plain support requests as neutral while our labels treat failure statements as negative.
- Confident local errors on neutral tickets (153, 166, 172): never routed because confidence was above 0.70.
  Ticket sentiment needs urgency rules rather than raw sentiment.
- Yelp rows labelled neutral but scored positive (178, 189, 198, 200): ambiguous or non-review text.
- Amazon 122 (mixed review) and 123 (ironic title).
- Play Store 148 (Marathi in Latin letters): language detector treated it as English, so it was not routed.

## Limitations

- Evaluation sets are small (100 rows each); mixed-opinion labels are subjective.
- LLM confidence is self-reported and not calibrated.
- Sentiment on support tickets reflects wording, not customer emotion.
- Short code-mixed text (Hinglish, Marathi in Latin letters) is detected poorly.
- Free-tier LLM prompts may be used by the provider; only masked text is sent.
- Do not change the prompt, threshold or rules and re-quote the hold-out number; use a fresh third set.
