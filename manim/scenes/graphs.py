"""Figures for the vault's `graphs` page.

The first four replace the interactive vis-network widgets the source notes used, whose
node and edge data was written inline in the MDX. The first two share one vertex
layout, so the undirected friendship graph and the directed likes graph can be
read against each other: the same six people in the same places, with only the
edges changing. John is accented in the first because the isolated vertex is the
reason the vertex set has six names rather than five.

The others count something on a graph (degrees, density), show a graph with a
structure of its own (regular graphs, grids, a chessboard, hypercubes) or store
one. A stored graph is always drawn next to its table, with one edge in purple
in both. Whatever a figure claims about degrees and edges is asserted while it
is drawn.
"""

from __future__ import annotations

import random
from itertools import combinations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Circle, Dot, Line, Rectangle, Square, VGroup

from figure import Figure, fit, point
from shapes import CornerAxes, arrow, describe, enclosure, graph_of, guide, matrix_of, numbered, plot_axes
from theme import (
    ACCENT,
    DOT_R,
    DOT_SMALL,
    HAIRLINE,
    INK,
    SECOND,
    STROKE,
    STROKE_MID,
    STROKE_THIN,
    math,
    math_parts,
    outline,
    text,
)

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


class AncestorTree(Figure):
    """Alice with parents and grandparents. The purple edge has the names of its two ends next to it."""

    file = "ancestor-tree"
    size = (640, 330)
    frame_h = 4.7

    def construct(self):
        people = {
            "Rosa": (-3.0, 1.5), "Karl": (-1.0, 1.5), "Anna": (1.0, 1.5), "Otto": (3.0, 1.5),
            "Maria": (-2.0, 0.0), "Peter": (2.0, 0.0), "Alice": (0.0, -1.5),
        }
        sides = {"Maria": LEFT, "Peter": RIGHT, "Alice": DOWN}
        parents = {"Maria": ("Rosa", "Karl"), "Peter": ("Anna", "Otto"), "Alice": ("Maria", "Peter")}
        drawn = VGroup()
        for child, both in parents.items():
            for parent in both:
                on = (parent, child) == ("Maria", "Alice")
                drawn.add(arrow(point(*people[parent]), point(*people[child]), color=ACCENT if on else INK,
                                width=STROKE if on else STROKE_MID, buff=DOT_R + 0.06))
        for who, spot in people.items():
            on = who in ("Maria", "Alice")
            drawn.add(Dot(point(*spot), radius=DOT_R, color=ACCENT if on else INK))
            drawn.add(text(who, 28, ACCENT if on else INK).next_to(point(*spot), sides.get(who, UP), buff=0.17))
        middle = (point(*people["Maria"]) + point(*people["Alice"])) / 2
        drawn.add(text("tail, predecessor", 24).next_to(point(*people["Maria"]), LEFT, buff=0.2).shift(0.38 * DOWN))
        drawn.add(text("head, successor", 24).next_to(point(*people["Alice"]), LEFT, buff=0.3).shift(0.05 * DOWN))
        drawn.add(math("e", 28, ACCENT).move_to(middle + point(0.2, 0.18)))
        self.add(fit(drawn, self))


class LikesComponents(Figure):
    """Who can reach each other in the graph of the likes, with and without the directions of the edges."""

    file = "likes-components"
    size = (740, 230)
    frame_h = 3.7

    def construct(self):
        likes = [(0, 1), (0, 2), (1, 3), (1, 4), (4, 1)]
        away = [self.reach(v, likes) for v in range(6)]
        strong = {frozenset(u for u in away[v] if v in away[u]) for v in range(6)}
        weak = {frozenset(self.reach(v, likes + [(b, a) for a, b in likes])) for v in range(6)}
        assert len(strong) == 5 and {1, 4} in strong and weak == {frozenset({0, 1, 2, 3, 4}), frozenset({5})}
        sides = (UP + 0.5 * LEFT, UP, LEFT, RIGHT, RIGHT, UP)
        spots = [0.78 * spot for spot in PEOPLE]
        panels = VGroup()
        for groups, directed, words in ((strong, True, "path in both directions"), (weak, False, "directions ignored")):
            together = {v for group in groups if len(group) > 1 for v in group}
            drawn = VGroup()
            for a, b in likes:
                if (b, a) in likes and a > b:
                    continue  # one line with a head at each end
                colour = ACCENT if any({a, b} <= group for group in groups) else INK
                if directed:
                    drawn.add(arrow(spots[a], spots[b], color=colour, buff=DOT_R + 0.06, both=(b, a) in likes))
                else:
                    drawn.add(Line(spots[a], spots[b], buff=DOT_R + 0.06).set_stroke(colour, width=STROKE_MID))
            for v, spot in enumerate(spots):
                colour = ACCENT if v in together else INK
                # Without directions Alice is in the middle of the outline, and the name fits inside of it.
                side, room = (UP + 0.5 * LEFT, 0.12) if v == 1 and not directed else (sides[v], 0.38)
                drawn.add(Dot(spot, radius=DOT_R, color=colour))
                drawn.add(text(NAMES[v], 30, colour).next_to(spot, side, buff=room))
            drawn.add(*(enclosure([spots[v] for v in group], ACCENT if len(group) > 1 else INK, 0.3)
                        for group in sorted(groups, key=min)))
            panels.add(VGroup(drawn, text(words, 30).move_to(point(drawn.get_center()[0], -1.75))))
        self.add(fit(panels.arrange(RIGHT, buff=0.9), self))

    @staticmethod
    def reach(start: int, edges: list[tuple[int, int]]) -> set[int]:
        """Everything there is a path to from `start`."""
        found = {start}
        while new := {b for a, b in edges if a in found} - found:
            found |= new
        return found


