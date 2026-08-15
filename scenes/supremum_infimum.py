"""Figures for the vault's `supremum-and-infimum` page.

The page's whole subject is a bound that need not be an element, so every
figure here turns on the same mark the intervals figures do: a filled dot for
a number the set contains and a hollow ring for one it does not. The rays of
bounds are closed at exactly the point the set is open at, which is the
distinction the notions were invented for.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, UP, Dot, Line, ValueTracker, VGroup, always_redraw

from figure import Animated, Figure, fit, point
from shapes import AWAY, IN, OUT, arrow, at, guide, real_line, stretch
from theme import ACCENT, DOT_R, INK, STROKE_MID, STROKE_THIN, math, text


class BoundsAsRays(Figure):
    """The two sets of bounds, and where each of them stops.

    Anything above an upper bound is another one, so the upper bounds run off
    to the right as a whole ray. What matters is the end they start at: it is
    closed even though the set is open there, because the supremum is itself an
    upper bound. That end is the supremum, and the other is the infimum.
    """

    file = "bounds-as-rays"
    size = (620, 320)
    frame_h = 4.2

    EDGE = 1.35

    def construct(self):
        middle, above = 0.0, 1.15
        left, right = point(-self.EDGE, middle), point(self.EDGE, middle)

        rays = VGroup(
            stretch(point(-self.EDGE, above), point(-self.EDGE, above), (AWAY, IN), INK, reach=2.4),
            stretch(point(self.EDGE, above), point(self.EDGE, above), (IN, AWAY), INK, reach=2.4),
        )

        self.add(
            fit(
                VGroup(
                    real_line((-4.0, 4.0), 1.0, middle),
                    stretch(left, right, (OUT, OUT)),
                    rays,
                    text("lower bounds", 22).next_to(point(-self.EDGE - 1.2, above), UP, buff=0.22),
                    text("upper bounds", 22).next_to(point(self.EDGE + 1.2, above), UP, buff=0.22),
                    math("A", 26, ACCENT).next_to(point(0, middle), DOWN, buff=0.3),
                    math(r"\inf A", 24).next_to(left, DOWN, buff=0.3),
                    math(r"\sup A", 24).next_to(right, DOWN, buff=0.3),
                    guide(left, point(-self.EDGE, above), opacity=0.4),
                    guide(right, point(self.EDGE, above), opacity=0.4),
                ),
                self,
            )
        )


class EpsilonCharacterization(Animated):
    """Shaving anything at all off the supremum stops it bounding the set.

    That is what least means, said in a form a single element can settle. The
    supremum here is never reached, and still nothing below it is an upper
    bound, because the set has already crept past whatever was shaved off.
    """

    file = "epsilon-characterization"
    size = (660, 280)
    frame_h = 2.8
    fps = 15

    UNIT = 5.0
    #: The shave stops well short of zero. Taken all the way, the measured gap
    #: closes to nothing and its two arrowheads meet in a blob, with every label
    #: piled on the same point, which shows less than the wider gap does.
    START, END = 0.62, 0.22
    SPAN_Y = 0.52

    def at(self, value: float) -> np.ndarray:
        return point(value * self.UNIT - self.UNIT / 2, 0)

    def construct(self):
        top = self.at(1.0)
        margin = ValueTracker(self.START)

        def edge() -> np.ndarray:
            return self.at(1.0 - margin.get_value())

        def witness() -> np.ndarray:
            return self.at(1.0 - margin.get_value() / 2)

        # No LaTeX inside an updater: every label is built once and only moved.
        cut = always_redraw(lambda: Line(edge() + point(0, -0.2), edge() + point(0, 0.2))
                            .set_stroke(INK, width=STROKE_THIN))
        span = always_redraw(lambda: arrow(edge() + point(0, self.SPAN_Y), top + point(0, self.SPAN_Y),
                                           color=ACCENT, width=STROKE_MID, both=True))
        found = always_redraw(lambda: Dot(witness(), radius=DOT_R, color=ACCENT))

        gap = math(r"\varepsilon", 24, ACCENT)
        gap.add_updater(lambda m: m.next_to((edge() + top) / 2 + point(0, self.SPAN_Y), UP, buff=0.08))
        shaved = math(r"1 - \varepsilon", 22)
        shaved.add_updater(lambda m: m.next_to(edge(), DOWN, buff=0.24))
        # Above the line, where the shrinking gap leaves room the underside does not.
        member = math("a", 22, ACCENT)
        member.add_updater(lambda m: m.next_to(witness(), UP, buff=0.1))

        self.add(
            stretch(self.at(0.0), top, (OUT, OUT)),
            math("0", 22).next_to(self.at(0.0), DOWN, buff=0.24),
            math(r"\sup A = 1", 24, ACCENT).move_to(top + point(0.15, 1.12)),
            cut,
            span,
            found,
            gap,
            shaved,
            member,
        )
        self.wait(0.5)
        self.play(margin.animate.set_value(self.END), run_time=2.4, rate_func=lambda t: t)
        self.wait(0.9)


class AddingSets(Figure):
    """Adding two sets adds their extremes, and nothing more happens.

    Every sum lands between the two sums of endpoints, and both of those are
    reached, so the supremum of the sum is the sum of the suprema.
    """

    file = "adding-sets"
    size = (600, 340)
    frame_h = 4.4

    UNIT = 0.72
    ROWS = [("A", 1.0, 2.0), ("B", 3.0, 5.0), ("A + B", 4.0, 7.0)]

    def construct(self):
        rows = VGroup()
        for k, (tag, low, high) in enumerate(self.ROWS):
            y = 1.35 - k * 1.35
            left, right = at(low, self.UNIT, y), at(high, self.UNIT, y)
            rows.add(
                real_line((-0.6, 8.0), self.UNIT, y),
                stretch(left, right, (IN, IN)),
                # Clear of the line's own arrowhead, which reaches past the span.
                math(tag, 26, ACCENT if k == 2 else INK).next_to(point(-1.15, y), LEFT, buff=0),
                math(f"{low:g}", 22).next_to(left, DOWN, buff=0.26),
                math(f"{high:g}", 22).next_to(right, DOWN, buff=0.26),
            )

        # The two sums, carried down from the rows they come from.
        for value, sum_of in ((4.0, "1 + 3"), (7.0, "2 + 5")):
            spot = at(value, self.UNIT, 1.35 - 2 * 1.35)
            rows.add(math(sum_of, 20, ACCENT).next_to(spot, DOWN, buff=0.62))
            rows.add(guide(spot + point(0, -0.42), spot + point(0, -0.28), color=ACCENT, opacity=0.5))
        self.add(fit(rows, self))
