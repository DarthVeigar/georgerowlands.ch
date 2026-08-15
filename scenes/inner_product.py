"""Figures for the vault's `inner-product` page.

The page builds a geometric toolkit out of one number, so the figures build the
same way: the dot product first as a projection and then as a sign, and only
then the norms, angles and orthogonality that rest on it.

Three dimensions appear twice, for the second use of Pythagoras and for the
standard unit vectors, drawn through `iso` rather than manim's 3D scenes. A
cabinet projection is a fixed linear map, so the drawing stays a flat figure
with the same strokes and arrowheads as every other one here.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Arc, Circle, Dot, Line, Polygon, VGroup, VMobject

from figure import Figure, fit, point
from shapes import arrow, guide, number_grid
from theme import ACCENT, DOT_R, GUIDE, INK, SERIES, STROKE, STROKE_MID, STROKE_THIN, math, shade, text

Pair = tuple[float, float]
Triple = tuple[float, float, float]


def iso(x: float, y: float, z: float) -> np.ndarray:
    """A cabinet projection: y runs right, z runs up, x comes toward the reader."""
    return point(-0.56 * x + y, -0.36 * x + z)


def unit(along: np.ndarray) -> np.ndarray:
    length = float(np.linalg.norm(along))
    return along / length if length else along


def right_angle(corner: np.ndarray, first: np.ndarray, second: np.ndarray, size: float = 0.17) -> VMobject:
    """The small square that marks a right angle at `corner`."""
    a, b = unit(first - corner) * size, unit(second - corner) * size
    mark = VMobject().set_points_as_corners([corner + a, corner + a + b, corner + b])
    return mark.set_stroke(INK, width=STROKE_THIN).set_fill(opacity=0)


def sweep(centre: np.ndarray, first: np.ndarray, second: np.ndarray, radius: float = 0.5,
          colour: str = INK) -> Arc:
    """The arc between two directions, for naming the angle they open."""
    start = float(np.arctan2(*(first - centre)[1::-1]))
    end = float(np.arctan2(*(second - centre)[1::-1]))
    return Arc(radius=radius, start_angle=start, angle=end - start, arc_center=centre).set_stroke(
        colour, width=STROKE_THIN
    )


class ManhattanNorm(Figure):
    """Every staircase between two corners is the same length.

    Only the axis-aligned distance is counted, so a route that never doubles
    back spends exactly the same total however it interleaves its steps. That
    is why the sum of the components is a sensible notion of length.
    """

    file = "vector-manhattan-norm"
    size = (440, 340)
    frame_h = 4.2

    ROUTES = [
        [(0, 0), (4, 0), (4, 3)],
        [(0, 0), (0, 3), (4, 3)],
        [(0, 0), (2, 0), (2, 1), (3, 1), (3, 3), (4, 3)],
    ]

    def construct(self):
        plane = number_grid((-0.6, 4.6), (-0.6, 3.6), unit=0.72, grid_opacity=0.4)
        drawn = VGroup(plane)
        for corners, colour in zip(self.ROUTES, (ACCENT, SERIES[1], SERIES[2]), strict=True):
            path = VMobject().set_points_as_corners([plane.c2p(*spot) for spot in corners])
            drawn.add(path.set_stroke(colour, width=STROKE).set_fill(opacity=0))

        for spot in ((0, 0), (4, 3)):
            drawn.add(Dot(plane.c2p(*spot), radius=DOT_R, color=INK))
        drawn.add(math(r"\lVert \mathbf{x} \rVert_1 = 4 + 3 = 7", 24)
                  .next_to(plane.c2p(2, -0.6), DOWN, buff=0.12))
        self.add(fit(drawn, self))


class EuclideanNorm(Figure):
    """Pythagoras once in the plane, and twice in space.

    The three-dimensional length is not a new rule. The base diagonal is the
    plane's answer, and the space diagonal is Pythagoras applied again to that
    diagonal and the remaining component.
    """

    file = "vector-euclidean-norm"
    size = (640, 320)
    frame_h = 4.0

    FLAT = (3.0, 2.0)
    SOLID = (2.2, 3.0, 2.2)

    def construct(self):
        plane = number_grid((-0.5, 3.6), (-0.5, 2.8), unit=0.62, grid_opacity=0.3)
        tip = plane.c2p(*self.FLAT)
        foot = plane.c2p(self.FLAT[0], 0)
        flat = VGroup(
            plane,
            guide(plane.c2p(0, 0), foot, opacity=0.8),
            guide(foot, tip, opacity=0.8),
            right_angle(foot, plane.c2p(0, 0), tip),
            arrow(plane.c2p(0, 0), tip, color=ACCENT, width=STROKE),
            math("x_1", 22).next_to(plane.c2p(self.FLAT[0] / 2, 0), DOWN, buff=0.14),
            math("x_2", 22).next_to(plane.c2p(self.FLAT[0], self.FLAT[1] / 2), RIGHT, buff=0.14),
            math(r"\sqrt{x_1^2 + x_2^2}", 22, ACCENT).next_to(tip, UP + LEFT, buff=0.05),
        )

        a, b, c = self.SOLID
        base, along, across = iso(0, 0, 0), iso(a, 0, 0), iso(0, b, 0)
        corner, top = iso(a, b, 0), iso(a, b, c)
        solid = VGroup(
            *(guide(*pair, opacity=0.75) for pair in ((base, along), (base, across), (along, corner),
                                                      (across, corner), (corner, top))),
            guide(base, corner, color=SERIES[1], opacity=0.9),
            arrow(base, top, color=ACCENT, width=STROKE),
            math("x_1", 20).next_to((base + along) / 2, LEFT, buff=0.1),
            math("x_2", 20).next_to((along + corner) / 2, DOWN, buff=0.1),
            math("x_3", 20).next_to((corner + top) / 2, RIGHT, buff=0.1),
            math(r"\sqrt{x_1^2 + x_2^2}", 20, SERIES[1]).next_to((base + corner) / 2, DOWN + LEFT, buff=0.12),
            math(r"\sqrt{x_1^2 + x_2^2 + x_3^2}", 20, ACCENT).next_to(top, UP, buff=0.1),
        )

        solid.next_to(flat, RIGHT, buff=1.0)
        self.add(fit(VGroup(flat, solid), self))


class UnitBalls(Figure):
    """The same length one, measured three ways.

    Each outline is the set of vectors a norm calls unit, and the shapes nest:
    anything of $L_1$ length one is within $L_2$ length one, and so on. The
    corners of the diamond are where a single component carries everything,
    which is the geometry behind an $L_1$ penalty preferring sparse answers.
    """

    file = "vector-norms"
    size = (440, 400)
    frame_h = 5.0

    def construct(self):
        plane = number_grid((-1.7, 1.7), unit=1.15, grid_opacity=0.25)
        one = plane.c2p(1, 0)[0] - plane.c2p(0, 0)[0]

        shapes = VGroup(
            Polygon(*(plane.c2p(*spot) for spot in ((1, 1), (-1, 1), (-1, -1), (1, -1))))
            .set_stroke(SERIES[2], width=STROKE).set_fill(opacity=0),
            Circle(radius=one).move_to(plane.c2p(0, 0)).set_stroke(SERIES[1], width=STROKE).set_fill(opacity=0),
            Polygon(*(plane.c2p(*spot) for spot in ((1, 0), (0, 1), (-1, 0), (0, -1))))
            .set_stroke(ACCENT, width=STROKE).set_fill(opacity=0),
        )
        self.add(
            fit(
                VGroup(
                    plane,
                    shapes,
                    math(r"\lVert \mathbf{x} \rVert_1 = 1", 22, ACCENT).next_to(plane.c2p(0.5, 0.5), RIGHT, buff=0.6),
                    math(r"\lVert \mathbf{x} \rVert_2 = 1", 22, SERIES[1]).next_to(plane.c2p(-0.71, 0.71), LEFT,
                                                                                  buff=0.12),
                    math(r"\lVert \mathbf{x} \rVert_\infty = 1", 22, SERIES[2]).next_to(plane.c2p(0, -1), DOWN,
                                                                                        buff=0.5),
                ),
                self,
            )
        )


class Normalization(Figure):
    """Dividing by the length keeps the direction and throws away the size.

    Every normalized vector lands on the unit circle, so what survives is
    exactly the part two vectors can be compared on when their magnitudes are
    beside the point.
    """

    file = "vector-normalization"
    size = (460, 420)
    frame_h = 5.0

    HEADS = ((2.3, 0.8), (-0.9, 2.2), (-1.4, -1.6))

    def construct(self):
        plane = number_grid((-2.6, 2.6), unit=0.78, grid_opacity=0.25)
        one = plane.c2p(1, 0)[0] - plane.c2p(0, 0)[0]
        ring = Circle(radius=one).move_to(plane.c2p(0, 0)).set_stroke(INK, width=GUIDE, opacity=0.5)

        drawn = VGroup(plane, ring)
        for head in self.HEADS:
            length = (head[0] ** 2 + head[1] ** 2) ** 0.5
            hat = (head[0] / length, head[1] / length)
            drawn.add(
                arrow(plane.c2p(0, 0), plane.c2p(*head), color=INK, width=STROKE_MID),
                arrow(plane.c2p(0, 0), plane.c2p(*hat), color=ACCENT, width=STROKE),
            )
        self.add(fit(drawn, self))


class DotProductProjection(Figure):
    """What the dot product measures: how much of one vector lies along another.

    Dropping $\\mathbf{x}$ onto the line through $\\mathbf{y}$ leaves a shadow
    of length $\\lVert \\mathbf{x} \\rVert \\cos\\theta$, and the dot product is
    that shadow times the length of $\\mathbf{y}$. Everything else on the page
    is this picture rearranged.
    """

    file = "dot-product-projection"
    size = (500, 360)
    frame_h = 4.4

    X, Y = (1.7, 2.1), (3.4, 0.6)

    def construct(self):
        plane = number_grid((-0.6, 4.2), (-0.6, 2.8), unit=0.82, grid_opacity=0.25)
        origin = plane.c2p(0, 0)
        tip_x, tip_y = plane.c2p(*self.X), plane.c2p(*self.Y)

        along = unit(tip_y - origin)
        shadow = origin + along * float(np.dot(tip_x - origin, along))

        self.add(
            fit(
                VGroup(
                    plane,
                    guide(tip_x, shadow, color=ACCENT, opacity=0.7),
                    arrow(origin, tip_x, color=SERIES[1], width=STROKE),
                    arrow(origin, tip_y, color=SERIES[2], width=STROKE),
                    # Last, so it is not buried under the vector it lies along.
                    Line(origin, shadow).set_stroke(ACCENT, width=STROKE + 1.8),
                    right_angle(shadow, tip_x, tip_y),
                    sweep(origin, tip_y, tip_x, 0.6),
                    math(r"\theta", 22).move_to(origin + unit((tip_x - origin) + (tip_y - origin)) * 0.85),
                    math(r"\mathbf{x}", 24, SERIES[1]).next_to(tip_x, UP + RIGHT, buff=0.08),
                    math(r"\mathbf{y}", 24, SERIES[2]).next_to(tip_y, RIGHT, buff=0.08),
                    math(r"\lVert \mathbf{x} \rVert \cos\theta", 22, ACCENT).next_to(shadow, DOWN, buff=0.34),
                ),
                self,
            )
        )


class DotProductSign(Figure):
    """The sign alone says which side of a right angle two vectors are on.

    Sharing a direction makes the product positive, opposing it makes it
    negative, and the crossover is exactly perpendicularity, which is why
    orthogonality has so simple a test.
    """

    file = "dot-product-sign"
    size = (660, 250)
    frame_h = 3.0

    CASES = ((32.0, r"> 0"), (90.0, r"= 0"), (140.0, r"< 0"))

    def construct(self):
        panels = VGroup()
        for k, (degrees, sign) in enumerate(self.CASES):
            middle = point((k - 1) * 3.2, 0.25)
            turned = np.radians(degrees)
            first = point(1.35, 0.0)
            second = point(1.35 * float(np.cos(turned)), 1.35 * float(np.sin(turned)))
            drawn = VGroup(
                sweep(point(0, 0), first, second, 0.42, ACCENT),
                arrow(point(0, 0), first, color=SERIES[1], width=STROKE),
                arrow(point(0, 0), second, color=SERIES[2], width=STROKE),
            )
            if degrees == 90.0:
                drawn.add(right_angle(point(0, 0), first, second, 0.22))
            panels.add(drawn.shift(middle),
                       math(r"\mathbf{x} \cdot \mathbf{y} " + sign, 24, ACCENT).move_to(middle + point(0, -1.05)))
        self.add(fit(panels, self))


class DotProductAngle(Figure):
    """The derivation itself, with both legs of the triangle marked.

    Two unit vectors, one taken along the axis, leave a right triangle whose
    legs are $\\sin\\theta$ and $1 - \\cos\\theta$. Pythagoras on it and the dot
    product expansion of the same length are the two sides of the comparison
    that yields $\\mathbf{v} \\cdot \\mathbf{w} = \\cos\\theta$.
    """

    file = "vector-dot-product-angle"
    size = (460, 400)
    frame_h = 4.6

    ANGLE = 58.0

    def construct(self):
        plane = number_grid((-0.5, 1.7), (-0.4, 1.5), unit=1.9, grid_opacity=0.22)
        turned = np.radians(self.ANGLE)
        w = (float(np.cos(turned)), float(np.sin(turned)))

        origin, tip_v, tip_w = plane.c2p(0, 0), plane.c2p(1, 0), plane.c2p(*w)
        under = plane.c2p(w[0], 0)
        one = plane.c2p(1, 0)[0] - origin[0]

        self.add(
            fit(
                VGroup(
                    plane,
                    Arc(radius=one, start_angle=0, angle=turned, arc_center=origin)
                    .set_stroke(INK, width=GUIDE, opacity=0.45),
                    guide(tip_w, under, color=SERIES[2], opacity=0.9),
                    guide(under, tip_v, color=SERIES[2], opacity=0.9),
                    right_angle(under, tip_w, tip_v),
                    Line(tip_w, tip_v).set_stroke(ACCENT, width=STROKE),
                    arrow(origin, tip_v, color=SERIES[1], width=STROKE),
                    arrow(origin, tip_w, color=SERIES[1], width=STROKE),
                    sweep(origin, tip_v, tip_w, 0.42),
                    math(r"\theta", 22).move_to(origin + point(0.62, 0.26)),
                    math(r"\mathbf{v}", 22, SERIES[1]).next_to(tip_v, DOWN + RIGHT, buff=0.08),
                    math(r"\mathbf{w}", 22, SERIES[1]).next_to(tip_w, UP + RIGHT, buff=0.08),
                    math(r"\sin\theta", 20, SERIES[2]).next_to((tip_w + under) / 2, LEFT, buff=0.1),
                    math(r"1 - \cos\theta", 20, SERIES[2]).next_to((under + tip_v) / 2, DOWN, buff=0.14),
                    math(r"\lVert \mathbf{v} - \mathbf{w} \rVert", 20, ACCENT)
                    .next_to((tip_w + tip_v) / 2, UP + RIGHT, buff=0.1),
                ),
                self,
            )
        )


class Orthonormal(Figure):
    """Orthogonal asks about the angle, orthonormal asks about the length too.

    Both panels are perpendicular pairs. Only the right one has been cut down
    to the unit circle, which is the single extra condition the second word
    adds.
    """

    file = "vector-orthonormal"
    size = (620, 320)
    frame_h = 4.0

    PAIRS = (((1.9, 0.7), (-0.55, 1.5)), ((1.0, 0.0), (0.0, 1.0)))

    def construct(self):
        panels = VGroup()
        for k, (first, second) in enumerate(self.PAIRS):
            middle = point((k - 0.5) * 3.6, 0.2)
            drawn = VGroup()
            if k:
                drawn.add(Circle(radius=1.35).set_stroke(INK, width=GUIDE, opacity=0.45))
            span = 1.35 if k else 1.0
            ends = (point(*[c * span for c in first]), point(*[c * span for c in second]))
            drawn.add(
                right_angle(point(0, 0), *ends, 0.2),
                arrow(point(0, 0), ends[0], color=SERIES[1], width=STROKE),
                arrow(point(0, 0), ends[1], color=SERIES[2], width=STROKE),
            )
            panels.add(drawn.shift(middle),
                       text("orthogonal" if not k else "orthonormal", 22, INK if not k else ACCENT)
                       .move_to(middle + point(0, -1.85)))
        self.add(fit(panels, self))


class StandardUnitVectors(Figure):
    """The three axes as vectors, and any vector as a walk along them.

    Each $\\mathbf{e}_i$ is one step along one axis, so a vector's components
    are exactly how far to go along each before arriving.
    """

    file = "vector-standard-unit-vectors"
    size = (460, 400)
    frame_h = 4.8

    TARGET = (2.0, 2.6, 2.0)

    def construct(self):
        base = iso(0, 0, 0)
        a, b, c = self.TARGET
        axes = VGroup(
            *(
                arrow(base, iso(*spot), color=INK, width=STROKE_THIN)
                for spot in ((3.2, 0, 0), (0, 3.6, 0), (0, 0, 3.2))
            )
        )
        units = VGroup(
            *(
                arrow(base, iso(*spot), color=colour, width=STROKE)
                for spot, colour in (((1, 0, 0), SERIES[2]), ((0, 1, 0), SERIES[1]), ((0, 0, 1), SERIES[3]))
            )
        )
        # Accent rather than ink: the first leg lies exactly along the first
        # axis, and in grey it would vanish into it and leave the walk looking
        # as though it began in mid-air.
        walk = VGroup(
            guide(base, iso(a, 0, 0), color=ACCENT, opacity=0.7),
            guide(iso(a, 0, 0), iso(a, b, 0), color=ACCENT, opacity=0.7),
            guide(iso(a, b, 0), iso(a, b, c), color=ACCENT, opacity=0.7),
            arrow(base, iso(a, b, c), color=ACCENT, width=STROKE),
        )
        self.add(
            fit(
                VGroup(
                    axes,
                    walk,
                    units,
                    math(r"\mathbf{e}_1", 22, SERIES[2]).next_to(iso(1, 0, 0), DOWN + LEFT, buff=0.1),
                    math(r"\mathbf{e}_2", 22, SERIES[1]).next_to(iso(0, 1, 0), DOWN, buff=0.14),
                    math(r"\mathbf{e}_3", 22, SERIES[3]).next_to(iso(0, 0, 1), LEFT, buff=0.14),
                    math(r"\mathbf{x}", 24, ACCENT).next_to(iso(a, b, c), UP + RIGHT, buff=0.08),
                ),
                self,
            )
        )


class CrossProduct(Figure):
    """The other product: a vector rather than a number, and only in space.

    It leaves the plane the two inputs span, at right angles to both, and its
    length is the area of the parallelogram they close, which is why it carries
    a $\\sin\\theta$ where the dot product carries a cosine.
    """

    file = "cross-product"
    size = (460, 380)
    frame_h = 4.6

    X, Y = (2.6, 0.6, 0.0), (0.4, 2.6, 0.0)

    def construct(self):
        base = iso(0, 0, 0)
        tip_x, tip_y = iso(*self.X), iso(*self.Y)
        corner = iso(*(a + b for a, b in zip(self.X, self.Y, strict=True)))

        patch = Polygon(base, tip_x, corner, tip_y)
        self.add(
            fit(
                VGroup(
                    shade(patch, 0.18),
                    guide(tip_x, corner, opacity=0.6),
                    guide(tip_y, corner, opacity=0.6),
                    arrow(base, tip_x, color=SERIES[1], width=STROKE),
                    arrow(base, tip_y, color=SERIES[2], width=STROKE),
                    arrow(base, iso(0, 0, 2.8), color=ACCENT, width=STROKE),
                    right_angle(base, tip_x, iso(0, 0, 2.8), 0.22),
                    math(r"\mathbf{x}", 22, SERIES[1]).next_to(tip_x, DOWN + RIGHT, buff=0.1),
                    math(r"\mathbf{y}", 22, SERIES[2]).next_to(tip_y, RIGHT, buff=0.1),
                    math(r"\mathbf{x} \times \mathbf{y}", 22, ACCENT).next_to(iso(0, 0, 2.8), UP, buff=0.1),
                    text("area", 20).move_to((base + corner) / 2),
                ),
                self,
            )
        )
