"""Execute every member notebook so its outputs are stored for embedding.

The wiki renders the *stored* outputs of an executed notebook (the site builds with no
Python), so this is the explicit "refresh outputs" step. Run it after editing a notebook:

    uv run python run.py                 # every notebook
    uv run python run.py variational-autoencoders   # only the members named

Two kinds of notebook live here:

- Jupyter notebooks (`<member>/*.ipynb`) are executed in place with nbconvert.
- marimo notebooks (`<member>/*.py` files holding a `marimo.App`) are executed and exported to
  a sibling `.ipynb` with their outputs (`marimo export ipynb --include-outputs`). The `.py` is
  the source; the exported `.ipynb` is what the site reads, so it is never executed itself.
  A marimo notebook may also write files to `<member>/public/` (data for its live cells).

All members share one workspace environment (`--all-packages` installs every member's
deps into it), so a single interpreter runs them all. Invoke with `uv run python run.py`.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def is_marimo(path: Path) -> bool:
    return path.suffix == ".py" and "marimo.App(" in path.read_text(encoding="utf-8")


def main() -> int:
    only = set(sys.argv[1:])
    members = sorted(
        p for p in ROOT.iterdir()
        if p.is_dir() and (p / "pyproject.toml").exists() and (not only or p.name in only)
    )
    jobs = []
    for member in members:
        marimo_sources = [p for p in sorted(member.glob("*.py")) if is_marimo(p)]
        exported = {p.with_suffix(".ipynb") for p in marimo_sources}
        for source in marimo_sources:
            jobs.append((source, ["marimo", "export", "ipynb", "--include-outputs",
                                  str(source), "-o", str(source.with_suffix(".ipynb"))]))
        for nb in sorted(member.glob("*.ipynb")):
            if nb not in exported:
                # `nbconvert --inplace` (not `jupyter execute`) writes the outputs back
                jobs.append((nb, ["jupyter", "nbconvert", "--to", "notebook",
                                  "--execute", "--inplace", str(nb)]))
    if not jobs:
        print("no notebooks found")
        return 0

    failed = 0
    for path, command in jobs:
        rel = path.relative_to(ROOT)
        print(f"executing {rel} ...", flush=True)
        # Re-enter uv with --all-packages so the shared env has every member's deps,
        # regardless of how this script itself was launched.
        result = subprocess.run(["uv", "run", "--all-packages", *command], cwd=ROOT)
        if result.returncode != 0:
            print(f"  FAILED: {rel}")
            failed += 1
    print(f"\n{len(jobs) - failed}/{len(jobs)} notebook(s) executed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
