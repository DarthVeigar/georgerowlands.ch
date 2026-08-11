"""Figures for the vault's `sets` page.

The five operation figures share one geometry from `venn_pair`, so they can be
read against each other: only the shaded region moves.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Create,
    DashedLine,
    Difference,
    DoubleArrow,
    Dot,
    Exclusion,
    FadeIn,
    Intersection,
    LaggedStart,
    Line,
    Rectangle,
    RoundedRectangle,
    Transform,
    Union,
    VGroup,
    VMobject,
)

from figure import Animated, Figure, point
from theme import ACCENT, INK, STROKE, STROKE_THIN, math, math_parts, name, outline, shade, text

RADIUS = 1.55


def venn_pair(radius: float = RADIUS, offset: float = 1.0) -> tuple[Circle, Circle]:
    """The two overlapping circles the operation figures are built on."""
    left = Circle(radius=radius).shift(LEFT * offset)
    right = Circle(radius=radius).shift(RIGHT * offset)
    return outline(left), outline(right)


def universe(width: float = 7.4, height: float = 4.6) -> RoundedRectangle:
    """The universal set, drawn as the box the circles sit in."""
    return outline(RoundedRectangle(width=width, height=height, corner_radius=0.12), STROKE_THIN)


def set_names(left: Circle, right: Circle) -> VGroup:
    """A and B, outside the circles so a filled region never sits under them."""
    return VGroup(
        name("A").next_to(left, UP + LEFT, buff=-0.15),
        name("B").next_to(right, UP + RIGHT, buff=-0.15),
    )


class Operation(Figure):
    """A two-circle figure whose only variable is the region it shades."""

    size = (420, 265)
    frame_h = 4.8

    def region(self, left: Circle, right: Circle):
        raise NotImplementedError

    def construct(self):
        left, right = venn_pair()
        self.add(shade(self.region(left, right)), left, right, set_names(left, right))


class VennRegions(Figure):
    """Three circles, each region shaded by how many sets it lies in."""

    file = "venn-diagram"
    size = (460, 430)
    frame_h = 7.2

    def construct(self):
        offset = 1.0
        centres = [point(0, offset), point(-0.866 * offset, -0.5 * offset), point(0.866 * offset, -0.5 * offset)]
        a, b, c = (outline(Circle(radius=1.75).move_to(centre)) for centre in centres)

        def only(keep, drop_one, drop_two):
            return Difference(Difference(keep, drop_one), drop_two)

        def shared(one, two, drop):
            return Difference(Intersection(one, two), drop)

        regions = [
            *(shade(only(*trio), 0.18) for trio in ((a, b, c), (b, a, c), (c, a, b))),
            *(shade(shared(*trio), 0.38) for trio in ((a, b, c), (a, c, b), (b, c, a))),
            shade(Intersection(Intersection(a, b), c), 0.62),
        ]
        names = VGroup(
            name("A").move_to(point(0, 3.15)),
            name("B").move_to(point(-2.75, -1.6)),
            name("C").move_to(point(2.75, -1.6)),
        )
        self.add(*regions, a, b, c, names)


class SubsetPanels(Figure):
    """A inside B, drawn once as a subset and once as a proper subset."""

    file = "subset-and-proper-subset"
    size = (560, 300)
    frame_h = 4.6

    def panel(self, centre: np.ndarray, strict: bool) -> VGroup:
        outer = outline(Circle(radius=1.5).move_to(centre))
        inner = Circle(radius=0.95 if strict else 1.34).move_to(centre)
        if strict:
            inner.shift(DOWN * 0.3)

        # Colouring the two letters to match the two circles is what says which
        # is which, since the drawing itself carries no names.
        symbol = r"\subset" if strict else r"\subseteq"
        tag = math_parts((("A", ACCENT), (symbol, INK), ("B", INK)), 34).next_to(outer, DOWN, buff=0.28)

        panel = VGroup(shade(inner.copy()), outer, outline(inner.copy(), STROKE, ACCENT), tag)
        if strict:
            spare = ((0, 1.08), (-0.95, 0.55), (1.0, 0.45))
            panel.add(*(Dot(centre + point(*spot), radius=0.06, color=INK) for spot in spare))
        return panel

    def construct(self):
        divider = Line(point(0, 2.0), point(0, -1.9)).set_stroke(INK, width=1, opacity=0.35)
        self.add(self.panel(point(-2.3, 0.25), strict=False), self.panel(point(2.3, 0.25), strict=True), divider)


class Intersect(Operation):
    file = "intersection"

    def region(self, left, right):
        return Intersection(left, right)


class Unite(Operation):
    file = "union"

    def region(self, left, right):
        return Union(left, right)


class Minus(Operation):
    file = "difference"

    def region(self, left, right):
        return Difference(left, right)


class SymmetricMinus(Operation):
    file = "symmetric-difference"

    def region(self, left, right):
        return Exclusion(left, right)


class Complement(Figure):
    """Everything in the universe outside A."""

    file = "complement"
    size = (440, 310)
    frame_h = 5.6

    def construct(self):
        box, circle = universe(6.9, 4.2), outline(Circle(radius=RADIUS))
        self.add(shade(Difference(box, circle)), box, circle)
        # U sits above the box, since everything inside it is shaded and a grey
        # label on the fill is hard to read on the light matte.
        self.add(name("A"), name("U", 38).next_to(box, UP, buff=0.14).align_to(box, LEFT))


class Disjoint(Figure):
    """Circles that do not meet, so there is no overlap to shade."""

    file = "disjoint"
    size = (420, 230)
    frame_h = 4.2

    def construct(self):
        left = outline(Circle(radius=1.3).shift(LEFT * 1.65))
        right = outline(Circle(radius=1.3).shift(RIGHT * 1.65))
        gap = DashedLine(point(-0.35, 0), point(0.35, 0), dash_length=0.09)
        self.add(left, right, gap.set_stroke(INK, width=2, opacity=0.7), set_names(left, right))


class CartesianProduct(Animated):
    """A x B built one pair at a time, walking A along B.

    Filling the grid in this order is the multiplication principle happening in
    front of you: each of the three rows contributes three pairs.
    """

    file = "cartesian-product"
    size = (460, 440)
    frame_h = 7.0

    def construct(self):
        rows, cols, cell = ["x", "y", "z"], ["1", "2", "3"], 1.35
        origin = point(-0.9, 1.15)

        def centre_of(i: int, j: int) -> np.ndarray:
            return origin + point(j * cell, -i * cell)

        blanks = VGroup()
        for i in range(len(rows)):
            for j in range(len(cols)):
                box = Rectangle(width=cell, height=cell).move_to(centre_of(i, j))
                blanks.add(box.set_stroke(INK, width=1.2, opacity=0.35).set_fill(opacity=0))

        row_tags = VGroup(*(math(t, 32).move_to(centre_of(i, -1)) for i, t in enumerate(rows)))
        col_tags = VGroup(*(math(t, 32).move_to(origin + point(j * cell, cell)) for j, t in enumerate(cols)))
        rail_a = outline(RoundedRectangle(width=0.8, height=3 * cell + 0.3, corner_radius=0.3), STROKE_THIN)
        rail_b = outline(RoundedRectangle(width=3 * cell + 0.3, height=0.8, corner_radius=0.3), STROKE_THIN)
        rail_a.move_to(centre_of(1, -1))
        rail_b.move_to(origin + point(cell, cell))

        self.add(blanks, rail_a, rail_b, row_tags, col_tags)
        self.add(name("A").next_to(rail_a, LEFT, buff=0.25), name("B").next_to(rail_b, UP, buff=0.25))
        self.wait(0.4)

        for i, row in enumerate(rows):
            self.play(row_tags[i].animate.set_color(ACCENT), run_time=0.18)
            for j, col in enumerate(cols):
                filled = Rectangle(width=cell, height=cell).move_to(centre_of(i, j))
                filled.set_stroke(INK, width=1.2, opacity=0.5).set_fill(ACCENT, opacity=0.16)
                pair = math(f"({row},{col})", 26).move_to(centre_of(i, j))
                self.play(
                    col_tags[j].animate.set_color(ACCENT),
                    FadeIn(filled, scale=0.85),
                    FadeIn(pair, scale=0.85),
                    run_time=0.22,
                )
                self.play(col_tags[j].animate.set_color(INK), run_time=0.1)
            self.play(row_tags[i].animate.set_color(INK), run_time=0.12)

        self.wait(0.5)


class CartesianPlane(Figure):
    """R squared, where every point is an ordered pair."""

    file = "cartesian-plane"
    size = (420, 420)
    frame_h = 7.2

    def construct(self):
        span, reach = 3.0, 3.2
        # The grid runs past the axes on every side, so the figure reads as a
        # plane continuing outwards rather than as a box.
        grid = VGroup(
            *(Line(point(-reach, k), point(reach, k)) for k in range(-3, 4) if k),
            *(Line(point(k, -reach), point(k, reach)) for k in range(-3, 4) if k),
        )
        axes = VGroup(
            DoubleArrow(point(-span, 0), point(span, 0), buff=0, tip_length=0.22),
            DoubleArrow(point(0, -span), point(0, span), buff=0, tip_length=0.22),
        )

        marks = VGroup()
        for x, y in ((2, 1.5), (-1.5, 0.8), (-1, -2)):
            dot = Dot(point(x, y), radius=0.07, color=ACCENT)
            guides = VGroup(DashedLine(point(x, y), point(x, 0)), DashedLine(point(x, y), point(0, y)))
            marks.add(guides.set_stroke(ACCENT, width=1.6, opacity=0.55), dot)
            marks.add(math(f"({x:g}, {y:g})", 28, ACCENT).next_to(dot, UP + RIGHT, buff=0.06))

        # set_color rather than set_stroke, so the arrow tips are filled too.
        self.add(grid.set_stroke(INK, width=1.2, opacity=0.35), axes.set_color(INK).set_stroke(width=2.2))
        self.add(math("x", 32).move_to(point(span + 0.3, -0.32)), math("y", 32).move_to(point(-0.32, span + 0.3)))
        self.add(marks)


class PowerSetTree(Animated):
    """One binary choice per element, walked once in full and then completed.

    The detailed walk is what the figure is for: three yes-or-no answers
    assemble one subset, and the readout at the top grows as they are given.
    """

    file = "power-set-tree"
    size = (760, 470)
    frame_h = 6.6

    #: Leaf order, so leaf i is the path whose choices are the bits of i.
    SUBSETS = [r"\emptyset", r"\{3\}", r"\{2\}", r"\{2,3\}", r"\{1\}", r"\{1,3\}", r"\{1,2\}", r"\{1,2,3\}"]
    WALKED = 5  # the path spelling out {1,3}

    def construct(self):
        top, drop, half, shift = 2.0, 1.3, 2.15, 0.6
        nodes = {(0, 0): point(shift, top)}
        edges: dict[tuple[int, int, int], Line] = {}

        for depth in range(3):
            spread = half / (2**depth)
            for index in range(2**depth):
                parent = nodes[(depth, index)]
                for chosen in (0, 1):
                    child = parent + point(spread * (1 if chosen else -1), -drop)
                    nodes[(depth + 1, 2 * index + chosen)] = child
                    edge = Line(parent + point(0, -0.18), child + point(0, 0.18))
                    edges[(depth, index, chosen)] = edge.set_stroke(INK, width=2, opacity=0.4)

        dots = VGroup(*(Dot(spot, radius=0.06, color=INK) for key, spot in nodes.items() if key[0] < 3))
        prompts = VGroup(*(math(rf"{d + 1} \in X\,?", 28).move_to(point(-4.6, top - d * drop)) for d in range(3)))
        branch_tags = VGroup(
            text("out", 24).move_to((nodes[(0, 0)] + nodes[(1, 0)]) / 2 + point(-0.5, 0.12)),
            text("in", 24, ACCENT).move_to((nodes[(0, 0)] + nodes[(1, 1)]) / 2 + point(0.5, 0.12)),
        )
        readout = math(r"X = \{\}", 32, ACCENT).move_to(point(shift, top + 1.0))

        self.add(VGroup(*edges.values()), dots, prompts, branch_tags, readout)
        self.wait(0.5)

        # Walk one path, answering each element in turn.
        bits = [(self.WALKED >> (2 - depth)) & 1 for depth in range(3)]
        collected: list[str] = []
        for depth, chosen in enumerate(bits):
            index = self.WALKED >> (3 - depth)
            lit = edges[(depth, index, chosen)].copy().set_stroke(ACCENT, width=4, opacity=1)
            if chosen:
                collected.append(str(depth + 1))
            grown = math(rf"X = \{{{','.join(collected)}\}}", 32, ACCENT).move_to(readout)
            self.play(Create(lit), Transform(readout, grown), run_time=0.42)

        walked_leaf = math(self.SUBSETS[self.WALKED], 26, ACCENT).move_to(nodes[(3, self.WALKED)])
        self.play(FadeIn(walked_leaf, scale=0.8), run_time=0.3)
        self.wait(0.6)

        # Every other path is the same three questions with different answers.
        others = VGroup(
            *(
                math(expr, 26, ACCENT).move_to(nodes[(3, i)])
                for i, expr in enumerate(self.SUBSETS)
                if i != self.WALKED
            )
        )
        self.play(LaggedStart(*(FadeIn(leaf, scale=0.8) for leaf in others), lag_ratio=0.18), run_time=1.4)
        self.wait(0.6)


class PowerSetHasse(Figure):
    """The same subsets ordered by inclusion, one level per size."""

    file = "power-set-hasse"
    size = (420, 440)
    frame_h = 5.8

    def construct(self):
        levels = [[r"\emptyset"], [r"\{1\}", r"\{2\}", r"\{3\}"], [r"\{1,2\}", r"\{1,3\}", r"\{2,3\}"], [r"\{1,2,3\}"]]
        spread, step = 1.6, 1.6
        rows = {
            i: [(t, point((j - (len(texts) - 1) / 2) * spread, -2.2 + i * step)) for j, t in enumerate(texts)]
            for i, texts in enumerate(levels)
        }

        def members(expr: str) -> set[str]:
            return set(expr.replace(r"\{", "").replace(r"\}", "").split(",")) - {r"\emptyset"}

        edges = VGroup(
            *(
                Line(lower_at + point(0, 0.26), upper_at + point(0, -0.26))
                for i in range(3)
                for lower, lower_at in rows[i]
                for upper, upper_at in rows[i + 1]
                if members(lower) < members(upper)
            )
        )
        nodes = VGroup(
            *(
                math(expr, 28, ACCENT if i in (0, 3) else INK).move_to(spot)
                for i, entries in rows.items()
                for expr, spot in entries
            )
        )
        self.add(edges.set_stroke(INK, width=1.8, opacity=0.7), nodes)


class Partition(Figure):
    """One set cut into blocks that are disjoint and use it up.

    The cuts wander and the blocks come out different sizes on purpose. A
    partition asks only that the blocks be disjoint and cover the set, not that
    they be equal or tidy, and equal wedges quietly suggest otherwise.
    """

    file = "partition"
    size = (420, 300)
    frame_h = 4.8

    RADIUS = 1.7
    JUNCTION = np.array([0.28, -0.22, 0.0])
    CUTS = ((64, 2.0), (170, 3.0), (310, 2.5))  # rim angle, number of waves

    def cut(self, angle: float, waves: float, amplitude: float = 0.17, steps: int = 44) -> list[np.ndarray]:
        """A wandering path from the junction out to the rim.

        The sideways offset is tapered to zero at both ends, so adjacent blocks
        share the path exactly and meet with no gap or overlap.
        """
        rim = point(self.RADIUS * np.cos(np.radians(angle)), self.RADIUS * np.sin(np.radians(angle)))
        along = rim - self.JUNCTION
        across = point(-along[1], along[0]) / np.linalg.norm(along)
        return [
            self.JUNCTION + t * along + across * amplitude * np.sin(waves * np.pi * t) * np.sin(np.pi * t)
            for t in np.linspace(0, 1, steps)
        ]

    def rim(self, start: float, end: float, steps: int = 60) -> list[np.ndarray]:
        end = end + 360 if end < start else end
        return [
            point(self.RADIUS * np.cos(np.radians(a)), self.RADIUS * np.sin(np.radians(a)))
            for a in np.linspace(start, end, steps)
        ]

    def construct(self):
        paths = [self.cut(angle, waves) for angle, waves in self.CUTS]

        blocks, tags = VGroup(), VGroup()
        for k, (angle, _) in enumerate(self.CUTS):
            following = self.CUTS[(k + 1) % len(self.CUTS)][0]
            outline_points = paths[k] + self.rim(angle, following) + paths[(k + 1) % len(paths)][::-1]

            block = VMobject().set_points_as_corners([*outline_points, outline_points[0]])
            blocks.add(shade(block, 0.16 + 0.11 * k))
            tags.add(math(f"A_{k + 1}", 30).move_to(np.mean(outline_points, axis=0)))

        cuts = VGroup(*(VMobject().set_points_as_corners(path) for path in paths))
        edge = outline(Circle(radius=self.RADIUS))
        self.add(blocks, cuts.set_stroke(INK, width=2, opacity=0.6), edge, tags)
        self.add(name("A").next_to(edge, UP, buff=0.18))


class Multiset(Figure):
    """A set keeps one copy of each element, a bag keeps them all."""

    file = "multiset"
    size = (620, 290)
    frame_h = 4.7

    def crate(self, centre: np.ndarray, heading: str, values: list[str]) -> VGroup:
        box = outline(RoundedRectangle(width=4.5, height=1.8, corner_radius=0.15), STROKE_THIN).move_to(centre)
        crate = VGroup(box, text(heading, 28).next_to(box, UP, buff=0.22))
        for i, value in enumerate(values):
            spot = centre + point((i - (len(values) - 1) / 2) * 0.86, 0)
            chip = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.1).move_to(spot)
            crate.add(chip.set_stroke(ACCENT, width=2).set_fill(ACCENT, opacity=0.2))
            crate.add(math(value, 30, ACCENT).move_to(spot))
        return crate

    def construct(self):
        self.add(
            self.crate(point(-2.45, -0.2), "set", ["1", "2", "3", "4"]),
            self.crate(point(2.45, -0.2), "bag", ["1", "1", "2", "3", "3"]),
        )
