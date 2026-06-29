"""Execute every member notebook in place so its outputs are stored for embedding.

The wiki renders the *stored* outputs of an executed notebook (the site builds with no
Python), so this is the explicit "refresh outputs" step. Run it after editing a notebook:

    uv run python run.py

All members share one workspace environment (`--all-packages` installs every member's
deps into it), so a single Jupyter runs them all. Invoke with `uv run python run.py`.
"""

import subprocess
from pathlib import Path

ROOT = Path(__file__).parent


def main() -> int:
    notebooks = sorted(
        p for p in ROOT.glob("*/*.ipynb") if ".ipynb_checkpoints" not in p.parts
    )
    if not notebooks:
        print("no notebooks found")
        return 0
    failed = 0
    for nb in notebooks:
        rel = nb.relative_to(ROOT)
        print(f"executing {rel} ...", flush=True)
        # Re-enter uv with --all-packages so the shared env has every member's deps,
        # regardless of how this script itself was launched. `nbconvert --inplace`
        # (not `jupyter execute`) is what writes the outputs back into the file.
        result = subprocess.run(
            ["uv", "run", "--all-packages", "jupyter", "nbconvert",
             "--to", "notebook", "--execute", "--inplace", str(nb)],
            cwd=ROOT,
        )
        if result.returncode != 0:
            print(f"  FAILED: {rel}")
            failed += 1
    print(f"\n{len(notebooks) - failed}/{len(notebooks)} notebook(s) executed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
