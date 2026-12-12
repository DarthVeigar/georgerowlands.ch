"""Figures for the vault's `real-numbers` page.

The page is about the two things $\\mathbb{R}$ has that $\\mathbb{Q}$ does not,
so the completeness figure draws the same two sets in both and changes exactly
one mark, and the Archimedean figure walks the short stick along until it
passes. The other two draw consequences of the order axioms: the reversal a
negative multiplier causes, and the trade Young's inequality buys with its
free parameter.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Create, Dot, FadeIn, Line, VGroup

from figure import Animated, Figure, fit, point
from shapes import arrow, at, curved_arrow, endpoint, guide, plot_axes, real_line
from theme import ACCENT, DOT_R, INK, SERIES, STROKE, STROKE_MID, STROKE_THIN, math

ROOT_TWO = float(np.sqrt(2.0))


class Completeness(Figure):
    """The same two sets in both number systems, differing by one mark.

    Every rational at most $\\sqrt{2}$ sits in $A$ and every one at least it
    sits in $B$, and completeness demands a number between the two. In
    $\\mathbb{R}$ there is one. In $\\mathbb{Q}$ the seam is empty, which is the
    single property separating the two lines.
    """

    file = "completeness"
    size = (560, 320)
    frame_h = 4.2

    UNIT = 5.2

    def place(self, value: float, y: float) -> np.ndarray:
        return point((value - 1.5) * self.UNIT, y)

    def construct(self):
        rows = VGroup()
        for k, (system, found) in enumerate(((r"\mathbb{R}", True), (r"\mathbb{Q}", False))):
            y = 0.95 - k * 1.9
            gap = 0.11
            # Two colours, since these are two sets rather than one segment
            # with a nick in it.
            rows.add(
                Line(self.place(1.0, y), self.place(2.0, y)).set_stroke(INK, width=STROKE_THIN, opacity=0.4),
                Line(self.place(1.0, y), self.place(ROOT_TWO, y) - point(gap, 0)).set_stroke(INK, width=STROKE),
                Line(self.place(ROOT_TWO, y) + point(gap, 0), self.place(2.0, y)).set_stroke(SERIES[1], width=STROKE),
                Dot(self.place(1.0, y), radius=DOT_R, color=INK),
                Dot(self.place(2.0, y), radius=DOT_R, color=SERIES[1]),
                math("A", 26).next_to(self.place(1.2, y), UP, buff=0.24),
                math("B", 26, SERIES[1]).next_to(self.place(1.75, y), UP, buff=0.24),
                math("1", 22).next_to(self.place(1.0, y), DOWN, buff=0.24),
                math("2", 22).next_to(self.place(2.0, y), DOWN, buff=0.24),
                math(system, 28).next_to(self.place(1.0, y), LEFT, buff=0.55),
                endpoint(self.place(ROOT_TWO, y), found),
            )
            if found:
                rows.add(math("c", 22, ACCENT).next_to(self.place(ROOT_TWO, y), DOWN, buff=0.26))
        self.add(fit(rows, self))


class ArchimedeanProperty(Animated):
    """A short step laid end to end until it passes a given point.

    No length is infinitely small next to another, which is what stops the
    walk from stalling short. Every argument that chooses $n$ large enough is
    this figure.
    """

    file = "archimedean-property"
    size = (660, 280)
    frame_h = 3.4
    fps = 15

    UNIT = 0.85
    STEP = 1.3
    TARGET = 5.4
    SHIFT = -3.1

    def at(self, value: float) -> np.ndarray:
        return point(value * self.UNIT + self.SHIFT, 0)

    def construct(self):
        mark = self.at(self.TARGET)
        self.add(
            real_line((0.0, 7.4), self.UNIT).shift(point(self.SHIFT, 0)),
            Dot(self.at(0.0), radius=DOT_R, color=INK),
            math("0", 22).next_to(self.at(0.0), DOWN, buff=0.24),
            Dot(mark, radius=DOT_R, color=INK),
            math("y", 24).next_to(mark, DOWN, buff=0.24),
            guide(mark, mark + point(0, 1.5), opacity=0.45),
        )
        self.wait(0.5)

        reached = 0.0
        for n in range(1, 6):
            nxt = reached + self.STEP
            hop = curved_arrow(
                self.at(reached) + point(0.06, 0.1),
                self.at(nxt) - point(0.06, -0.1),
                angle=-0.9,
                color=ACCENT,
                opacity=0.85,
            )
            grown = Line(self.at(0.0), self.at(nxt)).set_stroke(ACCENT, width=STROKE)
            extras = [Create(hop), FadeIn(grown)]
            if n == 1:
                extras.append(FadeIn(math("x", 24, ACCENT).next_to(hop, UP, buff=0.08)))
            self.play(*extras, run_time=0.45)
            reached = nxt

        self.play(
            FadeIn(Dot(self.at(reached), radius=DOT_R, color=ACCENT), scale=0.6),
            FadeIn(math("nx", 24, ACCENT).next_to(self.at(reached), DOWN, buff=0.24)),
            run_time=0.4,
        )
        self.wait(0.9)


class NegationReversesOrder(Figure):
    """Multiplying by a negative number turns the line around.

    The two arrows cross, and the crossing is the whole content of the rule:
    the number that was on the right comes back on the left.
    """

    file = "negation-reverses-order"
    size = (560, 300)
    frame_h = 4.0

    UNIT = 1.0
    VALUES = ((1.2, "a"), (2.8, "b"))

    def construct(self):
        top, bottom = 1.0, -1.0
        drawing = VGroup(real_line((-3.8, 3.8), self.UNIT, top), real_line((-3.8, 3.8), self.UNIT, bottom))
        for value, tag in self.VALUES:
            above, below = at(value, self.UNIT, top), at(-value, self.UNIT, bottom)
            drawing.add(
                Dot(above, radius=DOT_R, color=ACCENT),
                Dot(below, radius=DOT_R, color=ACCENT),
                math(tag, 24, ACCENT).next_to(above, UP, buff=0.18),
                math(f"-{tag}", 24, ACCENT).next_to(below, DOWN, buff=0.18),
                arrow(above + point(0, -0.22), below + point(0, 0.22), color=INK, width=STROKE_THIN),
            )

        for y, tag in ((top, r"a \leq b"), (bottom, r"-b \leq -a")):
            drawing.add(math(tag, 24).move_to(point(-3.0 if y == top else 3.0, y + 0.55)))
        for y in (top, bottom):
            drawing.add(Dot(at(0, self.UNIT, y), radius=DOT_R, color=INK))
        self.add(fit(drawing, self))


class YoungsInequality(Figure):
    """What the free parameter buys, plotted for the page's own numbers.

    The bound $\\varepsilon a^2 + \\tfrac{1}{\\varepsilon} b^2$ is valid at every
    $\\varepsilon$, and equals $2|ab|$ at exactly one of them. Moving away from
    that point loosens the bound, which is the price of making one of the two
    terms as small as it needs to be.
    """

    file = "youngs-inequality"
    size = (460, 380)
    frame_h = 5.0

    A, B = 3.0, 4.0
    SHOWN = (0.75, 1.0, 4 / 3)

    def bound(self, eps: float) -> float:
        return eps * self.A**2 + self.B**2 / eps

    def construct(self):
        axes = plot_axes([0, 4, 1], [0, 44, 10], length=4.2, height=3.2)
        curve = axes.plot(self.bound, x_range=[0.45, 3.9], color=ACCENT, stroke_width=STROKE)

        tight = 2 * self.A * self.B
        floor = Line(axes.c2p(0, tight), axes.c2p(3.9, tight)).set_stroke(INK, width=STROKE_MID)

        marks = VGroup()
        for eps in self.SHOWN:
            spot = axes.c2p(eps, self.bound(eps))
            marks.add(guide(spot, axes.c2p(eps, 0), color=ACCENT, opacity=0.5), Dot(spot, radius=DOT_R, color=ACCENT))

        self.add(
            fit(
                VGroup(
                    axes,
                    floor,
                    curve,
                    marks,
                    math(r"\varepsilon a^2 + \tfrac{1}{\varepsilon} b^2", 24, ACCENT)
                    .next_to(axes.c2p(3.5, self.bound(3.5)), RIGHT, buff=0.05),
                    math("2|ab|", 24).next_to(axes.c2p(0, tight), LEFT, buff=0.15),
                    math(r"\varepsilon", 24).next_to(axes.c2p(4, 0), DOWN + RIGHT, buff=0.06),
                    math(r"\tfrac{4}{3}", 22, ACCENT).next_to(axes.c2p(4 / 3, 0), DOWN, buff=0.2),
                ),
                self,
            )
        )
