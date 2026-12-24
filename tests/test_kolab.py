import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from kolab.notebook import Notebook, demo_notebook
from kolab.engine import Executor

class TestNotebook(unittest.TestCase):
    def test_add_delete_move(self):
        nb = Notebook(); nb.add_cell("code", "a"); nb.add_cell("markdown", "b"); nb.add_cell("code", "c")
        self.assertEqual(nb.move_cell(2, -1), 1)
        self.assertEqual([c.source for c in nb.cells], ["a", "c", "b"])
        nb.delete_cell(0); self.assertEqual(len(nb.cells), 2)
    def test_ipynb_roundtrip(self):
        nb = demo_notebook()
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.ipynb"; nb.save(p)
            data = json.loads(p.read_text()); self.assertEqual(data["nbformat"], 4)
            nb2 = Notebook.load(p)
            self.assertEqual(len(nb2.cells), len(nb.cells))
            self.assertEqual(nb2.cells[1].source, nb.cells[1].source)
    def test_kolab_json_roundtrip(self):
        nb = demo_notebook()
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.kolab.json"; nb.save(p)
            self.assertEqual(len(Notebook.load(p).cells), len(nb.cells))

class TestEngine(unittest.TestCase):
    def test_persistent_namespace_and_last_expr(self):
        e = Executor()
        out, n = e.run("x = 21\nprint('hi')\nx * 2")
        self.assertIn("hi", out); self.assertIn("42", out); self.assertEqual(n, 1)
        out, _ = e.run("x + 1"); self.assertIn("22", out)
    def test_error_traceback(self):
        out, _ = Executor().run("1/0"); self.assertIn("ZeroDivisionError", out)
    def test_shell_bang(self):
        out, _ = Executor().run("!echo kolab-shell"); self.assertIn("kolab-shell", out)
    def test_variables_and_restart(self):
        e = Executor(); e.run("answer = 42")
        self.assertTrue(any(r[0] == "answer" for r in e.variables()))
        e.restart(); self.assertEqual(e.variables(), [])

class TestApp(unittest.IsolatedAsyncioTestCase):
    async def test_tui_runs_cell(self):
        from kolab.app import KolabApp
        app = KolabApp()
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause()
            await pilot.press("f6")  # run all
            await pilot.pause()
            self.assertIn("x", app.executor.namespace)

if __name__ == "__main__":
    unittest.main()
