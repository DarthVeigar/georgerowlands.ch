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
  The export is also the notebook's Jupyter version, for readers who open it in Jupyter or
  Colab: `jupyter_ready` puts the title first and adds a kernelspec and a cell that installs
  marimo, which its cells still use for text and layout. If the notebook has sliders or
  layouts, it also adds the cell in `marimo_in_jupyter.py`: there, sliders stay at their
  starting values, so those cells show fixed figures.

All members share one workspace environment (`--all-packages` installs every member's
deps into it), so a single interpreter runs them all. Invoke with `uv run python run.py`.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
# the cell that stands in for marimo's sliders and layouts in Jupyter, and the mo.ui elements
# it covers
JUPYTER_CELL = ROOT / "marimo_in_jupyter.py"
COVERED_UI = {"slider"}


def is_marimo(path: Path) -> bool:
    return path.suffix == ".py" and "marimo.App(" in path.read_text(encoding="utf-8")


def jupyter_ready(notebook: Path, source: Path) -> None:
    """Make a marimo export run as a plain Jupyter notebook (in Jupyter or on Colab)."""
    nb = json.loads(notebook.read_text(encoding="utf-8"))
    cells = nb["cells"]
    # the export is in dependency order, so the title (markdown that uses `mo`) comes after
    # the imports; in Jupyter a markdown cell runs nothing, so it can go back to the top
    title = next((c for c in cells if c["cell_type"] == "markdown"
                  and "".join(c["source"]).startswith("# ")), None)
    if title is not None:
        cells.remove(title)
        cells.insert(0, title)
    version = nb["metadata"].get("marimo", {}).get("marimo_version")
    requirement = f"marimo>={version}" if version else "marimo"
    install = [
        f"# exported from the marimo notebook {source.name}; its cells still use marimo (`mo`)\n",
        "# for text and layout, so install it first (for example on Colab)\n",
        f'%pip install -q "{requirement}"',
    ]
    at = 1 if title is not None else 0
    cells.insert(at, {
        "cell_type": "code",
        "execution_count": None,
        "id": "install-marimo",
        "metadata": {},
        "outputs": [],
        "source": install,
    })
    code = source.read_text(encoding="utf-8")
    ui = set(re.findall(r"\bmo\.ui\.(\w+)\(", code))
    if ui or re.search(r"\bmo\.[hv]stack\(", code):
        cells.insert(at + 1, {
            "cell_type": "code",
            "execution_count": None,
            "id": "marimo-in-jupyter",
            "metadata": {"cellView": "form"},  # Colab shows only its title
            "outputs": [],
            "source": JUPYTER_CELL.read_text(encoding="utf-8").rstrip("\n").splitlines(keepends=True),
        })
    for name in sorted(ui - COVERED_UI):
        print(f"  note: {JUPYTER_CELL.name} has no stand-in for mo.ui.{name}, so it shows "
              "nothing in the Jupyter export")
    nb["metadata"]["kernelspec"] = {
        "display_name": "Python 3", "language": "python", "name": "python3",
    }
    # the same layout nbformat and marimo write, so a re-export diffs cleanly
    notebook.write_text(json.dumps(nb, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                        encoding="utf-8")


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
            target = source.with_suffix(".ipynb")
            jobs.append((source, ["marimo", "export", "ipynb", "--include-outputs",
                                  str(source), "-o", str(target)],
                         lambda target=target, source=source: jupyter_ready(target, source)))
        for nb in sorted(member.glob("*.ipynb")):
            if nb not in exported:
                # `nbconvert --inplace` (not `jupyter execute`) writes the outputs back
                jobs.append((nb, ["jupyter", "nbconvert", "--to", "notebook",
                                  "--execute", "--inplace", str(nb)], None))
    if not jobs:
        print("no notebooks found")
        return 0

    failed = 0
    for path, command, after in jobs:
        rel = path.relative_to(ROOT)
        print(f"executing {rel} ...", flush=True)
        # Re-enter uv with --all-packages so the shared env has every member's deps,
        # regardless of how this script itself was launched.
        result = subprocess.run(["uv", "run", "--all-packages", *command], cwd=ROOT)
        if result.returncode != 0:
            print(f"  FAILED: {rel}")
            failed += 1
        elif after is not None:
            after()
    print(f"\n{len(jobs) - failed}/{len(jobs)} notebook(s) executed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
