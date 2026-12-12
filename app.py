from html import escape
from pathlib import Path
import streamlit as st
from core import analyse

st.set_page_config(page_title="Privacy checklist assistant", page_icon="🛡️", layout="wide")
st.markdown("""<style>
.hero{background:linear-gradient(120deg,#14233f,#1d4e89 60%,#2a9d8f);color:#fff;padding:22px 28px;border-radius:16px;margin-bottom:14px}
.hero h1{color:#fff;margin:0;padding:0;font-size:2rem}.hero p{margin:6px 0 0;opacity:.9}
.card{background:#fff;color:#1f2937;border:1px solid #e5e7eb;border-left:6px solid var(--c);border-radius:12px;padding:12px 16px;margin-bottom:10px}
.badge{float:right;background:var(--c);color:#fff;border-radius:20px;padding:2px 12px;font-size:.8rem;font-weight:600}
.card small{color:#6b7280}
</style>
<div class="hero"><h1>🛡️ Privacy checklist assistant</h1>
<p>Find personal data in mock forms and collect only what you need.</p></div>""", unsafe_allow_html=True)
st.caption("Prototype for mock forms only. Not legal advice. Do not paste real personal data.")

COLORS = {"keep": "#15803d", "make_optional": "#1d4ed8", "generalize": "#b45309",
          "remove": "#b91c1c", "review": "#6d28d9"}
examples = {p.stem[2:].replace("_", " ").title(): p
            for p in sorted(Path(__file__).parent.glob("examples/*.json"))}

left, right = st.columns([2, 3], gap="large")
with left:
    st.subheader("📝 Mock form")
    choice = st.selectbox("Example", list(examples))
    text = st.text_area("Form (JSON)", examples[choice].read_text(encoding="utf-8"), height=220, key=choice)
    engine = st.radio("Engine", ["mock", "ollama"], horizontal=True)
    model = st.text_input("Ollama model", "llama3.2") if engine == "ollama" else "llama3.2"
    clicked = st.button("🔍 Analyse", type="primary", use_container_width=True)

with right:
    st.subheader("📊 Results")
    if not clicked:
        st.info("Choose an example and click Analyse.")
    else:
        r = analyse(text, engine, model)
        if r.status == "error":
            st.error(" ".join(r.errors))
        else:
            (st.success if r.status == "ok" else st.warning)(
                f"Status: {r.status} · engine: {r.engine} · prompt: {r.prompt_version}")
            for w in r.warnings:
                st.warning(w)
            a, b, c = st.columns(3)
            a.metric("Fields", len(r.fields))
            b.metric("Personal data", sum(f.is_personal == "yes" for f in r.fields))
            c.metric("Need action", sum(f.action != "keep" for f in r.fields))
            for f in r.fields:
                st.markdown(
                    f'<div class="card" style="--c:{COLORS[f.action]}">'
                    f'<span class="badge">{f.action.replace("_", " ").upper()}</span>'
                    f'<b>{escape(f.name)}</b><br>{escape(f.reason)}<br>'
                    f'<small>Personal: {f.is_personal} · {escape(f.category)} · confidence: {f.confidence}</small></div>',
                    unsafe_allow_html=True)
        with st.expander("Output JSON"):
            st.code(r.model_dump_json(indent=2), language="json")
