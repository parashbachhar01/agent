"""A tiny tool-using agent that runs offline. Standard library only."""
import re
import sys

from guardrails import Guard, ask_human, deny
from ollama_model import ollama_model
from storage import load, save
from tools import run_tool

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


def run_agent(task, model=default_model, messages=None, guard=None):
    """Answer one task. Pass the same messages list again to keep history."""
    if messages is None:
        messages = []
    guard = guard or Guard()
    messages.append({"role": "user", "content": task})
    while True:
        stopped = guard.stop_reason()
        if stopped:
            messages.append({"role": "assistant", "content": [{"type": "text", "text": stopped}]})
            return stopped
        reply = model(messages)
        guard.record(reply.get("tokens", 0))
        messages.append({"role": "assistant", "content": reply["content"]})
        if reply["stop_reason"] != "tool_use":
            return "".join(b["text"] for b in reply["content"] if b["type"] == "text")
        results = []
        for block in reply["content"]:
            if block["type"] == "tool_use":
                output = guard.block_reason(block["name"], block["input"])
                if output is None:
                    output = run_tool(block["name"], block["input"])
                results.append({"type": "tool_result", "tool_use_id": block["id"], "content": output})
        messages.append({"role": "user", "content": results})


def recent(messages, turns=6):
    """Keep only the last few turns, starting at a user question."""
    starts = [i for i, m in enumerate(messages) if m["role"] == "user" and isinstance(m["content"], str)]
    return messages[starts[-turns]:] if len(starts) > turns else messages


def ask(task, approve=deny, guard=None, remember=True):
    """Answer a task, remembering the conversation between runs."""
    history = recent(load("history.json", [])) if remember else []
    answer = run_agent(task, messages=history, guard=guard or Guard(approve=approve))
    if remember:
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
            print("Agent:", ask(task, approve=ask_human))


if __name__ == "__main__":
    if sys.argv[1:]:
        print(ask(" ".join(sys.argv[1:]), approve=ask_human))
    else:
        chat()
