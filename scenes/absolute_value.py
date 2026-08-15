"""Figures for the vault's `absolute-value` page.

The page makes one claim several times over: the absolute value is a distance.
So the first figure reads it off the line, the second off the graph, and the
last two are the triangle inequality, once as the cancellation that makes it
strict and once as the triangle it is named after.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, DashedVMobject, Dot, FadeIn, Line, Transform, VGroup

from figure import Animated, Figure, fit, point
from shapes import arrow, at, endpoint, guide, plot_axes, real_line
from theme import ACCENT, DOT_R, GUIDE, INK, STROKE, STROKE_MID, STROKE_THIN, math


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


class AbsoluteValueGraph(Animated):
    """The graph of |x| as the graph of x with its lower half folded up.

    Halfway through the fold the moving branch lies flat on the axis, which is
    the mirror it is being reflected in. What is left behind dashed is the only
    part of $y = x$ the absolute value throws away.
    """

    file = "absolute-value-graph"
    size = (440, 400)
    frame_h = 5.6
    fps = 15

    REACH = 2.6

    def construct(self):
        axes = plot_axes([-3, 3, 1], [-3, 3, 1], length=4.4, height=4.4)
        rising = axes.plot(lambda x: x, x_range=[0, self.REACH], color=INK, stroke_width=STROKE)
        falling = axes.plot(lambda x: x, x_range=[-self.REACH, 0], color=INK, stroke_width=STROKE)
        naming = math("y = x", 24).next_to(axes.c2p(self.REACH, self.REACH), UP + RIGHT, buff=0.05)

        self.add(axes, rising, falling, naming)
        self.wait(0.6)

        # A straight morph from (x, x) to (x, -x) passes through (x, 0), so the
        # branch folds flat onto the axis and comes back up the other side.
        ghost = DashedVMobject(falling.copy(), num_dashes=22).set_stroke(INK, width=GUIDE, opacity=0.5)
        self.add(ghost)
        self.play(
            Transform(falling, axes.plot(lambda x: -x, x_range=[-self.REACH, 0], color=ACCENT, stroke_width=STROKE)),
            rising.animate.set_color(ACCENT),
            naming.animate.set_color(ACCENT),
            run_time=1.3,
        )
        self.play(
            FadeIn(math("y = -x", 24, ACCENT).next_to(axes.c2p(-self.REACH, self.REACH), UP + LEFT, buff=0.05)),
            FadeIn(math("y = |x|", 26, ACCENT).move_to(axes.c2p(1.5, -1.7))),
            run_time=0.4,
        )
        self.wait(0.9)


class DerivativeOfAbsoluteValue(Figure):
    """The slope of |x| above and the slope itself below.

    Every point but one has a slope, and the two answers never approach each
    other on the way in, so the jump at the origin is not a gap to be filled.
    """

    file = "derivative-of-absolute-value"
    size = (420, 460)
    frame_h = 6.4

    REACH = 2.4

    def construct(self):
        above = plot_axes([-3, 3, 1], [-0.5, 2.9, 1], length=4.0, height=2.3).move_to(point(0, 1.35))
        below = plot_axes([-3, 3, 1], [-1.8, 1.8, 1], length=4.0, height=2.0).move_to(point(0, -1.4))
        # The jump sits exactly on x = 0, so a vertical axis there would run
        # straight through both rings. The panels are aligned instead.
        below.get_y_axis().set_opacity(0)

        graph = VGroup(
            above.plot(abs, x_range=[-self.REACH, 0], color=ACCENT, stroke_width=STROKE),
            above.plot(abs, x_range=[0, self.REACH], color=ACCENT, stroke_width=STROKE),
        )

        # Hollow at both ends, since the derivative has no value at the origin
        # rather than an awkward one.
        slope = VGroup()
        for side, height in ((-1, -1), (1, 1)):
            start, stop = below.c2p(0, height), below.c2p(side * self.REACH, height)
            slope.add(Line(start + point(side * DOT_R, 0), stop).set_stroke(ACCENT, width=STROKE))
            slope.add(endpoint(start, False))

        self.add(
            fit(
                VGroup(
                    above,
                    below,
                    graph,
                    slope,
                    math("|x|", 24, ACCENT).next_to(above.c2p(self.REACH, self.REACH), RIGHT, buff=0.1),
                    math(r"\tfrac{d}{dx}|x|", 24, ACCENT).next_to(below.c2p(self.REACH, 1), RIGHT, buff=0.1),
                    math("1", 20).next_to(below.c2p(0, 1), LEFT, buff=0.22),
                    math("-1", 20).next_to(below.c2p(0, -1), RIGHT, buff=0.22),
                ),
                self,
            )
        )


class NoTangentAtZero(Figure):
    """Why the origin has no derivative: it has too many candidates.

    A tangent is the one line the graph settles on, and here every slope from
    $-1$ to $1$ gives a line touching the corner without crossing it. The two
    extremes are the one-sided limits of the difference quotient, and they are
    the reason the two-sided one does not exist.
    """

    file = "no-tangent-at-zero"
    size = (440, 330)
    frame_h = 4.4

    REACH = 2.2

    def construct(self):
        axes = plot_axes([-2.6, 2.6, 1], [-1.9, 2.4, 1], length=4.4, height=3.4)
        # Short enough to stay inside the frame: the fan is about the slopes it
        # takes at the corner, not about how far the lines run.
        fan = VGroup(
            *(
                axes.plot(lambda x, m=slope: m * x, x_range=[-1.6, 1.6])
                .set_stroke(INK, width=STROKE_THIN, opacity=0.55)
                for slope in (-1.0, -0.5, 0.0, 0.5, 1.0)
            )
        )
        graph = VGroup(
            axes.plot(abs, x_range=[-self.REACH, 0], color=ACCENT, stroke_width=STROKE),
            axes.plot(abs, x_range=[0, self.REACH], color=ACCENT, stroke_width=STROKE),
        )
        self.add(
            fit(
                VGroup(
                    fan,
                    axes,
                    graph,
                    Dot(axes.c2p(0, 0), radius=DOT_R, color=ACCENT),
                    math("|x|", 24, ACCENT).next_to(axes.c2p(self.REACH, self.REACH), UP + RIGHT, buff=0.05),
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
    #: `inner-product` states the same inequality for norms and proves it,
    #: so it embeds this rather than keeping a second drawing of one triangle.
    also = ("inner-product",)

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
                    math(r"\lVert \mathbf{x} \rVert", 24).next_to(along.get_center(), DOWN, buff=0.16),
                    math(r"\lVert \mathbf{y} \rVert", 24).next_to(across.get_center(), RIGHT, buff=0.16),
                    math(r"\lVert \mathbf{x} + \mathbf{y} \rVert", 24, ACCENT)
                    .next_to(direct.get_center(), LEFT, buff=0.2),
                ),
                self,
            )
        )
