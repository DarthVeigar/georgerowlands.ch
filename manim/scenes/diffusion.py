"""Figures for the vault's `diffusion` page.

Every process is simulated from its rules, and the figures show the states it goes through. Orange is what became
active in the current step and purple what was active before. In the voter model they are the two opinions.
"""

from __future__ import annotations

from math import erf, exp, sqrt

import numpy as np
from manim import DOWN, LEFT, PI, RIGHT, UP, Circle, DashedLine, Dot, Line, Polygon, VGroup, VMobject

from figure import Figure, fit, point
from shapes import CornerAxes, arrow, describe, guide, numbered
from theme import ACCENT, INK, SECOND, STROKE, STROKE_MID, STROKE_THIN, math, text

RADIUS = 0.3

Edge = tuple[int, int]


def vertex(name: str, spot: np.ndarray, colour: str = INK, *, fill: float = 0.0, size: float = 28) -> VGroup:
    ring = Circle(radius=RADIUS).move_to(spot).set_stroke(colour, width=STROKE_THIN).set_fill(colour, opacity=fill)
    return VGroup(ring, math(name, size, colour).move_to(spot))


def connection(a: np.ndarray, b: np.ndarray, *, dashed: bool) -> VMobject:
    """The line between two vertices, dashed when the attempt on it failed."""
    return DashedLine(a, b, buff=RADIUS + 0.04, dash_length=0.09) if dashed else Line(a, b, buff=RADIUS + 0.04)


