"""Figures for the vault's `vectors` page.

Every figure here is arrows on one plane, drawn through `vec` and `label`, and
the arithmetic figures all carry the same two vectors. So $\\mathbf{x}$ and
$\\mathbf{y}$ keep their directions across addition, subtraction and the two
readings of a difference, and the operations can be read against each other
rather than each drawing being read from scratch.
"""

from __future__ import annotations

from itertools import combinations, permutations

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Create,
    Dot,
    Intersection,
    LaggedStart,
    Line,
    NumberPlane,
    Rectangle,
    RoundedRectangle,
    VGroup,
    VMobject,
)

from figure import Animated, Figure, fit, point
from shapes import arrow, guide, number_grid
from theme import ACCENT, DOT_R, INK, SERIES, STROKE, STROKE_MID, math, outline, shade, text

Pair = tuple[float, float]

#: The two vectors carried across the arithmetic figures, so addition and
#: subtraction can be read against each other rather than separately.
X, Y = (3.0, 1.0), (1.0, 2.5)


def vec(plane: NumberPlane, head: Pair, tail: Pair = (0.0, 0.0), colour: str = ACCENT,
        width: float = STROKE):
    """One vector, from a tail to a head given in plane coordinates."""
    return arrow(plane.c2p(*tail), plane.c2p(*head), color=colour, width=width)


def label(plane: NumberPlane, tex: str, where: Pair, colour: str = ACCENT, side=UP + RIGHT,
          size: float = 24):
    """A name placed beside a point of the plane."""
    return math(tex, size, colour).next_to(plane.c2p(*where), side, buff=0.08)


def scaled(vector: Pair, factor: float) -> Pair:
    return (vector[0] * factor, vector[1] * factor)


def summed(*vectors: Pair) -> Pair:
    return (sum(v[0] for v in vectors), sum(v[1] for v in vectors))


def between(first: Pair, second: Pair, part: float = 0.5) -> Pair:
    return summed(first, scaled(summed(second, scaled(first, -1.0)), part))


class VectorPosition(Figure):
    """A vector is a movement, so it does not care where it is drawn.

    The accented one is in standard position, where the head lands on the very
    coordinates that name it. The two grey copies are the same vector, moved.
    """

    file = "vector-position"
    size = (520, 340)
    frame_h = 4.6

    HEAD = (3.0, 2.0)

    def construct(self):
        plane = number_grid((-1.0, 7.0), (-1.2, 4.6), unit=0.52)
        copies = VGroup(
            *(
                vec(plane, summed(self.HEAD, tail), tail, INK, STROKE_MID)
                for tail in ((1.6, 2.2), (3.6, -0.9))
            )
        )
        self.add(
            fit(
                VGroup(
                    plane,
                    copies,
                    guide(plane.c2p(*self.HEAD), plane.c2p(self.HEAD[0], 0), color=ACCENT, opacity=0.55),
                    guide(plane.c2p(*self.HEAD), plane.c2p(0, self.HEAD[1]), color=ACCENT, opacity=0.55),
                    vec(plane, self.HEAD),
                    Dot(plane.c2p(*self.HEAD), radius=DOT_R, color=ACCENT),
                    label(plane, "(3, 2)", self.HEAD),
                ),
                self,
            )
        )


class VectorPhysics(Figure):
    """Length is how much and heading is which way, which is all a vector is.

    Velocity and acceleration are the standard pair, drawn parallel because
    acceleration is the velocity changing along its own direction.
    """

    file = "vector-physics"
    size = (480, 280)
    frame_h = 3.4

    def construct(self):
        body = outline(RoundedRectangle(width=2.4, height=0.9, corner_radius=0.18), STROKE_MID)
        body.move_to(point(-1.5, -0.45))
        wheels = VGroup(
            *(outline(Circle(radius=0.26).move_to(point(-2.2 + k * 1.4, -1.0)), STROKE_MID) for k in range(2))
        )

        # Started at the car's own front edge, so both read as belonging to it.
        speed = arrow(point(-0.3, -0.1), point(2.6, -0.1), color=ACCENT, width=STROKE)
        rate = arrow(point(-0.3, -0.8), point(1.1, -0.8), color=SERIES[1], width=STROKE)
        self.add(
            fit(
                VGroup(
                    body,
                    wheels,
                    speed,
                    rate,
                    math(r"\mathbf{v}", 26, ACCENT).next_to(speed, UP, buff=0.12),
                    math(r"\mathbf{a}", 26, SERIES[1]).next_to(rate, DOWN, buff=0.12),
                ),
                self,
            )
        )


