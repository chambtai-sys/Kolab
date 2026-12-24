"""Persistent Python execution engine for Kolab cells."""
from __future__ import annotations
import ast, io, subprocess, sys, traceback
from contextlib import redirect_stdout, redirect_stderr

class Executor:
    def __init__(self):
        self.namespace = {"__name__": "__main__"}
        self.count = 0

    def run(self, source: str) -> tuple[str, int]:
        """Returns (output_text, execution_count). Supports !shell and %pip."""
        self.count += 1
        out = io.StringIO()
        lines, py_lines = source.splitlines(), []
        for line in lines:
            s = line.strip()
            if s.startswith("!") or s.startswith("%pip"):
                if py_lines:
                    self._exec("\n".join(py_lines), out); py_lines = []
                cmd = s[1:].strip() if s.startswith("!") else f"{sys.executable} -m pip {s[4:].strip()}"
                if s.startswith("!pip"):
                    cmd = f"{sys.executable} -m pip {s[4:].strip()}"
                try:
                    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
                    out.write(r.stdout); out.write(r.stderr)
                except Exception as e:
                    out.write(f"{type(e).__name__}: {e}\n")
            else:
                py_lines.append(line)
        if py_lines:
            self._exec("\n".join(py_lines), out)
        return out.getvalue(), self.count

    def _exec(self, code, out):
        if not code.strip(): return
        try:
            tree = ast.parse(code)
            last_expr = None
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last_expr = tree.body.pop()
            with redirect_stdout(out), redirect_stderr(out):
                if tree.body:
                    exec(compile(tree, "<kolab-cell>", "exec"), self.namespace)
                if last_expr is not None:
                    val = eval(compile(ast.Expression(last_expr.value), "<kolab-cell>", "eval"), self.namespace)
                    if val is not None:
                        out.write(repr(val) + "\n")
                        self.namespace["_"] = val
        except BaseException:
            out.write(traceback.format_exc(limit=3))

    def variables(self):
        rows = []
        for k, v in sorted(self.namespace.items()):
            if k.startswith("__") or k == "_": continue
            try: r = repr(v)
            except Exception: r = "<unrepr>"
            rows.append((k, type(v).__name__, r[:60]))
        return rows

    def restart(self):
        self.namespace = {"__name__": "__main__"}; self.count = 0
