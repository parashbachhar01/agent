import tempfile
import unittest
from pathlib import Path
from unittest import mock

import documents
import storage
from agent import recent
from tools import FUNCTIONS, TOOLS, run_tool


class FeatureTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        (root / "docs").mkdir()
        (root / "docs" / "report.txt").write_text("The total cost was 500 rupees.")
        (root / "secret.txt").write_text("hidden")
        for patch in (mock.patch.object(storage, "DATA", root / "data"),
                      mock.patch.object(documents, "DOCS", root / "docs")):
            patch.start()
            self.addCleanup(patch.stop)

    def test_every_tool_has_a_function(self):
        self.assertEqual({t["name"] for t in TOOLS}, set(FUNCTIONS))

    def test_notes(self):
        run_tool("save_note", {"text": "Exam is on Friday"})
        self.assertIn("Friday", run_tool("search_notes", {"query": "exam"}))

    def test_todos(self):
        run_tool("add_todo", {"task": "buy milk"})
        run_tool("complete_todo", {"number": "1"})
        self.assertIn("[x] buy milk", run_tool("list_todos", {}))
        self.assertIn("no to-do", run_tool("complete_todo", {"number": 9}))

    def test_file_reader_stays_inside_docs(self):
        self.assertIn("500", run_tool("read_file", {"name": "report.txt"}))
        self.assertNotIn("hidden", run_tool("read_file", {"name": "../secret.txt"}))

    def test_search_without_embedding_model(self):
        with mock.patch.object(documents, "_embed", side_effect=OSError):
            self.assertIn("500", run_tool("search_documents", {"query": "total cost"}))

    def test_search_with_embeddings(self):
        with mock.patch.object(documents, "_embed", side_effect=lambda t: [[1.0, 0.0]] * len(t)):
            self.assertIn("500", run_tool("search_documents", {"query": "cost"}))

    def test_history_is_trimmed(self):
        messages = [{"role": "user", "content": str(i)} for i in range(10)]
        self.assertEqual(recent(messages)[0]["content"], "4")


if __name__ == "__main__":
    unittest.main()
