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
  From the export, `jupyter_version` also writes `<name>_jupyter.ipynb`, the notebook for
  readers who open it in Jupyter or Colab: the title first, a kernelspec, a cell that installs
  marimo, and no sliders. Each control's definition is left out, the cells that read it use
  its starting value, and the cells that showed it show only the rest, so they show fixed
  figures.

All members share one workspace environment (`--all-packages` installs every member's
deps into it), so a single interpreter runs them all. Invoke with `uv run python run.py`.
"""

import ast
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
# the mo.ui elements whose `.value` starts as their `value=` argument (slider and number start
# at their first argument without one); controls of these kinds are fixed in the Jupyter version
FIXED_KINDS = {"slider", "range_slider", "number", "checkbox", "switch", "text", "text_area"}
STACKS = {"mo.hstack", "mo.vstack"}


def is_marimo(path: Path) -> bool:
    return path.suffix == ".py" and "marimo.App(" in path.read_text(encoding="utf-8")


def jupyter_path(source: Path) -> Path:
    """Where the Jupyter version of a marimo notebook goes: explore.py -> explore_jupyter.ipynb."""
    return source.with_name(f"{source.stem}_jupyter.ipynb")


def _dotted(node: ast.AST) -> str:
    """`mo.ui.slider` for the attribute chain mo.ui.slider; "" for anything else."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    return ".".join([node.id, *reversed(parts)]) if isinstance(node, ast.Name) else ""


class _Cell:
    """One exported code cell, parsed, with a way to map AST positions to string offsets."""

    def __init__(self, cell: dict):
        self.cell = cell
        self.code = "".join(cell["source"])
        self.tree = ast.parse(self.code)
        self.lines = self.code.splitlines(keepends=True)
        self.starts = [0]
        for line in self.lines:
            self.starts.append(self.starts[-1] + len(line))
        self.parent = {child: node for node in ast.walk(self.tree)
                       for child in ast.iter_child_nodes(node)}

    def offset(self, line: int, col: int) -> int:
        # ast columns count UTF-8 bytes
        return self.starts[line - 1] + len(self.lines[line - 1].encode()[:col].decode())

    def span(self, node: ast.AST) -> tuple[int, int]:
        return (self.offset(node.lineno, node.col_offset),
                self.offset(node.end_lineno, node.end_col_offset))

    def whole_lines(self, node: ast.AST) -> bool:
        start, end = self.span(node)
        return (not self.code[self.starts[node.lineno - 1]:start].strip()
                and not self.code[end:self.starts[node.end_lineno]].strip())


def _control(stmt: ast.AST) -> tuple[str, ast.Call] | None:
    """(name, call) for a statement `name = mo.ui.<kind>(...)`."""
    if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Name) and isinstance(stmt.value, ast.Call)
            and _dotted(stmt.value.func).startswith("mo.ui.")):
        return stmt.targets[0].id, stmt.value
    return None


def _starting_value(cell: _Cell, call: ast.Call) -> str | None:
    """The source of a control's starting value, if it is a literal."""
    kind = _dotted(call.func).removeprefix("mo.ui.")
    if kind not in FIXED_KINDS:
        return None
    keywords = {k.arg: k.value for k in call.keywords if k.arg}
    node = keywords.get("value")
    if node is None and kind in ("slider", "number"):
        if "steps" in keywords:
            steps = keywords["steps"]
            node = steps.elts[0] if isinstance(steps, (ast.List, ast.Tuple)) and steps.elts else None
        else:
            node = call.args[0] if call.args else keywords.get("start")
    try:
        ast.literal_eval(node)
    except (ValueError, TypeError, SyntaxError):
        return None
    return ast.get_source_segment(cell.code, node)


def _shown(node: ast.AST) -> list[ast.AST]:
    """What a cell's last expression shows, with mo.hstack/mo.vstack opened up."""
    if (isinstance(node, ast.Call) and _dotted(node.func) in STACKS and node.args
            and isinstance(node.args[0], (ast.List, ast.Tuple))):
        return [shown for item in node.args[0].elts for shown in _shown(item)]
    return [node]


