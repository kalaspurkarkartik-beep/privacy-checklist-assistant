# Privacy checklist assistant (GAI-024)
Flags personal-data fields in mock forms and suggests data minimization. Fictional, standalone prototype; not legal advice.

## Run
    python -m venv .venv
    .venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python -m pytest -q
    python cli.py examples/1_valid_delivery.json
    streamlit run app.py

Optional local model: install Ollama, `ollama pull llama3.2`, then add `--engine ollama` or pick it in the UI.
The default `mock` engine is deterministic and rule-based (no AI model).
