"""Figures for the vault's `network-reduction` page.

One company network and three reduced views of it. Every view keeps the people
in the positions they occupy in the full network, so the reader can see what each
reduction dropped rather than having to re-find everyone in a new layout.
"""

from __future__ import annotations

from manim import DOWN, VGroup

from figure import Figure, fit, point
from shapes import graph_of
from theme import INK, SERIES, text

IT, MGMT, HR = SERIES[1], SERIES[2], SERIES[4]   # blue, green, red

#: Bob, Alice, Michael, Urs, Karen in IT; David and Emily in management;
#: Linda and John in HR. The `from`/`to` pairs of the source, zero-indexed.
STAFF = (
    point(-2.5, 1.5),   # 0 Bob      IT
    point(-1.0, 2.1),   # 1 Alice    IT
    point(-2.9, 0.1),   # 2 Michael  IT
    point(-1.4, -0.8),  # 3 Urs      IT
    point(-0.6, 0.7),   # 4 Karen    IT
    point(1.5, 2.0),    # 5 David    management
    point(2.9, 1.4),    # 6 Emily    management
    point(1.2, -1.5),   # 7 Linda    HR
    point(2.7, -1.0),   # 8 John     HR
)
NAMES = ("Bob", "Alice", "Michael", "Urs", "Karen", "David", "Emily", "Linda", "John")
TEAM = (IT, IT, IT, IT, IT, MGMT, MGMT, HR, HR)

INSIDE = [(0, 1), (0, 3), (0, 4), (1, 4), (0, 2), (2, 3), (2, 4), (5, 6), (7, 8)]
BETWEEN = [(1, 5), (4, 8), (3, 7)]

KEY = r"blue: IT \quad green: management \quad red: HR"


class DepartmentNetwork(Figure):
    """The whole company, coloured by department."""

    file = "department-network"
    size = (620, 380)
    frame_h = 5.0

    def construct(self):
        drawing = graph_of(STAFF, INSIDE + BETWEEN, labels=NAMES,
                           outside=True, node_colours=TEAM)
        self.add(fit(VGroup(drawing, text(KEY, 24, INK).next_to(drawing, DOWN, buff=0.35)), self))


class LocalView(Figure):
    """One department alone, with everything outside it dropped."""

    file = "local-view"
    size = (460, 320)
    frame_h = 4.4

    def construct(self):
        inside_it = [(a, b) for a, b in INSIDE if a < 5 and b < 5]
        self.add(fit(graph_of(STAFF[:5], inside_it, labels=NAMES[:5],
                              outside=True, node_colours=TEAM[:5]), self))


class EgoView(Figure):
    """One person and their immediate neighbours, the rest discarded."""

    file = "ego-view"
    size = (460, 320)
    frame_h = 4.4

    def construct(self):
        ego = 0                                        # Bob
        near = sorted({b if a == ego else a
                       for a, b in INSIDE + BETWEEN if ego in (a, b)} | {ego})
        seat = {old: new for new, old in enumerate(near)}
        edges = [(seat[a], seat[b]) for a, b in INSIDE + BETWEEN
                 if a in seat and b in seat]
        self.add(fit(graph_of(
            tuple(STAFF[i] for i in near),
            edges,
            labels=tuple(NAMES[i] for i in near),
            outside=True,
            node_colours=tuple(TEAM[i] for i in near),
            lit=(seat[ego],),
        ), self))


class GlobalView(Figure):
    """Each department contracted to a single vertex, leaving only the traffic
    between them."""

    file = "global-view"
    size = (460, 300)
    frame_h = 4.0

    def construct(self):
        teams = (point(-1.8, 0.9), point(1.8, 0.9), point(0.0, -1.2))
        self.add(fit(graph_of(
            teams,
            [(0, 1), (0, 2)],                          # IT to management, IT to HR
            labels=("IT", "management", "HR"),
            outside=True,
            node_colours=(IT, MGMT, HR),
        ), self))
