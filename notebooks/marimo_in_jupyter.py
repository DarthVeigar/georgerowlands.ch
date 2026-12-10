# @title marimo sliders in Jupyter
# Added by notebooks/run.py to the Jupyter export of a marimo notebook (Colab hides this code).
# marimo draws its sliders and layouts itself, so outside marimo they show nothing. Here each
# mo.ui.slider becomes an ipywidgets slider, and a cell that reads a slider's value runs again
# when that slider is released, its output redrawn in place. Only that cell runs: unlike in
# marimo, nothing downstream does. Without ipywidgets, the cells show their output at the
# sliders' starting values.
import ast
from decimal import Decimal

import marimo as mo
from IPython import get_ipython
from IPython.display import clear_output, display

try:
    import ipywidgets as widgets
except ImportError:
    widgets = None


class _FixedSlider:
    """A slider at its starting value, shown as text (without ipywidgets)."""

    def __init__(self, label, value):
        self.label, self.value = label, value

    def __repr__(self):
        return f"{self.label} = {self.value:g}"


_sliders = []


def _slider(start=None, stop=None, step=None, value=None, *_, steps=None, label="", **__):
    """mo.ui.slider as an ipywidgets slider; marimo's other options have no counterpart here."""
    if steps is not None:
        steps = list(steps)
        value = value if value in steps else steps[0]
    elif value is None:
        value = start
    if widgets is None:
        return _FixedSlider(label, value)
    if steps is not None:
        slider = widgets.SelectionSlider(options=[(f"{s:g}", s) for s in steps], value=value)
    elif all(isinstance(x, int) for x in (start, stop, step or 1, value)):
        slider = widgets.IntSlider(min=start, max=stop, step=step or 1, value=value)
    else:
        step = step or (stop - start) / 100
        decimals = max(0, -Decimal(str(step)).as_tuple().exponent)
        slider = widgets.FloatSlider(
            min=start, max=stop, step=step, value=value, readout_format=f".{decimals}f"
        )
    slider.description = label
    slider.style.description_width = "initial"
    slider.continuous_update = False  # one redraw on release, not one per pixel
    _sliders.append(slider)
    return slider


class _Stack:
    """mo.hstack / mo.vstack: sliders side by side, anything else one item below the other."""

    def __init__(self, items, horizontal):
        self.items, self.horizontal = list(items), horizontal

    def _ipython_display_(self):
        if widgets and self.horizontal and all(isinstance(i, widgets.Widget) for i in self.items):
            display(widgets.HBox(self.items))
        else:
            for item in self.items:
                display(item)


def _stack(horizontal):
    def stack(items, *_, **__):
        return _Stack(items, horizontal)

    return stack


def _sliders_read(tree):
    """The sliders whose .value a cell's code reads."""
    names = {
        node.value.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and node.attr == "value"
        and isinstance(node.ctx, ast.Load) and isinstance(node.value, ast.Name)
    }
    namespace = get_ipython().user_ns
    return [namespace[n] for n in sorted(names) if any(namespace.get(n) is s for s in _sliders)]


def _run(source):
    """Run a cell's code again, and return the value of its last line (what Jupyter shows)."""
    tree = ast.parse(source)
    last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
    namespace = get_ipython().user_ns
    exec(compile(tree, "<cell>", "exec"), namespace)
    if last is not None:
        return eval(compile(ast.Expression(last.value), "<cell>", "eval"), namespace)


_watching = {}


def _slider_box(shown, source):
    """Show a slider cell's output in a box that redraws when one of its sliders is released."""
    for slider, handler in _watching.pop(source, ()):
        slider.unobserve(handler, names="value")
    box = widgets.Output()

    def redraw(_change):
        with box:
            clear_output(wait=True)
            try:
                again = _run(source)
                if again is not None:
                    display(again)
            except Exception:
                get_ipython().showtraceback()

    display(box)
    with box:
        if shown is not None:
            display(shown)
    sliders = _sliders_read(ast.parse(source))
    for slider in sliders:
        slider.observe(redraw, names="value")
    _watching[source] = [(slider, redraw) for slider in sliders]


class _BoxSliderCells(ast.NodeTransformer):
    """Before a cell that reads a slider runs, route its last line through _slider_box."""

    def visit_Module(self, module):
        if module.body and isinstance(module.body[-1], ast.Expr) and _sliders_read(module):
            source = ast.unparse(module)
            last = module.body[-1]
            call = ast.Call(ast.Name("_slider_box", ast.Load()), [last.value, ast.Constant(source)], [])
            module.body[-1] = ast.copy_location(ast.Expr(call), last)
            ast.fix_missing_locations(module)
        return module


_shell = get_ipython()
if _shell is not None and mo.app_meta().mode is None:
    mo.ui.slider = _slider
    mo.hstack, mo.vstack = _stack(True), _stack(False)
    if widgets is not None:
        _shell.ast_transformers[:] = [  # this cell may have run before
            t for t in _shell.ast_transformers if type(t).__name__ != "_BoxSliderCells"
        ]
        _shell.ast_transformers.append(_BoxSliderCells())
