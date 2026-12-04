"""Print a notebook's saved outputs as text and export its chart images as PNG files.

Why: a refactored notebook's commentary must match its real outputs, and charts must be
looked at, not assumed. Raw .ipynb JSON hides both (outputs are huge, images are base64).

Usage:
    python inspect_notebook.py <notebook.ipynb> [image_dir] [--max-lines N]

Prints, per code cell, the first line of its source plus every text/stream/error output.
Images are written to image_dir (default: ./notebook_images) as cell<NN>_<k>.png; open them
with an image-capable viewer (for example read_file) to check legends, labels and overlap.
Requires: nbformat (for example `uv run --no-project --with nbformat python inspect_notebook.py ...`).
"""
import argparse
import base64
from pathlib import Path

import nbformat


def clip(text: str, max_lines: int) -> str:
    lines = text.rstrip("\n").splitlines()
    if len(lines) <= max_lines:
        return "\n".join(lines)
    return "\n".join(lines[:max_lines] + [f"... ({len(lines) - max_lines} more lines)"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("notebook")
    parser.add_argument("image_dir", nargs="?", default="notebook_images")
    parser.add_argument("--max-lines", type=int, default=40, help="max lines printed per text output")
    args = parser.parse_args()

    nb = nbformat.read(args.notebook, as_version=4)
    image_dir = Path(args.image_dir)
    saved = 0

    for index, cell in enumerate(nb.cells):
        if cell.cell_type != "code" or not cell.outputs:
            continue
        first_line = (cell.source.strip().splitlines() or ["(empty)"])[0][:70]
        print(f"=== cell {index}: {first_line}")
        image_count = 0
        for output in cell.outputs:
            kind = output.output_type
            if kind == "stream":
                label = "stderr" if output.name == "stderr" else "stdout"
                print(f"[{label}]\n{clip(output.text, args.max_lines)}")
            elif kind == "error":
                print(f"[ERROR] {output.ename}: {output.evalue}")
            elif kind in ("display_data", "execute_result"):
                data = output.data
                if "image/png" in data:
                    image_dir.mkdir(parents=True, exist_ok=True)
                    path = image_dir / f"cell{index:02d}_{image_count}.png"
                    path.write_bytes(base64.b64decode(data["image/png"]))
                    image_count += 1
                    saved += 1
                    print(f"[image] {path}")
                elif "application/vnd.jupyter.widget-view+json" in data:
                    print("[widget view] (renders only in a live kernel)")
                elif "text/plain" in data:
                    print(f"[result]\n{clip(data['text/plain'], args.max_lines)}")
        print()

    print(f"{saved} image(s) saved to {image_dir}")


if __name__ == "__main__":
    main()
