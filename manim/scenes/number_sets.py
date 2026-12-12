"""Figures for the vault's `number-sets` page.

The page says the same thing twice, and each figure takes one of the readings.
The nested ellipses are the containment, five sets each sitting inside the next
with a representative number in every ring. The chain is the reason for the
containment, four operations that fail and the four extensions that repair them.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, Dot, Ellipse, FadeIn, RoundedRectangle, VGroup

from figure import Animated, Figure, fit, point
from shapes import arrow, at, guide, real_line
from theme import ACCENT, DOT_R, INK, STROKE_MID, STROKE_THIN, math, outline, text


class NestedSets(Figure):
    """The five number sets, each inside the next, with a member of every ring.

    The rings are what the figure is for. A number in one of them is in every
    set outside it and in none inside it, so where a number sits says exactly
    which extensions were needed to reach it. Only one ring has a name of its
    own, and it is written in it.
    """

    file = "number-sets-venn"
    size = (620, 380)
    frame_h = 5.8

    #: Name, half-width, half-height and centre of each ellipse, outermost first.
    RINGS = [
        (r"\mathbb{R}", 3.5, 1.95, -0.3),
        (r"\mathbb{Q}", 2.5, 1.45, -1.0),
        (r"\mathbb{Z}", 1.7, 1.0, -1.5),
        (r"\mathbb{N}", 0.95, 0.575, -1.9),
    ]

    def construct(self):
        box = outline(RoundedRectangle(width=8.8, height=5.2, corner_radius=0.2), STROKE_THIN)
        ovals = [
            Ellipse(width=2 * half_w, height=2 * half_h).move_to(point(middle, 0))
            for _, half_w, half_h, middle in self.RINGS
        ]

        names = VGroup(
            math(r"\mathbb{C}", 30).move_to(point(0, 2.32)),
            # The one ring the page gives a name of its own, named in it, and
            # in words to match the rings on the algebraic figure.
            text("irrational", 26).move_to(point(2.0, 0.95)),
        )
        for tag, _, half_h, middle in self.RINGS:
            # Just inside the top of its own ellipse, which is the one strip of
            # each ring that no smaller ellipse reaches into.
            names.add(math(tag, 30).move_to(point(middle, half_h - 0.26)))

        members = VGroup()
        for tag, spot in (("3", (-1.9, -0.2)), ("-2", (-0.35, -0.15)), (r"\tfrac{1}{2}", (0.85, -0.15)),
                          (r"\sqrt{2}", (2.3, 0.3)), (r"\pi", (2.3, -0.45)), ("3i", (3.5, -1.75))):
            members.add(math(tag, 26, ACCENT).move_to(point(*spot)))

        self.add(fit(VGroup(box, *(outline(o, STROKE_THIN) for o in ovals), names, members), self))


class AlgebraicAndTranscendental(Figure):
    """A second cut through the reals, which does not line up with the first.

    Every rational is algebraic and so is $\\sqrt{2}$, which is not rational, so
    the two cuts are genuinely different. Transcendental is the outer ring, the
    reals that are a root of no polynomial with rational coefficients, and the
    implication runs one way only: transcendental forces irrational, and
    irrational forces nothing.
    """

    file = "algebraic-and-transcendental"
    size = (560, 360)
    frame_h = 4.9

    def construct(self):
        reals = Ellipse(width=6.8, height=3.8).move_to(point(-0.2, 0))
        algebraic = Ellipse(width=4.8, height=2.8).move_to(point(-0.9, 0))
        rationals = Ellipse(width=2.7, height=1.6).move_to(point(-1.5, 0))

        members = VGroup()
        # The polynomial is why the number above it is in this ring, so it is
        # marked like the number rather than set apart from it.
        for tag, spot, size in (("3", (-1.95, -0.18), 26), (r"\tfrac{1}{2}", (-1.05, -0.18), 26),
                                (r"\sqrt{2}", (0.75, 0.12), 26), ("x^2 - 2", (0.75, -0.52), 22),
                                (r"\pi", (2.4, 0.35), 26), ("e", (2.4, -0.35), 26)):
            members.add(math(tag, size, ACCENT).move_to(point(*spot)))

        self.add(
            fit(
                VGroup(
                    outline(reals, STROKE_THIN),
                    outline(algebraic, STROKE_THIN),
                    outline(rationals, STROKE_THIN),
                    math(r"\mathbb{Q}", 28).move_to(point(-1.5, 0.54)),
                    text("algebraic", 26).move_to(point(-0.9, 1.14)),
                    math(r"\mathbb{R}", 28).move_to(point(-0.2, 1.64)),
                    text("transcendental", 26).move_to(point(-0.2, -1.5)),
                    members,
                ),
                self,
            )
        )


class ClosureChain(Animated):
    """Each extension arriving as the repair for one operation that fails.

    The expression above an arrow has no answer in the set on its left, and the
    number below the arrow is the answer it gains on the right. Read end to end,
    the chain of five sets is not a list but a sequence of forced repairs.
    """

    file = "closure-chain"
    size = (720, 220)
    frame_h = 2.6
    fps = 15

    #: The set reached, the expression that has no answer before it, and the
    #: answer it acquires.
    STEPS = [
        (r"\mathbb{Z}", "2 - 4", "-2"),
        (r"\mathbb{Q}", r"1 \div 4", r"\tfrac{1}{4}"),
        (r"\mathbb{R}", "x^2 = 2", r"\sqrt{2}"),
        (r"\mathbb{C}", "x^2 = -1", "i"),
    ]
    PITCH = 2.0

    def construct(self):
        places = [point((k - 2) * self.PITCH, 0) for k in range(len(self.STEPS) + 1)]

        self.add(math(r"\mathbb{N}", 32).move_to(places[0]))
        self.wait(0.4)

        for k, (reached, failing, gained) in enumerate(self.STEPS):
            middle = (places[k] + places[k + 1]) / 2
            self.play(FadeIn(math(failing, 24).move_to(middle + point(0, 0.72)), shift=DOWN * 0.12), run_time=0.36)
            self.play(
                FadeIn(arrow(places[k], places[k + 1], width=STROKE_MID, buff=0.42), shift=LEFT * 0.12),
                FadeIn(math(reached, 32).move_to(places[k + 1]), scale=0.8),
                run_time=0.34,
            )
            self.play(FadeIn(math(gained, 26, ACCENT).move_to(middle + point(0, -0.72)), scale=0.7), run_time=0.32)

        self.wait(0.7)


class RealNumberLine(Figure):
    """Every point of the line is a real number, rational or not.

    The two kinds are interleaved with no pattern a drawing can show, which is
    the honest picture: neither kind occupies a stretch of its own.
    """

    file = "real-number-line"
    size = (640, 280)
    frame_h = 3.4

    UNIT = 0.85
    #: Value, label and which of the two rows above the line it is written on.
    MARKS = [
        (-3.5, r"-\tfrac{7}{2}", 0),
        (-0.5, r"-\tfrac{1}{2}", 1),
        (0.5, r"\tfrac{1}{2}", 0),
        (float(np.sqrt(2)), r"\sqrt{2}", 1),
        (float(np.e), "e", 0),
        (float(np.pi), r"\pi", 1),
    ]
    RATIONAL = frozenset({0, 1, 2})

    def construct(self):
        drawing = VGroup(real_line((-4.2, 4.2), self.UNIT, ticks=range(-4, 5)))
        for index, (value, tag, row) in enumerate(self.MARKS):
            colour = INK if index in self.RATIONAL else ACCENT
            spot = at(value, self.UNIT)
            label = math(tag, 24, colour).move_to(point(value * self.UNIT, 0.72 + row * 0.62))
            drawing.add(guide(spot, label.get_bottom(), color=colour, opacity=0.45))
            drawing.add(Dot(spot, radius=DOT_R, color=colour), label)
        self.add(fit(drawing, self))