class VectorAddition(Figure):
    """Chaining the two movements in either order lands in the same place.

    The two routes are the two sides of a parallelogram and the sum is its
    diagonal, which is commutativity drawn rather than asserted.
    """

    file = "vector-addition"
    size = (440, 380)
    frame_h = 4.8

    def construct(self):
        plane = number_grid((-0.8, 5.2), (-0.8, 4.4), unit=0.62)
        total = summed(X, Y)
        self.add(
            fit(
                VGroup(
                    plane,
                    vec(plane, total, X, INK, STROKE_MID),
                    vec(plane, total, Y, INK, STROKE_MID),
                    vec(plane, X, colour=SERIES[1]),
                    vec(plane, Y, colour=SERIES[2]),
                    vec(plane, total),
                    label(plane, r"\mathbf{x}", between((0, 0), X, 0.6), SERIES[1], DOWN + RIGHT),
                    label(plane, r"\mathbf{y}", between((0, 0), Y, 0.6), SERIES[2], LEFT),
                    label(plane, r"\mathbf{x} + \mathbf{y}", total),
                ),
                self,
            )
        )


class VectorAssociative(Animated):
    """All six orders of three movements, every one arriving in the same place.

    The faint scaffold is every route at once: its corners are the eight
    running totals and its edges the single steps between them, so each route
    is one way of walking the corner opposite the origin. Six is $3!$, the
    number of orders, and the destination is the same for all of them.
    """

    file = "vector-addition-associative"
    size = (500, 420)
    frame_h = 5.2
    fps = 15

    LEGS = [(2.4, 0.3), (0.5, 2.0), (1.2, -1.0)]

    def total(self, taken: tuple[int, ...]) -> Pair:
        return summed((0.0, 0.0), *(self.LEGS[i] for i in taken))

    def construct(self):
        plane = number_grid((-0.8, 5.0), (-1.6, 2.8), unit=0.74)
        end = self.total((0, 1, 2))

        # Every single step between two running totals, drawn once. The six
        # routes are the six ways of walking this from corner to corner, so the
        # scaffold is all of them at the same time.
        parts = [taken for size in range(4) for taken in combinations(range(3), size)]
        lattice = VGroup(
            *(
                vec(plane, self.total(tuple(sorted(taken + (step,)))), self.total(taken), INK, STROKE_MID)
                .set_opacity(0.28)
                for taken in parts
                for step in range(3)
                if step not in taken
            )
        )

        self.add(plane, lattice, Dot(plane.c2p(0, 0), radius=DOT_R, color=INK))
        self.add(Dot(plane.c2p(*end), radius=DOT_R, color=ACCENT))
        self.add(label(plane, r"\mathbf{a} + \mathbf{b} + \mathbf{c}", end, ACCENT, UP + RIGHT, 22))
        self.wait(0.5)

        for run in permutations(range(3)):
            walked = VGroup()
            for step in range(3):
                walked.add(vec(plane, self.total(run[: step + 1]), self.total(run[:step]), ACCENT, STROKE))
            self.play(LaggedStart(*(Create(leg) for leg in walked), lag_ratio=0.5), run_time=0.62)
            self.wait(0.16)
            self.remove(walked)
        self.wait(0.9)


