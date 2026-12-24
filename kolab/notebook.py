"""Notebook model + .ipynb / .kolab.json IO. Zero dependencies."""
from __future__ import annotations
import json, uuid
from dataclasses import dataclass, field, asdict
from pathlib import Path

@dataclass
class Cell:
    cell_type: str = "code"  # code | markdown
    source: str = ""
    outputs: list = field(default_factory=list)
    execution_count: int | None = None
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])

@dataclass
class Notebook:
    cells: list[Cell] = field(default_factory=list)
    metadata: dict = field(default_factory=lambda: {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}})
    path: str | None = None

    def add_cell(self, cell_type="code", source="", index=None):
        c = Cell(cell_type, source)
        self.cells.insert(len(self.cells) if index is None else index, c)
        return c
    def delete_cell(self, i):
        if 0 <= i < len(self.cells) and len(self.cells) > 1:
            return self.cells.pop(i)
    def move_cell(self, i, delta):
        j = i + delta
        if 0 <= i < len(self.cells) and 0 <= j < len(self.cells):
            self.cells[i], self.cells[j] = self.cells[j], self.cells[i]
            return j
        return i

    def to_ipynb(self):
        cells = []
        for c in self.cells:
            d = {"cell_type": c.cell_type, "id": c.id, "metadata": {},
                 "source": c.source.splitlines(keepends=True)}
            if c.cell_type == "code":
                d["execution_count"] = c.execution_count
                d["outputs"] = c.outputs
            cells.append(d)
        return {"cells": cells, "metadata": self.metadata, "nbformat": 4, "nbformat_minor": 5}

    @classmethod
    def from_ipynb(cls, data, path=None):
        nb = cls(metadata=data.get("metadata", {}), path=path)
        for d in data.get("cells", []):
            src = d.get("source", "")
            if isinstance(src, list): src = "".join(src)
            nb.cells.append(Cell(d.get("cell_type", "code"), src,
                                 d.get("outputs", []), d.get("execution_count"),
                                 d.get("id") or uuid.uuid4().hex[:8]))
        if not nb.cells: nb.add_cell()
        return nb

    def save(self, path):
        p = Path(path); self.path = str(p)
        if p.suffix == ".ipynb":
            p.write_text(json.dumps(self.to_ipynb(), indent=1), encoding="utf-8")
        else:
            p.write_text(json.dumps({"cells": [asdict(c) for c in self.cells],
                                     "metadata": self.metadata}, indent=1), encoding="utf-8")

    @classmethod
    def load(cls, path):
        p = Path(path); data = json.loads(p.read_text(encoding="utf-8"))
        if p.suffix == ".ipynb" or "nbformat" in data:
            return cls.from_ipynb(data, str(p))
        nb = cls(metadata=data.get("metadata", {}), path=str(p))
        nb.cells = [Cell(**c) for c in data.get("cells", [])] or [Cell()]
        return nb

def demo_notebook():
    nb = Notebook()
    nb.add_cell("markdown", "# Welcome to Kolab 🧪\n\nColab, but in your terminal. **Ctrl+R** runs a cell, **Ctrl+N** adds one, **Ctrl+S** saves.")
    nb.add_cell("code", "import math\nx = 21\nprint('hello from Kolab')\nx * 2")
    nb.add_cell("code", "# namespace persists between cells\n[math.factorial(i) for i in range(6)]")
    nb.add_cell("code", "!echo shell works too — try !pip install rich")
    return nb
