# User Acceptance Testing (UAT) Checklist

- [ ] Ingestion endpoints (`/ingest`, webhook, survey, CSV upload) accept and persist valid feedback
- [ ] Preprocessing cleans HTML/URLs, detects language, masks PII, and deduplicates hashes
- [ ] Sentiment model + cascade fallback (< 0.60 confidence) produces expected scores
- [ ] Theme clustering and cosine-similarity assignment populate Themes view
- [ ] Urgency keywords and 28-day z-score anomaly detection trigger alerts and notifications
- [ ] Streamlit dashboard pages (1–7) load and filter data correctly
- [ ] Authentication and RBAC enforce role permissions
