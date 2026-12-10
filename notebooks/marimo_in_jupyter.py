# @title marimo sliders and layout in Jupyter
# Added by notebooks/run.py to the Jupyter export of a marimo notebook (Colab hides this code).
# marimo draws its sliders and layouts itself, so outside marimo they would show nothing. Here
# each slider is fixed at its starting value and shown as text, and mo.hstack / mo.vstack show
# their items one below the other, so the cells draw their figures for the starting values.
# The sliders move in marimo (and molab).
import marimo as mo
from IPython.display import display


class _FixedSlider:
    """mo.ui.slider outside marimo: its starting value, shown as text."""

    def __init__(self, start=None, stop=None, step=None, value=None, *_, steps=None, label="", **__):
        if value is None:
            value = steps[0] if steps else start
        self.label, self.value = label, value

    def __repr__(self):
        return f"{self.label} = {self.value:g}"


class _Stack:
    """mo.hstack / mo.vstack outside marimo: the items one below the other."""

    def __init__(self, items, *_, **__):
        self.items = list(items)

    def _ipython_display_(self):
        for item in self.items:
            display(item)


if mo.app_meta().mode is None:  # not running in marimo
    mo.ui.slider = _FixedSlider
    mo.hstack = mo.vstack = _Stack
