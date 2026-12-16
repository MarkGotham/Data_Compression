# Contributing

Feedback, requests and suggestions are welcome: please open an issue or pull request.

## Maintenance tools

Edit worked examples and exploratory cells directly in the notebooks.
Keep reusable functions in `implementations/`. Plots display by default.
Use `write_not_show=True` if you want to save a plot.

Two kinds of cells are generated.

- Edit task text in `tasks/*.md`. Only Markdown cells with `synced_from` metadata
  (e.g. `{"synced_from": "tasks/fourier.md"}`) are refreshed.
- Keep the `setup` tag on the Colab setup cell. Its extra installs depend on the notebook's imports.

After changing imports or task text, run these from the repo root and commit the result.

```bash
python tools/sync_task_text.py
python tools/add_setup_cell.py
```

## Tests

CI runs the checks below. The doctest command also collects the regression tests
in `implementations/tests/`. To run locally, activate the Compression environment
and install `pytest` and `nbmake`.

```bash
python tools/scan_imports.py --strict
python tools/sync_task_text.py --check
python tools/add_setup_cell.py --check
python -m pytest --doctest-modules implementations -q
python -m pytest --nbmake --nbmake-timeout=600 -q *.ipynb
```

To run just the regression tests, use `python -m unittest discover -s implementations/tests`.
