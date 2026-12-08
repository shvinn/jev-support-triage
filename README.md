# Support triage with Jev

A support system for a fictional food delivery app. Jev reads each ticket and answers typed questions; plain Python
rules decide what happens.

## Setup

```bash
uv sync
ollama pull qwen3:4b-instruct   # only for hello_jev.py
```

Add your TypeSafe API key to `.env`:

```
TYPESAFE_API_KEY=your-key-here
```

## Run

```bash
uv run --env-file .env hello_jev.py
uv run --env-file .env simulate.py
uv run evaluate.py
uv run --env-file .env streamlit run app.py
```
