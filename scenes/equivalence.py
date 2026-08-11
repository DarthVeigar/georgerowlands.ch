"""Figures for the vault's `equivalence-relations` page.

The relation figures are reused deliberately: an equivalence relation is a
relation, and showing it in the same matrix-and-digraph pair is what makes the
block structure recognisable as a special case rather than a new object.
"""

from __future__ import annotations

import numpy as np
from manim import (
    RIGHT,
    UP,
    Arrow,
    CurvedArrow,
    Dot,
    RoundedRectangle,
    SurroundingRectangle,
    VGroup,
)

from figure import Figure, point
from scenes.relations import digraph_of, matrix_of, side_by_side
from theme import ACCENT, INK, STROKE_THIN, math, name, outline

#: Two classes over five elements: {1,2,3} and {4,5}.
BLOCKS = ([0, 1, 2], [3, 4])
TRIANGLE = (point(0, 0.75), point(-0.72, -0.5), point(0.72, -0.5))
PAIR = (point(0, 0.65), point(0, -0.65))


def hull_style(hull: RoundedRectangle) -> RoundedRectangle:
    """The outline marking one class."""
    return hull.set_stroke(ACCENT, width=1.8, opacity=0.55).set_fill(opacity=0)


def hull_around(nodes: VGroup, radius: float = 0.5, buff: float = 0.4) -> SurroundingRectangle:
    """A class outline fitted to whatever it is given."""
    return hull_style(SurroundingRectangle(nodes, corner_radius=radius, buff=buff))


class Blocks(Figure):
    """An equivalence relation is a disjoint union of complete clusters.

    The three properties together force exactly this shape, and it is the whole
    reason the classes partition the set: reflexivity puts a loop everywhere,
    symmetry makes every arrow two-way, and transitivity fills each cluster in.
    The matrix says the same thing by being block diagonal.
    """

    file = "equivalence-blocks"
    size = (800, 340)
    frame_h = 5.2

    def construct(self):
        rows = [[1 if any(i in b and j in b for b in BLOCKS) else 0 for j in range(5)] for i in range(5)]
        pairs = {(i, j) for i in range(5) for j in range(5) if rows[i][j]}

        # Each class is drawn as its own little digraph, so its loops radiate
        # from its own centre and its hull can be measured around the result.
        clusters = []
        for places, labels, centre in ((TRIANGLE, ("1", "2", "3"), -1.6), (PAIR, ("4", "5"), 1.9)):
            inside = {(i, j) for i in range(len(places)) for j in range(len(places))}
            cluster = digraph_of(places, inside, accents=inside, labels=labels)
            clusters.append(cluster.move_to(point(centre, 0)))

        # One height for both hulls, so the two classes line up however many
        # elements each of them happens to hold.
        height = max(cluster.height for cluster in clusters) + 0.34
        drawing = VGroup()
        for cluster, tag in zip(clusters, ("[1]", "[4]")):
            hull = hull_style(
                RoundedRectangle(width=cluster.width + 0.44, height=height, corner_radius=0.42).move_to(
                    point(cluster.get_center()[0], 0)
                )
            )
            drawing.add(hull, cluster, math(tag, 30, ACCENT).next_to(hull, UP, buff=0.14))

        self.add(side_by_side(matrix_of(rows, accents=pairs).scale(0.8), drawing, gap=1.0))


class Quotient(Figure):
    """Passing to A/R collapses each class to a single element of a new set."""

    file = "quotient-set"
    size = (620, 290)
    frame_h = 4.4

    def construct(self):
        spots = {
            0: point(-3.3, 0.5),
            1: point(-3.9, -0.55),
            2: point(-2.7, -0.55),
            3: point(-1.4, 0.45),
            4: point(-1.4, -0.6),
        }
        elements = VGroup()
        for index, spot in spots.items():
            elements.add(Dot(spot, radius=0.075, color=INK))
            elements.add(math(str(index + 1), 24).next_to(spot, UP, buff=0.1))

        hulls = VGroup(
            *(hull_around(VGroup(*(Dot(spots[i]) for i in block)), radius=0.4, buff=0.4) for block in BLOCKS)
        )
        left = VGroup(outline(SurroundingRectangle(hulls, corner_radius=0.3, buff=0.3), STROKE_THIN), hulls, elements)
        left.add(name("A", 34).next_to(left, UP, buff=0.12))

        classes = VGroup()
        for tag, spot in (("[1]", point(2.5, 0.45)), ("[4]", point(2.5, -0.6))):
            classes.add(Dot(spot, radius=0.09, color=ACCENT))
            classes.add(math(tag, 28, ACCENT).next_to(spot, RIGHT, buff=0.16))

        right = VGroup(outline(SurroundingRectangle(classes, corner_radius=0.3, buff=0.35), STROKE_THIN), classes)
        right.add(math("A/R", 32).next_to(right, UP, buff=0.12))

        arrow = Arrow(left.get_right(), right.get_left(), buff=0.22, tip_length=0.2)
        self.add(left, right, arrow.set_color(INK).set_stroke(width=2.2))


class ModularWheel(Figure):
    """Congruence modulo 3, with the integers wrapped onto three positions.

    Wrapping is what keeps the number of classes finite: counting past the last
    position returns to the first, so every integer lands on one of three. The
    cyclic arrows are why the arithmetic survives the quotient, since adding one
    is a step around the wheel whichever representative you started from.
    """

    file = "congruence-mod-3"
    size = (520, 380)
    frame_h = 4.3

    def construct(self):
        radius = 1.25
        angles = [90 - 120 * k for k in range(3)]
        spots = [point(radius * np.cos(np.radians(a)), radius * np.sin(np.radians(a))) for a in angles]
        members = [r"\ldots, 0, 3, 6, \ldots", r"\ldots, 1, 4, 7, \ldots", r"\ldots, 2, 5, 8, \ldots"]

        wheel = VGroup()
        for k, (spot, angle) in enumerate(zip(spots, angles)):
            outward = point(np.cos(np.radians(angle)), np.sin(np.radians(angle)))
            wheel.add(Dot(spot, radius=0.1, color=ACCENT))
            wheel.add(math(f"[{k}]", 30, ACCENT).move_to(spot - outward * 0.52))
            wheel.add(math(members[k], 24).move_to(spot + outward * 0.78))

        # The steps bow inward, clear of the class labels sitting on the ring.
        steps = VGroup()
        for start, end in ((0, 1), (1, 2), (2, 0)):
            arc = CurvedArrow(spots[start], spots[end], angle=-0.62, tip_length=0.16)
            steps.add(arc.set_color(INK).set_stroke(width=1.8, opacity=0.8))

        # The modulus goes in the middle, since it is what the whole figure is
        # about, and the step label sits against one arc rather than competing
        # with it for the centre.
        subject = math(r"x \bmod 3", 30).move_to(point(0, 0))
        anchor = steps[0].point_from_proportion(0.5)
        step_tag = math("+1", 24).move_to(anchor + anchor / np.linalg.norm(anchor) * 0.3)

        self.add(VGroup(steps, wheel, subject, step_tag).move_to(point(0, 0)))
