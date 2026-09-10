"""Figures for the vault's `graphs` page.

These replace the interactive vis-network widgets the source notes used, whose
node and edge data was written inline in the MDX. The first two share one vertex
layout, so the undirected friendship graph and the directed likes graph can be
read against each other: the same six people in the same places, with only the
edges changing. John is accented in the first because the isolated vertex is the
reason the vertex set has six names rather than five.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, VGroup

from figure import Figure, fit, point
from shapes import graph_of
from theme import ACCENT, math

#: Bob, Alice, Michael, Urs, Karen, John. Shared by the two social figures.
PEOPLE = (
    point(-1.5, 0.15),   # 0 Bob
    point(0.25, 0.15),   # 1 Alice
    point(-2.7, -1.15),  # 2 Michael
    point(1.5, 1.25),    # 3 Urs
    point(1.5, -1.05),   # 4 Karen
    point(2.9, 0.15),    # 5 John
)
NAMES = ("Bob", "Alice", "Michael", "Urs", "Karen", "John")


def ring(count: int, radius: float) -> tuple[np.ndarray, ...]:
    """`count` points evenly around a circle, first one at the top."""
    return tuple(
        point(radius * np.sin(2 * np.pi * k / count), radius * np.cos(2 * np.pi * k / count))
        for k in range(count)
    )


class Friendship(Figure):
    """An undirected graph, with one isolated vertex."""

    file = "friendship-graph"
    size = (640, 300)
    frame_h = 4.2

    def construct(self):
        self.add(fit(graph_of(
            PEOPLE,
            [(0, 1), (0, 2), (1, 3), (1, 4)],
            labels=NAMES,
            outside=True,
            lit=(5,),
        ), self))


class DirectedLikes(Figure):
    """The same people, with edges that need not be mutual."""

    file = "directed-likes"
    size = (640, 300)
    frame_h = 4.2

    def construct(self):
        self.add(fit(graph_of(
            PEOPLE,
            [(0, 1), (0, 2), (1, 3), (1, 4), (4, 1)],
            labels=NAMES,
            outside=True,
            directed=True,
        ), self))


class WeightedCities(Figure):
    """A weighted graph: three cities and the distances between them."""

    file = "weighted-cities"
    size = (520, 300)
    frame_h = 3.9

    def construct(self):
        places = (point(-1.7, -0.75), point(1.7, -0.75), point(0.0, 1.25))
        self.add(fit(graph_of(
            places,
            [(0, 1), (0, 2), (1, 2)],
            labels=("London", "Paris", "Berlin"),
            outside=True,
            weights={(0, 1): "343", (0, 2): "933", (1, 2): "878"},
        ), self))


class CompleteGraph(Figure):
    """K5, every vertex joined to every other."""

    file = "complete-graph"
    size = (420, 360)
    frame_h = 4.4

    def construct(self):
        spots = ring(5, 1.45)
        edges = [(i, j) for i in range(5) for j in range(i + 1, 5)]
        drawing = graph_of(spots, edges)
        caption = math(r"K_5", 36, ACCENT).next_to(drawing, DOWN, buff=0.3)
        self.add(fit(VGroup(drawing, caption), self))
