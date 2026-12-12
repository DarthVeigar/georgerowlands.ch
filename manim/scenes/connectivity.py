"""Figures for the vault's `connectivity` page.

One graph drawn twice, once with its bridge accented and once with its
articulation points accented, so the reader can see that the two notions pick out
different things on the same structure.
"""

from __future__ import annotations

from manim import DOWN, RIGHT, VGroup

from figure import Figure, fit, point
from shapes import graph_of
from theme import ACCENT, INK, text

#: Two triangles joined by a single edge, so 3-4 is the only bridge and both
#: of its endpoints are articulation points.
SPOTS = (
    point(-2.6, 0.9),   # 0
    point(-2.6, -0.9),  # 1
    point(-1.3, 0.0),   # 2  an articulation point
    point(0.2, 0.0),    # 3  an articulation point
    point(1.5, 0.9),    # 4
    point(1.5, -0.9),   # 5
)
EDGES = [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5)]


class BridgeAndCutVertices(Figure):
    """The one bridge, and the two vertices whose removal disconnects the graph."""

    file = "bridge-and-cut-vertices"
    size = (660, 320)
    frame_h = 4.2

    def construct(self):
        bridge = graph_of(SPOTS, EDGES, accents=[(2, 3)])
        cuts = graph_of(SPOTS, EDGES, lit=(2, 3))
        left = VGroup(bridge, text("the bridge", 26, ACCENT).next_to(bridge, DOWN, buff=0.34))
        right = VGroup(cuts, text("the articulation points", 26, ACCENT).next_to(cuts, DOWN, buff=0.34))
        self.add(fit(VGroup(left, right).arrange(RIGHT, buff=1.0), self))


class InternallyDisjointPaths(Figure):
    """Three routes from u to v sharing no interior vertex, so no separator
    smaller than three can split them."""

    file = "internally-disjoint-paths"
    size = (560, 320)
    frame_h = 4.2

    def construct(self):
        spots = (
            point(-2.3, 0.0),   # 0 u
            point(2.3, 0.0),    # 1 v
            point(0.0, 1.3),    # 2
            point(0.0, 0.0),    # 3
            point(0.0, -1.3),   # 4
        )
        edges = [(0, 2), (2, 1), (0, 3), (3, 1), (0, 4), (4, 1)]
        drawing = graph_of(
            spots, edges,
            labels=("u", "v", "", "", ""),
            accents=edges,
            lit=(0, 1),
        )
        note = text("three internally disjoint u-v paths", 26, INK).next_to(drawing, DOWN, buff=0.34)
        self.add(fit(VGroup(drawing, note), self))
