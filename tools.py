"""Tools the agent can call. Add new ones here."""
import ast
import operator
from datetime import datetime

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
    raise ValueError("only numbers and + - * / are allowed")


def calculate(expression):
    return str(_evaluate(ast.parse(expression, mode="eval").body))


def current_time():
    return datetime.now().isoformat(timespec="seconds")


FUNCTIONS = {"calculate": calculate, "current_time": current_time}

def run_tool(name, arguments):
    try:
        return FUNCTIONS[name](**arguments)
    except Exception as error:
        return f"Error: {error}"
