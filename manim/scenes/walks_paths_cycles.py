"""Figures for the vault's `walks-paths-cycles` page.

The directed acyclic graph is laid out in levels so that every arc points
downwards. Drawn by hand rather than by a layout engine because the point of the
figure is that the levels exist: an arc that went back up would be a cycle, and
the layout is what makes that visible.

The kinds of walks all use one small graph, so the only thing that changes from
panel to panel is the walk. Purple is the walk and orange what it repeats.
"""

from __future__ import annotations

from collections import Counter

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Circle, CubicBezier, Dot, Line, VGroup, VMobject

from figure import Figure, fit, point
from shapes import arrow, box, curved_arrow, graph_of, guide
from theme import ACCENT, DOT_R, INK, SECOND, STROKE, STROKE_MID, STROKE_THIN, math, math_parts, outline, text


def cycle_in(edges: list[tuple[int, int]]) -> bool:
    """Whether an undirected graph contains a cycle: an edge inside one connected group closes one."""
    group = {v: v for edge in edges for v in edge}

    def root(v: int) -> int:
        while group[v] != v:
            v = group[v]
        return v

    for a, b in edges:
        if root(a) == root(b):
            return True
        group[root(a)] = root(b)
    return False


class Subgraphs(Figure):
    """A graph, a subgraph on four of its vertices, and the subgraph those four induce."""

    file = "subgraphs"
    size = (740, 250)
    frame_h = 3.6

    def construct(self):
        spots = [point(x, y) for x, y in (
            (-1.35, 0.95), (0.1, 0.95), (-1.35, -0.6), (0.1, -0.6), (1.4, 0.95), (1.4, -0.6))]
        edges = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (1, 4), (3, 5), (4, 5)]
        chosen, some = {0, 1, 2, 3}, {(0, 1), (0, 2), (2, 3)}
        induced = {edge for edge in edges if set(edge) <= chosen}
        assert some < induced
        panels = VGroup()
        for words, kept in ((r"$G$", None), ("a subgraph", some), (r"induced subgraph $G[S]$", induced)):
            drawn = VGroup()
            for a, b in edges:
                on = kept is not None and (a, b) in kept
                line = Line(spots[a], spots[b], buff=0.34)
                line.set_stroke(ACCENT if on else INK, width=STROKE if on else STROKE_MID)
                drawn.add(line if kept is None or on else line.set_stroke(opacity=0.22))
            for v, spot in enumerate(spots):
                on = kept is not None and v in chosen
                ring = outline(Circle(radius=0.3).move_to(spot), STROKE_THIN, ACCENT if on else INK)
                node = VGroup(ring, math(str(v + 1), 26, ACCENT if on else INK).move_to(spot))
                if kept is not None and not on:
                    ring.set_stroke(opacity=0.22)
                    node[1].set_opacity(0.3)
                drawn.add(node)
            panels.add(VGroup(drawn, text(words, 26, INK if kept is None else ACCENT).next_to(drawn, DOWN, buff=0.28)))
        self.add(fit(panels.arrange(RIGHT, buff=0.95, aligned_edge=DOWN), self))


#: Two triangles that share the vertex C.
HOUSES = {
    "A": point(-1.5, 0.85), "B": point(-1.5, -0.85), "C": point(0, 0), "D": point(1.5, 0.85), "E": point(1.5, -0.85),
}
ROADS = ("AB", "BC", "AC", "CD", "DE", "CE")


