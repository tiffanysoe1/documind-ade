# DocuMind Tiff ADE

A local agentic document analysis environment built with Python and Streamlit.

## Current status

The initial project structure and dashboard shell are in place. Document extraction, agent workflows, and tests will be added incrementally.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

Copy `.env.example` to `.env` and add an OpenAI API key before running AI-backed workflows.
