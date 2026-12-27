import datetime as dt, json
from pathlib import Path
import pandas as pd
import streamlit as st
import rag

st.set_page_config("RuleShift", layout="wide")
st.title("RuleShift")
st.caption("Know what changed. Know what applies now. Demo data is synthetic.")
ask, timeline, library, review, evals = st.tabs(["Ask", "Timeline", "Documents", "Rule review", "Evaluation"])

with library:
    if st.button("Load the 10 demo circulars"):
        bar = st.progress(0.0)
        files = sorted(Path("sample_data").glob("*.md"))
        for i, f in enumerate(files):
            rag.ingest(f.name, f.read_bytes(), approved=True)
            bar.progress((i + 1) / len(files))
        st.success("Loaded. Check the extracted rules under Rule review.")
    up = st.file_uploader("Add a circular", type=["pdf", "docx", "txt", "md"])
    if up and st.button("Process file"):
        try:
            doc, n = rag.ingest(up.name, up.getvalue())
            st.success(f"{doc}: {n} rules extracted. Approve replacements under Rule review.")
        except Exception as e:
            st.error(str(e))
    st.write(sorted({m["doc"] for m in rag.col.get()["metadatas"]}))

with ask:
    q = st.text_input("What rule are you looking for?", "What is the minimum CGPA for CSE placement drives?")
    a, b, c = st.columns(3)
    as_of = a.date_input("As of", dt.date(2026, 3, 1)).isoformat()
    aud = b.selectbox("Audience", ["ug", "cse", "mtech"])
    both = c.checkbox("Compare with plain RAG", True)
    if st.button("Get answer", type="primary"):
        cols = st.columns(2 if both else 1)
        runs = [("RuleShift", lambda: rag.ruleshift(q, as_of, aud))]
        if both:
            runs.append(("Plain RAG", lambda: rag.plain(q, as_of)))
        for col, (name, fn) in zip(cols, runs):
            with col:
                st.subheader(name)
                try:
                    r = fn()
                except Exception as e:
                    st.error(str(e)); continue
                {"current": st.success, "conflict": st.warning}.get(r["status"], st.info)(r["answer"])
                st.write("Sources:", ", ".join(r["sources"]) or "none")
                with st.expander("Evidence"):
                    st.json(r.get("trace", r["evidence"]))

with timeline:
    rs = rag.rules()
    if rs:
        t = st.selectbox("Topic", sorted({r["topic"] for r in rs}))
        st.dataframe(pd.DataFrame([r for r in rs if r["topic"] == t]).sort_values("effective")
                     [["effective", "value", "scope", "doc", "supersedes", "excerpt"]], hide_index=True)
    else:
        st.info("Load documents first.")

with review:
    rs = rag.rules()
    if rs:
        st.write("A replacement counts only when 'approved' is ticked.")
        df = st.data_editor(pd.DataFrame(rs), disabled=[k for k in rs[0] if k != "approved"], hide_index=True)
        if st.button("Save review"):
            for r, ok in zip(rs, df["approved"]):
                r["approved"] = bool(ok)
            rag.save(rs); st.success("Saved.")

with evals:
    if st.button("Run 20 tests in both modes"):
        rows, bar = [], st.progress(0.0)
        cases = json.loads(Path("tests/cases.json").read_text())
        for i, (q, status, src, words) in enumerate(cases):
            for mode, fn in (("Plain RAG", rag.plain), ("RuleShift", rag.ruleshift)):
                try:
                    r = fn(q, "2026-03-01")
                except Exception as e:
                    r = {"answer": f"ERROR {e}", "status": "error", "sources": []}
                text = r["answer"].lower()
                ok = (status is None or r["status"] == status) and all(w.lower() in text for w in words)
                rows.append({"n": i + 1, "mode": mode, "correct": ok, "cited": set(src) <= set(r["sources"]),
                             "question": q, "answer": r["answer"], "status": r["status"]})
            bar.progress((i + 1) / len(cases))
        st.session_state.results = pd.DataFrame(rows)
    if "results" in st.session_state:
        df = st.session_state.results
        score = df.groupby("mode")[["correct", "cited"]].mean() * 100
        st.bar_chart(score, stack=False); st.dataframe(score); st.dataframe(df, hide_index=True)
        st.download_button("Download CSV", df.to_csv(index=False), "evaluation.csv")
