import io
import json
import unittest
from unittest import mock

from agent import run_agent
from ollama_model import ollama_model


def reply(message):
    return io.BytesIO(json.dumps({"message": message}).encode())


class OllamaTest(unittest.TestCase):
    def test_tool_call_and_history(self):
        call = {"function": {"name": "calculate", "arguments": {"expression": "6 * 7"}}}
        replies = [
            reply({"content": "", "tool_calls": [call]}),
            reply({"content": "42"}),
            reply({"content": "84"}),
        ]
        history = []
        with mock.patch("urllib.request.urlopen", side_effect=replies) as urlopen:
            self.assertEqual(run_agent("6 times 7?", ollama_model, history), "42")
            self.assertEqual(run_agent("Double that", ollama_model, history), "84")
        sent = json.loads(urlopen.call_args.args[0].data)["messages"]
        self.assertIn({"role": "tool", "tool_name": "calculate", "content": "42"}, sent)
        self.assertEqual(sent[-1]["content"], "Double that")

    def test_fallback_when_ollama_is_down(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("refused")):
            with mock.patch("sys.stderr", new_callable=io.StringIO):
                self.assertEqual(run_agent("what is 2 + 3"), "5")


if __name__ == "__main__":
    unittest.main()