class SourceAndSink(Figure):
    """Water runs through the edges of a directed graph, out of the source and into the sink."""

    file = "source-and-sink"
    size = (620, 250)
    frame_h = 3.3

    def construct(self):
        spots = tuple(point(*spot) for spot in ((-2.9, 0), (-0.95, 0.95), (-0.95, -0.95), (0.95, 0.95), (0.95, -0.95),
                                                (2.9, 0)))
        edges = [(0, 1), (0, 2), (1, 3), (2, 1), (2, 4), (1, 4), (3, 5), (4, 5)]
        into, out = ([sum(edge[end] == v for edge in edges) for v in range(6)] for end in (1, 0))
        assert [v for v in range(6) if not into[v]] == [0] and [v for v in range(6) if not out[v]] == [5]
        colour = {0: ACCENT, 5: SECOND}
        drawn = graph_of(spots, edges, directed=True, labels=("a", "b", "c", "d", "e", "f"),
                         colours=[colour.get(a, colour.get(b, INK)) for a, b in edges],
                         node_colours=[colour.get(v, INK) for v in range(6)])
        for v, words in ((0, "source"), (5, "sink")):
            drawn.add(text(words, 28, colour[v]).next_to(spots[v], DOWN, buff=0.58))
        self.add(fit(drawn, self))


#: Longitude and latitude of six cities, which also place them on the page like on a map.
CITIES = {
    "London": (-0.13, 51.51), "Paris": (2.35, 48.86), "Berlin": (13.41, 52.52),
    "Zurich": (8.54, 47.38), "Madrid": (-3.70, 40.42), "Rome": (12.50, 41.90),
}
#: Distances in kilometres as the crow flies, for the flights of an imagined airline.
FLIGHTS = {
    ("London", "Paris"): 343, ("London", "Berlin"): 933, ("Paris", "Berlin"): 878, ("Paris", "Zurich"): 488,
    ("Berlin", "Zurich"): 669, ("Zurich", "Rome"): 684, ("Paris", "Madrid"): 1053, ("Madrid", "Rome"): 1364,
}


def as_the_crow_flies(start: str, end: str) -> float:
    """The length of the shortest way between two cities on a ball of the size of the earth."""
    (a, b), (c, d) = np.radians([CITIES[start], CITIES[end]])
    half = np.sin((d - b) / 2) ** 2 + np.cos(b) * np.cos(d) * np.sin((c - a) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(half))


class WeightedCities(Figure):
    """A weighted graph: six cities and the distances of the flights between them."""

    file = "weighted-cities"
    size = (620, 380)
    frame_h = 5.0

    def construct(self):
        assert all(abs(as_the_crow_flies(*pair) / far - 1) < 0.005 for pair, far in FLIGHTS.items())
        # One degree of longitude is shorter than one of latitude this far north.
        spots = {city: point(0.72 * 0.42 * east, 0.36 * (north - 46)) for city, (east, north) in CITIES.items()}
        drawn = VGroup()
        for (start, end), far in FLIGHTS.items():
            along = spots[end] - spots[start]
            along /= np.linalg.norm(along)
            label = math(str(far), 26)
            # Away from the line by as much as the label needs in that direction, always on its upper side.
            above = np.array([-along[1], along[0], 0]) * (1 if along[0] > 0 else -1)
            room = abs(above[0]) * label.width / 2 + abs(above[1]) * label.height / 2 + 0.1
            drawn.add(Line(spots[start], spots[end], buff=DOT_R + 0.06).set_stroke(INK, width=STROKE_MID))
            drawn.add(label.move_to((spots[start] + spots[end]) / 2 + room * above))
        sides = {"London": LEFT, "Paris": LEFT, "Berlin": RIGHT, "Zurich": RIGHT, "Madrid": LEFT, "Rome": RIGHT}
        for city, spot in spots.items():
            drawn.add(Dot(spot, radius=DOT_R, color=INK), text(city, 28).next_to(spot, sides[city], buff=0.17))
        self.add(fit(drawn, self))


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


