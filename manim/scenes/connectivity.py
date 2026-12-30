"""Figures for the vault's `connectivity` page.

One graph drawn twice, once with its bridge accented and once with its
articulation points accented, so the reader can see that the two notions pick out
different things on the same structure.
"""

from __future__ import annotations

from math import cos, pi, sin

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Circle, CubicBezier, DashedVMobject, Dot, Line, VGroup

from figure import Figure, fit, point
from shapes import arrow, enclosure, graph_of, guide, squiggle
from theme import ACCENT, DOT_R, INK, SECOND, STROKE, STROKE_MID, STROKE_THIN, math, outline, text

#: Two triangles joined by a single edge, so 3-4 is the only bridge and both
#: of its endpoints are articulation points.
SPOTS = (
    point(-2.6, 0.9),   # 0
    point(-2.6, -0.9),  # 1
    point(-1.3, 0.0),   # 2  an articulation point
    point(0.2, 0.0),    # 3  an articulation point
    point(1.5, 0.9),    # 4
    point(1.5, -0.9),   # 5
)
EDGES = [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5)]


def vertex(name: str, spot: np.ndarray, colour: str = INK) -> VGroup:
    ring = outline(Circle(radius=0.36).move_to(spot), STROKE_THIN, colour)
    return VGroup(ring, math(name, 28, colour).move_to(spot))


class BridgeAndCutVertices(Figure):
    """The one bridge, and the two vertices whose removal disconnects the graph."""

    file = "bridge-and-cut-vertices"
    size = (660, 320)
    frame_h = 4.2

    def construct(self):
        bridge = graph_of(SPOTS, EDGES, accents=[(2, 3)])
        cuts = graph_of(SPOTS, EDGES, lit=(2, 3))
        left = VGroup(bridge, text("the bridge", 26, ACCENT).next_to(bridge, DOWN, buff=0.34))
        right = VGroup(cuts, text("the articulation points", 26, ACCENT).next_to(cuts, DOWN, buff=0.34))
        self.add(fit(VGroup(left, right).arrange(RIGHT, buff=1.0), self))


class InternallyDisjointPaths(Figure):
    """Three routes from u to v sharing no interior vertex, so no separator
    smaller than three can split them."""

    file = "internally-disjoint-paths"
    size = (560, 320)
    frame_h = 4.2

    def construct(self):
        u, v = point(-2.6, 0), point(2.6, 0)
        drawing = VGroup(*(vertex(name, spot, ACCENT) for name, spot in (("u", u), ("v", v))))
        for turn, out, back, seed in ((50, point(-1.4, 1.9), point(0.8, 1.5), 3),
                                      (0, point(-0.9, 0.4), point(0.9, -0.4), 11),
                                      (-50, point(-0.8, -1.5), point(1.5, -1.9), 17)):
            rim = 0.42 * point(cos(turn * pi / 180), sin(turn * pi / 180))
            drawing.add(squiggle(u + rim, v + rim * point(-1, 1), seed, color=ACCENT, head=False, handles=(out, back)))
        note = text("three internally disjoint $u$-$v$ paths", 26).next_to(drawing, DOWN, buff=0.34)
        self.add(fit(VGroup(drawing, note), self))


class PreAndLowValues(Figure):
    """The depth-first search tree around v. Only one of its three children has a back edge that gets past v."""

    file = "pre-and-low-values"
    size = (700, 520)
    frame_h = 7.6

    def construct(self):
        root, above, v = point(0, 3.0), point(0, 1.4), point(0, 0)
        drawn = VGroup(squiggle(root, above, 5, buff=0.16),
                       arrow(above + 0.16 * DOWN, v + 0.4 * UP, width=STROKE), vertex("v", v, ACCENT))
        drawn.add(*(Dot(spot, radius=DOT_R, color=INK) for spot in (root, above)))
        drawn.add(enclosure([root, above], INK, 0.42))
        drawn.add(VGroup(text("ancestors of $v$", 26), math(r"\mathrm{pre} < \mathrm{pre}[v]", 26))
                  .arrange(DOWN, buff=0.14).move_to(point(-1.95, 2.55)))

        # Another branch of the tree, which starts at an ancestor of v.
        aside, leaf = point(3.1, 1.75), point(3.1, 0.6)
        drawn.add(squiggle(root + point(0.15, -0.05), aside + point(-0.1, 0.13), 18,
                           handles=(point(1.3, 3.0), point(2.4, 2.7))))
        drawn.add(squiggle(aside, leaf, 13, buff=0.14), enclosure([aside, leaf], INK, 0.42))
        drawn.add(*(Dot(spot, radius=DOT_R, color=INK) for spot in (aside, leaf)))

        for k, (x, sign, words, colour, seed) in enumerate((
                (-3.1, "<", "still connected", ACCENT, 31), (0, "=", "cut off", SECOND, 10),
                (3.1, ">", "cut off", SECOND, 17))):
            child, last = point(x, -1.3), point(x, -2.75)
            along = (child - v) / np.linalg.norm(child - v)
            drawn.add(arrow(v + 0.4 * along, child - 0.4 * along, color=colour, width=STROKE))
            drawn.add(squiggle(child + 0.4 * DOWN, last + 0.14 * UP, seed, color=colour))
            drawn.add(vertex(f"c_{k + 1}", child, colour), Dot(last, radius=DOT_R, color=colour))
            drawn.add(enclosure([child, last], colour, 0.5))
            low = math(rf"\mathrm{{low}}[c_{k + 1}] {sign} \mathrm{{pre}}[v]", 28, colour)
            drawn.add(VGroup(low, text(words, 26, colour)).arrange(DOWN, buff=0.14).move_to(point(x, -3.75)))

        for curve, colour in (
                (CubicBezier(point(-3.22, -2.7), point(-5.4, -1.6), point(-3.4, 1.5), above + 0.16 * LEFT), ACCENT),
                (CubicBezier(point(0.12, -2.68), point(1.3, -2.2), point(1.1, -1.1), point(0.25, -0.32)), SECOND)):
            before, end = curve.point_from_proportion(0.95), curve.get_end()
            curve.pointwise_become_partial(curve, 0, 0.95).set_stroke(colour, width=STROKE_MID)
            drawn.add(DashedVMobject(curve, num_dashes=int(curve.get_arc_length() / 0.17)))
            drawn.add(arrow(before, end, color=colour, width=STROKE_MID))

        # There is never an edge between two different branches.
        for start, end in ((point(-2.6, -2.35), point(-0.5, -2.35)), (point(3.1, 0.18), point(3.1, -0.8))):
            middle = (start + end) / 2
            drawn.add(guide(start, end))
            drawn.add(*(Line(middle - 0.13 * way, middle + 0.13 * way).set_stroke(INK, width=STROKE)
                        for way in (UP + RIGHT, UP + LEFT)))
        self.add(fit(drawn, self, margin=0.15))