def in_rows(panels: list[VGroup], step: np.ndarray, columns: int = 2) -> VGroup:
    """Panels on a grid. They are only shifted, so that the same vertex stays at the same height in a row."""
    return VGroup(*(panel.shift(point(step[0] * (k % columns), -step[1] * (k // columns)))
                    for k, panel in enumerate(panels)))


class RogersCurve(Figure):
    """The bell curve of the adoption times cut into five segments, and the market share as its running total."""

    file = "rogers-curve"
    size = (720, 400)
    frame_h = 5.4

    def construct(self):
        def below(x: float) -> float:
            return (1 + erf(x / sqrt(2))) / 2

        edge, cuts = 3.1, (-2, -1, 0, 1)
        names = ("innovators", r"early\\adopters", r"early\\majority", r"late\\majority", "laggards")
        shares = (2.5, 13.5, 34, 34, 16)
        exact = [100 * (below(b) - below(a)) for a, b in zip((-9, *cuts), (*cuts, 9), strict=True)]
        assert all(abs(a - b) < 0.5 for a, b in zip(shares, exact, strict=True)), exact

        axes = CornerAxes((-edge, edge), (0, 1), 7.4, 3.0)
        bell = axes.plot(lambda x: 0.55 * exp(-x * x / 2), x_range=[-edge, edge, 0.05])
        total = axes.plot(below, x_range=[-edge, edge, 0.05])
        drawn = VGroup(axes.x_axis, bell.set_stroke(ACCENT, width=STROKE), total.set_stroke(SECOND, width=STROKE))
        for x, name in zip(cuts, (r"\mu - 2\sigma", r"\mu - \sigma", r"\mu", r"\mu + \sigma"), strict=True):
            drawn.add(Line(axes.c2p(x, 0), axes.c2p(x, 0.55 * exp(-x * x / 2))).set_stroke(ACCENT, width=STROKE_THIN))
            below_axis = axes.c2p(x, 0) + 0.38 * DOWN
            drawn.add(math(name, 24).move_to(below_axis, aligned_edge=DOWN))
        for x, name, share in zip((-2.55, -1.5, -0.5, 0.5, 2.05), names, shares, strict=True):
            drawn.add(text(name, 24, ACCENT).move_to(axes.c2p(x, 0) + 0.85 * DOWN))
            drawn.add(text(rf"{share:g}\,\%", 24, ACCENT).move_to(axes.c2p(x, 0) + 1.4 * DOWN))
        scale = Line(axes.c2p(edge, 0), axes.c2p(edge, 1.0)).set_stroke(SECOND, width=STROKE_THIN)
        drawn.add(scale)
        for share in (25, 50, 75, 100):
            spot = axes.c2p(edge, share / 100)
            drawn.add(Line(spot + 0.06 * LEFT, spot + 0.06 * RIGHT).set_stroke(SECOND, width=STROKE_THIN))
            drawn.add(math(str(share), 22, SECOND).next_to(spot, RIGHT, buff=0.16))
        drawn.add(text(r"market share in \%", 24, SECOND).rotate(-PI / 2).next_to(scale, RIGHT, buff=0.7))
        drawn.add(text("time of adoption", 24).move_to(axes.c2p(0, 0) + 1.95 * DOWN))
        self.add(fit(drawn, self, margin=0.15))


# --- the independent cascade model ----------------------------------------------

#: The network of the example with the probability of every edge, and the random number that is drawn for it.
CASCADE = {1: point(0, 0), 2: point(1.15, 0.75), 3: point(1.15, -0.75), 4: point(2.3, 0), 5: point(4.3, 0),
           6: point(5.45, 0.75), 7: point(5.45, -0.75)}
CHANCE: dict[Edge, float] = {(1, 2): 0.5, (1, 3): 0.8, (2, 4): 0.2, (3, 4): 0.1, (4, 5): 0.6, (5, 6): 0.3, (5, 7): 0.9}
DRAWN: dict[Edge, float] = {(1, 2): 0.4, (1, 3): 0.9, (2, 4): 0.1, (3, 4): 0.9, (4, 5): 0.4, (5, 6): 0.2, (5, 7): 1.0}


def cascade(start: set[int]) -> list[tuple[set[int], dict[Edge, bool]]]:
    """The newly active vertices of every step, with the attempts that were made in it and whether they succeeded."""
    active, steps = set(start), [(set(start), {})]
    while steps[-1][0]:
        tried = {edge: DRAWN[edge] <= p for edge, p in CHANCE.items() for a, b in (edge, edge[::-1])
                 if a in steps[-1][0] and b not in active}
        new = {v for edge, worked in tried.items() if worked for v in edge if v not in active}
        active |= new
        steps.append((new, tried))
    return steps


def chance_label(edge: Edge, words: str, colour: str, size: float = 24) -> VMobject:
    """What stands next to an edge of the cascade network, on the side that points away from the middle."""
    a, b = (CASCADE[v] for v in edge)
    middle = (a + b) / 2
    side = {(1, 2): point(-0.32, 0.24), (1, 3): point(-0.32, -0.24), (2, 4): point(0.32, 0.24),
            (3, 4): point(0.32, -0.24), (4, 5): point(0, 0.24), (5, 6): point(-0.32, 0.24),
            (5, 7): point(-0.32, -0.24)}[edge]
    shown = math(words, size, colour).move_to(middle + side)
    if side[0] < 0:
        shown.move_to(middle + side + 0.1 * RIGHT, aligned_edge=RIGHT)
    elif side[0] > 0:
        shown.move_to(middle + side + 0.1 * LEFT, aligned_edge=LEFT)
    return shown


class IndependentCascade(Figure):
    """A run of the independent cascade model on seven vertices, with the random number that is drawn for each try."""

    file = "independent-cascade"
    size = (700, 500)
    frame_h = 9.4

    def construct(self):
        steps = cascade({1})
        assert [new for new, _ in steps] == [{1}, {2}, {4}, {5}, {6}, set()]
        panels, active, over = [], set(), {}
        for t, (new, tried) in enumerate(steps):
            drawn = VGroup()
            for edge, p in CHANCE.items():
                a, b = (CASCADE[v] for v in edge)
                now, colour, words = edge in tried, INK, f"{p:g}"
                if now:
                    colour = SECOND
                    words = rf"{DRAWN[edge]:.1f} {r'\leq' if tried[edge] else '>'} {p:g}"
                elif over.get(edge):
                    colour = ACCENT
                failed = (edge in tried and not tried[edge]) or over.get(edge) is False
                strong = now or over.get(edge)
                drawn.add(connection(a, b, dashed=failed)
                          .set_stroke(colour, width=STROKE if strong else STROKE_THIN, opacity=1 if strong else 0.6))
                drawn.add(chance_label(edge, words, colour if now else INK, 26 if now else 24))
            for v, spot in CASCADE.items():
                colour = SECOND if v in new else ACCENT if v in active else INK
                drawn.add(vertex(str(v), spot, colour, fill=0.3 if colour != INK else 0))
            result = rf"\{{{', '.join(map(str, sorted(new)))}\}}" if new else r"\varnothing"
            title = math(rf"S_{t} = {result}", 32, SECOND if new else INK).move_to(point(3.3, -1.45))
            panels.append(VGroup(drawn, title))
            active |= new
            over |= tried
        self.add(fit(in_rows(panels, point(7.4, 3.3)), self, margin=0.15))


class LiveEdges(Figure):
    """The same run with all random numbers drawn at the start, and the paths that are left over."""

    file = "live-edges"
    size = (740, 240)
    frame_h = 3.5

    def construct(self):
        kept = [edge for edge, p in CHANCE.items() if DRAWN[edge] <= p]
        reached = {1}
        for _ in CASCADE:
            reached |= {v for edge in kept if reached & set(edge) for v in edge}
        assert reached == set().union(*(new for new, _ in cascade({1})))
        panels = []
        for words, everything in (("draw a number for every edge", True), ("follow the edges that are left", False)):
            drawn = VGroup()
            for edge, p in CHANCE.items():
                a, b = (CASCADE[v] for v in edge)
                good = edge in kept
                if not good and not everything:
                    continue
                drawn.add(connection(a, b, dashed=not good)
                          .set_stroke(ACCENT if good else INK, width=STROKE if good else STROKE_THIN))
                if everything:
                    label = rf"{DRAWN[edge]:.1f} {r'\leq' if good else '>'} {p:g}"
                    drawn.add(chance_label(edge, label, ACCENT if good else INK))
            for v, spot in CASCADE.items():
                colour = INK if everything and v != 1 else SECOND if v == 1 else ACCENT if v in reached else INK
                drawn.add(vertex(str(v), spot, colour, fill=0.3 if colour != INK else 0))
            panels.append(VGroup(drawn, text(words, 28).move_to(point(2.7, -1.6))))
        panels[1].shift(7.9 * RIGHT)
        self.add(fit(VGroup(*panels, arrow(point(6.3, 0), point(7.3, 0))), self))


class VertexCoverNetwork(Figure):
    """A graph with a vertex cover of size two, and the network where picking it activates every edge."""

    file = "vertex-cover-network"
    size = (640, 320)
    frame_h = 4.8

    def construct(self):
        spots = {"a": point(-1.1, 1.0), "b": point(1.1, 1.0), "c": point(1.1, -1.0), "d": point(-1.1, -1.0)}
        edges, cover = ("ab", "bc", "bd", "cd"), {"b", "d"}
        assert all(cover & set(edge) for edge in edges)
        assert not any(all(v in edge for edge in edges) for v in spots)  # one vertex is not enough
        graph = VGroup()
        for edge in edges:
            graph.add(Line(spots[edge[0]], spots[edge[1]], buff=RADIUS + 0.04).set_stroke(INK, width=STROKE_MID))
        for v, spot in spots.items():
            graph.add(vertex(v, spot, ACCENT if v in cover else INK, fill=0.3 if v in cover else 0))
        network, left, right = VGroup(), {}, {}
        for k, v in enumerate(spots):
            left[v] = point(0, 1.65 - 1.1 * k)
        for k, edge in enumerate(edges):
            right[edge] = point(3.0, 1.65 - 1.1 * k)
            for v in edge:
                on = v in cover
                colour, width = (ACCENT, STROKE) if on else (INK, STROKE_THIN)
                network.add(arrow(left[v], right[edge], color=colour, width=width, buff=0.42)
                            .set_opacity(1 if on else 0.6))
        for v, spot in left.items():
            on = v in cover
            network.add(vertex(f"x_{v}", spot, ACCENT if on else INK, fill=0.3 if on else 0, size=26))
        for edge, spot in right.items():
            network.add(vertex(rf"y_{{{edge}}}", spot, SECOND, fill=0.3, size=24))
        network.shift(4.6 * RIGHT)
        self.add(fit(VGroup(graph, arrow(point(2.2, 0), point(3.3, 0)), network), self))


# --- the linear threshold model ---------------------------------------------------

TOWN = {1: point(3.1, 0), 2: point(4.35, -1.15), 3: point(5.4, 0), 4: point(4.35, 1.15), 5: point(1.05, 0),
        6: point(1.5, -1.15), 7: point(1.5, 1.15), 8: point(0, 0.65), 9: point(-0.1, -0.65)}
STREETS: tuple[Edge, ...] = ((7, 8), (5, 8), (8, 9), (5, 9), (6, 9), (5, 6), (1, 5), (6, 7), (1, 7), (1, 6), (1, 4),
                             (1, 3), (3, 4), (2, 4), (2, 3))


def friends(v: int) -> set[int]:
    return {a if b == v else b for a, b in STREETS if v in (a, b)}


class LinearThreshold(Figure):
    """A run of the linear threshold model where every vertex needs half of its neighbours."""

    file = "linear-threshold"
    size = (680, 620)
    frame_h = 12.2

    def construct(self):
        steps, active = [{8, 9}], {8, 9}
        while steps[-1]:
            steps.append({v for v in TOWN if v not in active and 2 * len(friends(v) & active) >= len(friends(v))})
            active |= steps[-1]
        assert steps == [{8, 9}, {5}, {6}, {7}, {1}, set()] and active == {1, 5, 6, 7, 8, 9}
        sides = {1: point(-0.06, 0.52), 2: point(0, -0.5), 3: point(0, 0.5), 4: point(0, 0.5), 5: point(0.05, 0.5),
                 6: point(0, -0.5), 7: point(0, 0.5)}
        panels, before = [], set()
        for t, new in enumerate(steps):
            drawn = VGroup(*(Line(TOWN[a], TOWN[b], buff=RADIUS + 0.04).set_stroke(INK, width=STROKE_THIN, opacity=0.6)
                             for a, b in STREETS))
            for v, spot in TOWN.items():
                colour = SECOND if v in new else ACCENT if v in before else INK
                drawn.add(vertex(str(v), spot, colour, fill=0.3 if colour != INK else 0))
                if t and v not in before:
                    # The share of its neighbours that were active when the step began.
                    share = f"{len(friends(v) & before)}/{len(friends(v))}"
                    drawn.add(math(share, 28, SECOND if v in new else INK).move_to(spot + sides[v]))
            title = "start" if not t else f"step {t}"
            panels.append(VGroup(drawn, text(title, 32, SECOND if new else INK).move_to(point(2.85, -2.0))))
            before |= new
        self.add(fit(in_rows(panels, point(7.2, 4.1)), self, margin=0.15))


# --- the voter model --------------------------------------------------------------


class VoterStep(Figure):
    """One step of the voter model: a vertex is picked, then one of its neighbours, and the vertex copies it."""

    file = "voter-step"
    size = (720, 250)
    frame_h = 4.0

    def construct(self):
        spots = {"a": point(0, 0), "b": point(1.15, 0.85), "c": point(1.15, -0.85), "d": point(-1.15, -0.85),
                 "e": point(-1.15, 0.85)}
        opinion = {"a": SECOND, "b": ACCENT, "c": SECOND, "d": ACCENT, "e": ACCENT}
        assert sum(colour == ACCENT for v, colour in opinion.items() if v != "a") == 3
        panels = VGroup()
        for k, words in enumerate(("$a$ is picked", "$a$ picks its neighbour $b$", "$a$ adopts the opinion of $b$")):
            drawn = VGroup()
            for v in "bcde":
                chosen = v == "b" and k
                if chosen and k == 1:
                    line = arrow(spots["b"], spots["a"], color=ACCENT, width=STROKE, buff=RADIUS + 0.06)
                else:
                    line = Line(spots["a"], spots[v], buff=RADIUS + 0.04).set_stroke(INK, width=STROKE_MID)
                drawn.add(line)
            for v, spot in spots.items():
                colour = opinion["b"] if v == "a" and k == 2 else opinion[v]
                drawn.add(vertex(v, spot, colour, fill=0.3))
            if k != 1:
                drawn.add(Circle(radius=RADIUS + 0.1).move_to(spots["a"]).set_stroke(INK, width=STROKE_THIN))
            panels.add(VGroup(drawn, text(words, 26).move_to(point(0, -1.65))).shift(4.6 * k * RIGHT))
        for k in range(2):
            panels.add(arrow(point(4.6 * k + 1.95, 0), point(4.6 * k + 2.65, 0)))
        self.add(fit(panels, self))


def votes(side: int, share: float, rounds: int, seed: int, keep: tuple[int, ...] = ()) -> tuple[list, list]:
    """The voter model on a square grid. Returns the opinions after the rounds in `keep`, and the share of ones after
    every round, weighted by degree. One round is as many steps as there are vertices."""
    dice, count = np.random.default_rng(seed), side * side
    state = np.zeros(count, dtype=int)
    state[dice.choice(count, round(share * count), replace=False)] = 1
    near = [[(i + di) * side + j + dj for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0))
             if 0 <= i + di < side and 0 <= j + dj < side] for i in range(side) for j in range(side)]
    weight = np.array([len(n) for n in near])
    state, shots, shares = state.tolist(), [], []
    for done in range(rounds + 1):
        if done in keep:
            shots.append(np.array(state).reshape(side, side))
        shares.append(float(np.dot(weight, state) / weight.sum()))
        if shares[-1] in (0.0, 1.0) and not keep:
            break
        for v, luck in zip(dice.integers(count, size=count).tolist(), dice.random(count).tolist(), strict=True):
            state[v] = state[near[v][int(luck * len(near[v]))]]
    return shots, shares


class VoterGrid(Figure):
    """The voter model on a grid: from random opinions to areas where everyone agrees."""

    file = "voter-grid"
    size = (760, 240)
    frame_h = 3.5

    def construct(self):
        side, keep = 48, (0, 10, 100, 1000)
        shots, shares = votes(side, 0.5, keep[-1], 7, keep)
        print(self.file, "share of ones", [round(float(shot.mean()), 2) for shot in shots])
        cell, panels = 2.55 / side, VGroup()
        for shot, done in zip(shots, keep, strict=True):
            drawn = VGroup()
            for opinion, colour in ((1, ACCENT), (0, SECOND)):
                shape = VMobject().set_stroke(width=0).set_fill(colour, opacity=0.8)
                for i in range(side):
                    ends = np.flatnonzero(np.diff(np.concatenate([[0], shot[i] == opinion, [0]])))
                    for left, right in zip(ends[::2], ends[1::2], strict=True):
                        corners = ((left, -i), (right, -i), (right, -i - 1), (left, -i - 1), (left, -i))
                        shape.add_subpath(Polygon(*(point(cell * x, cell * y) for x, y in corners[:4])).points)
                drawn.add(shape)
            words = "start" if not done else f"{done} rounds"
            panels.add(VGroup(drawn, text(words, 26).next_to(drawn, DOWN, buff=0.2)))
        self.add(fit(panels.arrange(RIGHT, buff=0.35, aligned_edge=UP), self, margin=0.15))


class VoterRuns(Figure):
    """Ten runs of the voter model on a small grid. Each of them ends with everyone agreeing."""

    file = "voter-runs"
    size = (660, 340)
    frame_h = 4.7

    def construct(self):
        runs = [votes(10, 0.3, 2000, seed)[1] for seed in range(20, 30)]
        ones = sum(run[-1] == 1 for run in runs)
        print(self.file, "runs that end with 1:", ones, "of", len(runs), "longest", max(map(len, runs)))
        assert all(run[-1] in (0.0, 1.0) for run in runs)
        last = max(map(len, runs))
        axes = CornerAxes((0, last), (0, 1), 6.6, 3.1)
        drawn = VGroup(axes, guide(axes.c2p(0, 0.3), axes.c2p(last, 0.3)))
        for run in runs:
            colour = ACCENT if run[-1] == 1 else SECOND
            line = VMobject().set_points_as_corners([axes.c2p(k, share) for k, share in enumerate(run)])
            drawn.add(line.set_stroke(colour, width=STROKE_THIN, opacity=0.85))
            drawn.add(Dot(axes.c2p(len(run) - 1, run[-1]), radius=0.07, color=colour))
        drawn.add(numbered(axes, tuple(range(0, last, 100)), (0, 0.3, 1)))
        drawn.add(describe(axes, "rounds", "weighted share of opinion 1", below=0.45, beside=0.6))
        self.add(fit(drawn, self, margin=0.15))