class Handshakes(Figure):
    """The friendship graph with every edge as two arms that meet in the middle, and the degree in each vertex."""

    file = "handshakes"
    size = (660, 330)
    frame_h = 4.7

    def construct(self):
        edges = [(0, 1), (0, 2), (1, 3), (1, 4)]
        degree = [sum(v in edge for edge in edges) for v in range(len(PEOPLE))]
        assert sum(degree) == 2 * len(edges)
        drawn, radius = VGroup(), 0.27
        for a, b in edges:
            along = (PEOPLE[b] - PEOPLE[a]) / np.linalg.norm(PEOPLE[b] - PEOPLE[a])
            middle = (PEOPLE[a] + PEOPLE[b]) / 2
            for v, way in ((a, along), (b, -along)):
                drawn.add(Line(PEOPLE[v] + (radius + 0.04) * way, middle - 0.09 * way).set_stroke(ACCENT, width=STROKE))
        centre = np.mean(PEOPLE, axis=0)
        for v, spot in enumerate(PEOPLE):
            away = spot - centre
            drawn.add(outline(Circle(radius=radius).move_to(spot), STROKE_THIN), math(str(degree[v]), 28).move_to(spot))
            drawn.add(text(NAMES[v], 26).next_to(spot, away / np.linalg.norm(away), buff=radius + 0.1))
        total = "+".join(map(str, degree))
        words = math(rf"{total} = {sum(degree)} = 2 \cdot {len(edges)}", 32, ACCENT)
        self.add(fit(VGroup(drawn, words.next_to(drawn, DOWN, buff=0.45)), self))


class AverageDegree(Figure):
    """The degrees of the friendship graph as stacks of arms, with the height that all stacks have on average."""

    file = "average-degree"
    size = (620, 300)
    frame_h = 4.3

    def construct(self):
        degree = (2, 3, 1, 1, 1, 0)
        mean = sum(degree) / len(degree)
        axes = CornerAxes((0, 6), (0, 3), 6.0, 2.4)
        drawn = VGroup(axes, numbered(axes, up=(1, 2, 3)), describe(axes, up="degree", beside=0.45))
        for v, height in enumerate(degree):
            colour = ACCENT if height > mean else INK
            for level in range(height):
                low, high = axes.c2p(v + 0.2, level), axes.c2p(v + 0.8, level + 1)
                arm = Rectangle(width=high[0] - low[0], height=high[1] - low[1]).move_to((low + high) / 2)
                drawn.add(arm.set_stroke(colour, width=STROKE_THIN).set_fill(colour, opacity=0.25))
            drawn.add(text(NAMES[v], 26, colour).move_to(axes.c2p(v + 0.5, 0) + 0.3 * DOWN))
        line = guide(axes.c2p(0, mean), axes.c2p(6, mean), color=SECOND, opacity=1)
        words = VGroup(text("average", 26, SECOND), math(r"\tfrac{8}{6} \approx 1.33", 28, SECOND))
        words.arrange(DOWN, buff=0.1).next_to(line, RIGHT, buff=0.2)
        self.add(fit(VGroup(drawn, line, words), self))


def regular_panel(spots: list[np.ndarray], edges: set[tuple[int, int]], k: int, name: str = "",
                  size: float = 30) -> VGroup:
    """A graph in which every vertex has `k` edges, with k and the number of edges below it."""
    count = len(spots)
    assert all(sum(v in edge for edge in edges) == k for v in range(count)) and k * count == 2 * len(edges)
    drawn = VGroup(*(Line(spots[a], spots[b]).set_stroke(INK, width=STROKE_THIN) for a, b in sorted(edges)))
    drawn.add(*(Dot(spot, radius=0.1, color=INK) for spot in spots))
    words = VGroup(math(f"k = {k}", size + 4, ACCENT), text(f"{len(edges)} edges", size))
    if name:
        words.add(text(name, size))
    return VGroup(drawn, words.arrange(DOWN, buff=0.1))


class RegularGraphs(Figure):
    """Six vertices with the same degree each, for all five possible degrees."""

    file = "regular-graphs"
    size = (740, 215)
    frame_h = 3.2

    def construct(self):
        spots, panels = ring(6, 0.95), VGroup()
        # Joining every vertex to the ones a fixed number of places further gives all of them the same degree.
        for k, steps in ((1, (3,)), (2, (1,)), (3, (1, 3)), (4, (1, 2)), (5, (1, 2, 3))):
            edges = {tuple(sorted((v, (v + step) % 6))) for v in range(6) for step in steps}
            drawn, words = regular_panel(spots, edges, k)
            panels.add(VGroup(drawn, words.next_to(drawn, DOWN, buff=0.22)))
        self.add(fit(panels.arrange(RIGHT, buff=0.85), self))


def icosahedron(radius: float) -> tuple[list[np.ndarray], set[tuple[int, int]]]:
    """The corners and edges of a die with 20 sides, looked at through one of its sides.

    Seen from that side the corners lie in four layers of three. Each layer gets a ring of its own, from the
    outside to the inside, which is what keeps the edges from crossing.
    """
    golden = (1 + np.sqrt(5)) / 2
    corners = np.array([np.roll((0, a, b * golden), turn) for turn in range(3) for a in (1, -1) for b in (1, -1)])
    edges = {(i, j) for i, j in combinations(range(12), 2) if np.isclose(np.linalg.norm(corners[i] - corners[j]), 2)}
    side = next(s for s in combinations(range(12), 3) if all(pair in edges for pair in combinations(s, 2)))
    toward = corners[list(side)].mean(axis=0)
    toward /= np.linalg.norm(toward)
    up = corners[side[0]] - toward * (corners[side[0]] @ toward)
    up /= np.linalg.norm(up)
    spots = []
    for corner in corners:
        layer = sum(corner @ toward < other @ toward - 0.1 for other in corners) // 3
        flat = point(corner @ np.cross(up, toward), corner @ up)
        spots.append(flat / np.linalg.norm(flat) * radius * (1, 0.3, 0.4, 0.12)[layer])
    assert not any(crossing(*(spots[v] for v in (*one, *other))) for one, other in combinations(edges, 2)
                   if not set(one) & set(other))
    return spots, edges


