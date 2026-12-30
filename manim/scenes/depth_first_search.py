"""Figures for the vault's `depth-first-search` page.

All numbers, trees and kinds of edges are computed by running the search on the
drawn graph, with the neighbours in alphabetical or increasing order. The kinds
of edges have the same colours in every figure: tree edges purple, back edges
orange, forward edges blue and cross edges green.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    ArcBetweenPoints,
    Circle,
    DashedVMobject,
    Dot,
    Line,
    Rectangle,
    VGroup,
    VMobject,
)

from figure import Figure, fit, point
from scenes.breadth_first_search import EXIT, START, Cell, around, maze, shortest_way
from scenes.connected_components import ARCS as WAYS
from scenes.connected_components import NAMES, SHADES, SPOTS, components, in_colours
from shapes import arrow, graph_of
from theme import ACCENT, DOT_R, HAIRLINE, INK, SECOND, SERIES, STROKE, STROKE_MID, STROKE_THIN, TIP, math, text

KINDS = {"tree": ACCENT, "back": SECOND, "forward": SERIES[1], "cross": SERIES[2]}


def curved(start: np.ndarray, end: np.ndarray, angle: float, colour: str, *, dashed: bool = False,
           clear: float = 0.42) -> VGroup:
    """A bent arrow between two vertices, trimmed to their circles along its own direction."""
    whole = ArcBetweenPoints(start, end, angle=angle)
    portion = clear / whole.get_arc_length()
    first, last = whole.point_from_proportion(portion), whole.point_from_proportion(1 - portion)
    arc = ArcBetweenPoints(first, last, angle=angle * (1 - 2 * portion)).set_stroke(colour, width=STROKE_MID)
    if not dashed:
        return VGroup(arc.add_tip(tip_length=TIP, tip_width=TIP).set_color(colour))
    tipped = arc.copy().add_tip(tip_length=TIP, tip_width=TIP).set_color(colour)
    return VGroup(DashedVMobject(arc, num_dashes=int(arc.get_arc_length() / 0.17)), tipped.tip)


class MazeDepthFirst(Figure):
    """The maze of the breadth first search, walked through by a depth first search that follows the right-hand rule."""

    file = "maze-depth-first"
    size = (620, 350)
    frame_h = 4.4

    def construct(self):
        order, steps = [], []

        def right_first(v: Cell, facing: Cell) -> list[Cell]:
            """The open squares around v: to the right of where we are facing, then straight on, left and back."""
            down, right = facing
            turns = ((right, -down), (down, right), (-right, down), (-down, -right))
            return [u for i, j in turns if (u := (v[0] + i, v[1] + j)) in around(v)]

        def walk(v: Cell, facing: Cell, way: list[Cell]) -> list[Cell] | None:
            order.append(v)
            steps.append(v)
            if v == EXIT:
                return [*way, v]
            for u in right_first(v, facing):
                if u not in order:
                    if found := walk(u, (u[0] - v[0], u[1] - v[1]), [*way, v]):
                        return found
                    steps.append(v)
            return None

        way = walk(START, (0, 1), [])
        assert way is not None and len(way) - 1 == 28 > len(shortest_way()[1]) - 1
        assert [k + 1 for k, v in enumerate(order) if v not in way] == list(range(18, 24))
        # With the right hand on the wall and no memory at all we take exactly the same steps.
        rule, facing = [START], (0, 1)
        while rule[-1] != EXIT:
            v, u = rule[-1], right_first(rule[-1], facing)[0]
            rule.append(u)
            facing = (u[0] - v[0], u[1] - v[1])
        assert rule == steps
        self.add(fit(maze({v: k + 1 for k, v in enumerate(order)}, way), self, margin=0.15))


class DfsTree(Figure):
    """A graph, and the tree that the search from vertex 1 builds in it. Dashed edges were not needed."""

    file = "dfs-tree"
    size = (640, 470)
    frame_h = 7.4

    def construct(self):
        edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4), (1, 4), (0, 5)]
        parent, order = {}, []

        def visit(v: int) -> None:
            order.append(v)
            for u in sorted({a + b - v for a, b in edges if v in (a, b)}):
                if u not in order:
                    parent[u] = v
                    visit(u)

        visit(0)
        tree = {(p, u) for u, p in parent.items()}
        rest = [e for e in edges if e not in tree]
        assert len(tree) == 5 and rest == [(0, 4), (1, 4)]
        flat = (point(-1.6, 0.4), point(0, 1.7), point(1.6, 1.0), point(1.6, -0.7), point(0, -1.4), point(-1.6, -2.0))
        left = graph_of(flat, sorted(tree), accents=sorted(tree))
        for a, b in rest:
            line = Line(flat[a], flat[b], buff=0.48).set_stroke(SECOND, width=STROKE_MID)
            left.add(DashedVMobject(line, num_dashes=int(line.get_length() / 0.17)))
        deep = (point(1.0, 3.0), point(0, 1.5), point(0, 0), point(0, -1.5), point(0, -3.0), point(2.0, 1.5))
        right = VGroup(graph_of(deep, sorted(tree), directed=True, accents=sorted(tree)))
        right.add(curved(deep[4], deep[1], -PI / 2.6, SECOND, dashed=True))
        right.add(curved(deep[4], deep[0], PI / 2.4, SECOND, dashed=True))
        right.move_to(point(5.0, left.get_center()[1]))
        low = right.get_bottom()[1] - 0.45
        words = VGroup(text("undirected graph", 28).move_to(point(left.get_center()[0], low)),
                       text("DFS tree", 28).move_to(point(right.get_center()[0], low)))
        self.add(fit(VGroup(left, right, words), self))


class Orderings(Figure):
    """The walk around a binary tree, which passes every vertex on its left, from below and on its right."""

    file = "orderings"
    size = (740, 330)
    frame_h = 4.9

    def construct(self):
        spots = {4: point(0, 1.2), 2: point(-1.05, 0.1), 6: point(1.05, 0.1), 1: point(-1.6, -1.05),
                 3: point(-0.5, -1.05), 5: point(0.5, -1.05), 7: point(1.6, -1.05)}
        children = {4: (2, 6), 2: (1, 3), 6: (5, 7)}
        sides = {"left": 0.36 * LEFT, "below": 0.36 * DOWN, "right": 0.36 * RIGHT}

        def around(v: int) -> list[tuple[int, str]]:
            first, second = (around(u) for u in children[v]) if v in children else ([], [])
            return [(v, "left"), *first, (v, "below"), *second, (v, "right")]

        tour, panels = around(4), VGroup()
        for title, side, words in (("pre-order", "left", "on the left"), ("in-order", "below", "from below"),
                                   ("post-order", "right", "on the right")):
            order = [v for v, where in tour if where == side]
            drawn = VGroup(*(Line(spots[v], spots[u], buff=0.27).set_stroke(INK, width=STROKE_THIN)
                             for v in children for u in children[v]))
            stops = [spots[v] + sides[where] for v, where in tour]
            route = VMobject().set_points_smoothly([spots[4] + 0.62 * LEFT + 0.35 * UP, *stops,
                                                    spots[4] + 0.62 * RIGHT + 0.35 * UP])
            drawn.add(route.set_stroke(SECOND, width=STROKE_THIN))
            tip = route.get_end() + 0.12 * UP
            drawn.add(arrow(route.point_from_proportion(0.985), tip, color=SECOND, width=STROKE_THIN))
            for v, spot in spots.items():
                ring = Circle(radius=0.25).move_to(spot).set_stroke(INK, width=STROKE_THIN)
                drawn.add(ring, math(str(v), 26).move_to(spot))
                drawn.add(Dot(spot + sides[side], radius=DOT_R, color=ACCENT))
            head = VGroup(text(title, 32, ACCENT), text(f"passed {words}", 27)).arrange(DOWN, buff=0.13)
            listed = math(r"\;".join(map(str, order)), 34, ACCENT)
            panels.add(VGroup(drawn, head.move_to(point(0, 2.35)), listed.move_to(point(0, -1.95))))
        assert [v for v, where in tour if where == "below"] == sorted(spots)
        self.add(fit(panels.arrange(RIGHT, buff=0.4), self, margin=0.1))


#: The example from the notes, with the edges of every vertex in alphabetical order.
PLACES = {"B": point(-2.2, 1.7), "A": point(0, 1.7), "C": point(2.2, 1.7), "E": point(-2.2, 0), "F": point(0, 0),
          "D": point(2.2, 0), "G": point(0, -1.7), "H": point(2.2, -1.7)}
ARCS = {"A": "BCF", "B": "E", "C": "D", "D": "AH", "E": "FGH", "F": "BG", "G": "", "H": "G"}


def numbers() -> tuple[dict[str, int], dict[str, int], dict[tuple[str, str], str]]:
    """The pre and post numbers, counted from 1, and the kind of every edge read off the intervals."""
    pre, post, tree, clock = {}, {}, set(), iter(range(1, 99))

    def visit(v: str) -> None:
        pre[v] = next(clock)
        for u in ARCS[v]:
            if u not in pre:
                tree.add((v, u))
                visit(u)
        post[v] = next(clock)

    visit("A")
    kinds = {}
    for u in ARCS:
        for v in ARCS[u]:
            if pre[u] < pre[v] and post[v] < post[u]:
                kinds[u, v] = "tree" if (u, v) in tree else "forward"
            elif pre[v] < pre[u] and post[u] < post[v]:
                kinds[u, v] = "back"
            else:
                assert post[v] < pre[u]
                kinds[u, v] = "cross"
    return pre, post, kinds


class PreAndPostNumbers(Figure):
    """The search on the example graph with its pre and post numbers, and the same numbers as nested intervals."""

    file = "pre-and-post-numbers"
    size = (760, 380)
    frame_h = 5.9

    def construct(self):
        pre, post, kinds = numbers()
        left = VGroup()
        for (u, v), kind in kinds.items():
            colour, a, b = ACCENT if kind == "tree" else INK, PLACES[u], PLACES[v]
            bend = {("E", "H"): 0.82 * PI, ("E", "G"): PI / 7, ("F", "B"): -PI / 7, ("D", "A"): -PI / 7}.get((u, v), 0)
            left.add(curved(a, b, bend, colour) if bend else arrow(a, b, color=colour, buff=0.46,
                                                                   width=STROKE if kind == "tree" else STROKE_MID))
        for v, spot in PLACES.items():
            ring = Circle(radius=0.38).move_to(spot).set_stroke(INK, width=STROKE_THIN)
            side = UP if v in "ABC" else LEFT if v == "E" else RIGHT
            times = math(f"{pre[v]}/{post[v]}", 26, SECOND).next_to(ring, side, buff=0.12)
            left.add(ring, math(v, 30).move_to(spot), times.shift(0.3 * UP * (v in "FG")))
        unit, right = 0.36, VGroup()
        depth = {"A": 0, "B": 1, "C": 1, "E": 2, "D": 2, "F": 3, "H": 3, "G": 4}
        for v, row in depth.items():
            y = 1.9 - 0.8 * row
            a, b = point(unit * pre[v], y), point(unit * post[v], y)
            bar = VGroup(Line(a, b).set_stroke(ACCENT, width=STROKE))
            bar.add(*(Line(e + 0.09 * DOWN, e + 0.09 * UP).set_stroke(ACCENT, width=STROKE) for e in (a, b)))
            right.add(bar, math(f"I_{v}", 26, ACCENT).move_to((a + b) / 2 + 0.24 * UP))
            right.add(*(math(str(by[v]), 21, SECOND).next_to(e, DOWN, buff=0.13) for by, e in ((pre, a), (post, b))))
        right.move_to(point(6.4, 0.45))
        orders = VGroup()
        for words, by in (("pre-order", pre), ("post-order", post)):
            listed = math(r"\;".join(sorted(pre, key=by.get)), 28, ACCENT)
            orders.add(VGroup(text(words, 26), listed).arrange(RIGHT, buff=0.25))
        orders.arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to(point(6.4, -2.6))
        self.add(fit(VGroup(left, right, orders), self, margin=0.15))


def interval(name: str, first: float, last: float, y: float, colour: str) -> VGroup:
    """One small interval with its name above it."""
    a, b = point(first, y), point(last, y)
    ends = (Line(e + 0.07 * DOWN, e + 0.07 * UP) for e in (a, b))
    drawn = VGroup(Line(a, b), *ends).set_stroke(colour, width=STROKE_MID)
    return VGroup(drawn, math(name, 24, colour).move_to((a + b) / 2 + 0.18 * UP))


class EdgeTypes(Figure):
    """The search tree of the example with all other edges added, and the interval pattern of every kind."""

    file = "edge-types"
    size = (760, 430)
    frame_h = 6.7

    def construct(self):
        _, _, kinds = numbers()
        spots = {"A": point(0, 2.5), "B": point(-1.2, 1.25), "C": point(1.2, 1.25), "E": point(-1.2, 0),
                 "D": point(1.2, 0), "F": point(-2.1, -1.25), "H": point(-0.1, -1.25), "G": point(-2.1, -2.5)}
        # The two long ones bend far enough to pass B and C on the outside.
        bends = {("F", "B"): -PI / 4, ("D", "A"): 0.85 * PI, ("A", "F"): 0.62 * PI, ("E", "G"): -PI / 6,
                 ("D", "H"): -PI / 6, ("H", "G"): -PI / 6}
        left = VGroup()
        for (u, v), kind in kinds.items():
            if kind == "tree":
                left.add(arrow(spots[u], spots[v], color=ACCENT, buff=0.42, width=STROKE))
            else:
                left.add(curved(spots[u], spots[v], bends[u, v], KINDS[kind], clear=0.4))
        for v, spot in spots.items():
            left.add(Circle(radius=0.34).move_to(spot).set_stroke(INK, width=STROKE_THIN), math(v, 28).move_to(spot))
        right = VGroup()
        rows = (("tree", (0, 2), (0.45, 1.55)), ("forward", (0, 2), (0.45, 1.55)), ("back", (0.45, 1.55), (0, 2)),
                ("cross", (1.15, 2), (0, 0.85)), (None, (0, 0.85), (1.15, 2)), (None, (0, 1.3), (0.7, 2)))
        for k, (kind, u, v) in enumerate(rows):
            y, colour = 2.55 - 1.0 * k, KINDS.get(kind, INK)
            outer, inner = (("a", u), ("b", v)) if u[1] - u[0] >= v[1] - v[0] else (("b", v), ("a", u))
            flat = kind == "cross" or k == 4
            row = VGroup(interval(outer[0], *outer[1], y, colour),
                         interval(inner[0], *inner[1], y if flat else y - 0.36, colour))
            examples = r",\ ".join(f"({a}, {b})" for (a, b), which in kinds.items() if which == kind)
            if kind:
                listed = r"(A, B),\ (B, E),\ \dots" if kind == "tree" else examples
                words = VGroup(text(kind, 28, colour), math(listed, 24))
            else:
                words = VGroup(text("not possible", 28))
                row.set_opacity(0.6)
            words.arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(point(2.45, y - 0.08), RIGHT, buff=0)
            right.add(row, words)
        right.move_to(point(5.6, 0))
        self.add(fit(VGroup(left, right), self, margin=0.15))


def box_stack(items: Sequence[int], x: float) -> VGroup:
    """A stack drawn upwards. The one on top is orange because it is taken out next."""
    drawn = VGroup()
    for k, item in enumerate(items):
        colour = SECOND if k == len(items) - 1 else INK
        box = Rectangle(width=0.5, height=0.5).move_to(point(x, 0.5 * k))
        box.set_stroke(colour, width=HAIRLINE if colour == INK else STROKE_THIN)
        drawn.add(box, math(str(item), 26, colour).move_to(box))
    return drawn


class PushOrPop(Figure):
    """The stack before every step, once when vertices are marked as they are pushed and once as they are popped."""

    file = "push-or-pop"
    size = (740, 330)
    frame_h = 5.0

    def construct(self):
        near = {1: (2, 3, 4), 2: (1, 4), 3: (1,), 4: (1, 2)}

        def states(on_push: bool) -> tuple[list[list[int]], list[int]]:
            stack, marked, seen, order = [1], {1} if on_push else set(), [], []
            while stack:
                seen.append(list(stack))
                v = stack.pop()
                if not on_push:
                    if v in marked:
                        continue
                    marked.add(v)
                order.append(v)
                for u in near[v]:
                    if u not in marked:
                        stack.append(u)
                        if on_push:
                            marked.add(u)
            return seen, order

        spots = (point(0, 1.2), point(-1.1, 0), point(1.1, 0), point(0, -1.2))
        graph = graph_of(spots, [(0, 1), (0, 2), (0, 3), (1, 3)])
        right = VGroup()
        for y, on_push in ((0.75, True), (-1.85, False)):
            seen, order = states(on_push)
            row = VGroup(*(box_stack(stack, 0.95 * k) for k, stack in enumerate(seen)))
            words = VGroup(text("marked when pushed" if on_push else "marked when popped", 28),
                           math(r",\ ".join(map(str, order)), 30, ACCENT)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
            right.add(row.shift(UP * y), words.next_to(point(5.3, y + 0.35), RIGHT, buff=0))
            print(self.file, on_push, seen, order)
        right.next_to(graph, RIGHT, buff=1.0)
        self.add(fit(VGroup(graph, right), self, margin=0.15))


class Kosaraju(Figure):
    """The two searches of the algorithm: the post numbers, and then the components in the reversed graph."""

    file = "kosaraju"
    size = (760, 330)
    frame_h = 6.6

    def construct(self):
        # Closer together than on the other page, because the graph is drawn twice next to each other.
        spots = [point(0.7 * x - 0.35 * (v == 0), 1.05 * y) for v, (x, y, _) in enumerate(SPOTS)]
        post, clock, seen = {}, iter(range(1, 99)), set()

        def leave(v: int) -> None:
            seen.add(v)
            next(clock)
            for u in sorted(b for a, b in WAYS if a == v):
                if u not in seen:
                    leave(u)
            post[v] = next(clock)

        for v in range(len(SPOTS)):
            if v not in seen:
                leave(v)
        back, found = sorted((b, a) for a, b in WAYS), []
        for v in sorted(post, key=post.get, reverse=True):
            if not any(v in group for group in found):
                group, todo = {v}, [v]
                while todo:
                    x = todo.pop()
                    new = {b for a, b in back if a == x and not any(b in g for g in found)} - group
                    group |= new
                    todo += new
                found.append(group)
        assert found == [{5}, {6, 7}, {1, 2, 3, 4}, {0}]
        assert sorted(map(sorted, found)) == sorted(map(sorted, components(len(SPOTS), WAYS)))

        left = graph_of(spots, WAYS, labels=NAMES, directed=True)
        for v, spot in enumerate(spots):
            side = {0: LEFT, 1: UP, 2: RIGHT, 3: RIGHT, 4: LEFT, 5: UP, 6: UP, 7: DOWN}[v]
            left.add(math(str(post[v]), 32, SECOND).move_to(spot + 0.68 * side))
        groups = components(len(SPOTS), WAYS)
        right = in_colours(spots, back, groups, NAMES, True)
        for k, group in enumerate(found):
            top, height = ((5, 0.92), (6, 0.92), (1, 0.92), (0, 0.92))[k]
            right.add(math(f"{k + 1}.", 32, SHADES[groups.index(group)]).move_to(spots[top] + height * UP))
        panels = VGroup(left, right.shift(8.7 * RIGHT))
        low = min(left.get_bottom()[1], right.get_bottom()[1]) - 0.5
        words = VGroup(text("post numbers", 34).move_to(point(0, low)),
                       text("reversed edges", 34).move_to(point(8.7, low)))
        self.add(fit(VGroup(panels, words), self, margin=0.15))
