"""Figures for the vault's `relations` page.

The six property figures share one geometry: the same three nodes and the same
matrix layout, so each property can be read against the others. Accent marks
the cells and arrows the definition actually constrains.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Arc,
    Arrow,
    Circle,
    DoubleArrow,
    Ellipse,
    Matrix,
    VGroup,
)

from figure import Figure, point
from theme import ACCENT, INK, STROKE_THIN, math, name, outline

NODE_R = 0.42
TRIPLE = (point(-1.2, 0.85), point(1.2, 0.85), point(0.0, -1.05))
SQUARE = (point(-1.1, 1.0), point(1.1, 1.0), point(-1.1, -1.0), point(1.1, -1.0))


def matrix_of(rows: list[list[int]], accents: set[tuple[int, int]] = frozenset()) -> VGroup:
    """A relation matrix with its row and column headers.

    Accented cells are the ones the property under discussion constrains, which
    is what turns the matrix from a table into something to look *at*.
    """
    labels = [str(k + 1) for k in range(len(rows))]
    grid = Matrix(
        [[str(value) for value in row] for row in rows],
        h_buff=0.95,
        v_buff=0.8,
        bracket_h_buff=0.12,
        element_to_mobject_config={"font_size": 34},
    )
    grid.set_color(INK)
    for i, row in enumerate(rows):
        for j in range(len(row)):
            if (i, j) in accents:
                grid.get_entries()[i * len(row) + j].set_color(ACCENT)

    # Headers are placed against the grid's outer edge rather than against a row
    # or column, which would put them under the brackets.
    headers = VGroup()
    above, beside = grid.get_top()[1] + 0.34, grid.get_left()[0] - 0.42
    for j, label in enumerate(labels):
        headers.add(math(label, 28).move_to(point(grid.get_columns()[j].get_center()[0], above)))
    for i, label in enumerate(labels):
        headers.add(math(label, 28).move_to(point(beside, grid.get_rows()[i].get_center()[1])))
    return VGroup(grid, headers)


def loop_at(centre: np.ndarray, outward: np.ndarray, accent: bool = False) -> Arc:
    """A self-loop, hung on the far side of its node from the rest of the graph
    so it does not collide with the arrows arriving there."""
    bearing = np.arctan2(outward[1], outward[0])
    arc = Arc(radius=0.3, start_angle=bearing + 1.2 * PI, angle=1.6 * PI, arc_center=centre + 0.62 * outward)
    arc.set_stroke(ACCENT if accent else INK, width=2.4 if accent else 2.0)
    arc.add_tip(tip_length=0.17)
    return arc


def digraph_of(
    positions: tuple[np.ndarray, ...],
    edges: set[tuple[int, int]],
    accents: set[tuple[int, int]] = frozenset(),
    labels: tuple[str, ...] | None = None,
) -> VGroup:
    """Nodes as circles, pairs as arrows, and (a, a) as a loop.

    `labels` names the nodes when they are not simply 1 to n, which is what a
    graph drawn for one part of a larger set needs.
    """
    middle = np.mean(positions, axis=0)
    graph = VGroup()
    for start, end in sorted(edges):
        lit = (start, end) in accents
        colour, width = (ACCENT, 2.8) if lit else (INK, 2.0)
        if start == end:
            away = positions[start] - middle
            graph.add(loop_at(positions[start], away / np.linalg.norm(away), lit))
        elif (end, start) in edges and start < end:
            arrow = DoubleArrow(positions[start], positions[end], buff=NODE_R + 0.04, tip_length=0.18)
            graph.add(arrow.set_color(colour).set_stroke(width=width))
        elif (end, start) not in edges:
            arrow = Arrow(positions[start], positions[end], buff=NODE_R + 0.04, tip_length=0.18)
            graph.add(arrow.set_color(colour).set_stroke(width=width))

    names = labels or tuple(str(k + 1) for k in range(len(positions)))
    for index, spot in enumerate(positions):
        graph.add(outline(Circle(radius=NODE_R).move_to(spot), STROKE_THIN))
        graph.add(math(names[index], 30).move_to(spot))
    return graph


def side_by_side(left: VGroup, right: VGroup, gap: float = 1.3) -> VGroup:
    """The matrix and the digraph of one relation, shown together."""
    right.next_to(left, RIGHT, buff=gap)
    return VGroup(left, right).move_to(point(0, 0))


class Property(Figure):
    """A relation shown as a matrix beside its digraph."""

    size = (560, 270)
    frame_h = 4.4

    rows: list[list[int]] = []
    accents: set[tuple[int, int]] = frozenset()
    positions = TRIPLE

    def construct(self):
        edges = {(i, j) for i, row in enumerate(self.rows) for j, value in enumerate(row) if value}
        self.add(
            side_by_side(
                matrix_of(self.rows, self.accents),
                digraph_of(self.positions, edges, self.accents),
            )
        )


class ParityRelation(Property):
    """The same-parity relation on four elements, in both representations."""

    file = "parity-relation"
    size = (680, 330)
    frame_h = 5.0
    positions = SQUARE
    rows = [[1, 0, 1, 0], [0, 1, 0, 1], [1, 0, 1, 0], [0, 1, 0, 1]]


class Reflexive(Property):
    file = "reflexive"
    rows = [[1, 1, 0], [0, 1, 0], [1, 0, 1]]
    accents = {(0, 0), (1, 1), (2, 2)}


class Irreflexive(Property):
    file = "irreflexive"
    rows = [[0, 1, 1], [1, 0, 1], [1, 0, 0]]
    accents = {(0, 0), (1, 1), (2, 2)}


class Symmetric(Property):
    file = "symmetric"
    rows = [[1, 1, 1], [1, 0, 0], [1, 0, 0]]
    accents = {(0, 1), (1, 0), (0, 2), (2, 0)}


class Antisymmetric(Property):
    file = "antisymmetric"
    rows = [[1, 0, 0], [1, 0, 1], [1, 0, 1]]
    accents = {(1, 0), (0, 1), (1, 2), (2, 1)}


class Asymmetric(Property):
    file = "asymmetric"
    rows = [[0, 0, 0], [1, 0, 1], [1, 0, 0]]
    accents = {(0, 0), (1, 1), (2, 2), (1, 0), (0, 1)}


class Transitive(Property):
    file = "transitive"
    rows = [[0, 1, 1], [0, 1, 1], [0, 0, 1]]
    accents = {(0, 1), (1, 2), (0, 2)}


def oval(items: list[str], centre: np.ndarray, tag: str, height: float = 3.1) -> tuple[VGroup, list]:
    """A set drawn as an oval of labelled elements, with its name above."""
    shell = outline(Ellipse(width=1.25, height=height).move_to(centre), STROKE_THIN)
    group = VGroup(shell, name(tag, 34).next_to(shell, UP, buff=0.18))
    spots = []
    for k, item in enumerate(items):
        spot = centre + point(0, (len(items) - 1) / 2 * 0.62 - k * 0.62)
        label = math(item, 28).move_to(spot)
        spots.append(label)
        group.add(label)
    return group, spots


def link(source, target, accent: bool = False) -> Arrow:
    arrow = Arrow(source.get_right(), target.get_left(), buff=0.16, tip_length=0.16)
    return arrow.set_color(ACCENT if accent else INK).set_stroke(width=2.0)


class Heterogeneous(Figure):
    """A relation between two different sets, where the slots hold different
    kinds of thing and the properties above no longer make sense."""

    file = "heterogeneous-relation"
    size = (440, 300)
    frame_h = 4.6

    def construct(self):
        left, from_a = oval(["1", "2", "5", "7"], point(-1.9, 0), "A")
        right, to_b = oval(["a", "c", "m", "n"], point(1.9, 0), "B")
        arrows = VGroup(
            link(from_a[0], to_b[1]),
            link(from_a[1], to_b[0]),
            link(from_a[2], to_b[0]),
            link(from_a[3], to_b[3]),
        )
        self.add(left, right, arrows)


class InverseRelation(Figure):
    """The same pairs read backwards."""

    file = "inverse-relation"
    size = (620, 300)
    frame_h = 4.6

    def panel(self, shift: float, backwards: bool, tag: str) -> VGroup:
        left, from_a = oval(["1", "2", "3"], point(shift - 1.15, -0.15), "A", height=2.4)
        right, to_b = oval(["a", "b", "c"], point(shift + 1.15, -0.15), "B", height=2.4)
        pairs = ((0, 0), (0, 1), (2, 2))

        arrows = VGroup()
        for i, j in pairs:
            source, target = (to_b[j], from_a[i]) if backwards else (from_a[i], to_b[j])
            tail = source.get_left() if backwards else source.get_right()
            head = target.get_right() if backwards else target.get_left()
            arrows.add(Arrow(tail, head, buff=0.16, tip_length=0.16).set_color(INK).set_stroke(width=2.0))

        return VGroup(left, right, arrows, math(tag, 32).move_to(point(shift, 1.75)))

    def construct(self):
        self.add(self.panel(-2.6, False, "R"), self.panel(2.6, True, "R^{-1}"))


class Composition(Figure):
    """Following an arrow of R and then one of S."""

    file = "composition"
    size = (500, 320)
    frame_h = 5.0

    def construct(self):
        left, from_a = oval(["a", "b", "c"], point(-2.5, -0.2), "A", height=2.6)
        middle, through_b = oval(["1", "2", "3"], point(0, -0.2), "B", height=2.6)
        right, to_c = oval(["I", "II"], point(2.5, -0.2), "C", height=2.6)

        first = VGroup(link(from_a[0], through_b[0]), link(from_a[1], through_b[2]), link(from_a[2], through_b[0]))
        second = VGroup(link(through_b[0], to_c[1], accent=True), link(through_b[2], to_c[0], accent=True))

        tags = VGroup(
            math("R", 30).move_to(point(-1.25, 1.55)),
            math("S", 30, ACCENT).move_to(point(1.25, 1.55)),
        )
        self.add(left, middle, right, first, second, tags)