class ScalarMultiplication(Figure):
    """Scaling changes the length, and past zero it changes the heading.

    Every multiple lands on one line through the origin, which is the line a
    single vector spans.
    """

    file = "vector-scalar-multiplication"
    size = (480, 340)
    frame_h = 4.4

    BASE = (1.4, 1.0)
    FACTORS = ((1.8, ACCENT, r"1.8\,\mathbf{x}", UP + LEFT), (1.0, INK, r"\mathbf{x}", DOWN + RIGHT),
               (0.5, SERIES[2], r"0.5\,\mathbf{x}", DOWN + RIGHT), (-1.0, SERIES[1], r"-\mathbf{x}", DOWN + LEFT))

    def construct(self):
        plane = number_grid((-2.6, 3.4), (-2.0, 2.6), unit=0.72)
        spanned = Line(plane.c2p(*scaled(self.BASE, -1.7)), plane.c2p(*scaled(self.BASE, 2.2)))

        drawn = VGroup(plane, spanned.set_stroke(INK, width=STROKE_MID, opacity=0.25))
        for factor, colour, tag, side in self.FACTORS:
            head = scaled(self.BASE, factor)
            drawn.add(vec(plane, head, colour=colour, width=STROKE if colour == ACCENT else STROKE_MID))
            drawn.add(label(plane, tag, head, colour, side, 22))
        self.add(fit(drawn, self))


class VectorSubtraction(Figure):
    """Subtraction by its definition: flip the second vector and chain it on."""

    file = "vector-subtraction"
    size = (440, 380)
    frame_h = 4.8

    def construct(self):
        plane = number_grid((-0.8, 4.6), (-2.4, 3.2), unit=0.62)
        gap = summed(X, scaled(Y, -1.0))
        self.add(
            fit(
                VGroup(
                    plane,
                    vec(plane, X, colour=SERIES[1]),
                    vec(plane, Y, colour=SERIES[2]),
                    vec(plane, gap, X, SERIES[2], STROKE_MID),
                    vec(plane, gap),
                    label(plane, r"\mathbf{x}", between((0, 0), X, 0.55), SERIES[1], UP + LEFT),
                    label(plane, r"\mathbf{y}", between((0, 0), Y, 0.6), SERIES[2], LEFT),
                    label(plane, r"-\mathbf{y}", between(X, gap, 0.5), SERIES[2], RIGHT),
                    label(plane, r"\mathbf{x} - \mathbf{y}", gap, ACCENT, DOWN + RIGHT),
                ),
                self,
            )
        )


class SubtractionGeometric(Figure):
    """Both differences at once, which is the only way the direction sticks.

    With the tails together the difference joins the two heads, and the two
    panels differ in nothing but which way the arrow runs. The rule that
    settles it is that the arrow points at whichever vector is written first,
    because that is the one it arrives at: $\\mathbf{y} + (\\mathbf{x} -
    \\mathbf{y}) = \\mathbf{x}$.
    """

    file = "vector-subtraction-geometric"
    size = (640, 340)
    frame_h = 4.2

    PANELS = ((X, Y, r"\mathbf{x} - \mathbf{y}"), (Y, X, r"\mathbf{y} - \mathbf{x}"))
    UNIT = 0.62

    def construct(self):
        panels = VGroup()
        for k, (to, away, tag) in enumerate(self.PANELS):
            tip_x, tip_y = point(*scaled(X, self.UNIT)), point(*scaled(Y, self.UNIT))
            drawn = VGroup(
                arrow(point(0, 0), tip_x, color=SERIES[1], width=STROKE),
                arrow(point(0, 0), tip_y, color=SERIES[2], width=STROKE),
                # The arrow leaves the subtracted vector and arrives at the one
                # written first, which is the whole of the direction rule.
                arrow(point(*scaled(away, self.UNIT)), point(*scaled(to, self.UNIT)), color=ACCENT, width=STROKE),
                math(r"\mathbf{x}", 24, SERIES[1]).next_to(tip_x, DOWN + RIGHT, buff=0.1),
                math(r"\mathbf{y}", 24, SERIES[2]).next_to(tip_y, UP + LEFT, buff=0.1),
                math(tag, 24, ACCENT).next_to(point(*scaled(between(X, Y, 0.5), self.UNIT)), UP + RIGHT, buff=0.14),
            )
            panels.add(drawn.shift(point((k - 0.5) * 3.6, -0.35)))
        self.add(fit(panels, self))


