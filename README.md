# mini-agent

A small AI agent in plain Python that runs locally with `qwen2.5:3b` in Ollama.
No API key and no Python packages. Needs Python 3.9 or newer.

## Setup

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text   # for document search
```

## Run

```bash
python agent.py                      # chat mode
python agent.py "What is 25 * 4?"    # one question
python web.py                        # web page at http://localhost:8000
```

## Features

| Feature | Try |
|---|---|
| Calculator and clock | What is 15% of 2400? |
| Chat history, saved between runs | Now double that |
| Notes | Remember my exam is on Friday |
| To-do list | Add "buy milk" to my list |
| File reader | Summarize example.txt |
| Document search | What does my report say about costs? |
| Web page | `python web.py` |

Put your own `.txt`, `.md` or `.csv` files in `docs/`.
Your files and saved data are not committed to Git.

If Ollama is not reachable, simple rules handle arithmetic and the time only.

## Guardrails

| Guardrail | Default | Change with |
|---|---|---|
| Step limit (model calls per task) | 8 | `MAX_STEPS` |
| Allowed tools | all listed in `guardrails.py` | `ALLOWED_TOOLS=calculate,current_time` |
| Cost cap per task (checked before each model call) | $0.05 | `COST_CAP`, `PRICE_PER_1K` |
| Human approval | send and publish tools | `NEEDS_APPROVAL` in `guardrails.py` |

The price is pretend, because the local model is free. Sending and publishing only
write to `data/outbox.json`. On the web page, Approve and Reject buttons appear,
and there is a test button for each guardrail.

Demo of all four (no Ollama needed):

```bash
python demo.py
```

## Test

```bash
python -m unittest
```