def town(walk: str, detour: tuple[int, ...] | None = None) -> VGroup:
    """The houses with a walk through them, its steps numbered. What it repeats is orange, or else the given detour."""
    closed = walk[0] == walk[-1]
    steps = list(zip(walk, walk[1:], strict=False))
    used = Counter(frozenset(step) for step in steps)
    seen = Counter(walk[:-1] if closed else walk)
    assert all("".join(sorted(step)) in ROADS for step in used)
    orange = {name for name in HOUSES if seen[name] > 1}
    if detour is not None:
        direct = {name for k, step in enumerate(steps) if k not in detour for name in step}
        orange = set(walk) - direct
    drawn = VGroup()
    for road in ROADS:
        if frozenset(road) not in used:
            line = Line(HOUSES[road[0]], HOUSES[road[1]], buff=0.34)
            drawn.add(line.set_stroke(INK, width=STROKE_THIN, opacity=0.35))
    for k, (a, b) in enumerate(steps):
        repeated = used[frozenset((a, b))] > 1
        colour = SECOND if (repeated if detour is None else k in detour) else ACCENT
        along = (HOUSES[b] - HOUSES[a]) / np.linalg.norm(HOUSES[b] - HOUSES[a])
        left = np.array([-along[1], along[0], 0])
        first, last = HOUSES[a] + 0.34 * along, HOUSES[b] - 0.34 * along
        if repeated:  # there and back run beside each other
            first, last = first - 0.1 * left, last - 0.1 * left
            side = -left
        else:
            middle = (HOUSES[a] + HOUSES[b]) / 2
            side = left if np.dot(left, middle) > 0 else -left
        drawn.add(arrow(first, last, color=colour, width=STROKE))
        drawn.add(math(str(k + 1), 24, colour).move_to((first + last) / 2 + 0.24 * side))
    for name, spot in HOUSES.items():
        drawn.add(house(name, spot, SECOND if name in orange else ACCENT if seen[name] else INK, name == walk[0]))
    return drawn


def house(name: str, spot: np.ndarray, colour: str, start: bool = False) -> VGroup:
    """One vertex of the town. The start of a walk is filled."""
    ring = Circle(radius=0.28).move_to(spot).set_stroke(colour, width=STROKE_THIN)
    return VGroup(ring.set_fill(colour, opacity=0.25 if start else 0), math(name, 26, colour).move_to(spot))


def titled(drawn: VGroup, words: str, walk: str) -> VGroup:
    """A drawing of the town with a title and the sequence of vertices below it."""
    title = VGroup(text(words, 30, ACCENT), math(r",\,".join(walk), 26)).arrange(DOWN, buff=0.14)
    return VGroup(drawn, title.move_to(point(0, -1.75)))


class FirstWalk(Figure):
    """A sequence of houses that is a walk, and one that is not because two of its houses are not connected."""

    file = "first-walk"
    size = (620, 290)
    frame_h = 3.9

    def construct(self):
        assert "AD" not in ROADS and "DE" in ROADS
        broken = VGroup(*(Line(HOUSES[a], HOUSES[b], buff=0.34).set_stroke(INK, width=STROKE_THIN, opacity=0.35)
                          for a, b in ROADS if a + b != "DE"))
        broken.add(guide(HOUSES["A"] + 0.34 * RIGHT, HOUSES["D"] + 0.34 * LEFT, color=SECOND, opacity=1))
        broken.add(text("no edge", 24, SECOND).move_to(point(0, 1.08)))
        broken.add(arrow(HOUSES["D"], HOUSES["E"], color=ACCENT, width=STROKE, buff=0.34))
        broken.add(math("2", 24, ACCENT).move_to(point(1.74, 0)))
        broken.add(*(house(name, spot, ACCENT if name in "ADE" else INK, name == "A") for name, spot in HOUSES.items()))
        walk, no_walk = titled(town("ACDCE"), "a walk", "ACDCE"), titled(broken, "not a walk", "ADE")
        self.add(fit(VGroup(walk, no_walk.shift(5.4 * RIGHT)), self))


class WalkToPath(Figure):
    """A walk that comes past the same house twice, and the path that is left without the detour in between."""

    file = "walk-to-path"
    size = (620, 290)
    frame_h = 3.9

    def construct(self):
        walk, detour = "ACDECB", (1, 2, 3)
        path = walk[:2] + walk[5:]
        assert walk[detour[0]] == walk[detour[-1] + 1] == "C" and path == "ACB" and len(set(path)) == len(path)
        left = titled(town(walk, detour), "a walk from A to B", walk)
        right = titled(town(path), "a path from A to B", path)
        gap = arrow(point(-0.4, 0), point(0.4, 0))
        # Moved to the side only, so that the houses of both drawings stay at the same height.
        right.shift(5.7 * RIGHT)
        self.add(fit(VGroup(left, right, gap.move_to(point(2.85, 0))), self))


