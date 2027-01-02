import tempfile
import unittest
from pathlib import Path
from unittest import mock

import storage
from agent import run_agent
from demo import never_stops, wants
from guardrails import Guard


class GuardrailTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patch = mock.patch.object(storage, "DATA", Path(folder.name))
        patch.start()
        self.addCleanup(patch.stop)
        quiet = mock.patch("builtins.print")
        quiet.start()
        self.addCleanup(quiet.stop)

    def run_with(self, model, **settings):
        return run_agent("task", model=model, guard=Guard(**settings))

    def test_step_limit(self):
        guard = Guard(max_steps=3)
        self.assertIn("step limit", run_agent("task", model=never_stops(0), guard=guard))
        self.assertEqual(guard.steps, 3)

    def test_allowed_tools(self):
        result = self.run_with(wants("save_note", {"text": "x"}), allowed=["calculate"])
        self.assertIn("not an allowed tool", result)
        self.assertEqual(storage.load("notes.json", []), [])

    def test_cost_cap(self):
        guard = Guard(cost_cap=0.01, price_per_1k=0.002)
        self.assertIn("cost cap", run_agent("task", model=never_stops(2000), guard=guard))
        self.assertEqual(guard.steps, 3)

    def test_publish_and_send_need_approval(self):
        for name, arguments in (("publish_post", {"text": "hi"}),
                                ("send_message", {"to": "Sam", "text": "hi"})):
            self.assertIn("did not approve", self.run_with(wants(name, arguments)))
        self.assertEqual(storage.load("outbox.json", []), [])

    def test_approved_post_is_published(self):
        self.run_with(wants("publish_post", {"text": "hi"}), approve=lambda n, a: True)
        self.assertEqual(len(storage.load("outbox.json", [])), 1)


if __name__ == "__main__":
    unittest.main()
