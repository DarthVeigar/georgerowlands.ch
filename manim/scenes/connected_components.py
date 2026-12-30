"""Figures for the vault's `connected-components` page.

The components are computed from the edges with a search, and each one is drawn
in its own colour inside a dashed outline. The directed graph is the same in all
of its figures, so the reader can see that only the question changes: what is
joined at all, what can reach each other, and what is left when each strong
component is shrunk to one vertex.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Dot, Line, VGroup, VMobject

from figure import Figure, fit, point
from scenes.graphs import NAMES as FRIENDS
from scenes.graphs import PEOPLE
from scenes.walks_paths_cycles import HOUSES, house
from shapes import CornerAxes, arrow, describe, enclosure, graph_of, guide, numbered, squiggle
from theme import ACCENT, DOT_R, INK, SECOND, SERIES, STROKE, STROKE_MID, STROKE_THIN, math, text

#: The colours of the components, largest first.
SHADES = (ACCENT, SECOND, SERIES[1], SERIES[2])

Edges = Sequence[tuple[int, int]]


def reach(start: int, edges: Edges) -> set[int]:
    """Everything a directed walk from `start` can get to."""
    found, todo = {start}, [start]
    while todo:
        v = todo.pop()
        new = {b for a, b in edges if a == v} - found
        found |= new
        todo += new
    return found


def components(count: int, edges: Edges) -> list[set[int]]:
    """The strong components, largest first. With every edge in both directions they are the ordinary ones."""
    away = [reach(v, edges) for v in range(count)]
    groups = {frozenset(u for u in away[v] if v in away[u]) for v in range(count)}
    return sorted((set(g) for g in groups), key=lambda g: (-len(g), min(g)))


def both_ways(edges: Edges) -> list[tuple[int, int]]:
    return [*edges, *((b, a) for a, b in edges)]


def in_colours(spots: Sequence[np.ndarray], edges: Edges, groups: list[set[int]], names: str, directed: bool) -> VGroup:
    """A graph with each group in its own colour, and the edges between groups in grey."""
    shade = {v: SHADES[k] for k, group in enumerate(groups) for v in group}
    colours = [shade[a] if any({a, b} <= g for g in groups) else INK for a, b in edges]
    drawn = graph_of(spots, edges, labels=names, directed=directed, colours=colours,
                     node_colours=[shade[v] for v in range(len(spots))])
    return VGroup(drawn, *(enclosure([spots[v] for v in group], SHADES[k]) for k, group in enumerate(groups)))


class TwoComponents(Figure):
    """An undirected graph with two connected components."""

    file = "connected-components"
    size = (700, 300)
    frame_h = 5.0

    def construct(self):
        spots = [point(x, y) for x, y in (
            (-3.2, 0), (-4.7, 0.9), (-3.1, 1.6), (-1.2, 0), (-1.0, 1.6), (0.5, 0.45),
            (1.9, -0.45), (-0.4, -1.5), (-2.1, -1.5), (4.9, -0.9), (5.8, 0.8), (4.0, 0.6))]
        edges = [(0, 1), (0, 2), (0, 3), (3, 4), (3, 5), (5, 6), (3, 7), (3, 8), (9, 11), (9, 10)]
        groups = components(12, both_ways(edges))
        assert [len(g) for g in groups] == [9, 3]
        self.add(fit(in_colours(spots, edges, groups, "ABCDEFGHIJKL", False), self, margin=0.15))


class JoiningPaths(Figure):
    """A path from a to b and one from b to c that share a vertex, and the path that is left without the detour."""

    file = "joining-paths"
    size = (680, 250)
    frame_h = 3.7

    def construct(self):
        spots = {"a": point(-2, -0.7), "d": point(0, -0.7), "c": point(2, -0.7), "b": point(0, 1.1)}
        first, second = "adb", "bdc"
        joined = first + second[1:]
        kept = joined[:joined.index("d")] + joined[joined.rindex("d"):]
        assert joined == "adbdc" and kept == "adc"
        # The two parts between d and b bulge to different sides, so that they don't touch.
        low, high = spots["d"][1], spots["b"][1]
        up = [point(-0.17, low + 0.32), point(-0.42, low + 0.8), point(-0.42, high - 0.8), point(-0.17, high - 0.32)]
        down = [spot * point(-1, 1) for spot in up[::-1]]
        panels = VGroup()
        for walk in (joined, kept):
            full = walk == joined
            drawn = VGroup(squiggle(spots["a"], spots["d"], 6, color=ACCENT, buff=0.36),
                           squiggle(spots["d"], spots["c"], 19, color=SECOND, buff=0.36))
            for (start, out, back, end), seed, colour in ((up, 4, ACCENT), (down, 23, SECOND)):
                drawn.add(squiggle(start, end, seed, handles=(out, back), color=colour if full else INK,
                                   width=STROKE if full else STROKE_THIN, head=full, opacity=1 if full else 0.35))
            for name, spot in spots.items():
                colour = INK if name not in walk else SECOND if name == "c" else ACCENT
                drawn.add(house(name, spot, colour))
            words = math(r"(" + r", \ldots, ".join(walk) + r")", 30).move_to(point(0, -1.55))
            panels.add(VGroup(drawn, words))
        panels[1].shift(5.8 * RIGHT)
        self.add(fit(VGroup(panels, arrow(point(2.5, -0.7), point(3.3, -0.7))), self))


class AddingEdges(Figure):
    """A graph that gets its edges one by one. The new edge is purple if it joins two components, or else orange."""

    file = "adding-edges"
    size = (740, 210)
    frame_h = 3.2

    def construct(self):
        spots = [point(x, y) for x, y in ((-0.65, 0.7), (0.65, 0.7), (-0.65, -0.35), (0.65, -0.35), (0, 0.17))]
        edges = [(0, 1), (2, 3), (0, 2), (1, 3)]
        counts = [len(components(5, both_ways(edges[:k]))) for k in range(len(edges) + 1)]
        assert counts == [5, 4, 3, 2, 2] and all(c >= 5 - k for k, c in enumerate(counts))
        panels = VGroup()
        for k, count in enumerate(counts):
            joins = k > 0 and count < counts[k - 1]
            drawn = VGroup()
            for e, (a, b) in enumerate(edges[:k]):
                colour = INK if e < k - 1 else ACCENT if joins else SECOND
                drawn.add(Line(spots[a], spots[b]).set_stroke(colour, width=STROKE))
            drawn.add(*(Dot(spot, radius=0.1, color=INK) for spot in spots))
            words = VGroup(text(f"{k} {'edge' if k == 1 else 'edges'}", 26), text(f"{count} components", 26))
            panels.add(VGroup(drawn, words.arrange(DOWN, buff=0.12).move_to(point(0, -1.15))).shift(2.6 * k * RIGHT))
        for k in range(len(edges)):
            middle = point(2.6 * k + 1.3, 0.17)
            panels.add(arrow(middle - 0.22 * RIGHT, middle + 0.22 * RIGHT))
        self.add(fit(panels, self))


class LikesComponents(Figure):
    """Who can reach each other in the graph of the likes, with and without the directions of the edges."""

    file = "likes-components"
    size = (740, 230)
    frame_h = 3.7

    def construct(self):
        likes = [(0, 1), (0, 2), (1, 3), (1, 4), (4, 1)]
        strong, weak = components(6, likes), components(6, both_ways(likes))
        assert len(strong) == 5 and strong[0] == {1, 4} and weak == [{0, 1, 2, 3, 4}, {5}]
        sides = (UP + 0.5 * LEFT, UP, LEFT, RIGHT, RIGHT, UP)
        spots = [0.78 * spot for spot in PEOPLE]
        panels = VGroup()
        for groups, directed, words in ((strong, True, "path in both directions"), (weak, False, "directions ignored")):
            together = groups[0]
            drawn = VGroup()
            for a, b in likes:
                if (b, a) in likes and a > b:
                    continue  # one line with a head at each end
                colour = ACCENT if {a, b} <= together else INK
                if directed:
                    drawn.add(arrow(spots[a], spots[b], color=colour, buff=DOT_R + 0.06, both=(b, a) in likes))
                else:
                    drawn.add(Line(spots[a], spots[b], buff=DOT_R + 0.06).set_stroke(colour, width=STROKE_MID))
            for v, spot in enumerate(spots):
                colour = ACCENT if v in together else INK
                # Without directions Alice is in the middle of the outline, and the name fits inside of it.
                side, room = (UP + 0.5 * LEFT, 0.12) if v == 1 and not directed else (sides[v], 0.38)
                drawn.add(Dot(spot, radius=DOT_R, color=colour))
                drawn.add(text(FRIENDS[v], 30, colour).next_to(spot, side, buff=room))
            drawn.add(*(enclosure([spots[v] for v in group], ACCENT if group is together else INK, 0.3)
                        for group in groups))
            panels.add(VGroup(drawn, text(words, 30).move_to(point(drawn.get_center()[0], -1.75))))
        self.add(fit(panels.arrange(RIGHT, buff=0.9), self))


#: The directed graph of the other figures. A two-way arrow is two edges.
SPOTS = (point(-4.6, 0.0), point(-2.2, 1.9), point(-0.3, 0.6), point(-0.6, -1.7), point(-3.7, -1.7),
         point(2.0, 0.5), point(4.6, 0.5), point(3.3, -1.5))
ARCS = [(4, 0), (4, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 4), (5, 7), (6, 7), (7, 6)]
NAMES = "ABCDEFGH"


class WeaklyConnected(Figure):
    """What is joined when the directions are ignored."""

    file = "weakly-connected"
    size = (680, 350)
    frame_h = 5.6

    def construct(self):
        groups = components(8, both_ways(ARCS))
        assert [len(g) for g in groups] == [5, 3]
        self.add(fit(in_colours(SPOTS, ARCS, groups, NAMES, True), self, margin=0.15))


class StronglyConnected(Figure):
    """What can reach each other along the arrows."""

    file = "strongly-connected"
    size = (680, 350)
    frame_h = 5.6

    def construct(self):
        groups = components(8, ARCS)
        assert groups == [{1, 2, 3, 4}, {6, 7}, {0}, {5}]
        self.add(fit(in_colours(SPOTS, ARCS, groups, NAMES, True), self, margin=0.15))


class OneWayStreets(Figure):
    """The town of the `walks-paths-cycles` page with one-way streets, before and after one of them is turned around."""

    file = "one-way-streets"
    size = (680, 260)
    frame_h = 3.9

    def construct(self):
        names, panels = "ABCDE", VGroup()
        streets = ["AB", "BC", "CA", "CD", "DE", "EC"]
        for turned, words in ((None, "one component"), ("EC", "three components")):
            ways = [way[::-1] if way == turned else way for way in streets]
            groups = components(5, [(names.index(a), names.index(b)) for a, b in ways])
            assert [len(g) for g in groups] == ([5] if turned is None else [3, 1, 1])
            shade = {names[v]: SHADES[k] for k, group in enumerate(groups) for v in group}
            drawn = VGroup()
            for a, b in ways:
                colour = shade[a] if shade[a] == shade[b] else INK
                drawn.add(arrow(HOUSES[a], HOUSES[b], color=colour, width=STROKE, buff=0.36))
            drawn.add(*(house(name, spot, shade[name]) for name, spot in HOUSES.items()))
            panels.add(VGroup(drawn, text(words, 28).move_to(point(0, -1.7))))
        panels[1].shift(5.4 * RIGHT)
        self.add(fit(panels, self))


class Condensation(Figure):
    """Every strong component shrunk to one vertex. The edges that are left never form a cycle."""

    file = "condensation"
    size = (560, 200)
    frame_h = 3.0

    def construct(self):
        groups = components(8, ARCS)
        home = {v: k for k, group in enumerate(groups) for v in group}
        left = sorted({(home[a], home[b]) for a, b in ARCS if home[a] != home[b]})
        assert all(len(g) == 1 for g in components(len(groups), left))
        spots = (point(-1.2, 0), point(3.6, 0), point(-3.6, 0), point(1.4, 0))
        half = [0.157 * (len(group) - 1) for group in groups]  # half the length of the straight part of an outline
        drawn = VGroup()
        for a, b in left:
            way = np.sign(spots[b][0] - spots[a][0]) * RIGHT
            drawn.add(arrow(spots[a] + way * (half[a] + 0.5), spots[b] - way * (half[b] + 0.5)))
        for k, group in enumerate(groups):
            label = math(r"\,".join(NAMES[v] for v in sorted(group)), 32, SHADES[k]).move_to(spots[k])
            drawn.add(label, enclosure([spots[k] - half[k] * RIGHT, spots[k] + half[k] * RIGHT], SHADES[k], 0.45))
        self.add(fit(drawn, self))


class GiantComponent(Figure):
    """The largest component of a random graph while edges are added one by one."""

    file = "giant-component"
    size = (640, 360)
    frame_h = 5.0
    COUNT = 20_000

    def construct(self):
        pick, group, size = random.Random(1), list(range(self.COUNT)), [1] * self.COUNT

        def root(v: int) -> int:
            while group[v] != v:
                group[v] = group[group[v]]
                v = group[v]
            return v

        largest, curve = 1, [(0.0, 1 / self.COUNT)]
        for m in range(1, 2 * self.COUNT + 1):
            a, b = root(pick.randrange(self.COUNT)), root(pick.randrange(self.COUNT))
            if a != b:
                if size[a] < size[b]:
                    a, b = b, a
                group[b], size[a] = a, size[a] + size[b]
                largest = max(largest, size[a])
            if m % 200 == 0:
                curve.append((2 * m / self.COUNT, largest / self.COUNT))
        for degree in (0.8, 1.0, 1.2, 1.5, 2.0, 4.0):
            print(self.file, degree, f"{min(curve, key=lambda p: abs(p[0] - degree))[1]:.3f}")
        axes = CornerAxes((0, 4), (0, 1), 6.2, 3.1)
        line = VMobject().set_points_as_corners([axes.c2p(x, y) for x, y in curve]).set_stroke(ACCENT, width=STROKE)
        half = guide(axes.c2p(0, 0.5), axes.c2p(4, 0.5))
        start = guide(axes.c2p(1, 0), axes.c2p(1, 1), color=SECOND, opacity=0.9)
        self.add(fit(VGroup(
            axes, half, start, line, numbered(axes, (0, 1, 2, 3, 4), (0, 0.5, 1)),
            text("average degree 1", 26, SECOND).next_to(start.get_end(), RIGHT, buff=0.15),
            text("largest component", 26, ACCENT).next_to(axes.c2p(3.1, 0.94), DOWN, buff=0.42),
            describe(axes, "average degree", "share of all vertices", below=0.45, beside=0.6),
        ), self, margin=0.15))


class GiantComponentEquation(Figure):
    """Both sides of S = 1 - exp(-cS). A second solution needs a curve that starts steeper than the line."""

    file = "giant-component-equation"
    size = (480, 420)
    frame_h = 5.3

    def construct(self):
        axes = CornerAxes((0, 1), (0, 1), 4.2, 3.9)
        steps = np.linspace(0, 1, 101)
        drawn = VGroup(axes, numbered(axes, (0, 1), (0, 1)))
        drawn.add(Line(axes.c2p(0, 0), axes.c2p(1, 1)).set_stroke(INK, width=STROKE))
        drawn.add(math("S", 30).next_to(axes.c2p(1, 1), RIGHT, buff=0.15))
        for c, colour in ((2, ACCENT), (1, SECOND), (0.5, SERIES[1])):
            spots = [axes.c2p(s, 1 - np.exp(-c * s)) for s in steps]
            drawn.add(VMobject().set_points_as_corners(np.array(spots)).set_stroke(colour, width=STROKE))
            drawn.add(math(f"c = {c:g}", 30, colour).next_to(spots[-1], RIGHT, buff=0.15))
        share = 1.0
        for _ in range(200):
            share = 1 - np.exp(-2 * share)
        assert abs(share - 0.797) < 0.001
        meet = axes.c2p(share, share)
        drawn.add(guide(meet, axes.c2p(share, 0), color=ACCENT, opacity=0.9), Dot(meet, radius=DOT_R, color=ACCENT))
        drawn.add(math(f"{share:.1f}", 26, ACCENT).next_to(axes.c2p(share, 0), DOWN, buff=0.14))
        drawn.add(describe(axes, up="both sides of the equation", beside=0.4))
        drawn.add(math("S", 30).next_to(axes.c2p(0.5, 0), DOWN, buff=0.4))
        self.add(fit(drawn, self, margin=0.12))
