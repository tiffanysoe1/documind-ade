"""Streamlit interface for the local DocuMind document workflow."""

from hashlib import sha256
from pathlib import Path

import streamlit as st

from documind.dashboard import export_json, export_txt, process_upload


st.set_page_config(page_title="DocuMind ADE", page_icon="🧠", layout="wide")
st.title("🧠 DocuMind ADE")
st.caption("Local, deterministic document analysis")
st.write(
    "Upload a PDF, DOCX, or TXT document to extract its text and run the Reader, "
    "Summarizer, Key Points, and Fact-Checking agents. Processing runs locally and "
    "does not require an API key."
)

uploaded_file = st.file_uploader(
    "Choose a document",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=False,
    help="Supported formats: PDF, DOCX, and UTF-8 TXT.",
)

uploaded_content = None
upload_identity = None
if uploaded_file is not None:
    uploaded_content = uploaded_file.getvalue()
    upload_identity = (uploaded_file.name, sha256(uploaded_content).hexdigest())
    st.caption(f"Selected: {uploaded_file.name} ({uploaded_file.size:,} bytes)")

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "analysis_upload_identity" not in st.session_state:
    st.session_state.analysis_upload_identity = None

if st.button("Analyze Document", type="primary", disabled=uploaded_file is None):
    st.session_state.analysis_result = None
    st.session_state.analysis_upload_identity = None
    try:
        with st.spinner("Extracting and analyzing your document locally..."):
            result = process_upload(uploaded_file.name, uploaded_content)
        st.session_state.analysis_result = result
        st.session_state.analysis_upload_identity = upload_identity
    except ValueError as exc:
        st.error(str(exc))
    except Exception as exc:
        st.error(f"Document processing failed: {exc}")

result = st.session_state.analysis_result
if (
    result is not None
    and uploaded_file is not None
    and st.session_state.analysis_upload_identity == upload_identity
):
    reader = result.reader_output

    st.divider()
    st.header(f"Analysis: {reader.filename}")

    st.subheader("Overview")
    st.write(reader.overview)

    with st.expander("Detected sections", expanded=True):
        if reader.sections:
            for section in reader.sections:
                st.markdown(f"- {section}")
        else:
            st.write("No section headings were detected.")

    st.subheader("Summary")
    st.write(result.summary.summary)

    st.subheader("Key points")
    if result.key_points:
        for point in result.key_points:
            st.markdown(f"- {point}")
    else:
        st.write("No key points were identified.")

    st.subheader("Fact checks")
    st.caption("These checks compare wording with the source text. ‘Unsupported’ means no matching evidence was found; it does not prove a claim is false.")
    if result.fact_checks:
        for index, check in enumerate(result.fact_checks, start=1):
            with st.container(border=True):
                st.markdown(f"**{index}. {check.claim}**")
                status_labels = {
                    "supported": "Supported",
                    "unsupported": "Unsupported",
                    "uncertain": "Uncertain",
                }
                st.write(f"Status: {status_labels.get(check.status, check.status.title())}")
                if check.evidence:
                    st.caption("Evidence")
                    for evidence in check.evidence:
                        st.markdown(f"- {evidence}")
                else:
                    st.caption("No matching source evidence was found.")
    else:
        st.write("No fact checks were produced.")

    st.subheader("Download reports")
    base_name = Path(reader.filename).stem or "document-analysis"
    json_report = export_json(result)
    txt_report = export_txt(result)
    json_column, txt_column = st.columns(2)
    with json_column:
        st.download_button(
            "Download JSON report",
            data=json_report,
            file_name=f"{base_name}-analysis.json",
            mime="application/json",
        )
    with txt_column:
        st.download_button(
            "Download TXT report",
            data=txt_report,
            file_name=f"{base_name}-analysis.txt",
            mime="text/plain",
        )
