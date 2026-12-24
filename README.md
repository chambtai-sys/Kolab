# Kolab 🧪

**A Colab alternative that's a TUI instead of a web app.**

Notebooks in your terminal: code + markdown cells, persistent Python namespace,
inline outputs, variables inspector, file browser — no browser, no account, no
"runtime disconnected" popup. Your machine is the runtime.

![Kolab running the demo notebook](docs/screenshots/kolab.png)

*Real screenshot: Kolab TUI after Run All on `examples/demo.ipynb`.*

## Install & run

```bash
pip install textual
pip install .
kolab                  # demo notebook
kolab my.ipynb         # open a Jupyter notebook
kolab notes.kolab.json # or Kolab's own format
python -m kolab examples/demo.ipynb
```

Requires Python 3.10+ and [Textual](https://textual.textualize.io/).

## Features

- 📓 **Cells** — code and markdown, add / delete / move, syntax highlighting
- ▶️ **Persistent kernel** — variables survive between cells, last expression
  shows its repr (like Jupyter), tracebacks inline, restart anytime
- 🐚 **Shell in cells** — `!echo hi`, `!pip install rich`, `%pip install rich`
- 🔍 **Variables inspector** — live name / type / value table in the sidebar
- 📂 **File browser** — click a `.ipynb` to open it
- 💾 **Real notebook IO** — reads/writes standard `.ipynb` (nbformat 4, opens in
  Jupyter/Colab too) and `.kolab.json`
- 🎨 **Themes** — cycle dark/dracula/tokyo-night/monokai/gruvbox/light

## Keyboard

| Key | Action |
|---|---|
| `Ctrl+R` / `F5` | Run cell |
| `F6` | Run all cells |
| `Ctrl+N` | New code cell below |
| `Ctrl+M` | New markdown cell below |
| `Ctrl+D` | Delete cell |
| `Ctrl+↑` / `Ctrl+↓` | Move cell |
| `Ctrl+S` | Save |
| `Ctrl+T` | Cycle theme |
| `Ctrl+B` | Toggle sidebar |
| `Ctrl+K` | Restart kernel |
| `Ctrl+Q` | Quit |

## Honest scope

Kolab runs Python locally in-process — that's the point (fast, offline, yours),
but it means no free cloud GPU and no sandbox: cells can do anything your user
can, same as Jupyter. Rich outputs (plots/images) render as text reprs for now.

## Tests

```bash
pip install textual
python -m unittest discover -s tests -v
```

8 tests: notebook model, `.ipynb`/`.kolab.json` round-trips, persistent
execution, shell cells, variables, and a headless TUI run-all.

## License

MIT © 2026 Perseu ([chambtai-sys](https://github.com/chambtai-sys))

## Comparison

| | Kolab 📓 | Google Colab | Jupyter Notebook |
|---|---|---|---|
| Interface | Terminal TUI | Web app | Web app |
| Runs | Locally, your machine | Google cloud | Local / server |
| GPU | Your hardware | Free cloud GPU (limits) | Your hardware |
| Setup | `pip install textual` | Google account | pip + browser |
| Offline | Yes | No | Yes |
| Files | `.ipynb` + `.kolab.json` | Drive `.ipynb` | `.ipynb` |
| Collaboration | Git | Real-time sharing | Limited |
| Keyboard-first | Yes | Partial | Partial |
| Cost | Free, MIT | Free tier + Pro | Free |

Kolab trades cloud GPUs for a fast, offline, keyboard-first notebook that lives in your terminal.

## Contributors

[![Contributors](https://contrib.rocks/image?repo=chambtai-sys/Kolab)](https://github.com/chambtai-sys/Kolab/graphs/contributors)

Made by [Perseu](https://github.com/chambtai-sys) with Pika 🐾 (PawOps).
