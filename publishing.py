"""Send and publish tools. They only write to data/outbox.json (no real sending)."""
from storage import load, save


def _add(item):
    outbox = load("outbox.json", [])
    outbox.append(item)
    save("outbox.json", outbox)


def publish_post(text):
    _add({"type": "post", "text": text})
    return "Published to the local outbox."


def send_message(to, text):
    _add({"type": "message", "to": to, "text": text})
    return f"Message to {to} saved in the local outbox."
