"""Kolab TUI — Colab in your terminal, built with Textual."""
from __future__ import annotations
from pathlib import Path
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import DataTable, DirectoryTree, Footer, Header, Static, TextArea
from .engine import Executor
from .notebook import Notebook, demo_notebook

THEMES = ["textual-dark", "dracula", "tokyo-night", "monokai", "gruvbox", "textual-light"]

class CellWidget(Vertical):
    def __init__(self, index, cell):
        super().__init__(classes="cell")
        self.index, self.cell = index, cell
    def compose(self) -> ComposeResult:
        icon = "🐍" if self.cell.cell_type == "code" else "📝"
        n = self.cell.execution_count or " "
        yield Static(f"{icon} [{n}] {self.cell.cell_type}  ·  Ctrl+R run", classes="cell-head")
        yield TextArea(self.cell.source, language="python" if self.cell.cell_type == "code" else "markdown",
                       classes="editor", show_line_numbers=False)
        out = ""
        for o in self.cell.outputs:
            if o.get("text"): out += "".join(o["text"]) if isinstance(o["text"], list) else o["text"]
        yield Static(out.rstrip(), classes="output")
    def sync(self):
        self.cell.source = self.query_one(TextArea).text
    def set_output(self, text, count):
        self.cell.execution_count = count
        self.cell.outputs = [{"output_type": "stream", "name": "stdout", "text": text}] if text else []
        self.query_one(".output", Static).update(text.rstrip())
        icon = "🐍" if self.cell.cell_type == "code" else "📝"
        self.query_one(".cell-head", Static).update(f"{icon} [{count}] {self.cell.cell_type}  ·  Ctrl+R run")

class KolabApp(App):
    TITLE = "Kolab 🧪"
    SUB_TITLE = "Colab, but in your terminal"
    CSS = """
    #sidebar { width: 34; border-right: solid $primary; }
    #vars { height: 40%; }
    #files { height: 60%; }
    .cell { border: round $primary; margin: 1 2; padding: 0 1; height: auto; }
    .cell-head { color: $accent; text-style: bold; }
    .editor { height: auto; min-height: 3; max-height: 14; }
    .output { color: $success; padding: 0 1; }
    """
    BINDINGS = [
        Binding("ctrl+r", "run_cell", "Run cell", priority=True),
        Binding("f6", "run_all", "Run all", priority=True),
        Binding("f5", "run_cell", "Run cell", priority=True),
        Binding("ctrl+n", "add_code", "＋ Code", priority=True),
        Binding("ctrl+m", "add_md", "＋ Markdown", priority=True),
        Binding("ctrl+d", "delete_cell", "Delete", priority=True),
        Binding("ctrl+up", "move(-1)", "Move ↑", priority=True),
        Binding("ctrl+down", "move(1)", "Move ↓", priority=True),
        Binding("ctrl+s", "save", "Save", priority=True),
        Binding("ctrl+t", "theme", "Theme", priority=True),
        Binding("ctrl+b", "toggle_sidebar", "Sidebar", priority=True),
        Binding("ctrl+k", "restart", "Restart kernel", priority=True),
        Binding("ctrl+q", "quit", "Quit", priority=True),
    ]
    def __init__(self, path=None):
        super().__init__()
        self.executor = Executor()
        self.theme_i = 0
        if path and Path(path).exists():
            self.notebook = Notebook.load(path)
        elif path:
            self.notebook = demo_notebook(); self.notebook.path = path
        else:
            self.notebook = demo_notebook()

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="sidebar"):
                yield Static("📂 Files", classes="cell-head")
                yield DirectoryTree(".", id="files")
                yield Static("🔍 Variables", classes="cell-head")
                yield DataTable(id="vars")
            yield VerticalScroll(id="cells")
        yield Footer()

    async def on_mount(self):
        table = self.query_one("#vars", DataTable)
        table.add_columns("name", "type", "value")
        await self.rebuild()
        self.notify("Welcome to Kolab 🧪 Ctrl+R runs a cell")

    async def rebuild(self, focus=0):
        scroll = self.query_one("#cells", VerticalScroll)
        await scroll.remove_children()
        for i, cell in enumerate(self.notebook.cells):
            await scroll.mount(CellWidget(i, cell))
        widgets = list(scroll.query(CellWidget))
        if widgets:
            widgets[min(focus, len(widgets)-1)].query_one(TextArea).focus()

    def current_index(self):
        focused = self.focused
        w = focused
        while w is not None and not isinstance(w, CellWidget):
            w = w.parent
        return w.index if isinstance(w, CellWidget) else 0

    def sync_all(self):
        for w in self.query(CellWidget): w.sync()

    def refresh_vars(self):
        table = self.query_one("#vars", DataTable)
        table.clear()
        for row in self.executor.variables(): table.add_row(*row)

    def action_run_cell(self):
        i = self.current_index(); self.sync_all()
        cell = self.notebook.cells[i]
        if cell.cell_type != "code":
            self.notify("Markdown cell — nothing to run"); return
        out, count = self.executor.run(cell.source)
        list(self.query(CellWidget))[i].set_output(out, count)
        self.refresh_vars()

    def action_run_all(self):
        self.sync_all()
        for i, cell in enumerate(self.notebook.cells):
            if cell.cell_type == "code":
                out, count = self.executor.run(cell.source)
                list(self.query(CellWidget))[i].set_output(out, count)
        self.refresh_vars(); self.notify("Ran all cells ▶")

    async def action_add_code(self):
        self.sync_all(); i = self.current_index()
        self.notebook.add_cell("code", "", i + 1); await self.rebuild(i + 1)
    async def action_add_md(self):
        self.sync_all(); i = self.current_index()
        self.notebook.add_cell("markdown", "## Notes", i + 1); await self.rebuild(i + 1)
    async def action_delete_cell(self):
        self.sync_all(); i = self.current_index()
        self.notebook.delete_cell(i); await self.rebuild(i)
    async def action_move(self, delta):
        self.sync_all(); i = self.current_index()
        j = self.notebook.move_cell(i, delta); await self.rebuild(j)
    def action_save(self):
        self.sync_all()
        path = self.notebook.path or "notebook.ipynb"
        self.notebook.save(path); self.notify(f"Saved {path} 💾")
    def action_theme(self):
        self.theme_i = (self.theme_i + 1) % len(THEMES)
        try: self.theme = THEMES[self.theme_i]
        except Exception: pass
        self.notify(f"Theme: {THEMES[self.theme_i]}")
    def action_toggle_sidebar(self):
        s = self.query_one("#sidebar"); s.display = not s.display
    def action_restart(self):
        self.executor.restart(); self.refresh_vars(); self.notify("Kernel restarted 🔄")

    async def on_directory_tree_file_selected(self, event):
        p = str(event.path)
        if p.endswith((".ipynb", ".json")):
            self.notebook = Notebook.load(p); self.executor.restart()
            await self.rebuild(); self.notify(f"Opened {p}")

def main(argv=None):
    import sys
    args = argv if argv is not None else sys.argv[1:]
    KolabApp(args[0] if args else None).run()

if __name__ == "__main__":
    main()
