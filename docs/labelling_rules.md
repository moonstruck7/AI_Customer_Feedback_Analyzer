# Labelling rules for sentiment evaluation sets

Label each row positive, neutral or negative from the TEXT ONLY. Do not look at star ratings or model predictions.

- Sentiment means how the customer feels about their experience, not whether a task succeeded.
- Positive: clearly happy, praises, recommends. Negative: complains, angry, disappointed, demands a refund.
- Neutral: factual, a question, or a plain request with no emotion.
- Plain support requests are neutral ("cancel my order", "how do I change my address").
- Problem reports with no emotion are also neutral ("I cannot add items to my order", "trouble editing my address").
  They are negative only if the customer shows dissatisfaction or anger.
- Mixed reviews are neutral unless one side clearly dominates.
- Sarcasm: label the real feeling ("great, another crash" is negative).
- Not a review (self-promotion, announcements, off-topic): neutral.
- Non-English text: label by meaning. Add the word non-English in a note column.
- If you cannot decide in 10 seconds, pick neutral and write ambiguous in a note column.

Convention history: the development and hold-out sets were labelled earlier under a different ticket rule
(failure statements such as "I cannot swap a product" were negative). The third set uses the rule above.
Report this difference when comparing results.
