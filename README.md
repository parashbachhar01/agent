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

## Test

```bash
python -m unittest
```
