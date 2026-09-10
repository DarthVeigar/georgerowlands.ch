"""Figures for the vault's `bipartite-graphs` page.

Two-mode networks drawn as two columns, since the split into two vertex kinds is
the whole content of the definition and a force layout hides it. The projection
figure keeps the people in the same places as the bipartite figure, so the reader
can see which edges the projection invented.
"""

from __future__ import annotations

from figure import Figure, fit, point
from shapes import graph_of
from theme import SERIES

OTHER = SERIES[3]  # the second vertex kind: films, events


class TwoModeNetwork(Figure):
    """People on one side, films on the other, ratings on the edges. Every edge
    crosses between the two kinds, which is what makes it bipartite."""

    file = "two-mode-network"
    size = (660, 380)
    frame_h = 5.0

    def construct(self):
        people = tuple(point(-2.6, 1.7 - 0.85 * k) for k in range(5))
        films = tuple(point(2.6, 1.9 - 0.95 * k) for k in range(5))
        names = ("Bob", "Alice", "Michael", "Urs", "Karen",
                 "Inception", "Titanic", "Godfather", "Pulp Fiction", "Dark Knight")
        edges = [(0, 5), (0, 6), (1, 7), (1, 8), (4, 7),
                 (2, 5), (2, 6), (3, 8), (4, 9), (0, 9)]
        self.add(fit(graph_of(
            people + films, edges,
            labels=names,
            outside=True,
            weights=("4", "3", "5", "4", "2", "3", "5", "3", "4", "5"),
        ), self))


#: The people keep these positions in both the bipartite figure and the
#: projection, so the projected edges are visibly new rather than rearranged.
GUESTS = (
    point(1.4, 2.1),    # 0 Bob
    point(2.5, 1.1),    # 1 Alice
    point(2.6, -0.2),   # 2 Michael
    point(2.1, -1.4),   # 3 Urs
    point(0.9, -2.1),   # 4 Karen
    point(-0.5, -2.0),  # 5 John
    point(-1.5, -1.0),  # 6 Emma
    point(-1.7, 0.3),   # 7 David
    point(-0.9, 1.5),   # 8 Sophia
)
GUEST_NAMES = ("Bob", "Alice", "Michael", "Urs", "Karen", "John", "Emma", "David", "Sophia")

#: Concert, Open Day, Birthday, and who went to each.
CONCERT = (0, 2, 3, 4, 6, 7, 8)
OPEN_DAY = (2, 3, 4, 5)
BIRTHDAY = (0, 1)


class EventBipartite(Figure):
    """Three events and nine people, as a two-column bipartite graph."""

    file = "event-bipartite"
    size = (600, 380)
    frame_h = 5.0

    def construct(self):
        events = (point(2.4, 1.4), point(2.4, 0.0), point(2.4, -1.4))
        people = tuple(point(-2.4, 2.0 - 0.5 * k) for k in range(9))
        spots = events + people
        names = ("Concert", "Open Day", "Birthday") + GUEST_NAMES
        edges = ([(0, 3 + p) for p in CONCERT]
                 + [(1, 3 + p) for p in OPEN_DAY]
                 + [(2, 3 + p) for p in BIRTHDAY])
        self.add(fit(graph_of(
            spots, edges,
            labels=names,
            outside=True,
            lit=(0, 1, 2),
        ), self))


class EventProjection(Figure):
    """The people alone, joined when they shared an event, with the pairs who
    shared more than one accented."""

    file = "event-projection"
    size = (520, 420)
    frame_h = 5.4

    def construct(self):
        shared: dict[tuple[int, int], int] = {}
        for attendees in (CONCERT, OPEN_DAY, BIRTHDAY):
            for i, a in enumerate(attendees):
                for b in attendees[i + 1:]:
                    key = (min(a, b), max(a, b))
                    shared[key] = shared.get(key, 0) + 1

        edges = sorted(shared)
        twice = [pair for pair, count in shared.items() if count > 1]
        self.add(fit(graph_of(
            GUESTS, edges,
            labels=GUEST_NAMES,
            outside=True,
            accents=twice,
        ), self))
