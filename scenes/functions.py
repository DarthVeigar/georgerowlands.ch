"""Figures for the vault's `functions` page.

Mapping diagrams are reused from the relations module, since a function is a
relation with one extra requirement, and drawing it the same way is what makes
that requirement visible rather than merely stated.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Axes,
    Create,
    DashedVMobject,
    Dot,
    FadeIn,
    Line,
    RoundedRectangle,
    VGroup,
)

from figure import Animated, Figure, point
from scenes.relations import link, oval
from theme import ACCENT, INK, STROKE_THIN, math, outline, text

Pair = tuple[int, int]


def mapping(
    pairs: list[Pair],
    inputs: list[str],
    outputs: list[str],
    centre: np.ndarray,
    height: float = 2.5,
    accents: frozenset[Pair] = frozenset(),
) -> tuple[VGroup, list, list]:
    """Two ovals joined by one arrow per pair, the shape every figure here uses."""
    left, from_a = oval(inputs, centre + LEFT * 1.15, "A", height)
    right, to_b = oval(outputs, centre + RIGHT * 1.15, "B", height)
    arrows = VGroup(*(link(from_a[i], to_b[j], accent=(i, j) in accents) for i, j in pairs))
    return VGroup(left, right, arrows), from_a, to_b


def caption(words: str, under: VGroup, accent: bool = False) -> VGroup:
    """The one word saying which case a panel is."""
    return text(words, 26, ACCENT if accent else INK).next_to(under, DOWN, buff=0.3)


def divider(height: float = 1.9) -> Line:
    return Line(point(0, height), point(0, -height)).set_stroke(INK, width=1, opacity=0.35)


class InputOutput(Figure):
    """A function as a machine: one thing in, exactly one thing out."""

    file = "input-output"
    size = (380, 200)
    frame_h = 2.6

    def construct(self):
        box = outline(RoundedRectangle(width=1.5, height=1.5, corner_radius=0.18), STROKE_THIN)
        incoming = Arrow(point(-2.1, 0), box.get_left(), buff=0.12, tip_length=0.18)
        outgoing = Arrow(box.get_right(), point(2.1, 0), buff=0.12, tip_length=0.18)
        for arrow in (incoming, outgoing):
            arrow.set_color(INK).set_stroke(width=2.2)
        self.add(
            box,
            math("f", 40).move_to(box),
            incoming,
            outgoing,
            math("x", 30, ACCENT).next_to(incoming, UP, buff=0.12),
            math("f(x)", 30, ACCENT).next_to(outgoing, UP, buff=0.12),
        )


class FunctionOrNot(Figure):
    """The single-output rule, and the two ways of breaking it."""

    file = "function-or-not"
    size = (600, 320)
    frame_h = 4.6

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 1), (2, 1), (3, 2)], ["1", "2", "3", "4"], ["a", "b", "c"], point(-2.6, 0.3))
        bad, from_a, _ = mapping([(0, 0), (1, 1), (1, 2)], ["1", "2", "3", "4"], ["a", "b", "c"], point(2.6, 0.3), accents=frozenset({(1, 1), (1, 2)}))
        from_a[2].set_color(ACCENT)
        from_a[3].set_color(ACCENT)
        self.add(good, bad, divider(2.1), caption("a function", good), caption("not a function", bad, accent=True))


class Injective(Figure):
    """Distinct inputs keep distinct outputs, or they collide."""

    file = "injective"
    size = (600, 320)
    frame_h = 4.6

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 1), (2, 2)], ["1", "2", "3"], ["a", "b", "c", "d"], point(-2.6, 0.3))
        bad, _, to_b = mapping([(0, 0), (1, 0), (2, 2)], ["1", "2", "3"], ["a", "b", "c", "d"], point(2.6, 0.3), accents=frozenset({(0, 0), (1, 0)}))
        to_b[0].set_color(ACCENT)
        self.add(good, bad, divider(2.1), caption("injective", good), caption("not injective", bad, accent=True))


class Surjective(Figure):
    """Every output is reached, or one of them is missed."""

    file = "surjective"
    size = (600, 320)
    frame_h = 4.6

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 0), (2, 1), (3, 2)], ["1", "2", "3", "4"], ["a", "b", "c"], point(-2.6, 0.3))
        bad, _, to_b = mapping([(0, 0), (1, 0), (2, 2)], ["1", "2", "3"], ["a", "b", "c"], point(2.6, 0.3))
        to_b[1].set_color(ACCENT)
        self.add(good, bad, divider(2.1), caption("surjective", good), caption("not surjective", bad, accent=True))


class Bijective(Figure):
    """Both conditions at once, so the two sets pair off exactly."""

    file = "bijective"
    size = (600, 320)
    frame_h = 4.6

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 1), (2, 2)], ["1", "2", "3"], ["a", "b", "c"], point(-2.6, 0.3))
        bad, _, to_b = mapping([(0, 0), (1, 0), (2, 2)], ["1", "2", "3"], ["a", "b", "c"], point(2.6, 0.3), accents=frozenset({(0, 0), (1, 0)}))
        to_b[1].set_color(ACCENT)
        self.add(good, bad, divider(2.1), caption("bijective", good), caption("not bijective", bad, accent=True))


class ImageAndPreimage(Figure):
    """Codomain against image, and a set of outputs traced back to its inputs.

    One function serves both panels, so the two operations can be compared: the
    image reads forwards off the arrows, the preimage reads backwards.
    """

    file = "image-and-preimage"
    size = (700, 340)
    frame_h = 4.8

    PAIRS = [(0, 0), (1, 1), (2, 1), (3, 3)]

    def construct(self):
        forwards, _, hit = mapping(self.PAIRS, ["1", "2", "3", "4"], ["a", "b", "c", "d"], point(-3.0, 0.35), height=2.9)
        for index in (0, 1, 3):
            hit[index].set_color(ACCENT)

        backwards, sources, targets = mapping(self.PAIRS, ["1", "2", "3", "4"], ["a", "b", "c", "d"], point(3.0, 0.35), height=2.9, accents=frozenset({(1, 1), (2, 1)}))
        for index in (1, 2):
            targets[index].set_color(ACCENT)
        for index in (1, 2):
            sources[index].set_color(ACCENT)

        self.add(
            forwards,
            backwards,
            divider(2.3),
            caption("image", forwards, accent=True).shift(DOWN * 0.1),
            caption("preimage", backwards, accent=True).shift(DOWN * 0.1),
        )


class Composition(Figure):
    """Following an arrow of g and then one of f."""

    file = "composition"
    size = (560, 340)
    frame_h = 5.0

    def construct(self):
        left, from_a = oval(["a", "b", "c"], point(-2.6, 0.3), "A", 2.6)
        middle, through_b = oval(["1", "2", "3"], point(0, 0.3), "B", 2.6)
        right, to_c = oval(["I", "II"], point(2.6, 0.3), "C", 2.6)

        first = VGroup(link(from_a[0], through_b[0]), link(from_a[1], through_b[2]), link(from_a[2], through_b[0]))
        second = VGroup(link(through_b[0], to_c[1]), link(through_b[2], to_c[0]))

        composite = Arrow(left.get_bottom() + DOWN * 0.1, right.get_bottom() + DOWN * 0.1, buff=0.1, tip_length=0.18)
        composite.set_color(ACCENT).set_stroke(width=2.2)

        self.add(left, middle, right, first, second, composite)
        self.add(
            math("g", 30).move_to(point(-1.3, 1.9)),
            math("f", 30).move_to(point(1.3, 1.9)),
            math(r"f \circ g", 30, ACCENT).next_to(composite, DOWN, buff=0.12),
        )


class Inverse(Figure):
    """A bijection read backwards is again a function."""

    file = "inverse"
    size = (620, 300)
    frame_h = 4.6

    def construct(self):
        pairs = [(0, 1), (1, 0), (2, 2)]
        forwards, _, _ = mapping(pairs, ["1", "2", "3"], ["a", "b", "c"], point(-2.6, 0.3))
        backwards, from_a, to_b = mapping([], ["1", "2", "3"], ["a", "b", "c"], point(2.6, 0.3))
        reversed_arrows = VGroup(
            *(
                Arrow(to_b[j].get_left(), from_a[i].get_right(), buff=0.16, tip_length=0.16)
                .set_color(ACCENT)
                .set_stroke(width=2.0)
                for i, j in pairs
            )
        )
        self.add(forwards, backwards, reversed_arrows, divider(2.0))
        self.add(math("f", 30).move_to(point(-2.6, 1.9)), math("f^{-1}", 30, ACCENT).move_to(point(2.6, 1.9)))


def plot_axes(x_range: list[float], y_range: list[float], length: float = 4.2) -> Axes:
    axes = Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=length,
        y_length=length,
        tips=True,
        axis_config={"stroke_width": 2.0, "tip_length": 0.18, "include_ticks": True, "tick_size": 0.06},
    )
    axes.set_color(INK)
    return axes


class InverseGraph(Figure):
    """Swapping the inputs and outputs reflects the graph in the line y = x."""

    file = "inverse-graph"
    size = (400, 400)
    frame_h = 5.2

    def construct(self):
        axes = plot_axes([-4, 4, 1], [-4, 4, 1])
        forwards = axes.plot(lambda x: 2 * x + 1, x_range=[-2.4, 1.4], color=ACCENT, stroke_width=3)
        backwards = axes.plot(lambda x: (x - 1) / 2, x_range=[-4, 4], color=ACCENT, stroke_width=3)
        backwards.set_stroke(opacity=0.55)
        mirror = DashedVMobject(axes.plot(lambda x: x, x_range=[-3.6, 3.6]), num_dashes=26)
        mirror.set_stroke(INK, width=1.6, opacity=0.6)

        self.add(mirror, axes, forwards, backwards)
        self.add(
            math("f", 28, ACCENT).move_to(axes.c2p(1.0, 3.5)),
            math("f^{-1}", 28, ACCENT).move_to(axes.c2p(3.4, 1.4)),
            math("y = x", 24).move_to(axes.c2p(2.6, 3.4)),
        )


class TableToGraph(Animated):
    """A value table becoming a graph, one point at a time.

    The two representations hold the same information, and watching each column
    of the table land as a point is the shortest way to say so.
    """

    file = "value-table-to-graph"
    size = (700, 340)
    frame_h = 4.8
    fps = 15

    INPUTS = [-2, -1, 0, 1, 2]

    def construct(self):
        rule = lambda x: 2 * x + 1

        # The table, built by hand so a single column can be lit on its own.
        origin, step = point(-4.25, 0.55), 0.82
        headers = VGroup(math("x", 26).move_to(origin), math("f(x)", 26).move_to(origin + point(0, -1.1)))
        columns = []
        for k, value in enumerate(self.INPUTS):
            spot = origin + point(0.95 + k * step, 0)
            columns.append(
                VGroup(
                    math(str(value), 26).move_to(spot),
                    math(str(rule(value)), 26).move_to(spot + point(0, -1.1)),
                )
            )
        line_under = Line(origin + point(-0.35, -0.55), origin + point(0.75 + len(self.INPUTS) * step, -0.55))
        line_under.set_stroke(INK, width=1.2, opacity=0.5)

        axes = plot_axes([-3, 3, 1], [-4, 6, 1], length=3.6).move_to(point(2.7, 0))
        self.add(headers, VGroup(*columns), line_under, axes)
        self.wait(0.4)

        dots = VGroup()
        for value, column in zip(self.INPUTS, columns):
            dot = Dot(axes.c2p(value, rule(value)), radius=0.07, color=ACCENT)
            self.play(column.animate.set_color(ACCENT), run_time=0.16)
            self.play(FadeIn(dot, scale=0.6), run_time=0.24)
            self.play(column.animate.set_color(INK), run_time=0.12)
            dots.add(dot)

        curve = axes.plot(rule, x_range=[-2.6, 2.4], color=ACCENT, stroke_width=3)
        self.play(Create(curve), run_time=0.9)
        self.add(dots)
        self.wait(0.5)
