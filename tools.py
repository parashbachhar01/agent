"""Tools the agent can call. Add new ones here."""
import ast
import operator
from datetime import datetime

from documents import list_files, read_file, search_documents
from notes import add_todo, complete_todo, list_todos, save_note, search_notes
from publishing import publish_post, send_message


def _tool(tool_name, description, /, **properties):
    required = [key for key in properties if not (tool_name == "search_notes" and key == "query")]
    schema = {"type": "object", "properties": {k: {"type": v} for k, v in properties.items()}}
    schema["required"] = required
    return {"name": tool_name, "description": description, "parameters": schema}


TOOLS = [
    _tool("calculate", "Arithmetic with + - * /. For 15% of 80, send 0.15 * 80.", expression="string"),
    _tool("current_time", "Get the current local date and time."),
    _tool("save_note", "Remember a fact the user asks you to remember.", text="string"),
    _tool("search_notes", "Look up what the user asked you to remember.", query="string"),
    _tool("add_todo", "Add a task to the to-do list.", task="string"),
    _tool("list_todos", "Show the to-do list with numbers."),
    _tool("complete_todo", "Mark a to-do as done.", number="integer"),
    _tool("list_files", "List the user's documents."),
    _tool("read_file", "Read one document, for example to summarize it.", name="string"),
    _tool("search_documents", "Find passages in the documents that answer a question.", query="string"),
    _tool("publish_post", "Publish a post. A human must approve it.", text="string"),
    _tool("send_message", "Send a message to someone. A human must approve it.", to="string", text="string"),
]

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def _evaluate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_evaluate(node.operand)
    raise ValueError("only numbers and + - * / are allowed")


def calculate(expression):
    return str(_evaluate(ast.parse(expression, mode="eval").body))


def current_time():
    return datetime.now().isoformat(timespec="seconds")


FUNCTIONS = {
    f.__name__: f
    for f in (
        calculate, current_time, save_note, search_notes, add_todo,
        list_todos, complete_todo, list_files, read_file, search_documents, publish_post, send_message,
    )
}

def run_tool(name, arguments):
    try:
        return FUNCTIONS[name](**arguments)
    except Exception as error:
        return f"Error: {error}"
