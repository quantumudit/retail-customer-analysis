---
name: refactor-jupyter-notebook
description: >-
  Refactors an existing Jupyter notebook (.ipynb) into a clean, well-structured,
  teachable notebook with section headings, explanatory markdown, output
  commentary grounded in executed results, commented code, fuller EDA, styled
  charts, and optional ipywidgets controls while preserving behavior. Use when
  cleaning up, restructuring, documenting, polishing, or adding interactivity to
  a Jupyter or Colab .ipynb file. Don't use for marimo .py notebooks or plain
  Python scripts.
---

# Refactor a Jupyter notebook

Turn a working but rough `.ipynb` (cells dumped in the order they were typed, bare expressions, no explanation, default charts) into something that reads like a prepared lesson or report: clear structure, markdown that explains each step and what its result means, commented code, and charts a reader can trust. The notebook should do the same job afterwards; only its form and explanations improve.

## Inputs

Apply this workflow to the target notebook and optional arguments provided by the user (such as `<notebook.ipynb> [reference notes ...] [--widgets | --no-widgets]`):

- **Notebook** (required). If none is given, look in the conversation or a `notebooks/` folder; ask only if several candidates remain.
- **Reference notes** (optional): markdown files, a folder, or URLs, used as a source for the text. Read them all.
- **Widget preference** (optional): `--widgets`, `--no-widgets`, or plain words in the request.

## Step 0: ask about ipywidgets

Ask this **before doing any work**, unless the arguments or the conversation already state a preference. Use the `ask_question` tool with two options:

- `(Recommended) No, keep it static — markdown, tables, and charts only`
- `Yes, add ipywidgets — interactive controls (sliders, dropdowns, toggles, tabs) where they help explore`

Why ask: widgets add a dependency, behave differently in headless runs and static viewers (see [ipywidgets.md](./references/ipywidgets.md)), and many people want a plain notebook. It is the user's call, and it changes the work.

If you cannot ask (a non-interactive run, or the tool is unavailable), do not guess upward: default to **no widgets** and say so in the report so the user can ask for them.

- **Yes**: read [ipywidgets.md](./references/ipywidgets.md) now and apply it in "Interactive controls" below.
- **No**: add no widgets. Leave any widgets the notebook already has untouched.

## Before changing anything

1. **Back up the notebook** unless it is tracked by git with no uncommitted changes. An untracked or modified `.ipynb` cannot be recovered, and the refactor rewrites it. Copy it to the conversation scratch folder (`<appDataDir>/brain/<conversation-id>/scratch/`) and tell the user the path.
2. **Inspect the whole notebook.** Run [inspect_notebook.py](./scripts/inspect_notebook.py) (check `--help` first if needed) to print saved text outputs and export chart images, and read cell source via `read_file` or a short `nbformat` snippet. Build a picture of what it demonstrates, how the ideas build, and which cells have side effects (network or paid API calls, file writes, random seeds, absolute paths).
3. **Read the reference notes, if given**, and the repo's sibling notes and notebooks to learn house style (heading numbering, emojis, dashes, tone). Match the siblings.
4. **Decide how to run it** (see [code-and-charts.md](./references/code-and-charts.md), "Executing the notebook"). You will execute the refactored notebook, because commentary must be written against real outputs.

## Where the markdown comes from

- **Notes provided**: primary source. Take what matches what the notebook does, adapted to the cell it introduces, and link to the notes file at the top. Do not paste notes wholesale; skip off-topic sections and say so. If notes and code disagree, the code defines behavior; point out the mismatch.
- **No notes**: the notebook's own markdown and comments are the source. Reorganize, tighten, and complete them.
- **Gaps**: supplement briefly from general knowledge, and use `search_web` for version-sensitive facts. List every outside addition in the report. Never invent facts, API details, or numbers.

## What to do

Read [structure-and-markdown.md](./references/structure-and-markdown.md) (outline and markdown patterns) and [code-and-charts.md](./references/code-and-charts.md) (code, EDA, and chart rules) before writing. In short:

1. **Structure.** A `#` title with a one-line blockquote and a contents list, then `##` sections in the order a reader needs the ideas, `###` subsections within. Group imports and setup at the top; one idea per cell.
2. **Markdown above each step** saying what happens and why, in plain language. Tables for comparisons, callouts for rules of thumb.
3. **Code.** Comment every code cell, label every print, name constants once, select columns by name, fix warnings at their cause, remove empty or duplicate cells.
4. **EDA and checks** appropriate to the notebook (data quality, balance, distributions, correlation, a relationship plot) so the reader knows the data before trusting a model.
5. **Charts.** Title, axis labels, readable legend that covers no data, one fixed colour and marker per category, quiet grid. Look at the rendered images.
6. **Interactive controls** (widgets path only). Static analysis first; widgets as an explore layer on top.
7. **"Reading the output" commentary** below each result, written after execution, quoting real numbers and what they imply.
8. **Conclusions**: what was established, what the evidence cannot show, next step.

Extra checks the notebook's story suggests (a seed-stability table, scaling on or off) are welcome when they explain a surprising result, since commentary that cannot say why a number is weak is not much use. Keep them short and flag them as additions in the report so the user can remove them.

## Build, run, verify

Heavy restructures are easiest by generating the notebook from a small script in `<appDataDir>/brain/<conversation-id>/scratch/` that builds cells with `nbformat` (markdown and code cells in order), rather than hundreds of single-cell edits. Keep that script out of the repo. For light changes, edit cells directly.

Work in this order, because each step feeds the next:

1. Write the structure, intro markdown, and code with **no result commentary yet**.
2. Execute the notebook top to bottom (no errors, no stderr warnings).
3. Run [inspect_notebook.py](./scripts/inspect_notebook.py) (`<notebook> <image_dir>`); read the outputs and **open each exported chart PNG with `read_file`**. Fix what you see (legend over points, clipped labels, wrong colours, default styling) and re-run.
4. Write the "reading the output" and conclusions cells from the real numbers, then rebuild and re-execute so the final file is consistent.
5. Run [check_notebook.py](./scripts/check_notebook.py) (`<notebook>`). It fails on error outputs and unexecuted cells and reports: stderr warnings, code cells without comments, runs of code cells with no markdown, numbered headings, em and en dashes, widget usage, and the heading outline. Fix what matters and match the repo's conventions.
6. Re-read each commentary sentence against the outputs. Look for overclaims and for mechanisms stated without evidence.
7. On the widgets path, test the callbacks as [ipywidgets.md](./references/ipywidgets.md) describes.

Both helper scripts accept `--help` and require `nbformat` (for example: `uv run --no-project --with nbformat python <script> --help`).

Only claim what you verified. If you could not execute some cells (paid calls, missing credentials), say you checked them statically.

## Preserve behavior

Same data, model, defaults, and side effects. If something is plainly broken, fix it and report it. If a change would alter results (a train/test split, new hyperparameters, a different metric), do not make it silently: either leave it and state the limitation in the markdown, or add it as a clearly labelled extra and list it in the report. Do not delete the user's content without a reason you can state. Keep the data-path style the author uses.

## Report back

Keep it short and concrete:

- the new section outline
- what changed structurally, and the backup location
- widgets added and what each is for, or "none, by your choice"
- behavior changes, bugs fixed, warnings removed
- the findings that changed the story, for example a surprising result and what explains it
- additions beyond the request (extra checks, outside sources) so they can be checked or removed
- anything skipped or left for the user to decide, and anything only checked statically

Do not commit or push unless the user asks.
