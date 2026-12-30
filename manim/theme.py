"""Shared palette and text helpers for the vault figures.

Figures render on a transparent background and the site paints them on either
#f6f6f4 or #0e0e10, with a per-figure button to flip. Every colour here is
mid-tone so it stays legible on both.

Text is set with LaTeX, so figure notation matches the notation on the pages.
"""

from __future__ import annotations

from collections.abc import Sequence

from manim import MathTex, Tex, VMobject

# The site's purple. Its dark-theme value survives both mattes, so it is used
# for both. Reserved for whatever a figure is about, usually the shaded region.
ACCENT = "#8b5cf6"

# The partner of the purple. The second thing a figure is about takes this colour,
# and only a third or fourth one moves on to the blue and the green of SERIES.
SECOND = "#ff7f0e"

# Structure: outlines, labels, axes. Balanced between the two mattes.
INK = "#83838a"

# Categorical palette for figures needing more than one colour. This is
# matplotlib's tab10 with its purple swapped for the site accent, so a
# matplotlib plot can share the same order via mpl_cycle().
SERIES = (
    ACCENT,
    "#1f77b4",  # blue
    "#2ca02c",  # green
    "#ff7f0e",  # orange
    "#d62728",  # red
    "#17becf",  # cyan
    "#8c564b",  # brown
    "#e377c2",  # pink
)

# tab20's light partner for each SERIES hue, for a fill under a SERIES stroke.
SERIES_SOFT = (
    "#c4b5fd",
    "#aec7e8",
    "#98df8a",
    "#ffbb78",
    "#ff9896",
    "#9edae5",
    "#c49c94",
    "#f7b6d2",
)

# Sequential violet ramp, for ordered quantities rather than categories.
VIOLET_RAMP = ("#ede9fe", "#c4b5fd", "#a78bfa", ACCENT, "#7c3aed", "#5b21b6")

# Sequential ramp for the height of a surface: purple in the valleys, orange on the peaks.
HEIGHT_RAMP = ("#7c3aed", ACCENT, "#e377c2", "#ff7f0e", "#ffbb78")

FILL = 0.55

# Stroke tiers. Every stroke in every figure is one of these five, so two
# figures always agree on how heavy a given kind of line is: the subject is
# boldest, arrows sit just under it, outlines and axes under that, and guides
# and grids recede.
STROKE = 3.0  # the subject: accented arrows, plotted curves, results
STROKE_MID = 2.2  # ordinary arrows
STROKE_THIN = 2.0  # outlines, axes, node circles, angle arcs
GUIDE = 1.6  # dashed guides, Hasse edges, hulls, faint rings
HAIRLINE = 1.2  # grids and table rules

#: The one arrowhead size. Arrow, DoubleArrow, axis tips, curved arrows and
#: self-loops all take this, which is what keeps heads identical across figures.
TIP = 0.18

# Marked points share two radii: a point the figure is about, and the small
# dots that are mere scenery (spare elements, tree vertices).
DOT_R = 0.08
DOT_SMALL = 0.06


def mpl_cycle() -> list[str]:
    """SERIES as a matplotlib colour cycle."""
    return list(SERIES)


def math(expr: str, size: float = 34, color: str = INK) -> MathTex:
    """Math mode, so figures use the same notation as the pages."""
    return MathTex(expr, font_size=size, color=color)


def text(words: str, size: float = 30, color: str = INK) -> Tex:
    """Words rather than math."""
    return Tex(words, font_size=size, color=color)


def math_parts(parts: Sequence[tuple[str, str]], size: float = 34) -> MathTex:
    """Math whose pieces are coloured separately, so a symbol can be tied to
    the thing it names in the drawing."""
    expr = MathTex(*(piece for piece, _ in parts), font_size=size)
    for rendered, (_, colour) in zip(expr, parts, strict=True):
        rendered.set_color(colour)
    return expr


def name(symbol: str, size: float = 44, color: str = INK) -> MathTex:
    """The name of a set, bolder than a plain label."""
    return MathTex(rf"\mathbf{{{symbol}}}", font_size=size, color=color)


def outline(mobject: VMobject, width: float = STROKE, color: str = INK) -> VMobject:
    """Grey stroke, no fill."""
    return mobject.set_stroke(color, width=width).set_fill(opacity=0)


def hull(shape: VMobject, color: str = ACCENT) -> VMobject:
    """The outline marking a subset of a drawing, such as a class or an image."""
    return shape.set_stroke(color, width=GUIDE, opacity=0.55).set_fill(opacity=0)


def shade(mobject: VMobject, opacity: float = FILL, color: str = ACCENT) -> VMobject:
    """Fill marking the region a figure is about."""
    return mobject.set_stroke(width=0).set_fill(color, opacity=opacity)
