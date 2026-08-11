"""Figures for the vault's `functions` page.

Mapping diagrams are reused from the relations module, since a function is a
relation with one extra requirement, and drawing it the same way is what makes
that requirement visible rather than merely stated.

Every figure ends by passing its drawing through `fit`, which centres it and
shrinks it if it would otherwise run past an edge.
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
    SurroundingRectangle,
    VGroup,
)

from figure import Animated, Figure, fit, point
from scenes.relations import link, oval
from theme import ACCENT, INK, STROKE_THIN, hull, math, outline, text

Pair = tuple[int, int]

#: One map serves both the image and the preimage figures: 3 shares b with 2,
#: and d is reached by nothing, which is what makes the two ideas differ.
SAMPLE = [(0, 0), (1, 1), (2, 1), (3, 2)]

#: Captions sit at one fixed height rather than under each panel, whose own
#: extent depends on how its arrows happen to run.
CAPTION_Y = -1.6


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


def caption(words: str, centre_x: float, accent: bool = False) -> VGroup:
    """The one word saying which case a panel is."""
    return text(words, 26, ACCENT if accent else INK).move_to(point(centre_x, CAPTION_Y))


def divider(height: float = 2.1) -> Line:
    return Line(point(0, height), point(0, -height)).set_stroke(INK, width=1, opacity=0.35)


def two_panels(left: VGroup, right: VGroup, words: tuple[str, str], figure: Figure) -> VGroup:
    """The holds-and-fails pair, captioned on one baseline and fitted."""
    return fit(
        VGroup(left, right, divider(), caption(words[0], -2.6), caption(words[1], 2.6, accent=True)),
        figure,
    )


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
            fit(
                VGroup(
                    box,
                    math("f", 40).move_to(box),
                    incoming,
                    outgoing,
                    math("x", 30, ACCENT).next_to(incoming, UP, buff=0.12),
                    math("f(x)", 30, ACCENT).next_to(outgoing, UP, buff=0.12),
                ),
                self,
            )
        )


class FunctionOrNot(Figure):
    """The single-output rule, and the two ways of breaking it."""

    file = "function-or-not"
    size = (620, 340)
    frame_h = 5.0

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 1), (2, 1), (3, 2)], ["1", "2", "3", "4"], ["a", "b", "c"], point(-2.6, 0.3))
        bad, from_a, _ = mapping(
            [(0, 0), (1, 1), (1, 2)],
            ["1", "2", "3", "4"],
            ["a", "b", "c"],
            point(2.6, 0.3),
            accents=frozenset({(1, 1), (1, 2)}),
        )
        for index in (2, 3):
            from_a[index].set_color(ACCENT)
        self.add(two_panels(good, bad, ("a function", "not a function"), self))


class Injective(Figure):
    """Distinct inputs keep distinct outputs, or they collide."""

    file = "injective"
    size = (620, 340)
    frame_h = 5.0

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 1), (2, 2)], ["1", "2", "3"], ["a", "b", "c", "d"], point(-2.6, 0.3))
        bad, _, to_b = mapping(
            [(0, 0), (1, 0), (2, 2)],
            ["1", "2", "3"],
            ["a", "b", "c", "d"],
            point(2.6, 0.3),
            accents=frozenset({(0, 0), (1, 0)}),
        )
        to_b[0].set_color(ACCENT)
        self.add(two_panels(good, bad, ("injective", "not injective"), self))


class Surjective(Figure):
    """Every output is reached, or one of them is missed."""

    file = "surjective"
    size = (620, 340)
    frame_h = 5.0

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 0), (2, 1), (3, 2)], ["1", "2", "3", "4"], ["a", "b", "c"], point(-2.6, 0.3))
        bad, _, to_b = mapping([(0, 0), (1, 0), (2, 2)], ["1", "2", "3"], ["a", "b", "c"], point(2.6, 0.3))
        to_b[1].set_color(ACCENT)
        self.add(two_panels(good, bad, ("surjective", "not surjective"), self))


class Bijective(Figure):
    """Both conditions at once, so the two sets pair off exactly."""

    file = "bijective"
    size = (620, 340)
    frame_h = 5.0

    def construct(self):
        good, _, _ = mapping([(0, 0), (1, 1), (2, 2)], ["1", "2", "3"], ["a", "b", "c"], point(-2.6, 0.3))
        bad, _, to_b = mapping(
            [(0, 0), (1, 0), (2, 2)],
            ["1", "2", "3"],
            ["a", "b", "c"],
            point(2.6, 0.3),
            accents=frozenset({(0, 0), (1, 0)}),
        )
        to_b[1].set_color(ACCENT)
        self.add(two_panels(good, bad, ("bijective", "not bijective"), self))


class DomainCodomainImage(Figure):
    """The three sets a function is declared with, and the one it reaches.

    The codomain is chosen when the function is written down and the image is
    whatever the arrows land on. Here they differ by d, which nothing maps to.
    """

    file = "domain-codomain-image"
    size = (520, 340)
    frame_h = 5.0

    def construct(self):
        diagram, _, to_b = mapping(SAMPLE, ["1", "2", "3", "4"], ["a", "b", "c", "d"], point(-0.3, 0.35), height=3.0)
        reached = hull(SurroundingRectangle(VGroup(*to_b[:3]), corner_radius=0.28, buff=0.2))
        for label in to_b[:3]:
            label.set_color(ACCENT)

        label = text("image", 24, ACCENT).next_to(diagram[1], RIGHT, buff=0.3).set_y(reached.get_center()[1])
        self.add(
            fit(
                VGroup(
                    diagram,
                    reached,
                    label,
                    text("domain", 24).next_to(diagram[0], DOWN, buff=0.3),
                    text("codomain", 24).next_to(diagram[1], DOWN, buff=0.3),
                ),
                self,
            )
        )


class Preimage(Figure):
    """A chosen set of outputs traced back to the inputs that reach it.

    The chosen set includes d, which nothing maps to, so it contributes nothing
    to the preimage. That is why a preimage can come out smaller than the set
    it was taken from, and why it needs no inverse to exist.
    """

    file = "preimage"
    size = (520, 340)
    frame_h = 5.0

    def construct(self):
        diagram, from_a, to_b = mapping(
            SAMPLE,
            ["1", "2", "3", "4"],
            ["a", "b", "c", "d"],
            point(-0.3, 0.35),
            height=3.0,
            accents=frozenset({(3, 2)}),
        )
        target = hull(SurroundingRectangle(VGroup(*to_b[2:]), corner_radius=0.28, buff=0.2))
        source = hull(SurroundingRectangle(from_a[3], corner_radius=0.28, buff=0.2))
        for label in (*to_b[2:], from_a[3]):
            label.set_color(ACCENT)

        chosen = math("S", 26, ACCENT).next_to(diagram[1], RIGHT, buff=0.3).set_y(target.get_center()[1])
        traced = math("f^{-1}(S)", 26, ACCENT).next_to(diagram[0], LEFT, buff=0.3).set_y(source.get_center()[1])
        self.add(fit(VGroup(diagram, target, source, chosen, traced), self))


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

        self.add(
            fit(
                VGroup(
                    left,
                    middle,
                    right,
                    first,
                    second,
                    composite,
                    math("g", 30).move_to(point(-1.3, 1.9)),
                    math("f", 30).move_to(point(1.3, 1.9)),
                    math(r"f \circ g", 30, ACCENT).next_to(composite, DOWN, buff=0.12),
                ),
                self,
            )
        )


class Inverse(Figure):
    """A bijection read backwards is again a function."""

    file = "inverse"
    size = (620, 320)
    frame_h = 4.8

    def construct(self):
        pairs = [(0, 1), (1, 0), (2, 2)]
        forwards, _, _ = mapping(pairs, ["1", "2", "3"], ["a", "b", "c"], point(-2.6, 0.1))
        backwards, from_a, to_b = mapping([], ["1", "2", "3"], ["a", "b", "c"], point(2.6, 0.1))
        reversed_arrows = VGroup(
            *(
                Arrow(to_b[j].get_left(), from_a[i].get_right(), buff=0.16, tip_length=0.16)
                .set_color(ACCENT)
                .set_stroke(width=2.0)
                for i, j in pairs
            )
        )
        self.add(
            fit(
                VGroup(
                    forwards,
                    backwards,
                    reversed_arrows,
                    divider(1.9),
                    math("f", 30).move_to(point(-2.6, 1.85)),
                    math("f^{-1}", 30, ACCENT).move_to(point(2.6, 1.85)),
                ),
                self,
            )
        )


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

        self.add(
            fit(
                VGroup(
                    mirror,
                    axes,
                    forwards,
                    backwards,
                    math("f", 28, ACCENT).move_to(axes.c2p(1.0, 3.5)),
                    math("f^{-1}", 28, ACCENT).move_to(axes.c2p(3.4, 1.4)),
                    math("y = x", 24).move_to(axes.c2p(2.6, 3.4)),
                ),
                self,
            )
        )


class TableToGraph(Animated):
    """A value table becoming a graph, one point at a time.

    The two representations hold the same information, and watching each column
    of the table land as a point is the shortest way to say so. The plot's x
    axis is lined up with the table's own rule, so the two read as one object.
    """

    file = "value-table-to-graph"
    size = (700, 340)
    frame_h = 4.8
    fps = 15

    INPUTS = [-2, -1, 0, 1, 2]
    STEP = 0.86

    def construct(self):
        rule = lambda x: 2 * x + 1
        origin = point(-4.2, 0.55)
        rule_y = origin[1] - 0.55

        def column_x(index: int) -> float:
            return origin[0] + 1.0 + index * self.STEP

        headers = VGroup(math("x", 26).move_to(origin), math("f(x)", 26).move_to(origin + point(0, -1.1)))
        plain, lit = [], []
        for k, value in enumerate(self.INPUTS):
            spot = point(column_x(k), origin[1])
            plain.append(
                VGroup(math(str(value), 26).move_to(spot), math(str(rule(value)), 26).move_to(spot + point(0, -1.1)))
            )
            # Bold as well as coloured, since accent alone is faint on the light matte.
            lit.append(
                VGroup(
                    math(rf"\mathbf{{{value}}}", 26, ACCENT).move_to(spot),
                    math(rf"\mathbf{{{rule(value)}}}", 26, ACCENT).move_to(spot + point(0, -1.1)),
                )
            )

        left_edge, right_edge = origin[0] - 0.42, column_x(len(self.INPUTS) - 1) + self.STEP / 2
        grid = VGroup(Line(point(left_edge, rule_y), point(right_edge, rule_y)))
        for k in range(len(self.INPUTS)):
            divide = column_x(k) - self.STEP / 2
            grid.add(Line(point(divide, rule_y + 0.85), point(divide, rule_y - 1.05)))
        grid.set_stroke(INK, width=1.2, opacity=0.45)

        # The plot sits so its x axis continues the table's rule.
        axes = plot_axes([-3, 3, 1], [-4, 6, 1], length=3.6).move_to(point(2.9, 0))
        axes.shift(point(0, rule_y - axes.c2p(0, 0)[1]))

        self.add(headers, VGroup(*plain), grid, axes)
        self.wait(0.4)

        # The bold column is swapped in outright rather than animated into
        # place: morphing one set of glyphs into another passes through shapes
        # that are neither, and at this frame rate that is visible.
        dots = VGroup()
        for value, column, bold in zip(self.INPUTS, plain, lit):
            dot = Dot(axes.c2p(value, rule(value)), radius=0.075, color=ACCENT)
            self.remove(column)
            self.add(bold)
            self.play(FadeIn(dot, scale=0.6), run_time=0.3)
            self.remove(bold)
            self.add(column)
            self.wait(0.1)
            dots.add(dot)

        curve = axes.plot(rule, x_range=[-2.6, 2.4], color=ACCENT, stroke_width=3)
        self.play(Create(curve), run_time=0.9)
        self.add(dots)
        self.wait(0.5)
