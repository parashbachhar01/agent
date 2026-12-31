# mini-agent

A small tool-using agent in plain Python. It runs offline: no API, key or dependencies. Simple rules stand in for the AI model.

## Run

```bash
python agent.py "What is 1234 * 5678?"
```

## Test

```bash
python -m unittest
```

## Roadmap

- [ ] Chat mode that keeps history
- [ ] File reading tool, limited to one folder
- [ ] Unit conversion tool
- [ ] Save memory between runs
- [ ] Log each tool call
- [ ] Plug in a local AI model
