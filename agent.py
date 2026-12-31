"""A tiny tool-using agent that runs offline. Standard library only."""
import re
import sys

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


def run_agent(task, model=rule_model):
    messages = [{"role": "user", "content": task}]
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


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or input("Task: ")
    print(run_agent(task))
