"""A short demo of each guardrail. A scripted model makes the results repeatable."""
import tempfile
from pathlib import Path

import storage
from agent import run_agent
from guardrails import Guard, ask_human


def wants(name, arguments, tokens=100):
    """A fake model that asks for the same tool, then reports the result."""
    def model(messages):
        last = messages[-1]["content"]
        if isinstance(last, list):
            return {"stop_reason": "end_turn", "tokens": tokens,
                    "content": [{"type": "text", "text": last[0]["content"]}]}
        return {"stop_reason": "tool_use", "tokens": tokens,
                "content": [{"type": "tool_use", "id": "1", "name": name, "input": arguments}]}
    return model


def never_stops(tokens):
    def model(messages):
        print("  model call: asks for the time again")
        return {"stop_reason": "tool_use", "tokens": tokens,
                "content": [{"type": "tool_use", "id": "1", "name": "current_time", "input": {}}]}
    return model


def show(title, model, guard):
    print(f"\n=== {title} ===")
    print("Result:", run_agent("demo task", model=model, guard=guard))


def main():
    show("1. Step limit (3 steps)", never_stops(100), Guard(max_steps=3))
    show("2. Allowed tools (only calculate)",
         wants("save_note", {"text": "hello"}), Guard(allowed=["calculate"]))
    show("3. Cost cap ($0.01, each call costs $0.004)",
         never_stops(2000), Guard(cost_cap=0.01, price_per_1k=0.002))
    show("4. Human approval (try n, then run again and try y)",
         wants("publish_post", {"text": "Hello from mini-agent!"}), Guard(approve=ask_human))


if __name__ == "__main__":
    # Use a temporary folder so the demo never touches your real data.
    with tempfile.TemporaryDirectory() as folder:
        storage.DATA = Path(folder)
        main()