def squiggle(start: np.ndarray, out: np.ndarray, back: np.ndarray, end: np.ndarray, waves: int,
             colour: str) -> VGroup:
    """A wavy arrow along the curve with these two handles. It ends straight, so that its head sits well."""
    curve = CubicBezier(start, out, back, end)
    share = np.linspace(0, 1, 40 * waves + 1)
    base = np.array([curve.point_from_proportion(t) for t in share])
    along = np.gradient(base, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    aside = np.stack([-along[:, 1], along[:, 0], np.zeros(len(share))], axis=1)
    last = int(0.86 * len(share))
    wavy = np.minimum(share / share[last], 1)
    # The waves fade out at both ends, so that they run into the straight part without a kink.
    size = 0.11 * np.sin(2 * np.pi * waves * wavy) * (1 - (2 * wavy - 1) ** 4)
    spots = base + size[:, None] * aside
    body = VMobject().set_points_smoothly(spots[:last + 1]).set_stroke(colour, width=STROKE)
    return VGroup(body, arrow(spots[last], spots[-1], color=colour, width=STROKE))


class Detours(Figure):
    """A walk from a to b with a detour from c to d and another one at d, and the path that is left without them."""

    file = "detours"
    size = (740, 330)
    frame_h = 4.9

    def construct(self):
        spots = {"a": point(-2.2, -0.9), "c": point(0, -0.9), "b": point(2.2, -0.9), "d": point(0, 0.75)}

        def rim(name: str, degrees: float) -> np.ndarray:
            turn = np.radians(degrees)
            return spots[name] + 0.36 * point(np.cos(turn), np.sin(turn))

        panels = VGroup()
        for words, full in (("a walk from $a$ to $b$", True), ("a path from $a$ to $b$", False)):
            drawn = VGroup(*(arrow(spots[x], spots[y], color=ACCENT, width=STROKE, buff=0.36) for x, y in ("ac", "cb")))
            names = {"a": "v_1", "c": "v_i = v_j" if full else "v_i", "b": "v_k"}
            for name, index in names.items():
                drawn.add(house(name, spots[name], ACCENT, name == "a"))
                drawn.add(math(index, 26, ACCENT).move_to(spots[name] + 0.55 * DOWN))
            if full:
                drawn.add(squiggle(rim("c", 125), point(-1.1, -0.3), point(-1.1, 0.35), rim("d", 215), 3, SECOND))
                drawn.add(squiggle(rim("d", -35), point(1.1, 0.35), point(1.1, -0.3), rim("c", 55), 3, SECOND))
                drawn.add(squiggle(rim("d", 135), point(-1.3, 2.3), point(1.3, 2.3), rim("d", 45), 5, SECOND))
                drawn.add(house("d", spots["d"], SECOND))
            kept = [(r"(v_1, \ldots, v_i,", ACCENT), (r"\, \ldots, v_j,", SECOND),
                    (r"\, v_{j+1}, \ldots, v_k)", ACCENT)]
            drawn.add(text(words, 30, ACCENT).move_to(point(0, -2.0), aligned_edge=UP))
            drawn.add(math_parts(kept if full else [kept[0], kept[2]], 28).move_to(point(0, -2.45), aligned_edge=UP))
            panels.add(drawn)
        # Moved to the side only, so that the vertices of both drawings stay at the same height.
        panels[1].shift(6.3 * RIGHT)
        self.add(fit(VGroup(panels, arrow(point(2.75, -0.9), point(3.55, -0.9))), self))


class TwoPaths(Figure):
    """Two paths from a to b that split up at c and meet again at d, named like in the proof."""

    file = "two-paths"
    size = (620, 280)
    frame_h = 3.9

    def construct(self):
        spots = {"a": point(-3.9, 0), "c": point(-1.9, 0), "d": point(1.9, 0), "b": point(3.9, 0)}
        drawn = VGroup(*(arrow(spots[x], spots[y], width=STROKE, buff=0.36) for x, y in ("ac", "db")))
        for side, colour, first, last in ((UP, ACCENT, "p_{i+1}", "p_{j-1}"), (DOWN, SECOND, "q_{i+1}", "q_{h-1}")):
            left, right = point(-0.8, 0) + 1.05 * side, point(0.8, 0) + 1.05 * side
            for start, end, gaps in ((spots["c"], left, (0.36, 0.16)), (right, spots["d"], (0.16, 0.36))):
                along = (end - start) / np.linalg.norm(end - start)
                drawn.add(arrow(start + gaps[0] * along, end - gaps[1] * along, color=colour, width=STROKE))
            drawn.add(math(r"\cdots", 34, colour).move_to((left + right) / 2))
            for spot, index in ((left, first), (right, last)):
                drawn.add(Dot(spot, radius=DOT_R, color=colour), math(index, 26, colour).move_to(spot + 0.38 * side))
        # The names of c and d are moved outwards, away from the arrows of the second path.
        for name, index, aside in (("a", "p_1 = q_1", 0), ("c", "p_i = q_i", -0.42), ("d", "p_j = q_h", 0.42),
                                   ("b", "p_k = q_m", 0)):
            drawn.add(house(name, spots[name], INK), math(index, 24).move_to(spots[name] + point(aside, -0.55)))
        drawn.add(text("a cycle", 28))
        self.add(fit(drawn, self))


class WalkTypes(Figure):
    """One walk of each kind in the same graph, with its steps numbered and its repeats in orange."""

    file = "walk-types"
    size = (740, 480)
    frame_h = 7.4

    def construct(self):
        kinds = (("walk", "ACDCE"), ("trail", "ACDEC"), ("path", "ABCDE"),
                 ("closed walk", "ACDCA"), ("circuit", "ABCDECA"), ("cycle", "ABCA"))
        panels = VGroup()
        for words, walk in kinds:
            closed = walk[0] == walk[-1]
            steps = list(zip(walk, walk[1:], strict=False))
            used = Counter(frozenset(step) for step in steps)
            seen = Counter(walk[:-1] if closed else walk)
            twice, again = max(used.values()) > 1, max(seen.values()) > 1
            assert (twice, again) == {"walk": (True, True), "closed walk": (True, True), "trail": (False, True),
                                      "circuit": (False, True), "path": (False, False), "cycle": (False, False)}[words]
            panels.add(titled(town(walk), words, walk))
        self.add(fit(panels.arrange_in_grid(rows=2, cols=3, buff=(1.0, 0.7)), self, margin=0.15))


class DirectedWalks(Figure):
    """The graph of the likes from the `graphs` page, with a path in it and a cycle of only two vertices."""

    file = "directed-walks"
    size = (740, 240)
    frame_h = 3.9

    def construct(self):
        spots = {"Bob": point(-1.2, 0.1), "Alice": point(0.2, 0.1), "Michael": point(-2.15, -0.95),
                 "Urs": point(1.2, 1.0), "Karen": point(1.2, -0.95), "John": point(2.3, 0.1)}
        sides = {"Bob": UP + 0.5 * LEFT, "Alice": UP + 0.5 * LEFT, "Michael": LEFT, "Urs": RIGHT, "Karen": RIGHT,
                 "John": UP}
        likes = [("Bob", "Alice"), ("Bob", "Michael"), ("Alice", "Urs"), ("Alice", "Karen"), ("Karen", "Alice")]
        panels = VGroup()
        for words, walk in (("a path", ("Bob", "Alice", "Karen")), ("a cycle", ("Alice", "Karen", "Alice"))):
            steps = list(zip(walk, walk[1:], strict=False))
            assert set(steps) <= set(likes)
            drawn = VGroup()
            for a, b in likes:
                on = (a, b) in steps
                colour, width = (ACCENT, STROKE) if on else (INK, STROKE_MID)
                along = (spots[b] - spots[a]) / np.linalg.norm(spots[b] - spots[a])
                first, last = spots[a] + 0.16 * along, spots[b] - 0.16 * along
                bent = (b, a) in likes  # the two likes between Alice and Karen are two edges
                drawn.add(curved_arrow(first, last, 0.9, color=colour, width=width) if bent
                          else arrow(first, last, color=colour, width=width))
                if on:
                    away = np.array([along[1], -along[0], 0])
                    number = math(str(steps.index((a, b)) + 1), 26, ACCENT)
                    drawn.add(number.move_to((first + last) / 2 + (0.48 if bent else 0.24) * away))
            for who, spot in spots.items():
                colour = ACCENT if who in walk else INK
                drawn.add(Dot(spot, radius=DOT_R, color=colour))
                drawn.add(text(who, 28, colour).next_to(spot, sides[who], buff=0.15))
            title = VGroup(text(words, 30, ACCENT), text(", ".join(walk), 26)).arrange(DOWN, buff=0.12)
            panels.add(VGroup(drawn, title.next_to(drawn, DOWN, buff=0.25)))
        self.add(fit(panels.arrange(RIGHT, buff=1.1), self))


class AcyclicGraph(Figure):
    """A DAG in levels, replacing the source's hierarchical vis-network widget."""

    file = "acyclic-graph"
    size = (560, 420)
    frame_h = 6.0

    def construct(self):
        # Index order follows the levels, so the labels are not 1..n. The levels
        # are far enough apart for a vertical arc to keep its full head.
        spots = (
            point(0.0, 2.4),    # 0  labelled 5, the only source
            point(-1.35, 0.8),  # 1  labelled 2
            point(1.35, 0.8),   # 2  labelled 6
            point(-2.3, -0.8),  # 3  labelled 1
            point(-0.7, -0.8),  # 4  labelled 4
            point(1.35, -0.8),  # 5  labelled 8
            point(-0.7, -2.4),  # 6  labelled 3
            point(0.6, -2.4),   # 7  labelled 7
            point(2.2, -2.4),   # 8  labelled 9
        )
        self.add(fit(graph_of(
            spots,
            [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (4, 6), (5, 7), (5, 8)],
            labels=("5", "2", "6", "1", "4", "8", "3", "7", "9"),
            directed=True,
        ), self))


class CookingPasta(Figure):
    """Tasks that depend on each other. Two ways lead to the last one, but none leads back, unless we add one."""

    file = "cooking-pasta"
    size = (620, 270)
    frame_h = 4.0

    def construct(self):
        tasks = {"buy the food": (-3.0, 0), "cook the pasta": (0, 0.8), "make the sauce": (0, -0.8), "eat": (2.8, 0)}
        boxes = {task: box(text(task, 28), point(*spot)) for task, spot in tasks.items()}
        first, pasta, sauce, last = boxes.values()
        drawn = VGroup(*boxes.values())
        for a, b in ((first, pasta), (first, sauce), (pasta, last), (sauce, last)):
            up = np.sign(b.get_center()[1] - a.get_center()[1])
            drawn.add(arrow(a.get_right() + point(0, 0.12 * up), b.get_left() - point(0, 0.12 * up), color=ACCENT,
                            width=STROKE, buff=0.1))
        back = curved_arrow(last.get_bottom() + 0.1 * DOWN, first.get_bottom() + 0.1 * DOWN, -1.7, color=SECOND,
                            width=STROKE)
        drawn.add(back, text("would form a cycle", 26, SECOND).next_to(back, DOWN, buff=0.15))
        self.add(fit(drawn, self))


class TreeVersusCycle(Figure):
    """A tree on six vertices with its only path from 6 to 3, and the same graph with a second path."""

    file = "tree-vs-cycle"
    size = (660, 330)
    frame_h = 4.7

    def construct(self):
        spots = (point(0, 1.3), point(-1.9, -1.2), point(1.1, 0), point(-0.4, -1.2), point(1.6, -1.2), point(-1.1, 0))
        tree, extra = [(0, 5), (0, 2), (1, 5), (2, 4), (3, 5)], (2, 5)
        assert not cycle_in(tree) and cycle_in([*tree, extra])
        path, panels = {(0, 5), (0, 2)}, VGroup()
        for edges, title, words in ((tree, "a tree", "one path from 6 to 3"),
                                    ([*tree, extra], "not a tree", "two paths form a cycle")):
            colours = [SECOND if e == extra else ACCENT if e in path else INK for e in edges]
            drawn = graph_of(spots, edges, colours=colours, lit=(2, 5))
            caption = VGroup(text(title, 30), text(words, 26, ACCENT)).arrange(DOWN, buff=0.13)
            panels.add(VGroup(drawn, caption.next_to(drawn, DOWN, buff=0.3)))
        self.add(fit(panels.arrange(RIGHT, buff=1.4), self))


class GrowingATree(Figure):
    """A tree that starts as a single vertex. Every step adds one vertex and one edge, drawn in purple."""

    file = "growing-a-tree"
    size = (740, 220)
    frame_h = 3.3

    def construct(self):
        spots = (point(0, 0.8), point(-0.6, 0), point(0.6, 0), point(-1.0, -0.8), point(-0.2, -0.8))
        edges = [(0, 1), (0, 2), (1, 3), (1, 4)]
        assert not cycle_in(edges) and all(b == k + 1 and a <= k for k, (a, b) in enumerate(edges))
        panels = VGroup()
        for count in range(1, len(spots) + 1):
            drawn = VGroup(*(Line(spots[a], spots[b]).set_stroke(ACCENT if b == count - 1 else INK, width=STROKE)
                             for a, b in edges[:count - 1]))
            drawn.add(*(Dot(spot, radius=0.1, color=ACCENT if v == count - 1 else INK)
                        for v, spot in enumerate(spots[:count])))
            words = VGroup(text(f"{count} {'vertex' if count == 1 else 'vertices'}", 28),
                           text(f"{count - 1} {'edge' if count == 2 else 'edges'}", 28)).arrange(DOWN, buff=0.12)
            panels.add(VGroup(drawn, words.move_to(point(-0.2, -1.5))))
        for k, panel in enumerate(panels):
            panel.shift(2.35 * k * RIGHT)
        for k in range(len(panels) - 1):
            middle = point(2.35 * k + 0.98, -1.5)
            panels.add(arrow(middle - 0.22 * RIGHT, middle + 0.22 * RIGHT))
        self.add(fit(panels, self))


class GraphTreeForest(Figure):
    """Ten vertices three times: with cycles, with just enough edges for a tree, and as a forest of two trees."""

    file = "graph-tree-forest"
    size = (740, 290)
    frame_h = 4.0

    def construct(self):
        spots = [point((x - 1135) / 95, (138 - y) / 95) for x, y in (
            (1097, 60), (1199, 39), (1252, 85), (1192, 106), (1248, 153),
            (1018, 130), (1083, 137), (1053, 190), (1100, 236), (1208, 237))]
        edges = [(0, 1), (1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (0, 5),
                 (5, 6), (5, 7), (6, 7), (3, 7), (7, 8), (8, 9), (4, 9)]
        tree = [(0, 5), (5, 6), (6, 7), (7, 8), (3, 7), (1, 3), (2, 3), (2, 4), (4, 9)]
        forest = [(0, 5), (5, 7), (6, 7), (7, 8), (1, 2), (2, 4), (3, 4), (4, 9)]
        assert cycle_in(edges) and not cycle_in(tree) and not cycle_in(forest) and set(tree) | set(forest) <= set(edges)
        assert len(tree) == 9 and len(forest) == 8  # one edge fewer than vertices per tree
        second, panels = {1, 2, 3, 4, 9}, VGroup()
        for title, words, kept in (("graph", "with cycles", edges), ("tree", "no cycles, connected", tree),
                                   ("forest", "no cycles, not connected", forest)):
            plain = kept is edges
            colour = lambda v: INK if plain else SECOND if kept is forest and v in second else ACCENT  # noqa: B023, E731
            drawn = VGroup(*(Line(spots[a], spots[b]).set_stroke(colour(a), width=STROKE_MID) for a, b in kept))
            drawn.add(*(Dot(spot, radius=0.1, color=colour(v)) for v, spot in enumerate(spots)))
            caption = VGroup(text(title, 30), text(words, 24)).arrange(DOWN, buff=0.12)
            panels.add(VGroup(drawn, caption.next_to(drawn, DOWN, buff=0.3)))
        self.add(fit(panels.arrange(RIGHT, buff=0.9), self))
