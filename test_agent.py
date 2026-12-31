import unittest

from agent import run_agent
from tools import run_tool


class AgentTest(unittest.TestCase):
    def test_calculate(self):
        self.assertEqual(run_tool("calculate", {"expression": "6 * 7"}), "42")

    def test_rejects_code(self):
        self.assertTrue(run_tool("calculate", {"expression": "__import__('os')"}).startswith("Error"))

    def test_tool_loop(self):
        replies = iter([
            {"stop_reason": "tool_use", "content": [
                {"type": "tool_use", "id": "1", "name": "calculate", "input": {"expression": "2+2"}}]},
            {"stop_reason": "end_turn", "content": [{"type": "text", "text": "4"}]},
        ])
        self.assertEqual(run_agent("2+2?", model=lambda messages: next(replies)), "4")


if __name__ == "__main__":
    unittest.main()
