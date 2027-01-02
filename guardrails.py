"""Limits that the code enforces, whatever the model asks for."""
import json
import os

ALL_TOOLS = (
    "calculate,current_time,save_note,search_notes,add_todo,list_todos,"
    "complete_todo,list_files,read_file,search_documents,publish_post,send_message"
)
NEEDS_APPROVAL = {"publish_post", "send_message"}


def deny(name, arguments):
    """Used when no human is available to ask."""
    return False


def ask_human(name, arguments):
    print(f"\nAPPROVAL NEEDED: {name}")
    print(json.dumps(arguments, indent=2, ensure_ascii=False))
    try:
        return input("Allow this? [y/N]: ").strip().lower() == "y"
    except (EOFError, KeyboardInterrupt):
        return False


class Guard:
    """Create one Guard for each task."""

    def __init__(self, max_steps=None, allowed=None, cost_cap=None, price_per_1k=None, approve=deny):
        def setting(value, name, default):
            return os.getenv(name, default) if value is None else value

        self.max_steps = int(setting(max_steps, "MAX_STEPS", "8"))
        self.cost_cap = float(setting(cost_cap, "COST_CAP", "0.05"))
        # The local model is free. This pretend price shows how a paid one is capped.
        self.price_per_1k = float(setting(price_per_1k, "PRICE_PER_1K", "0.002"))
        if allowed is None:
            allowed = os.getenv("ALLOWED_TOOLS", ALL_TOOLS).split(",")
        self.allowed = {name.strip() for name in allowed}
        self.approve = approve
        self.steps = 0
        self.spent = 0.0
        self.events = []  # blocked tool calls, shown on the web page

    def stop_reason(self):
        """Checked before every model call."""
        if self.steps >= self.max_steps:
            return f"Stopped: step limit of {self.max_steps} reached."
        if self.spent >= self.cost_cap:
            return f"Stopped: cost cap of ${self.cost_cap:.4f} reached (spent ${self.spent:.4f})."
        return None

    def record(self, tokens):
        self.steps += 1
        self.spent += tokens / 1000 * self.price_per_1k

    def block_reason(self, name, arguments):
        """Checked before every tool call. None means the tool may run."""
        reason = None
        if name not in self.allowed:
            reason = f"Blocked: {name} is not an allowed tool."
        elif name in NEEDS_APPROVAL and not self.approve(name, arguments):
            reason = f"Blocked: the human did not approve {name}. Nothing was sent or published."
        if reason:
            self.events.append(reason)
        return reason
