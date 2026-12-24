# Contributing to Kolab 📓

Thanks for helping make the terminal notebook better!

## Setup

```bash
git clone https://github.com/chambtai-sys/Kolab.git
cd Kolab
pip install textual
pip install -e .
kolab examples/demo.ipynb
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Guidelines

- Keep cells fast and keyboard-first — Kolab is a TUI, not a web app.
- New shortcuts go in the README Keyboard table and the wiki FAQ.
- Real screenshots only for UI changes.
- Open an issue first for big features (kernels, plots, collaboration).

Made by Perseu with Pika 🐾 (PawOps). MIT licensed.
