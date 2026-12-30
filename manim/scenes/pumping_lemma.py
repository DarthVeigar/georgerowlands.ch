"""Figures for the vault's `pumping-lemma` page.

The parts y, x and z are words and not single letters, so each of them is a
wavy line that passes through states we don't show. The loop is purple.
"""

from __future__ import annotations

import numpy as np
from manim import LEFT, Circle, VGroup

from figure import Figure, fit, point
from shapes import arrow, squiggle
from theme import ACCENT, INK, STROKE_MID, STROKE_THIN, math, outline


class PumpingLoop(Figure):
    """A long word split into y, x and z, where x leads from the state p back to p."""

    file = "pumping-loop"
    size = (520, 230)
    frame_h = 3.4

    def construct(self):
        start, p, final = point(-2.6, 0), point(0, 0), point(2.6, 0)

        def rim(degrees: float) -> np.ndarray:
            return p + 0.42 * point(np.cos(np.radians(degrees)), np.sin(np.radians(degrees)))

        drawn = VGroup(arrow(start + 1.05 * LEFT, start + 0.4 * LEFT, width=STROKE_MID))
        drawn.add(squiggle(start, p, 6, buff=0.42), squiggle(p, final, 11, buff=0.42))
        drawn.add(squiggle(rim(125), rim(55), 21, handles=(point(-1.5, 2.1), point(1.5, 2.1)), color=ACCENT))
        for spot, name, colour in ((start, "q_0", INK), (p, "p", ACCENT), (final, "q_f", INK)):
            drawn.add(outline(Circle(radius=0.36).move_to(spot), STROKE_THIN, colour))
            drawn.add(math(name, 28, colour).move_to(spot))
        drawn.add(outline(Circle(radius=0.3).move_to(final), STROKE_THIN, INK))
        for words, spot, colour in (("y", (start + p) / 2 + point(0, 0.38), INK), ("x", point(0, 1.02), ACCENT),
                                    ("z", (p + final) / 2 + point(0, 0.38), INK),
                                    (r"|yx| \leq n_0", point(-1.7, -0.75), INK),
                                    (r"|x| \geq 1 \text{ (the loop)}", point(0.35, -0.75), ACCENT)):
            drawn.add(math(words, 30 if len(words) == 1 else 26, colour).move_to(spot))
        self.add(fit(drawn, self))
