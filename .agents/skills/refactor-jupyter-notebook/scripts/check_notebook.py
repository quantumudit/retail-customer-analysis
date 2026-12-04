"""Structural checks for a refactored notebook. Run after executing it.

Usage:
    python check_notebook.py <notebook.ipynb>

Hard failures (exit code 1): error outputs, code cells that were never executed.
Reported for you to judge: stderr output (usually warnings worth fixing), code cells
without a comment, runs of code cells with no markdown between them, empty cells,
numbered headings, em/en dashes (match the repo's house style), ipywidgets usage,
and the heading outline.
Requires: nbformat (for example `uv run --no-project --with nbformat python check_notebook.py ...`).
"""
import argparse
import re
import sys

import nbformat

DASHES = re.compile("[–—]")
NUMBERED_HEADING = re.compile(r"^#{1,6}\s+(?:\d+[.)]|Step\s+\d+)\s", re.MULTILINE | re.IGNORECASE)
HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Structural checks for a refactored Jupyter notebook."
    )
    parser.add_argument("notebook", help="Path to the .ipynb file to check")
    args = parser.parse_args()

    nb = nbformat.read(args.notebook, as_version=4)
    cells = nb.cells
    code_cells = [(i, c) for i, c in enumerate(cells) if c.cell_type == "code"]
    markdown_cells = [(i, c) for i, c in enumerate(cells) if c.cell_type == "markdown"]
    failures = 0

    print(f"cells: {len(cells)} ({len(markdown_cells)} markdown, {len(code_cells)} code)")

    error_cells = [
        i for i, c in code_cells for o in c.outputs if o.output_type == "error"
    ]
    print(f"error outputs: {error_cells or 'none'}")
    failures += bool(error_cells)

    unexecuted = [i for i, c in code_cells if c.source.strip() and c.execution_count is None]
    print(f"unexecuted code cells: {unexecuted or 'none'}")
    failures += bool(unexecuted)

    stderr_cells = [
        i
        for i, c in code_cells
        for o in c.outputs
        if o.output_type == "stream" and o.name == "stderr"
    ]
    print(f"cells with stderr output (warnings?): {sorted(set(stderr_cells)) or 'none'}")

    no_comment = [i for i, c in code_cells if c.source.strip() and "#" not in c.source]
    print(f"code cells without any comment: {no_comment or 'none'}")

    empty = [i for i, c in enumerate(cells) if not c.source.strip()]
    print(f"empty cells: {empty or 'none'}")

    # Runs of code cells with no markdown between them (each run should be a deliberate group)
    runs, current = [], []
    for i, c in enumerate(cells):
        if c.cell_type == "code" and c.source.strip():
            current.append(i)
        elif c.cell_type == "markdown":
            if len(current) > 1:
                runs.append(current)
            current = []
    if len(current) > 1:
        runs.append(current)
    print(f"runs of consecutive code cells with no markdown between: {runs or 'none'}")

    text = "\n".join(c.source for c in cells)
    print(f"numbered headings: {NUMBERED_HEADING.findall(text) or 'none'}")
    print(f"em/en dashes: {len(DASHES.findall(text))}")
    widget_uses = len(re.findall(r"\bipywidgets\b|\bwidgets\.\w+", "\n".join(c.source for _, c in code_cells)))
    print(f"ipywidgets references in code: {widget_uses}")

    print("\nheading outline:")
    for _, c in markdown_cells:
        for hashes, title in HEADING.findall(c.source):
            print(f"{'  ' * (len(hashes) - 1)}{hashes} {title}")

    print("\nRESULT:", "FAIL" if failures else "OK (review the reported items above)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