def _static_outputs(outputs: list) -> list:
    """marimo stores a layout as HTML that only draws with marimo's JavaScript; keep the
    figures in it (as plain image outputs) and drop the rest."""
    kept = []
    for out in outputs:
        page = out.get("data", {}).get("text/html")
        if page is None:
            kept.append(out)
            continue
        for mime, data in re.findall(r"<marimo-mime-renderer data-mime='([^']*)' "
                                     r"data-data='([^']*)'></marimo-mime-renderer>", "".join(page)):
            if json.loads(html.unescape(mime)) != "application/vnd.marimo+mimebundle":
                continue
            bundle = json.loads(json.loads(html.unescape(data)))
            meta = bundle.pop("__metadata__", {})
            kept.append({"output_type": "display_data", "metadata": meta, "data": {
                mime: value.split(";base64,", 1)[1] if value.startswith("data:") else value
                for mime, value in bundle.items()}})
    return kept


def fix_controls(cells: list[dict]) -> None:
    """Take marimo's controls out of the code cells: a control's definition goes, a cell that
    reads `control.value` or passes `control` to a function starts by setting `control` to its
    starting value instead, and the controls drop out of what a cell shows. A control used any
    other way stays as it was. (A function that is passed a control so gets a plain value, so it
    must accept one: see `web_figures` in variational-autoencoders/explore.py.)"""
    parsed = [_Cell(c) for c in cells if c["cell_type"] == "code"]
    controls, kinds = {}, {}  # name -> starting value and kind, in the order they are defined
    for cell in parsed:
        for stmt in cell.tree.body:
            if (found := _control(stmt)) and cell.whole_lines(stmt):
                name, call = found
                if (value := _starting_value(cell, call)) is not None:
                    controls[name], kinds[name] = value, _dotted(call.func).removeprefix("mo.ui.")

    def last_shown(cell):
        last = cell.tree.body[-1] if cell.tree.body else None
        return (last, _shown(last.value)) if isinstance(last, ast.Expr) else (last, [])

    def passed(cell, node):
        """Whether node is an argument of a call, as itself (`f(control)`, `f(x=control)`)."""
        parent = cell.parent.get(node)
        if isinstance(parent, ast.keyword):
            parent = cell.parent.get(parent)
        return isinstance(parent, ast.Call) and parent.func is not node

    # a control that is only read (`control.value`), passed to a function or shown can go; any
    # other use (`control.value = ...`, say) keeps it
    for cell in parsed:
        shown = {id(node) for node in last_shown(cell)[1]}
        for node in ast.walk(cell.tree):
            if isinstance(node, ast.Name) and node.id in controls and isinstance(node.ctx, ast.Load):
                parent = cell.parent.get(node)
                if not (isinstance(parent, ast.Attribute) and parent.attr == "value"
                        or id(node) in shown or passed(cell, node)):
                    del controls[node.id]

    emptied = []
    for cell in parsed:
        reads = [node for node in ast.walk(cell.tree) if isinstance(node, ast.Attribute)
                 and node.attr == "value" and isinstance(node.value, ast.Name)
                 and node.value.id in controls]
        # controls handed to a function, which here gets their starting values; what the cell
        # stored showed the controls too, so only its figures are kept
        handed = {node.id for node in ast.walk(cell.tree) if isinstance(node, ast.Name)
                  and node.id in controls and isinstance(node.ctx, ast.Load) and passed(cell, node)}

        def text(node, cell=cell, reads=reads):
            """The source of node, with each `control.value` in it read as `control`."""
            start, end = cell.span(node)
            out = cell.code[start:end]
            for read in sorted(reads, key=cell.span, reverse=True):
                a, b = cell.span(read)
                if start <= a and b <= end:
                    out = out[:a - start] + read.value.id + out[b - start:]
            return out

        edits = [(cell.starts[stmt.lineno - 1], cell.starts[stmt.end_lineno], "")
                 for stmt in cell.tree.body if (found := _control(stmt)) and found[0] in controls]
        last, shown = last_shown(cell)
        kept = [node for node in shown if not (isinstance(node, ast.Name) and node.id in controls)]
        display_changed = shown and kept != [last.value]
        if display_changed:
            # several things left to show: display all but the last, as the stack showed them
            parts = [text(node) for node in kept]
            start, end = cell.span(last)
            edits.append((start, end, "\n".join([f"display({p})" for p in parts[:-1]] + parts[-1:])))
            edits += [(*cell.span(r), r.value.id) for r in reads if not start <= cell.span(r)[0] < end]
        else:
            edits += [(*cell.span(r), r.value.id) for r in reads]
        if not edits and not handed:
            continue
        code = cell.code
        for start, end, new in sorted(edits, reverse=True):
            code = code[:start] + new + code[end:]
        used = [name for name in controls if name in {r.value.id for r in reads} | handed]
        if used:
            what = "sliders" if all(kinds[name] == "slider" for name in used) else "controls"
            code = "".join([f"# {what} in the marimo notebook, fixed at their starting values here\n",
                            *(f"{name} = {controls[name]}\n" for name in used), code])
        cell.cell["source"] = code.strip("\n").splitlines(keepends=True)
        if display_changed or handed:
            cell.cell["outputs"] = _static_outputs(cell.cell["outputs"])
        if not ast.parse(code).body:  # it only made controls
            emptied.append(cell.cell)
    cells[:] = [c for c in cells if all(c is not e for e in emptied)]