def crossing(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray) -> bool:
    """Whether the lines from a to b and from c to d cross each other."""
    def left(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) > (q[1] - p[1]) * (r[0] - p[0])
    return left(a, b, c) != left(a, b, d) and left(c, d, a) != left(c, d, b)


class MoreRegularGraphs(Figure):
    """Regular graphs need not be connected, and two graphs with the same k can look very different."""

    file = "more-regular-graphs"
    size = (740, 290)
    frame_h = 4.2

    def construct(self):
        triangle = [0.62 * spot for spot in ring(3, 1.0)]
        two = [spot + point(x, -0.1) for x in (-0.72, 0.72) for spot in triangle]
        cube = [size * point(x, y) for size in (1.0, 0.45) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        around = {(v, (v + 1) % 4) for v in range(4)}
        panels = VGroup()
        for name, k, (spots, edges) in (
            ("two triangles", 2, (two, {(a + v, a + (v + 1) % 3) for a in (0, 3) for v in range(3)})),
            ("cube", 3, (cube, around | {(a + 4, b + 4) for a, b in around} | {(v, v + 4) for v in range(4)})),
            ("Petersen graph", 3, ([*ring(5, 1.15), *ring(5, 0.58)], set(PETERSEN))),
            ("icosahedron", 5, icosahedron(1.65)),
        ):
            drawn, words = regular_panel(spots, edges, k, name, 36)
            panels.add(VGroup(drawn, words.next_to(point(drawn.get_center()[0], -1.45), DOWN, buff=0)))
        for left, right in zip(panels, panels[1:], strict=False):
            right.shift(RIGHT * (left.get_right()[0] - right.get_left()[0] + 0.75))
        self.add(fit(panels, self))


#: The Petersen graph: a ring of five, a star of five, and an edge between each corner and its point of the star.
PETERSEN = ([(v, (v + 1) % 5) for v in range(5)] + [(v + 5, (v + 2) % 5 + 5) for v in range(5)]
            + [(v, v + 5) for v in range(5)])


class PetersenGraph(Figure):
    """The ten teams of two out of five players, joined if they have no player in common."""

    file = "petersen-graph"
    size = (440, 400)
    frame_h = 6.6

    def construct(self):
        teams = ("12", "34", "15", "23", "45", "35", "25", "24", "14", "13")
        apart = {pair for pair in combinations(range(10), 2) if not set(teams[pair[0]]) & set(teams[pair[1]])}
        assert apart == {tuple(sorted(edge)) for edge in PETERSEN} and len(set(teams)) == 10
        near = {b if a == 0 else a for a, b in PETERSEN if 0 in (a, b)}
        assert {teams[v] for v in near} == {"34", "35", "45"}
        self.add(fit(graph_of(
            [*ring(5, 2.7), *ring(5, 1.4)], PETERSEN, labels=[rf"{a}\,{b}" for a, b in teams],
            accents=[edge for edge in PETERSEN if 0 in edge],
            node_colours=[ACCENT if v == 0 else SECOND if v in near else INK for v in range(10)],
        ), self))


#: The Frucht graph: a ring of twelve, and for each vertex how far along the ring its third neighbour is.
FRUCHT = (-5, -2, -4, 2, 5, -2, 2, 5, -2, -5, 4, 2)


class MovingVertices(Figure):
    """The Petersen graph before and after moving its vertices, and a regular graph without any symmetry."""

    file = "moving-vertices"
    size = (740, 280)
    frame_h = 4.4

    def construct(self):
        frucht = {tuple(sorted((v, (v + step) % 12))) for v, far in enumerate(FRUCHT) for step in (1, far)}
        assert self.symmetries(10, PETERSEN) == 120 and self.symmetries(12, frucht) == 1
        scattered = tuple(point(*spot) for spot in (
            (-1.3, 0.2), (0.5, -1.2), (0.1, 1.25), (1.35, -0.35), (-0.75, -1.05),
            (1.2, 0.85), (-0.95, 1.1), (-0.3, -0.35), (0.45, 0.25), (-0.35, 0.55)))
        panels = VGroup()
        for name, spots, edges, colours in (
            ("some regular graph", scattered, PETERSEN, [ACCENT] * 5 + [SECOND] * 5),
            ("the same graph", [*ring(5, 1.35), *ring(5, 0.68)], PETERSEN, [ACCENT] * 5 + [SECOND] * 5),
            ("Frucht graph", ring(12, 1.35), frucht, [INK] * 12),
        ):
            assert all(sum(v in edge for edge in edges) == 3 for v in range(len(spots)))
            drawn = VGroup(*(Line(spots[a], spots[b]).set_stroke(INK, width=STROKE_THIN) for a, b in sorted(edges)))
            drawn.add(*(Dot(spot, radius=0.1, color=colour) for spot, colour in zip(spots, colours, strict=True)))
            panels.add(VGroup(drawn, text(name, 30).move_to(point(drawn.get_center()[0], -1.9))))
        for left, right, gap in zip(panels, panels[1:], (1.3, 1.6), strict=False):
            right.shift(RIGHT * (left[0].get_right()[0] - right[0].get_left()[0] + gap))
        middle = (panels[0][0].get_right()[0] + panels[1][0].get_left()[0]) / 2
        panels.add(arrow(point(middle - 0.35, 0), point(middle + 0.35, 0)))
        self.add(fit(panels, self))

    @staticmethod
    def symmetries(count: int, edges) -> int:
        """In how many ways the vertices can swap places without changing any edge."""
        joined = {frozenset(edge) for edge in edges}

        def extend(places: list[int]) -> int:
            v = len(places)
            return v == count or sum(
                extend([*places, new]) for new in range(count) if new not in places
                and all((frozenset((u, v)) in joined) == (frozenset((places[u], new)) in joined) for u in range(v)))

        return int(extend([]))


class Density(Figure):
    """The same twelve vertices with more and more edges. Purple edges are new in that step."""

    file = "density"
    size = (720, 290)
    frame_h = 3.9

    def construct(self):
        spots, count = ring(12, 1.15), 12
        pairs = list(combinations(range(count), 2))
        random.Random(3).shuffle(pairs)
        panels, before = VGroup(), 0
        for size in (3, 7, 26):
            drawn = VGroup()
            for k, (a, b) in enumerate(pairs[:size]):
                drawn.add(Line(spots[a], spots[b]).set_stroke(ACCENT if k >= before else INK, width=STROKE_THIN))
            drawn.add(*(Dot(spot, radius=0.1, color=INK) for spot in spots))
            words = VGroup(math(f"D = {size / len(pairs):.3f}", 28), text(f"{size} of {len(pairs)} edges", 24))
            words.arrange(DOWN, buff=0.12)
            panels.add(VGroup(drawn, words.next_to(drawn, DOWN, buff=0.25)))
            before = size
        panels.arrange(RIGHT, buff=1.1)
        for left, right in zip(panels, panels[1:], strict=False):
            gap = (left[0].get_right() + right[0].get_left()) / 2
            panels.add(arrow(gap - 0.3 * RIGHT, gap + 0.3 * RIGHT))
        self.add(fit(panels, self))


#: A picture of a heart, one letter per pixel.
HEART = (
    ".........",
    "..##.##..",
    ".#######.",
    ".#######.",
    "..#####..",
    "...###...",
    "....#....",
    ".........",
)


class ImageAsGraph(Figure):
    """The pixels of an image as a grid graph, and what is left if an edge needs two pixels of the same colour."""

    file = "image-as-graph"
    size = (740, 250)
    frame_h = 3.7

    def construct(self):
        high, wide, step = len(HEART), len(HEART[0]), 0.34
        cells = [(r, c) for r in range(high) for c in range(wide)]
        spots = {(r, c): point(c * step, -r * step) for r, c in cells}
        edges = [(a, b) for a, b in combinations(cells, 2) if abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1]
        assert len(edges) == high * (wide - 1) + wide * (high - 1)
        heart = {(r, c) for r, c in cells if HEART[r][c] == "#"}
        same = [(a, b) for a, b in edges if (a in heart) == (b in heart)]
        assert self.parts(cells, same) == 2

        image = VGroup()
        for cell in cells:
            pixel = Square(step).move_to(spots[cell]).set_stroke(INK, width=HAIRLINE)
            image.add(pixel.set_fill(ACCENT if cell in heart else INK, opacity=0.8 if cell in heart else 0.12))
        panels = VGroup(image)
        for kept in (edges, same):
            drawn = VGroup()
            for a, b in kept:
                drawn.add(Line(spots[a], spots[b]).set_stroke(ACCENT if {a, b} <= heart else INK, width=STROKE_THIN))
            drawn.add(*(Dot(spots[c], radius=DOT_SMALL, color=ACCENT if c in heart else INK) for c in cells))
            panels.add(drawn)
        panels.arrange(RIGHT, buff=1.0)
        named = VGroup(panels)
        for panel, words in zip(panels, ("image", "grid graph", "only equal colours"), strict=True):
            named.add(text(words, 26).move_to(point(panel.get_center()[0], panels.get_bottom()[1] - 0.35)))
        for left, right in zip(panels, panels[1:], strict=False):
            gap = (left.get_right() + right.get_left()) / 2
            named.add(arrow(gap - 0.28 * RIGHT, gap + 0.28 * RIGHT))
        self.add(fit(named, self))

    @staticmethod
    def parts(cells: list, edges: list) -> int:
        """The number of connected components."""
        boss = {cell: cell for cell in cells}

        def top(cell):
            while boss[cell] != cell:
                cell = boss[cell]
            return cell

        for a, b in edges:
            boss[top(a)] = top(b)
        return sum(boss[cell] == cell for cell in cells)


class KnightMoves(Figure):
    """All moves of a knight as a graph, and the degree of every square."""

    file = "knight-moves"
    size = (700, 370)
    frame_h = 5.0

    def construct(self):
        step, squares = 0.5, [(c, r) for c in range(8) for r in range(8)]
        edges = [(a, b) for a, b in combinations(squares, 2) if {abs(a[0] - b[0]), abs(a[1] - b[1])} == {1, 2}]
        degree = {square: sum(square in edge for edge in edges) for square in squares}
        assert sum(degree.values()) == 336 == 2 * len(edges)
        assert [list(degree.values()).count(k) for k in (2, 3, 4, 6, 8)] == [4, 8, 20, 16, 16]
        shown = {(3, 3): ACCENT, (7, 7): SECOND}
        boards = VGroup()
        for numbers in (False, True):
            board = VGroup()
            for c, r in squares:
                board.add(Square(step).move_to(point(c * step, r * step)).set_stroke(width=0)
                          .set_fill(INK, opacity=0.05 if (c + r) % 2 else 0.2))
            if numbers:
                for (c, r), k in degree.items():
                    board.add(math(str(k), 28, shown.get((c, r), INK)).move_to(point(c * step, r * step)))
            else:
                for a, b in sorted(edges, key=lambda edge: any(square in shown for square in edge)):
                    colour = next((shown[square] for square in (a, b) if square in shown), None)
                    line = Line(step * point(*a), step * point(*b))
                    board.add(line.set_stroke(colour or INK, width=STROKE if colour else HAIRLINE,
                                              opacity=1 if colour else 0.6))
                board.add(*(Dot(step * point(*square), radius=DOT_SMALL, color=shown.get(square, INK))
                            for square in squares))
            boards.add(board)
        boards.arrange(RIGHT, buff=0.9)
        named = VGroup(boards)
        for board, words in zip(boards, ("moves of a knight", "degree of each square"), strict=True):
            named.add(text(words, 26).next_to(board, DOWN, buff=0.22))
        self.add(fit(named, self))


class Hypercubes(Figure):
    """Every hypercube is two copies of the one before, with purple edges between a vertex and its copy."""

    file = "hypercubes"
    size = (740, 240)
    frame_h = 3.9

    def construct(self):
        # The last step is long enough for the two cubes to stand next to each other.
        ways = (point(1.45, 0), point(0, 1.45), point(0.72, 0.6), point(2.5, 0.8))
        panels = VGroup()
        for d in range(1, 5):
            names = [format(v, f"0{d}b") for v in range(2 ** d)]
            # The last bit is the first dimension, so a new dimension puts its bit in front.
            spots = [sum((way for way, bit in zip(ways, reversed(name), strict=False) if bit == "1"), point(0, 0))
                     for name in names]
            edges = [(a, b) for a, b in combinations(range(2 ** d), 2)
                     if sum(x != y for x, y in zip(names[a], names[b], strict=True)) == 1]
            fresh = [names[a][0] != names[b][0] for a, b in edges]
            assert len(edges) == d * 2 ** (d - 1) and sum(fresh) == 2 ** (d - 1)
            drawn = VGroup(*(Line(spots[a], spots[b]).set_stroke(ACCENT if on else INK, width=STROKE_THIN)
                             for (a, b), on in sorted(zip(edges, fresh, strict=True), key=lambda pair: pair[1])))
            drawn.add(*(Dot(spot, radius=DOT_R, color=INK) for spot in spots))
            if d < 4:
                for name, spot in zip(names, spots, strict=True):
                    up, right = name[-2:-1] == "1", name[-1] == "1"
                    # Two corners of the cube have edges on their outer side, and more room on the other one.
                    up ^= name in ("011", "100")
                    lean = (RIGHT if right else LEFT) if d > 1 else 0 * LEFT
                    drawn.add(math(name, 32).next_to(spot, (UP if up else DOWN) + 0.5 * lean, buff=0.1))
            panels.add(drawn)
        panels.arrange(RIGHT, buff=0.5)
        named = VGroup(panels)
        for d, panel in enumerate(panels, start=1):
            named.add(math(f"Q_{d}", 40).move_to(point(panel.get_center()[0], panels.get_bottom()[1] - 0.35)))
        self.add(fit(named, self))


class Tesseract(Figure):
    """The four-dimensional hypercube twice, with the orange copy next to the first cube and inside of it."""

    file = "tesseract"
    size = (700, 320)
    frame_h = 4.7

    def construct(self):
        names = [format(v, "04b") for v in range(16)]
        edges = [(a, b) for a, b in combinations(range(16), 2) if bin(a ^ b).count("1") == 1]
        panels = VGroup()
        for inside in (False, True):
            spots = []
            for name in names:
                copy, deep, up, right = (int(bit) for bit in name)
                # Around the middle of the cube, so that a smaller copy stays in the middle.
                side = 2.5 if inside else 1.45
                spot = side * (point(right - 0.5, up - 0.5) + (deep - 0.5) * point(0.5, 0.41))
                spots.append(spot * (0.5 if copy else 1) if inside else spot + copy * point(2.5, 0.8))
            assert min(np.linalg.norm(one - other) for one, other in combinations(spots, 2)) > 3 * DOT_R
            drawn = VGroup()
            for a, b in sorted(edges, key=lambda edge: names[edge[0]][0] != names[edge[1]][0], reverse=True):
                crossing_over = names[a][0] != names[b][0]
                colour = ACCENT if crossing_over else SECOND if names[a][0] == "1" else INK
                drawn.add(Line(spots[a], spots[b]).set_stroke(colour, width=STROKE_THIN))
            drawn.add(*(Dot(spot, radius=DOT_R, color=SECOND if name[0] == "1" else INK)
                        for name, spot in zip(names, spots, strict=True)))
            panels.add(drawn)
        panels.arrange(RIGHT, buff=1.2)
        named = VGroup(panels)
        for panel, words in zip(panels, ("copy next to the cube", "copy inside of the cube"), strict=True):
            named.add(text(words, 28).move_to(point(panel.get_center()[0], panels.get_bottom()[1] - 0.35)))
        self.add(fit(named, self))


class FlippingBits(Figure):
    """In a cube every edge flips one bit. On the left all three from one vertex, on the right one after the other."""

    file = "flipping-bits"
    size = (700, 340)
    frame_h = 5.0

    def construct(self):
        names = [format(v, "03b") for v in range(8)]
        spots = {name: 2.1 * point(int(name[2]) + 0.5 * int(name[0]), int(name[1]) + 0.41 * int(name[0]))
                 for name in names}
        edges = [(a, b) for a, b in combinations(names, 2) if len(self.flipped(a, b)) == 1]
        around = [("010", b if a == "010" else a) for a, b in edges if "010" in (a, b)]
        walk = [("001", "101"), ("101", "111"), ("111", "110")]
        panels = VGroup()
        for steps, words in ((around, "the neighbours of 010"), (walk, "from 001 to 110")):
            assert len(steps) == 3 and all(len(self.flipped(a, b)) == 1 for a, b in steps)
            lit = {frozenset(step) for step in steps}
            drawn = VGroup(*(Line(spots[a], spots[b]).set_stroke(INK, width=STROKE_THIN) for a, b in edges
                             if frozenset((a, b)) not in lit))
            drawn.add(*(arrow(spots[a], spots[b], color=ACCENT, width=STROKE, buff=DOT_R + 0.05) for a, b in steps))
            changed = {b: self.flipped(a, b)[0] for a, b in steps}
            for name, spot in spots.items():
                on = name in changed or name == steps[0][0]
                drawn.add(Dot(spot, radius=DOT_R, color=ACCENT if on else INK))
                label = math_parts([(bit, SECOND if changed.get(name) == k else ACCENT if on else INK)
                                    for k, bit in enumerate(name)], 36)
                side = UP if (name[1] == "1") ^ (name in ("011", "100")) else DOWN
                drawn.add(label.next_to(spot, side + 0.5 * (RIGHT if name[2] == "1" else LEFT), buff=0.1))
            panels.add(VGroup(drawn, text(words, 30).next_to(drawn, DOWN, buff=0.3)))
        self.add(fit(panels.arrange(RIGHT, buff=1.4), self))

    @staticmethod
    def flipped(a: str, b: str) -> list[int]:
        """The positions of the bits that are different."""
        return [k for k, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]


#: The small graph that is stored in three ways, with the edge that is followed through all of them.
SQUARE = (point(-1.1, 1.1), point(1.1, 1.1), point(-1.1, -1.1), point(1.1, -1.1))
SQUARE_EDGES = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]
FOLLOWED = (1, 3)


