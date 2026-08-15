"""Figures for the vault's `absolute-value` page.

The page makes one claim several times over: the absolute value is a distance.
So the first figure reads it off the line, the second off the graph, and the
last two are the triangle inequality, once as the cancellation that makes it
strict and once as the triangle it is named after.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Dot, VGroup

from figure import Figure, fit, point
from shapes import arrow, at, guide, plot_axes, real_line
from theme import ACCENT, DOT_R, INK, SERIES, STROKE, STROKE_MID, math


def span(left: np.ndarray, right: np.ndarray, label: str, lift: float, colour: str = ACCENT,
         both: bool = True, inset: float = 0.0) -> VGroup:
    """A measured gap: an arrow spanning two points, named on its far side.

    The two thin uprights tie the measurement to the line, since the arrow is
    drawn clear of the marks it measures between. A single head instead of two
    turns the measurement into a displacement, which is what a sign contributes.
    `inset` pulls the arrow back from both ends, so two spans meeting at a
    shared mark do not run their heads into each other.
    """
    ends = [spot + point(0, lift) for spot in (left, right)]
    away = np.sign(right[0] - left[0]) * inset
    drawn = arrow(ends[0] + point(away, 0), ends[1] - point(away, 0), color=colour, width=STROKE_MID, both=both)
    return VGroup(
        guide(left, ends[0], color=colour, opacity=0.5),
        guide(right, ends[1], color=colour, opacity=0.5),
        drawn,
        math(label, 24, colour).next_to(drawn, UP if lift >= 0 else DOWN, buff=0.1),
    )


class DistanceOnTheLine(Figure):
    """The absolute value as a distance, from zero and then between any two points.

    Both readings are the same measurement, which is the reason the definition
    is worth having: it turns a sign into a length.
    """

    file = "distance-on-the-line"
    size = (620, 340)
    frame_h = 4.4

    UNIT = 0.62

    def construct(self):
        top, bottom = 1.15, -1.35

        marked = VGroup()
        for value in (-4, 0, 4):
            marked.add(Dot(at(value, self.UNIT, top), radius=DOT_R, color=INK if value == 0 else ACCENT))

        pair = VGroup()
        for value, tag in ((-2.0, "x"), (3.0, "y")):
            spot = at(value, self.UNIT, bottom)
            pair.add(Dot(spot, radius=DOT_R, color=ACCENT), math(tag, 24, ACCENT).next_to(spot, DOWN, buff=0.2))

        self.add(
            fit(
                VGroup(
                    real_line((-5.6, 5.6), self.UNIT, top, ticks=range(-5, 6)),
                    marked,
                    span(at(-4, self.UNIT, top), at(0, self.UNIT, top), "|-4| = 4", 0.62, inset=0.07),
                    span(at(0, self.UNIT, top), at(4, self.UNIT, top), "|4| = 4", 0.62, inset=0.07),
                    real_line((-5.6, 5.6), self.UNIT, bottom),
                    pair,
                    span(at(-2, self.UNIT, bottom), at(3, self.UNIT, bottom), "|x - y|", 0.55),
                ),
                self,
            )
        )


class AbsoluteValueGraph(Figure):
    """The graph of |x|, one branch per case of the definition.

    The branches are the two lines of the piecewise definition drawn out, and
    the pair of points at one height is the sign being discarded.
    """

    file = "absolute-value-graph"
    size = (420, 380)
    frame_h = 5.0

    def construct(self):
        axes = plot_axes([-3, 3, 1], [-0.6, 3.2, 1], length=4.4, height=2.8)
        branches = VGroup(
            axes.plot(lambda x: -x, x_range=[-2.8, 0], color=SERIES[1], stroke_width=STROKE),
            axes.plot(lambda x: x, x_range=[0, 2.8], color=ACCENT, stroke_width=STROKE),
        )

        reading = VGroup()
        for value, colour in ((-2.0, SERIES[1]), (2.0, ACCENT)):
            spot = axes.c2p(value, abs(value))
            reading.add(
                guide(spot, axes.c2p(value, 0), color=colour, opacity=0.6),
                guide(spot, axes.c2p(0, abs(value)), color=colour, opacity=0.6),
                Dot(spot, radius=DOT_R, color=colour),
                math(f"{value:g}", 22, colour).next_to(axes.c2p(value, 0), DOWN, buff=0.2),
            )

        self.add(
            fit(
                VGroup(
                    axes,
                    branches,
                    reading,
                    math("y = -x", 24, SERIES[1]).next_to(axes.c2p(-2.6, 2.6), LEFT, buff=0.08),
                    math("y = x", 24, ACCENT).next_to(axes.c2p(2.6, 2.6), RIGHT, buff=0.08),
                    math("2", 22).next_to(axes.c2p(0, 2), LEFT, buff=0.16),
                ),
                self,
            )
        )


class SameSignOrNot(Figure):
    """Why the triangle inequality is ever strict, read as two displacements.

    Laid end to end the same way, the two lengths add and the bound is met
    exactly. Pointing opposite ways they cancel, and the total falls short of
    the sum by twice the overlap.
    """

    file = "same-sign-or-not"
    size = (600, 380)
    frame_h = 5.4

    UNIT = 0.52
    CASES = ((3.0, 5.0, "|3 + 5| = 8"), (3.0, -5.0, "|3 + (-5)| = 2"))

    def construct(self):
        rows = VGroup()
        for k, (first, second, label) in enumerate(self.CASES):
            y = 1.35 - k * 2.75
            start, middle, end = (at(v, self.UNIT, y) for v in (0.0, first, first + second))
            rows.add(
                real_line((-3.5, 9.5), self.UNIT, y),
                Dot(start, radius=DOT_R, color=INK),
                # Left of the mark, clear of the upright dropped from it below.
                math("0", 22).next_to(start, DOWN + LEFT, buff=0.1),
                # The second displacement rides above the first, so a walk that
                # doubles back reads as two steps rather than one crossed line.
                span(start, middle, f"{first:g}", 0.55, INK, both=False),
                span(middle, end, f"{second:g}", 1.2, INK, both=False),
                Dot(end, radius=DOT_R, color=ACCENT),
                span(start, end, label, -0.62),
            )
        self.add(fit(rows, self))


class TriangleInequality(Figure):
    """The inequality the triangle is named for.

    Going out along one vector and then the other is a detour, and the arrow
    straight across is never longer than the two sides it replaces. Equality
    happens only when the two point the same way, leaving no corner to cut.
    """

    file = "triangle-inequality"
    size = (460, 340)
    frame_h = 4.4

    def construct(self):
        origin = point(-1.9, -1.15)
        first, second = point(2.7, 0.55), point(0.55, 2.2)
        corner, tip = origin + first, origin + first + second

        along = arrow(origin, corner, width=STROKE_MID)
        across = arrow(corner, tip, width=STROKE_MID)
        # A hair short of the corner, so its head sits beside v's rather than on it.
        direct = arrow(origin, tip, color=ACCENT, width=STROKE, buff=0.09)

        self.add(
            fit(
                VGroup(
                    along,
                    across,
                    direct,
                    math(r"\lVert \mathbf{u} \rVert", 24).next_to(along.get_center(), DOWN, buff=0.16),
                    math(r"\lVert \mathbf{v} \rVert", 24).next_to(across.get_center(), RIGHT, buff=0.16),
                    math(r"\lVert \mathbf{u} + \mathbf{v} \rVert", 24, ACCENT)
                    .next_to(direct.get_center(), LEFT, buff=0.2),
                ),
                self,
            )
        )
