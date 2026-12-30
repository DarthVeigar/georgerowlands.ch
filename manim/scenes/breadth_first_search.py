"""Figures for the vault's `breadth-first-search` page.

Every order shown here comes from running the search on the drawn graph. Purple
marks what the search has already reached and orange the vertex it is looking at.
The comparison of the two searches is embedded on the `depth-first-search` page
too.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Sequence

import numpy as np
from manim import LEFT, PI, RIGHT, UP, ArcBetweenPoints, Circle, DashedVMobject, Line, Rectangle, Square, VGroup

from figure import Animated, Figure, fit, point
from shapes import arrow, graph_of, guide
from theme import ACCENT, HAIRLINE, INK, SECOND, STROKE, STROKE_MID, STROKE_THIN, math, text


def node(spot: np.ndarray, label: str, colour: str, fill: float, radius: float = 0.36) -> VGroup:
    """A vertex that is filled once the search has reached it."""
    ring = Circle(radius=radius).move_to(spot).set_stroke(colour, width=STROKE_THIN).set_fill(colour, opacity=fill)
    return VGroup(ring, math(label, 28, colour).move_to(spot)) if label else VGroup(ring)


class TraversalComparison(Animated):
    """The same tree searched twice, one vertex per state, numbered in the order of the visits."""

    file = "traversal-comparison"
    also = ("depth-first-search",)
    size = (700, 340)
    frame_h = 5.4
    fps = 1

    def construct(self):
        spots = [point(x, y) for x, y in ((0, 1.9), (-1.7, 0.7), (0, 0.7), (1.7, 0.7), (-2.1, -0.5), (-0.6, -0.5),
                                          (0.6, -0.5), (2.1, -0.5), (-0.6, -1.7))]
        below = {0: (1, 2, 3), 1: (4,), 2: (5, 6), 3: (7,), 5: (8,)}

        def deep(v: int) -> list[int]:
            return [v, *(u for child in below.get(v, ()) for u in deep(child))]

        wide, queue = [], deque([0])
        while queue:
            wide.append(queue.popleft())
            queue.extend(below.get(wide[-1], ()))
        orders = (("depth first search", deep(0)), ("breadth first search", wide))
        assert sorted(wide) == sorted(deep(0)) == list(range(9))
        for done in range(10):
            frame = VGroup()
            for side, (words, order) in zip((-2.75, 2.75), orders, strict=True):
                shift, when = point(side, -0.25), {v: k for k, v in enumerate(order[:done])}
                for v, children in below.items():
                    for u in children:
                        line = Line(spots[v] + shift, spots[u] + shift, buff=0.4)
                        frame.add(line.set_stroke(ACCENT if u in when else INK, width=STROKE_MID))
                for v, spot in enumerate(spots):
                    colour = INK if v not in when else SECOND if when[v] == done - 1 else ACCENT
                    label = str(when[v] + 1) if v in when else ""
                    frame.add(node(spot + shift, label, colour, 0.25 if v in when else 0))
                frame.add(text(words, 28).move_to(point(side, 2.4)))
            self.add(frame)
            self.wait(1)
            if done < 9:
                self.remove(frame)


#: The graph of the run, laid out so that a column holds the vertices with the same distance from vertex 1.
SPOTS = (point(-3.6, 0), point(-1.2, 1.1), point(-1.2, -1.1), point(1.2, 1.1), point(1.2, -1.1), point(3.6, 1.1),
         point(3.6, -1.1))
EDGES = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (3, 5), (4, 5), (4, 6)]


def run() -> tuple[list[tuple[int | None, list[int], list[int]]], dict[int, int], dict[int, int]]:
    """The states of the search as (vertex taken out, its new neighbours, queue), the parents and the distances."""
    queue, parent, distance = deque([0]), {}, {0: 0}
    states: list[tuple[int | None, list[int], list[int]]] = [(None, [0], [0])]
    while queue:
        v = queue.popleft()
        new = [u for u in range(len(SPOTS)) if (min(u, v), max(u, v)) in EDGES and u not in distance]
        for u in new:
            parent[u], distance[u] = v, distance[v] + 1
        queue.extend(new)
        states.append((v, new, list(queue)))
    return states, parent, distance


class QueueRun(Animated):
    """Breadth first search with its queue, one vertex taken out per state."""

    file = "queue-run"
    size = (680, 390)
    frame_h = 5.6
    fps = 1

    def construct(self):
        states, parent, _ = run()
        reached, done = set(), set()
        for v, new, queue in states:
            reached |= set(new)
            frame = VGroup()
            for a, b in EDGES:
                used = parent.get(b) == a and b in reached
                line = Line(SPOTS[a], SPOTS[b], buff=0.4)
                frame.add(line.set_stroke(ACCENT if used else INK, width=STROKE if used else STROKE_MID))
            for u, spot in enumerate(SPOTS):
                colour = SECOND if u == v else ACCENT if u in reached else INK
                frame.add(node(spot, str(u + 1), colour, 0.35 if u in done or u == v else 0))
            frame.add(text("queue", 28).move_to(point(-3.45, -2.35)))
            for k in range(3):
                box = Rectangle(width=0.62, height=0.62).move_to(point(-2.4 + 0.62 * k, -2.35))
                frame.add(box.set_stroke(INK, width=HAIRLINE, opacity=0.5))
                if k < len(queue):
                    frame.add(math(str(queue[k] + 1), 30, ACCENT).move_to(box))
            if v is None:
                words = "start with 1"
            else:
                added = "add " + " and ".join(str(u + 1) for u in new) if new else "nothing new"
                words = f"take out {v + 1}, {added}"
            frame.add(text(words, 28, INK if v is None else SECOND).move_to(point(2.1, -2.35)))
            self.add(frame.shift(UP * 0.55))
            for _ in range(2):
                self.wait(1)
            if queue:
                self.remove(frame)
            if v is not None:
                done.add(v)


class ShortestPathsByLevels(Figure):
    """The levels of the same run, the edges that discovered each vertex, and one shortest path read off them."""

    file = "shortest-paths-by-levels"
    size = (680, 340)
    frame_h = 5.0

    def construct(self):
        _, parent, distance = run()
        path, v = [], 6
        while v in parent:
            path.append((parent[v], v))
            v = parent[v]
        assert len(path) == distance[6] == 3
        assert all(abs(distance[a] - distance[b]) <= 1 for a, b in EDGES)
        tree = {(p, u) for u, p in parent.items()}
        colours = [SECOND if e in path else ACCENT if e in tree else INK for e in EDGES]
        drawn = VGroup()
        for level in range(4):
            x = -3.6 + 2.4 * level
            drawn.add(text(f"distance {level}", 26).move_to(point(x, 2.1)))
            if level:
                drawn.add(guide(point(x - 1.2, 2.3), point(x - 1.2, -1.7), opacity=0.35))
        on = {u for edge in path for u in edge}
        drawn.add(graph_of(SPOTS, EDGES, colours=colours,
                           node_colours=[SECOND if u in on else ACCENT for u in range(len(SPOTS))]))
        self.add(fit(drawn, self))


class AddOrTakeOut(Figure):
    """The queue before every step, once when vertices are marked as they are added and once as they are taken out.

    The graph is the one of `push-or-pop` on the `depth-first-search` page, where the two versions differ.
    """

    file = "add-or-take-out"
    size = (700, 330)
    frame_h = 5.0

    def construct(self):
        near = {1: (2, 3, 4), 2: (1, 4), 3: (1,), 4: (1, 2)}

        def states(early: bool) -> tuple[list[list[int]], list[int]]:
            queue, marked, seen, order = deque([1]), {1} if early else set(), [], []
            while queue:
                seen.append(list(queue))
                v = queue.popleft()
                if not early:
                    if v in marked:
                        continue
                    marked.add(v)
                order.append(v)
                for u in near[v]:
                    if u not in marked:
                        queue.append(u)
                        if early:
                            marked.add(u)
            return seen, order

        spots = (point(0, 1.2), point(-1.1, 0), point(1.1, 0), point(0, -1.2))
        drawn, orders = VGroup(graph_of(spots, [(0, 1), (0, 2), (0, 3), (1, 3)])), []
        for x, early in ((3.0, True), (6.5, False)):
            seen, order = states(early)
            orders.append(order)
            for k, queue in enumerate(seen):
                for place, item in enumerate(queue):
                    colour = INK if place else SECOND
                    box = Rectangle(width=0.5, height=0.5).move_to(point(x + 0.5 * place, 1.25 - 0.68 * k))
                    # The orange box comes last, so that its neighbour doesn't cover its edge.
                    box.set_stroke(colour, width=STROKE_THIN if not place else HAIRLINE).set_z_index(0 if place else 1)
                    drawn.add(box, math(str(item), 26, colour).move_to(box))
            words = text("marked when added" if early else "marked when taken out", 26)
            drawn.add(words.move_to(point(x - 0.25, 2.0), aligned_edge=LEFT))
            visited = math(r",\ ".join(map(str, order)), 30, ACCENT)
            drawn.add(visited.move_to(point(x - 0.25, -2.2), aligned_edge=LEFT))
        assert orders[0] == orders[1] == [1, 2, 3, 4]
        self.add(fit(drawn, self, margin=0.15))


class SkippingALevel(Figure):
    """A new edge that would skip a level only brings the vertex at its end closer to the start."""

    file = "skipping-a-level"
    size = (740, 310)
    frame_h = 5.6

    def construct(self):
        def distances(edges: Sequence[tuple[int, int]]) -> list[int]:
            distance, queue = {0: 0}, deque([0])
            while queue:
                v = queue.popleft()
                for u in (sum(e) - v for e in edges if v in e):
                    if u not in distance:
                        distance[u] = distance[v] + 1
                        queue.append(u)
            return [distance[v] for v in range(len(SPOTS))]

        before, after = distances(EDGES), distances([*EDGES, (2, 6)])
        assert [v for v in range(len(SPOTS)) if before[v] != after[v]] == [6] and (before[6], after[6]) == (3, 2)
        wide, panels = 1.7, VGroup()
        for distance, moved in ((before, False), (after, True)):
            spots = [point(wide * d, SPOTS[v][1]) for v, d in enumerate(distance)]
            if moved:
                spots[6] = point(wide * distance[6], -2.6)
            colours = [ACCENT if v == 6 else INK for v in range(len(SPOTS))]
            drawn = VGroup(graph_of(spots, EDGES, colours=[INK] * len(EDGES), node_colours=colours))
            if moved:
                drawn.add(Line(spots[2], spots[6], buff=0.42).set_stroke(ACCENT, width=STROKE))
            else:
                whole = ArcBetweenPoints(spots[2], spots[6], angle=PI / 2.2)
                clear = 0.42 / whole.get_arc_length()
                arc = ArcBetweenPoints(whole.point_from_proportion(clear), whole.point_from_proportion(1 - clear),
                                       angle=PI / 2.2 * (1 - 2 * clear)).set_stroke(ACCENT, width=STROKE)
                drawn.add(DashedVMobject(arc, num_dashes=18))
            for level in range(4):
                drawn.add(text(f"distance {level}", 30).move_to(point(wide * level, 2.15)))
                if level:
                    x = wide * (level - 0.5)
                    drawn.add(guide(point(x, 2.35), point(x, -3.0), opacity=0.35))
            panels.add(drawn)
        panels[1].shift((3 * wide + 2.3) * RIGHT)
        middle = 3 * wide + 1.15
        self.add(fit(VGroup(panels, arrow(point(middle - 0.3, 0), point(middle + 0.3, 0))), self))


#: A maze as a grid graph, where # is a wall. We start at the top left and the exit is at the bottom right.
MAZE = (
    "...........",
    "########.#.",
    ".........#.",
    ".#.#.#.###.",
    ".#.#.......",
    ".#.###.####",
    ".#.........",
)
START, EXIT = (0, 0), (len(MAZE) - 1, len(MAZE[0]) - 1)

Cell = tuple[int, int]


def around(square: Cell) -> list[Cell]:
    """The open squares next to this one, in the order right, down, left and up."""
    r, c = square
    near = ((r, c + 1), (r + 1, c), (r, c - 1), (r - 1, c))
    return [(i, j) for i, j in near if 0 <= i < len(MAZE) and 0 <= j < len(MAZE[0]) and MAZE[i][j] == "."]


def maze(labels: dict[Cell, int], path: Sequence[Cell]) -> VGroup:
    """The maze with a number in the given squares, and with a way through it in orange."""
    step, drawn = 0.56, VGroup()
    for r, row in enumerate(MAZE):
        for c, kind in enumerate(row):
            spot, on = point(c * step, -r * step), (r, c) in path
            colour = INK if kind == "#" or (r, c) not in labels else SECOND if on else ACCENT
            pixel = Square(step).move_to(spot).set_stroke(INK, width=HAIRLINE, opacity=0.6)
            strength = 0.55 if kind == "#" else 0 if (r, c) not in labels else 0.3 if on else 0.16
            drawn.add(pixel.set_fill(colour, opacity=strength))
            if (r, c) in labels:
                drawn.add(math(str(labels[r, c]), 24, colour).move_to(spot))
    drawn.add(text("start", 26).next_to(point(0, 0), LEFT, buff=0.42))
    drawn.add(text("exit", 26).next_to(point(EXIT[1] * step, -EXIT[0] * step), RIGHT, buff=0.42))
    return drawn


def shortest_way() -> tuple[dict[Cell, int], list[Cell]]:
    """The distance of every square from the start, and the shortest way to the exit."""
    distance, parent, queue = {START: 0}, {}, deque([START])
    while queue:
        v = queue.popleft()
        for u in around(v):
            if u not in distance:
                distance[u], parent[u] = distance[v] + 1, v
                queue.append(u)
    way = [EXIT]
    while way[-1] != START:
        way.append(parent[way[-1]])
    return distance, way[::-1]


class MazeDistances(Figure):
    """The distance from the start in every square of a maze, and the shortest way out."""

    file = "maze-distances"
    size = (620, 350)
    frame_h = 4.4

    def construct(self):
        distance, way = shortest_way()
        assert distance[EXIT] == len(way) - 1 == 20
        self.add(fit(maze(distance, way), self, margin=0.15))
