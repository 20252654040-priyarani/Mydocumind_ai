import os
import streamlit as st
from google import genai
from docs import TYPES, MAX_MB, extract, chunk, search

st.set_page_config(page_title="DocuMind AI", page_icon="📄", layout="wide")
st.markdown("""<style>
.stApp{background:linear-gradient(160deg,#080d1c,#11162e)}
[data-testid="stSidebar"]{background:#0c1220}
.brand{font-size:2.4rem;font-weight:800;color:#7c9cff}
.hero{background:linear-gradient(120deg,#1b2456,#2f2c7e 55%,#4c1d95);border:1px solid #4a45a0;border-radius:24px;padding:2.5rem 2rem;margin-bottom:2rem}
.hero h1{color:#fff;font-size:2.4rem;line-height:1.2}
.hero p{color:#dbe0ff;font-size:1.1rem;line-height:1.7}
.stButton button{width:100%;min-height:3rem;border:0;border-radius:12px;color:#fff;background:linear-gradient(90deg,#2563eb,#7c3aed)}
</style>""", unsafe_allow_html=True)
ss = st.session_state
ss.setdefault("docs", {})
ss.setdefault("chat", [])

with st.sidebar:
    st.markdown('<div class="brand">📘 DocuMind</div>Your AI Knowledge Assistant', unsafe_allow_html=True)
    st.divider()
    st.subheader("⚙️ System Status")
    if os.getenv("GEMINI_API_KEY"):
        st.success("API key loaded")
    else:
        st.error("API key missing")
    st.divider()
    st.subheader("📂 Your Documents")
    total = st.empty()
    filter_box = st.empty()
    st.subheader("📤 Upload New Document")
    st.caption(f"One file at a time, up to {MAX_MB} MB. PDF (including scanned), Word, Excel, PowerPoint, TXT, MD, CSV and images.")
    f = st.file_uploader("Choose a file", type=TYPES)
    if st.button("🚀 Upload & Index File"):
        if not f:
            st.warning("Choose a file first.")
        else:
            try:
                with st.spinner(f"Reading {f.name}"):
                    ss.docs[f.name] = chunk(f.name, extract(f.name, f.getvalue()))
                st.success(f"Indexed {f.name}")
            except Exception as e:
                st.error(f"{f.name}: {e}")
    names = list(ss.docs)
    total.metric("Total Documents", len(names))
    pick = filter_box.selectbox("🔎 Filter answers by document", ["All Documents"] + names)
    chosen = names if pick == "All Documents" else [pick]
    st.divider()
    st.button("🗑️ Clear Chat
    st.rerun()
