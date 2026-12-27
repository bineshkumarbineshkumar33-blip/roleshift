# RuleShift
Temporal RAG: ChromaDB retrieval, Gemini extraction and wording, a deterministic engine for what applies.

## Tools
Python 3.11 or 3.12, VS Code, Git, a Gemini API key from Google AI Studio, GitHub and Streamlit Community Cloud.

## Run
    python -m venv .venv
    .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env        # Mac/Linux: cp; then add your key
    python tests/test_engine.py
    streamlit run app.py

## Check the output
1. Documents tab: load the demo circulars. Expect 10 IDs.
2. Rule review: confirm topics match across versions (both attendance circulars must share a topic name).
3. Ask: the default CSE question should show a conflict between 7.0 and 7.5.
4. Ask "minimum attendance" as of 2025-10-01 (75%) and 2026-03-01 (80%).
5. Ask about parking: "Not found in these documents."
6. Evaluation: run the tests, read the failures, download the CSV.
Scoring is keyword-based, so read each failed (and passed) answer before quoting a score.

## Deploy (public URL)
Push to GitHub (never .env). On share.streamlit.io choose the repo and app.py, and add
GEMINI_API_KEY = "..." under Secrets. Storage can reset on restart: reload the demo circulars.
The app has no login, so anyone with the link can upload and use your API quota.

## Limits
No React or FastAPI, PostgreSQL, Chroma Cloud, audit trail, delete button or dashboard.
No effective_to, section or page tracking. Scopes are only all, ug, cse, mtech.