class ColumnPicture(Figure):
    """The two vectors as a skewed pair of axes, and a walk along them.

    Reaching $\\mathbf{u}$ means going twice along $\\mathbf{v}$ and then once
    back along $\\mathbf{w}$. The shifted copies of both directions are where
    the walk changes from one axis to the other.
    """

    file = "vector-column-picture"
    size = (520, 420)
    frame_h = 5.6

    V, W = (2.0, 3.0), (3.0, -1.0)

    def construct(self):
        plane = number_grid((-1.4, 6.0), (-1.6, 8.0), unit=0.44)
        stepped = scaled(self.V, 2.0)
        target = summed(stepped, scaled(self.W, -1.0))

        # The skewed grid: each direction through the origin, and again through u.
        skew = VGroup()
        for direction, base in ((self.W, (0.0, 0.0)), (self.V, (0.0, 0.0)),
                                (self.W, stepped), (self.V, target)):
            skew.add(guide(plane.c2p(*summed(base, scaled(direction, -1.1))),
                           plane.c2p(*summed(base, scaled(direction, 1.4))), opacity=0.35))

        self.add(
            fit(
                VGroup(
                    plane,
                    skew,
                    vec(plane, self.V, colour=SERIES[1], width=STROKE_MID),
                    vec(plane, self.W, colour=SERIES[2], width=STROKE_MID),
                    vec(plane, stepped, colour=SERIES[1]),
                    vec(plane, target, stepped, SERIES[2]),
                    Dot(plane.c2p(*target), radius=DOT_R, color=ACCENT),
                    # Every name sits at its arrow's middle rather than its head,
                    # since two of the heads land within a hair of each other.
                    label(plane, r"\mathbf{v}", between((0, 0), self.V, 0.5), SERIES[1], RIGHT, 22),
                    label(plane, r"\mathbf{w}", between((0, 0), self.W, 0.6), SERIES[2], DOWN, 22),
                    label(plane, r"2\mathbf{v}", between((0, 0), stepped, 0.75), SERIES[1], LEFT, 22),
                    label(plane, r"-\mathbf{w}", between(stepped, target, 0.5), SERIES[2], UP, 22),
                    label(plane, r"\mathbf{u}", target, ACCENT, UP + LEFT),
                ),
                self,
            )
        )


class RowPicture(Figure):
    """The same system with the weights themselves as the coordinates.

    Each equation is a line in the plane of weights, and the pair solving both
    is where the two lines cross.
    """

    file = "vector-row-picture"
    size = (480, 400)
    frame_h = 5.2

    MEET = (2.0, -1.0)

    def construct(self):
        plane = number_grid((-1.4, 4.2), (-2.6, 2.6), unit=0.78)
        first = Line(plane.c2p(-1.2, (1 + 2 * 1.2) / 3), plane.c2p(3.9, (1 - 2 * 3.9) / 3))
        second = Line(plane.c2p(1.5, 3 * 1.5 - 7), plane.c2p(3.1, 3 * 3.1 - 7))

        self.add(
            fit(
                VGroup(
                    plane,
                    first.set_stroke(SERIES[1], width=STROKE),
                    second.set_stroke(SERIES[2], width=STROKE),
                    guide(plane.c2p(*self.MEET), plane.c2p(self.MEET[0], 0), color=ACCENT, opacity=0.55),
                    guide(plane.c2p(*self.MEET), plane.c2p(0, self.MEET[1]), color=ACCENT, opacity=0.55),
                    Dot(plane.c2p(*self.MEET), radius=DOT_R, color=ACCENT),
                    label(plane, r"(2, -1)", self.MEET, ACCENT, DOWN + RIGHT, 22),
                    math(r"2\mu + 3\lambda = 1", 20, SERIES[1]).next_to(plane.c2p(-1.2, 1.13), RIGHT, buff=0.1),
                    math(r"3\mu - \lambda = 7", 20, SERIES[2]).next_to(plane.c2p(3.1, 2.3), LEFT, buff=0.12),
                    math(r"\mu", 22).next_to(plane.c2p(4.2, 0), DOWN + RIGHT, buff=0.06),
                    math(r"\lambda", 22).next_to(plane.c2p(0, 2.6), UP + LEFT, buff=0.06),
                ),
                self,
            )
        )


