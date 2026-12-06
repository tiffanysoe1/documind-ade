import streamlit as st

st.set_page_config(page_title="DocuMind Tiff ADE", page_icon="🧠", layout="wide")

st.title("🧠 DocuMind Tiff ADE")
st.caption("Agentic Document Environment")

with st.sidebar:
    st.header("Workspace")
    st.radio("Navigate", ["Overview", "Documents", "Agent activity", "Settings"], label_visibility="collapsed")

st.subheader("Workspace overview")
st.write("Upload a document to begin analysis. Reader, summarizer, key points, and fact-checking agents will work from its source text.")

left, right = st.columns(2)
with left:
    st.metric("Documents", "0")
with right:
    st.metric("Last workflow", "Not started")

st.info("The workspace is ready. Document processing and agent execution will be added in the next step.")
