# DocuMind ADE

A local agentic environment for document extraction and analysis, built with Python and Streamlit.

## Current status

The project includes PDF, DOCX, and TXT extraction; text chunking; shared Pydantic models; and deterministic Reader, Summarizer, Key Points, and Fact-Checking agents. The Agent Orchestrator runs these agents as one local document-analysis workflow without external LLM services. Reusable dashboard processing helpers now accept PDF, DOCX, and TXT uploads, run the Stage 7 orchestrator, and export analysis reports as JSON or readable TXT. The Streamlit dashboard now provides upload, analysis results, and JSON/TXT report downloads using these helpers.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

The current document processing and analysis workflow runs locally and does not require an API key. Fact-check statuses are based on wording overlap with the source; an unsupported status means matching evidence was not found, not that the claim is false. The OpenAI dependency is reserved for possible future AI-backed workflows.

## Tests

```bash
python -m pytest -q
```
