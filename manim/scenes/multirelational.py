"""Figures for the vault's `multirelational-graphs` page.

Replaces the source notes' vis-network widgets. The three cities keep one layout
across the multigraph and the multirelational graph, so the only visible change
between them is that some of the parallel edges become a second relation.
"""

from __future__ import annotations

from manim import DOWN, VGroup

from figure import Figure, fit, point
from shapes import graph_of
from theme import INK, SERIES, text

CITIES = (point(0.0, 1.35), point(-2.1, -1.05), point(2.1, -1.05))
CITY_NAMES = ("London", "Paris", "Berlin")

PLANE = SERIES[3]  # orange, against the grey of the roads


class MultiGraph(Figure):
    """Parallel edges: several distinct roads between the same pair of cities."""

    file = "multigraph"
    size = (520, 320)
    frame_h = 4.2

    def construct(self):
        self.add(fit(graph_of(
            CITIES,
            [(0, 1), (0, 1), (0, 1), (0, 2), (0, 2), (1, 2)],
            labels=CITY_NAMES,
            outside=True,
            bends=(1.1, 0.0, -1.1, 0.8, -0.8, 0.0),
        ), self))


class MultirelationalGraph(Figure):
    """The same cities, with two kinds of edge rather than one."""

    file = "multirelational-graph"
    size = (520, 320)
    frame_h = 4.2

    def construct(self):
        drawing = graph_of(
            CITIES,
            [(0, 1), (0, 1), (0, 1), (0, 2), (0, 2), (1, 2)],
            labels=CITY_NAMES,
            outside=True,
            bends=(1.1, 0.0, -1.1, 0.8, -0.8, 0.0),
            colours=(INK, INK, PLANE, INK, PLANE, INK),
        )
        key = VGroup(
            text(r"grey: road \quad orange: flight", 26, INK),
        ).next_to(drawing, DOWN, buff=0.35)
        self.add(fit(VGroup(drawing, key), self))


class SignedGraph(Figure):
    """A signed graph: every edge is an alliance or a rivalry."""

    file = "signed-graph"
    size = (560, 320)
    frame_h = 4.2

    def construct(self):
        people = (
            point(-1.9, 0.9),   # 0 Bob
            point(0.1, 0.9),    # 1 Alice
            point(-0.9, -0.5),  # 2 Michael
            point(2.0, 0.9),    # 3 Urs
            point(0.5, -1.7),   # 4 Karen
        )
        minus, plus = SERIES[4], SERIES[2]   # red for negative, green for positive
        self.add(fit(graph_of(
            people,
            [(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (2, 4)],
            labels=("Bob", "Alice", "Michael", "Urs", "Karen"),
            outside=True,
            weights=("-", "+", "-", "+", "-", "+"),
            colours=(minus, plus, minus, plus, minus, plus),
        ), self))
