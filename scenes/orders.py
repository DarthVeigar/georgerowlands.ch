"""Figures for the vault's `order-relations` page.

A Hasse diagram draws only the cover relations and lets height carry the
direction, so these figures have no arrowheads: an edge always means the lower
element is below the upper one.
"""

from __future__ import annotations

from manim import VGroup

from figure import Figure, fit, point
from shapes import divider, hasse_of


class TotalOrderChain(Figure):
    """A total order has no incomparable pairs, so its diagram is one line."""

    file = "total-order-hasse"
    size = (240, 420)
    frame_h = 6.0

    def construct(self):
        places = {value: point(0, -2.2 + k * 1.1) for k, value in enumerate(("2", "4", "8", "16", "32"))}
        covers = [("2", "4"), ("4", "8"), ("8", "16"), ("16", "32")]
        self.add(fit(hasse_of(places, covers), self))


class DivisibilityHasse(Figure):
    """Divisibility on a set that does not sort itself into a tidy shape.

    Levels hold different numbers of elements, two edges cross, and there are
    two maximal elements rather than one top, which is what most posets look
    like once they are not a chain or a power set.
    """

    file = "divisibility-hasse"
    size = (420, 400)
    frame_h = 5.8

    PLACES = {
        "1": point(0, -2.1),
        "2": point(-1.1, -0.7),
        "3": point(1.1, -0.7),
        "6": point(-1.5, 0.7),
        "4": point(0.9, 0.7),
        "12": point(-0.5, 2.1),
        "8": point(1.5, 2.1),
    }
    COVERS = [("1", "2"), ("1", "3"), ("2", "6"), ("2", "4"), ("3", "6"), ("6", "12"), ("4", "12"), ("4", "8")]

    def construct(self):
        self.add(fit(hasse_of(self.PLACES, self.COVERS), self))


class MaximalVersusGreatest(Figure):
    """One top element against two, which is the whole distinction."""

    file = "maximal-versus-greatest"
    size = (560, 320)
    frame_h = 4.6

    def construct(self):
        left = hasse_of(
            {
                "a": point(-2.2, -1.3),
                "b": point(-3.1, 0.0),
                "c": point(-1.3, 0.0),
                "d": point(-2.2, 1.3),
            },
            [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")],
            accents=frozenset({"d"}),
        )
        right = hasse_of(
            {
                "a": point(2.2, -1.3),
                "b": point(2.2, 0.0),
                "c": point(1.3, 1.3),
                "d": point(3.1, 1.3),
            },
            [("a", "b"), ("b", "c"), ("b", "d")],
            accents=frozenset({"c", "d"}),
        )
        self.add(fit(VGroup(left, right, divider(1.9)), self))
