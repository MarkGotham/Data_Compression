# Contributing

Feedback, requests and suggestions are welcome: please open an issue or pull request.

## Maintenance tools

Notebooks contain two pieces of generated content.
After changing a notebook's imports,
or a file in `tasks/`, run these from the repo root (Python 3.10+) and commit the result:

```
python tools/add_setup_cell.py   # the Colab setup cell (extra installs come from the notebook's imports)
python tools/sync_task_text.py   # copies tasks/*.md into the notebooks
```

CI checks that both are up to date (`--check`), and runs both the doctests and notebooks.
Run the same tests locally with:

```
pytest --doctest-modules implementations
pytest --nbmake *.ipynb          # needs: pip install pytest nbmake
```