def captioned(drawing: VGroup, words: str, low: float) -> VGroup:
    """A panel with its name at a height shared by all panels of the figure."""
    return VGroup(drawing, text(words, 26).move_to(point(drawing.get_center()[0], low)))


class AdjacencyMatrix(Figure):
    """An undirected graph and its symmetric matrix. The purple edge fills two cells."""

    file = "adjacency-matrix"
    size = (660, 330)
    frame_h = 4.6

    def construct(self):
        rows = [[int((a, b) in SQUARE_EDGES or (b, a) in SQUARE_EDGES) for b in range(4)] for a in range(4)]
        assert rows == [list(column) for column in zip(*rows, strict=True)]
        drawn = graph_of(SQUARE, SQUARE_EDGES, accents=[FOLLOWED])
        table = matrix_of(rows, {FOLLOWED, FOLLOWED[::-1]})
        table.scale(0.85).next_to(drawn, RIGHT, buff=1.9)
        table.shift(UP * (drawn.get_center()[1] - table[0].get_center()[1]))
        same = math(r"\Longleftrightarrow", 40).move_to((drawn.get_right() + table.get_left()) / 2)
        self.add(fit(VGroup(captioned(drawn, "undirected graph", -2.1), same,
                            captioned(table, "adjacency matrix", -2.1)), self))


