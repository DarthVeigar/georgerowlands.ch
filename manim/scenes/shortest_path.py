"""Figures for the vault's `shortest-path` page.

The distances are lengths of whole paths and not of single edges, so they are
drawn as wavy lines. The direct way is purple and the detour orange.
"""

from __future__ import annotations

from manim import DOWN, Circle, VGroup

from figure import Figure, fit, point
from shapes import squiggle
from theme import ACCENT, INK, SECOND, STROKE_THIN, math, math_parts, outline


class TriangleInequality(Figure):
    """The shortest path from u to v, and the detour over w."""

    file = "triangle-inequality"
    size = (480, 300)
    frame_h = 4.4

    def construct(self):
        spots = {"u": point(-2.4, -0.9), "v": point(2.4, -0.9), "w": point(0.3, 1.3)}
        drawn = VGroup()
        for x, y, seed, colour, aside in (("u", "v", 8, ACCENT, point(0, -0.45)),
                                          ("u", "w", 5, SECOND, point(-0.75, 0.4)),
                                          ("w", "v", 16, SECOND, point(0.8, 0.35))):
            drawn.add(squiggle(spots[x], spots[y], seed, color=colour, buff=0.42))
            drawn.add(math(f"d({x}, {y})", 30, colour).move_to((spots[x] + spots[y]) / 2 + aside))
        for name, spot in spots.items():
            drawn.add(outline(Circle(radius=0.34).move_to(spot), STROKE_THIN, INK), math(name, 30).move_to(spot))
        words = math_parts([("d(u, v)", ACCENT), (r"\, \leq \,", INK), ("d(u, w) + d(w, v)", SECOND)], 32)
        self.add(fit(VGroup(drawn, words.next_to(drawn, DOWN, buff=0.3).set_x(0)), self))