class CombinationTypes(Figure):
    """What each restriction on the weights leaves reachable.

    Free weights reach everywhere, weights summing to one reach a line, weights
    kept non-negative reach a wedge, and both restrictions at once leave only
    the segment between the two tips.
    """

    file = "vector-combination-types"
    size = (560, 460)
    frame_h = 6.4

    #: Short enough that the line through the two tips still has room to run
    #: past both of them before it leaves the panel, which is the only thing
    #: separating the affine panel from the convex one.
    V, W = (0.85, 0.25), (0.3, 0.9)
    HALF = 1.35
    REACH = 0.85
    NAMES = ("linear", "affine", "conic", "convex")

    def region(self, kind: str) -> VGroup:
        box = Rectangle(width=2 * self.HALF, height=2 * self.HALF)
        tip_v, tip_w = point(*self.V), point(*self.W)
        if kind == "linear":
            return VGroup(shade(box, 0.16))
        if kind == "affine":
            along = tip_v - tip_w
            return VGroup(
                Line(tip_w - along * self.REACH, tip_v + along * self.REACH).set_stroke(ACCENT, width=STROKE)
            )
        if kind == "conic":
            # The wedge runs off the panel, so it is cut to the panel's own box.
            wedge = VMobject().set_points_as_corners(
                [point(0, 0), tip_v * 8, (tip_v + tip_w) * 6, tip_w * 8, point(0, 0)]
            )
            return VGroup(shade(Intersection(wedge, box), 0.2))
        return VGroup(Line(tip_v, tip_w).set_stroke(ACCENT, width=STROKE))

    def construct(self):
        panels = VGroup()
        for k, kind in enumerate(self.NAMES):
            # Rows far enough apart that a caption never lands inside the panel
            # below it, which a pitch matching the panel height does.
            middle = point((k % 2 - 0.5) * 3.4, (0.5 - k // 2) * 3.7)
            # shift, not move_to: each panel holds a different shape, so
            # re-centring by bounding box would line up their extents rather
            # than their origins, and the four would stop being comparable.
            drawn = VGroup(
                self.region(kind),
                outline(Rectangle(width=2 * self.HALF, height=2 * self.HALF), STROKE_MID).set_stroke(opacity=0.25),
                arrow(point(0, 0), point(*self.V), color=SERIES[1], width=STROKE_MID),
                arrow(point(0, 0), point(*self.W), color=SERIES[2], width=STROKE_MID),
            ).shift(middle)
            panels.add(drawn, text(kind, 22).move_to(middle + point(0, -self.HALF - 0.35)))
        self.add(fit(panels, self))


class LinearDependence(Figure):
    """Dependent means collinear, which in two dimensions is the whole of it.

    The independent pair opens an angle and between them reaches the plane. The
    dependent pair lies along one line, and every combination stays on it.
    """

    file = "vector-linear-dependence-2d"
    size = (560, 300)
    frame_h = 4.0

    PAIRS = (((1.5, 0.5), (0.5, 1.5), "independent"), ((1.5, 0.6), (-1.0, -0.4), "dependent"))

    def construct(self):
        panels = VGroup()
        for k, (first, second, verdict) in enumerate(self.PAIRS):
            middle = point((k - 0.5) * 3.4, 0.3)
            drawn = VGroup()
            if k:
                drawn.add(guide(point(*scaled(first, -1.5)), point(*scaled(first, 1.5)),
                                color=ACCENT, opacity=0.5))
            drawn.add(
                arrow(point(0, 0), point(*first), color=SERIES[1], width=STROKE),
                arrow(point(0, 0), point(*second), color=SERIES[2], width=STROKE),
            )
            panels.add(drawn.move_to(middle),
                       text(verdict, 22, ACCENT if k else INK).move_to(middle + point(0, -1.5)))
        self.add(fit(panels, self))