def _marimo_left(cell: dict) -> list[str]:
    """The controls and stacks a code cell still makes itself. The functions it defines are left
    out: one that builds a layout decides for itself what to show without marimo."""
    try:
        tree = ast.parse("".join(cell["source"])) if cell["cell_type"] == "code" else None
    except SyntaxError:  # a cell with IPython magics, such as the install cell
        return []
    if tree is None:
        return []
    own = [stmt for stmt in tree.body
           if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    called = {_dotted(node.func) for stmt in own for node in ast.walk(stmt)
              if isinstance(node, ast.Call)}
    return sorted(c for c in called if c.startswith("mo.ui.") or c in STACKS)


def jupyter_version(export: Path, source: Path) -> None:
    """Write the Jupyter version of a marimo notebook (for Jupyter or Colab) from its export."""
    nb = json.loads(export.read_text(encoding="utf-8"))
    cells = nb["cells"]
    fix_controls(cells)
    # the export is in dependency order, so the title (markdown that uses `mo`) comes after
    # the imports; in Jupyter a markdown cell runs nothing, so it can go back to the top
    title = next((c for c in cells if c["cell_type"] == "markdown"
                  and "".join(c["source"]).startswith("# ")), None)
    if title is not None:
        cells.remove(title)
        cells.insert(0, title)
    version = nb["metadata"].get("marimo", {}).get("marimo_version")
    requirement = f"marimo>={version}" if version else "marimo"
    cells.insert(1 if title is not None else 0, {
        "cell_type": "code",
        "execution_count": None,
        "id": "install-marimo",
        "metadata": {},
        "outputs": [],
        "source": [
            f"# made from the marimo notebook {source.name}, whose cells still use marimo (`mo`),\n",
            "# so install it first (for example on Colab)\n",
            f'%pip install -q "{requirement}"',
        ],
    })
    nb["metadata"]["kernelspec"] = {
        "display_name": "Python 3", "language": "python", "name": "python3",
    }
    target = jupyter_path(source)
    for cell in cells:
        for left in _marimo_left(cell):
            name = cell.get("metadata", {}).get("marimo", {}).get("name", cell.get("id"))
            print(f"  note: cell {name} keeps {left}, which shows nothing in {target.name}")
    # the same layout nbformat and marimo write, so a re-export diffs cleanly
    target.write_text(json.dumps(nb, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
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
        exported |= {jupyter_path(p) for p in marimo_sources}
        for source in marimo_sources:
            target = source.with_suffix(".ipynb")
            jobs.append((source, ["marimo", "export", "ipynb", "--include-outputs",
                                  str(source), "-o", str(target)],
                         lambda target=target, source=source: jupyter_version(target, source)))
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
