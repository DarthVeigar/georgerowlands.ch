"""Figures for the vault's `intervals` page.

Every figure here turns on one mark: a filled dot for an endpoint the set
contains and a hollow ring for one it does not. The ring is left unpainted,
since these figures are transparent and there is no background colour to fill
it with, so a segment reaching a hollow end stops at the ring instead.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Circle, Create, Dot, FadeIn, Line, VGroup, VMobject

from figure import Animated, Figure, fit, point
from shapes import arrow, guide
from theme import ACCENT, DOT_R, DOT_SMALL, INK, STROKE, STROKE_THIN, math, text

#: An endpoint is in the set, out of it, or infinitely far off.
IN, OUT, AWAY = "in", "out", "away"


def endpoint(spot: np.ndarray, kind: str, colour: str = ACCENT) -> VMobject:
    """The mark at one end of an interval."""
    if kind == IN:
        return Dot(spot, radius=DOT_R, color=colour)
    return Circle(radius=DOT_R).move_to(spot).set_stroke(colour, width=STROKE_THIN).set_fill(opacity=0)


def stretch(left: np.ndarray, right: np.ndarray, kinds: tuple[str, str], colour: str = ACCENT,
            reach: float = 0.9) -> VGroup:
    """One interval drawn between two positions, with the marks its ends deserve.

    An infinite end runs past the position given and finishes in an arrowhead,
    an excluded end stops at its ring, and an included end runs into its dot.
    """
    away = [left - point(reach, 0), right + point(reach, 0)]
    start = away[0] if kinds[0] == AWAY else left + point(DOT_R if kinds[0] == OUT else 0, 0)
    end = away[1] if kinds[1] == AWAY else right - point(DOT_R if kinds[1] == OUT else 0, 0)

    if kinds == (AWAY, AWAY):
        drawn = VGroup(arrow(start, end, color=colour, width=STROKE, both=True))
    elif kinds[0] == AWAY:
        drawn = VGroup(arrow(end, start, color=colour, width=STROKE))
    elif kinds[1] == AWAY:
        drawn = VGroup(arrow(start, end, color=colour, width=STROKE))
    else:
        drawn = VGroup(Line(start, end).set_stroke(colour, width=STROKE))

    for spot, kind in ((left, kinds[0]), (right, kinds[1])):
        if kind != AWAY:
            drawn.add(endpoint(spot, kind, colour))
    return drawn


class IntervalForms(Figure):
    """The seven forms, all with the same two endpoints, differing only in marks.

    The two uprights are what make the point: every row is bounded by the same
    $a$ and $b$, and the bracket records nothing except whether each of them
    belongs to the set.
    """

    file = "interval-forms"
    size = (540, 430)
    frame_h = 6.2

    FORMS = [
        (r"(a,\, b)", (OUT, OUT)),
        (r"[a,\, b]", (IN, IN)),
        (r"[a,\, b)", (IN, OUT)),
        (r"(a,\, b]", (OUT, IN)),
        (r"(-\infty,\, b]", (AWAY, IN)),
        (r"[a,\, \infty)", (IN, AWAY)),
        (r"(-\infty,\, \infty)", (AWAY, AWAY)),
    ]
    STEP = 0.74
    EDGE = 1.75

    def construct(self):
        top = (len(self.FORMS) - 1) / 2 * self.STEP
        rows = VGroup()
        for k, (notation, kinds) in enumerate(self.FORMS):
            y = top - k * self.STEP
            rows.add(stretch(point(-self.EDGE, y), point(self.EDGE, y), kinds))
            rows.add(math(notation, 24).next_to(point(-3.05, y), LEFT, buff=0))

        uprights = VGroup()
        for x, tag in ((-self.EDGE, "a"), (self.EDGE, "b")):
            uprights.add(guide(point(x, top + 0.42), point(x, -top - 0.42), opacity=0.4))
            uprights.add(math(tag, 24).move_to(point(x, -top - 0.74)))

        self.add(fit(VGroup(uprights, rows), self))


class ClosedUnderLimits(Animated):
    """A sequence inside $(0,1)$ walking to a limit the interval does not have.

    This is what closed means, and why including the endpoints was only ever a
    symptom of it. The same points sit inside $[0,1]$ with their limit included,
    so nothing about the sequence changed, only whether the set caught it.
    """

    file = "closed-under-limits"
    size = (660, 280)
    frame_h = 2.9
    fps = 15

    UNIT = 6.0
    TERMS = 7  # 1/2 down to 1/8, past which the dots would touch

    def at(self, value: float) -> np.ndarray:
        return point(value * self.UNIT - self.UNIT / 2, 0)

    def construct(self):
        left, right = self.at(0.0), self.at(1.0)
        ends = VGroup(endpoint(left, OUT, INK), endpoint(right, OUT, INK))
        self.add(
            Line(left + point(DOT_R, 0), right - point(DOT_R, 0)).set_stroke(INK, width=STROKE),
            ends,
            math("0", 22).next_to(left, DOWN, buff=0.24),
            math("1", 22).next_to(right, DOWN, buff=0.24),
        )
        notation = math("(0,\\, 1)", 26).move_to(point(0, 1.05))
        self.add(notation)
        self.wait(0.4)

        for n in range(2, self.TERMS + 2):
            spot = self.at(1 / n)
            landing = [FadeIn(Dot(spot, radius=DOT_SMALL, color=ACCENT), scale=0.6)]
            if n <= 4:
                landing.append(FadeIn(math(rf"\tfrac{{1}}{{{n}}}", 22, ACCENT).next_to(spot, UP, buff=0.2)))
            self.play(*landing, run_time=0.3)

        # The limit the walk is heading for, which the ring says is not here.
        chase = arrow(self.at(1 / 5) + point(0, 0.42), left + point(0.16, 0.42), color=ACCENT, width=STROKE_THIN)
        self.play(Create(chase), run_time=0.5)
        self.play(ends[0].animate.set_stroke(ACCENT), run_time=0.3)
        self.wait(0.7)

        # Closing the interval catches it, and nothing else has moved.
        self.play(
            FadeIn(endpoint(left, IN, ACCENT), scale=0.6),
            FadeIn(math("[0,\\, 1)", 26).move_to(notation), shift=UP * 0.1),
            notation.animate.set_opacity(0),
            run_time=0.45,
        )
        self.wait(0.9)


class BoundsAttainedOrNot(Figure):
    """The same two bounds twice, attained once and not the other time.

    Whichever brackets are used, $a$ and $b$ are the best bounds there are, so
    the infimum and supremum do not move. All the bracket decides is whether
    they belong to the set, which is whether they are also a minimum and a
    maximum.
    """

    file = "bounds-attained-or-not"
    size = (620, 260)
    frame_h = 3.0

    EDGE = 1.6

    def construct(self):
        rows = VGroup()
        for k, (notation, kinds, ends) in enumerate(
            (
                (r"(a,\, b)", (OUT, OUT), (r"\inf = a", r"\sup = b")),
                (r"[a,\, b]", (IN, IN), (r"\inf = \min = a", r"\sup = \max = b")),
            )
        ):
            y = 0.75 - k * 1.5
            rows.add(stretch(point(-self.EDGE, y), point(self.EDGE, y), kinds))
            rows.add(math(notation, 24).next_to(point(-self.EDGE - 0.55, y), LEFT, buff=0))
            for x, label in ((-self.EDGE, ends[0]), (self.EDGE, ends[1])):
                rows.add(math(label, 22, ACCENT if k else INK).next_to(point(x, y), DOWN, buff=0.28))
        self.add(fit(rows, self))


class CompactOrNot(Figure):
    """Compact means closed and bounded, and each of the two can fail alone.

    An open end lets a sequence approach a value the set does not have, and an
    infinite end lets it escape altogether. Only the first row shuts both doors,
    and in each of the others the mark that fails it is the one thing that
    differs: a ring instead of a dot, or a head instead of an end.
    """

    file = "compact-or-not"
    size = (640, 250)
    frame_h = 2.9

    ROWS = [
        (r"[0,\, 1]", (IN, IN), "compact", True),
        (r"(0,\, 1)", (OUT, OUT), "not closed", False),
        (r"[0,\, \infty)", (IN, AWAY), "not bounded", False),
    ]
    STEP = 0.82
    EDGE = 1.35

    def construct(self):
        rows = VGroup()
        for k, (notation, kinds, verdict, holds) in enumerate(self.ROWS):
            y = self.STEP - k * self.STEP
            rows.add(stretch(point(-self.EDGE, y), point(self.EDGE, y), kinds, reach=0.8))
            rows.add(math(notation, 24).next_to(point(-self.EDGE - 0.42, y), LEFT, buff=0))
            rows.add(text(verdict, 24, ACCENT if holds else INK).next_to(point(self.EDGE + 1.0, y), RIGHT, buff=0))

        self.add(fit(rows, self))
