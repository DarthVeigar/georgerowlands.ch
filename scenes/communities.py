"""Figures for the vault's `communities` page.

The two clustering-coefficient extremes drawn at the same size, since the whole
point is that the centre vertex has the same degree in both and the coefficient
still differs by its full range.
"""

from __future__ import annotations

from manim import DOWN, RIGHT, VGroup

from figure import Figure, fit, point
from shapes import graph_of
from theme import ACCENT, INK, math

#: A centre with three neighbours, used with and without the ring closed.
SPOKES = (point(0.0, 0.0), point(-1.1, 0.9), point(1.1, 0.9), point(0.0, -1.2))
NAMES = ("a", "b", "c", "d")
STAR = [(0, 1), (0, 2), (0, 3)]
RING = [(1, 2), (2, 3), (1, 3)]


class ClusteringCoefficient(Figure):
    """Coefficient one against coefficient zero, at the same degree."""

    file = "clustering-coefficient"
    size = (620, 330)
    frame_h = 4.4

    def construct(self):
        full = graph_of(SPOKES, STAR + RING, labels=NAMES, lit=(0,))
        bare = graph_of(SPOKES, STAR, labels=NAMES, lit=(0,))
        left = VGroup(full, math(r"C(a) = 1", 30, ACCENT).next_to(full, DOWN, buff=0.32))
        right = VGroup(bare, math(r"C(a) = 0", 30, INK).next_to(bare, DOWN, buff=0.32))
        self.add(fit(VGroup(left, right).arrange(RIGHT, buff=1.2), self))