class AdjacencyMatrixWeighted(Figure):
    """A weighted directed graph and its matrix, which has the weights in its cells and is not symmetric."""

    file = "adjacency-matrix-weighted"
    size = (720, 330)
    frame_h = 4.8

    def construct(self):
        weights = {(0, 1): 4, (1, 2): 2, (1, 3): 1, (2, 4): 8, (3, 0): 5, (4, 3): 10}
        spots = (point(-2.2, 1.0), point(0, 1.0), point(2.2, 1.0), point(-1.1, -1.0), point(1.1, -1.0))
        drawn = graph_of(spots, list(weights), directed=True, accents=[(4, 3)],
                         weights=[str(w) for w in weights.values()])
        table = matrix_of([[weights.get((a, b), 0) for b in range(5)] for a in range(5)], {(4, 3)})
        table.scale(0.8).next_to(drawn, RIGHT, buff=1.0)
        table.shift(UP * (drawn.get_center()[1] - table[0].get_center()[1]))
        self.add(fit(VGroup(captioned(drawn, "weighted directed graph", -2.2),
                            captioned(table, "adjacency matrix", -2.2)), self))


class SparseMatrices(Figure):
    """Networks in which everyone has 4 friends on average. The more people there are, the emptier the matrix gets."""

    file = "sparse-matrices"
    size = (720, 290)
    frame_h = 4.0

    def construct(self):
        panels, wide = VGroup(), 2.6
        for n in (10, 30, 90):
            edges = random.Random(1).sample(list(combinations(range(n), 2)), 2 * n)
            step, used = wide / n, [spot for a, b in edges for spot in ((a, b), (b, a))]
            assert len(used) == 4 * n
            drawn = VGroup(outline(Square(wide), STROKE_THIN))
            for row, column in used:
                spot = point((column + 0.5) * step - wide / 2, wide / 2 - (row + 0.5) * step)
                drawn.add(Square(step).move_to(spot).set_stroke(width=0).set_fill(ACCENT, opacity=1))
            words = VGroup(math(f"n = {n}", 30), text(f"{len(used)} of {n * n} entries used", 24))
            panels.add(VGroup(drawn, words.arrange(DOWN, buff=0.12).next_to(drawn, DOWN, buff=0.22)))
        self.add(fit(panels.arrange(RIGHT, buff=0.8), self))


