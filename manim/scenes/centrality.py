"""Figures for the vault's `centrality` page.

The star and the ring are the two extremes of Freeman's network centralization,
so they are drawn side by side at the same scale: one vertex holding everything
against every vertex holding the same.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, RIGHT, VGroup

from figure import Figure, fit, point
from shapes import graph_of
from theme import ACCENT, INK, text


def ring(count: int, radius: float) -> tuple[np.ndarray, ...]:
    return tuple(
        point(radius * np.sin(2 * np.pi * k / count), radius * np.cos(2 * np.pi * k / count))
        for k in range(count)
    )


class StarAndRing(Figure):
    """Centralization 1 and centralization 0, at the same size."""

    file = "star-and-ring"
    size = (640, 340)
    frame_h = 4.4

    def construct(self):
        rim = ring(6, 1.3)

        star = graph_of(
            (point(0.0, 0.0), *rim),
            [(0, k + 1) for k in range(6)],
            labels=("",) * 7,
            outside=True,
            lit=(0,),
        )
        loop = graph_of(
            rim,
            [(k, (k + 1) % 6) for k in range(6)],
            labels=("",) * 6,
            outside=True,
        )

        left = VGroup(star, text("star: centralization 1", 26, ACCENT).next_to(star, DOWN, buff=0.3))
        right = VGroup(loop, text("ring: centralization 0", 26, INK).next_to(loop, DOWN, buff=0.3))
        self.add(fit(VGroup(left, right).arrange(RIGHT, buff=1.1), self))
