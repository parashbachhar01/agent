"""Notes and to-do tools."""
from storage import load, save


def save_note(text):
    notes = load("notes.json", [])
    notes.append(text)
    save("notes.json", notes)
    return "Note saved."


def search_notes(query=""):
    words = query.lower().split()
    notes = load("notes.json", [])
    # Any matching word counts; with no match, return everything.
    found = [n for n in notes if any(w in n.lower() for w in words)] or notes
    return "\n".join(found[-20:]) or "No notes yet."


def add_todo(task):
    todos = load("todos.json", [])
    todos.append({"task": task, "done": False})
    save("todos.json", todos)
    return f"Added to-do {len(todos)}: {task}"


def list_todos():
    todos = load("todos.json", [])
    lines = [f"{i}. [{'x' if t['done'] else ' '}] {t['task']}" for i, t in enumerate(todos, 1)]
    return "\n".join(lines) or "The to-do list is empty."


def complete_todo(number):
    todos = load("todos.json", [])
    index = int(number) - 1
    if not 0 <= index < len(todos):
        return f"There is no to-do number {number}."
    todos[index]["done"] = True
    save("todos.json", todos)
    return f"Completed: {todos[index]['task']}"
