import streamlit as st
from goai.db import init_db, seed_demo, metrics
from goai.ui import dashboard, image_ai, audio_ai, video_ai, text_llm, annotation_studio, quality_control, review_center, analytics

st.set_page_config(page_title="GO-AI Operations Workbench", page_icon="GO", layout="wide", initial_sidebar_state="expanded")
init_db()
seed_demo()
st.markdown("""<style>
:root{--navy:#10243a;--teal:#0e9384}
[data-testid="stSidebar"]{background:#10243a}
[data-testid="stSidebar"] *{color:#eef5fa!important}
.block-container{padding-top:1.6rem;max-width:1500px}
h1,h2,h3{color:#142c43}
div[data-testid="stMetric"]{background:#f4f7f9;border:1px solid #e4ebef;padding:14px;border-radius:12px}
.stButton>button{border-radius:8px;border:1px solid #0e9384}
.small-muted{color:#687b89;font-size:.88rem}
</style>""", unsafe_allow_html=True)
with st.sidebar:
    st.markdown("## GO-AI")
    st.caption("OPERATIONS WORKBENCH")
    page = st.radio("WORKSPACE", ["Dashboard","Image AI","Audio AI","Video AI","Text & LLM","Annotation Studio","Quality Control","Review Center","Analytics & Reports"], label_visibility="collapsed")
    st.divider()
    m=metrics()
    st.metric("Open review items", m["pending"])
    st.caption("Human verification is required before production acceptance.")
    st.markdown("---")
    st.caption("Local-first · SQLite · Open-source models")
if page=="Dashboard": dashboard()
elif page=="Image AI": image_ai()
elif page=="Audio AI": audio_ai()
elif page=="Video AI": video_ai()
elif page=="Text & LLM": text_llm()
elif page=="Annotation Studio": annotation_studio()
elif page=="Quality Control": quality_control()
elif page=="Review Center": review_center()
else: analytics()
