"""A tiny tool-using agent that runs offline. Standard library only."""
import re
import sys

from ollama_model import ollama_model
from storage import load, save
from tools import run_tool

MAX_STEPS = 8


def rule_model(messages):
    """Offline stand-in for an AI model: picks a tool using simple rules."""
    last = messages[-1]["content"]
    if isinstance(last, list):  # a tool has just returned
        return _say(last[0]["content"])

    math = re.search(r"\d[\d\s.+*/()-]*[+*/-][\d\s.+*/()-]*\d\)?", last)
    if math:
        return _use("calculate", {"expression": math.group().strip()})
    if re.search(r"\b(time|date)\b", last, re.IGNORECASE):
        return _use("current_time", {})
    return _say("I can do arithmetic (+ - * /) and tell the time.")


def _say(text):
    return {"stop_reason": "end_turn", "content": [{"type": "text", "text": text}]}


def _use(name, arguments):
    block = {"type": "tool_use", "id": "1", "name": name, "input": arguments}
    return {"stop_reason": "tool_use", "content": [block]}


def default_model(messages):
    """Use Ollama, or fall back to the simple rules if it fails."""
    try:
        return ollama_model(messages)
    except OSError as error:
        print(f"[Ollama unavailable: {error}. Using simple rules.]", file=sys.stderr)
        return rule_model(messages)


def run_agent(task, model=default_model, messages=None):
    """Answer one task. Pass the same messages list again to keep history."""
    if messages is None:
        messages = []
    messages.append({"role": "user", "content": task})
    for _ in range(MAX_STEPS):
        reply = model(messages)
        messages.append({"role": "assistant", "content": reply["content"]})
        if reply["stop_reason"] != "tool_use":
            return "".join(b["text"] for b in reply["content"] if b["type"] == "text")
        results = [
            {"type": "tool_result", "tool_use_id": b["id"], "content": run_tool(b["name"], b["input"])}
            for b in reply["content"]
            if b["type"] == "tool_use"
        ]
        messages.append({"role": "user", "content": results})
    return "Stopped: step limit reached."


def recent(messages, turns=6):
    """Keep only the last few turns, starting at a user question."""
    starts = [i for i, m in enumerate(messages) if m["role"] == "user" and isinstance(m["content"], str)]
    return messages[starts[-turns]:] if len(starts) > turns else messages


def ask(task):
    """Answer a task, remembering the conversation between runs."""
    history = recent(load("history.json", []))
    answer = run_agent(task, messages=history)
    save("history.json", history)
    return answer


def chat():
    print("Chat with your agent. Type 'reset' to forget the chat, 'exit' to quit.")
    while True:
        try:
            task = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if task.lower() in ("exit", "quit"):
            break
        if task.lower() == "reset":
            save("history.json", [])
            print("Chat history cleared. Notes and to-dos are kept.")
        elif task:
            print("Agent:", ask(task))


if __name__ == "__main__":
    if sys.argv[1:]:
        print(ask(" ".join(sys.argv[1:])))
    else:
        chat()