def cell(words: str, spot: np.ndarray, color: str = INK, width: float = 0.5) -> VGroup:
    """One box of a list in memory."""
    box = Rectangle(width=width, height=0.5).move_to(spot)
    box.set_stroke(color, width=STROKE_THIN if color == ACCENT else HAIRLINE)
    return VGroup(box, math(words, 26, color).move_to(spot))


class EdgeListAndAdjacencyLists(Figure):
    """The same graph as a list of edges, and as one list of neighbours per vertex."""

    file = "edge-list-and-adjacency-lists"
    size = (740, 300)
    frame_h = 4.3

    def construct(self):
        drawn = graph_of(SQUARE, SQUARE_EDGES, accents=[FOLLOWED])
        pairs, lists, purple = VGroup(), VGroup(), VGroup()
        for k, (a, b) in enumerate(SQUARE_EDGES):
            colour = ACCENT if (a, b) == FOLLOWED else INK
            pairs.add(cell(rf"\{{{a + 1}, {b + 1}\}}", point(0, 1.1 - 0.55 * k), colour, 1.0))
        for v in range(4):
            y = 0.96 - 0.64 * v
            lists.add(math(str(v + 1), 28).move_to(point(-0.95, y)), arrow(point(-0.75, y), point(-0.3, y)))
            near = [b if a == v else a for a, b in SQUARE_EDGES if v in (a, b)]
            for k, u in enumerate(sorted(near)):
                on = {u, v} == set(FOLLOWED)
                (purple if on else lists).add(cell(str(u + 1), point(0.5 * k, y), ACCENT if on else INK))
        lists.add(purple)  # last, so that a neighbouring box does not cover its outline
        panels = VGroup(captioned(drawn, "graph", -2.0), captioned(pairs, "edge list", -2.0),
                        captioned(lists, "adjacency lists", -2.0)).arrange(RIGHT, buff=1.35, aligned_edge=DOWN)
        self.add(fit(panels, self))


