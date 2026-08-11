"""Figures for the vault's `relations` page.

The six property figures share one geometry: the same three nodes and the same
matrix layout, so each property can be read against the others. Accent marks
the cells and arrows the definition actually constrains.
"""

from __future__ import annotations

from manim import VGroup

from figure import Figure, point
from shapes import digraph_of, link, matrix_of, oval, side_by_side
from theme import ACCENT, math

TRIPLE = (point(-1.2, 0.85), point(1.2, 0.85), point(0.0, -1.05))
SQUARE = (point(-1.1, 1.0), point(1.1, 1.0), point(-1.1, -1.0), point(1.1, -1.0))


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
            arrows.add(link(source, target))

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
