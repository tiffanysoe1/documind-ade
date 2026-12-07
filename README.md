# DocuMind ADE

A local agentic environment for document extraction and analysis, built with Python and Streamlit.

## Current status

The project includes PDF, DOCX, and TXT extraction; text chunking; shared Pydantic models; and deterministic Reader, Summarizer, Key Points, and Fact-Checking agents. Each agent runs locally without an external LLM service. The Streamlit dashboard is currently a shell and is not yet connected to the agent workflow.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

Copy `.env.example` to `.env` and add an OpenAI API key if using future AI-backed workflows. The current agents do not require an API key.

## Tests

```bash
python -m pytest -q
```