class GraphOfAFunction(Figure):
    """The line f(x) = 2x + 1 with a few of its points, which are pairs of an input and an output."""

    file = "graph-of-a-function"
    size = (460, 330)
    frame_h = 4.8

    def construct(self):
        axes = plot_axes([-2.6, 2.6, 1], [-3.4, 5.4, 1], length=4.6, height=4.1)
        line = axes.plot(lambda x: 2 * x + 1, x_range=[-2.1, 2.1]).set_stroke(ACCENT, width=STROKE)
        drawn = VGroup(axes, line)
        for x in (-1, 0, 1):
            y = 2 * x + 1
            spot = axes.c2p(x, y)
            drawn.add(Dot(spot, radius=DOT_R, color=ACCENT))
            drawn.add(math(rf"({x}, {y})", 26).next_to(spot, LEFT if x < 0 else RIGHT, buff=0.16))
        drawn.add(math("f(x) = 2x + 1", 30, ACCENT).next_to(axes.c2p(0, 4.4), LEFT, buff=0.3))
        drawn.add(math("x", 28).next_to(axes.x_axis.get_end(), DOWN, buff=0.12))
        drawn.add(math("y", 28).next_to(axes.y_axis.get_end(), LEFT, buff=0.12))
        self.add(fit(drawn, self, margin=0.15))
