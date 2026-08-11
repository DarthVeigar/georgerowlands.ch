"""Figures for the vault's `complex-numbers` page.

Every figure here is drawn on one plane with one scale, so the same number can
be recognised from figure to figure: z = 1 + sqrt(3) i appears in Cartesian
form, then in polar form, and it is the same arrow both times.

The plane always draws both axes at one scale, so a right angle on the page is
a right angle in the data. Angles are the subject of half these figures, and a
stretched axis would quietly misdraw all of them.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    TAU,
    UP,
    Arc,
    Arrow,
    Circle,
    DashedLine,
    Dot,
    Line,
    ValueTracker,
    VGroup,
    always_redraw,
)

from figure import Animated, Figure, fit, point
from shapes import plot_axes
from theme import ACCENT, INK, SERIES, math

#: The number carried across the Cartesian and polar figures: modulus 2, angle
#: 60 degrees, which is the page's own worked example.
SAMPLE = (1.0, np.sqrt(3.0))


Span = tuple[float, float]


def plane(across: Span = (-3.0, 3.0), up: Span | None = None, unit: float = 0.73) -> VGroup:
    """The complex plane, with Re and Im named.

    One `unit` fixes the screen length of 1 on both axes, so the scale stays
    uniform however far each axis runs and an angle on the page is the angle in
    the data. Half these figures are about angles, and a stretched axis would
    misdraw every one of them. Giving the axes different spans is then just
    cropping: it trims a stretch of axis nothing is drawn on.
    """
    up = up or across
    axes = plot_axes(
        [*across, 1],
        [*up, 1],
        length=(across[1] - across[0]) * unit,
        height=(up[1] - up[0]) * unit,
    )
    labels = VGroup(
        math(r"\mathrm{Re}", 24).next_to(axes.x_axis.get_end(), DOWN + RIGHT, buff=0.08),
        math(r"\mathrm{Im}", 24).next_to(axes.y_axis.get_end(), UP + LEFT, buff=0.08),
    )
    return VGroup(axes, labels)


def phasor(axes, value: complex, colour: str = ACCENT, width: float = 3.0) -> Arrow:
    """The arrow from the origin to a number."""
    arrow = Arrow(axes.c2p(0, 0), axes.c2p(value.real, value.imag), buff=0, tip_length=0.2)
    return arrow.set_color(colour).set_stroke(width=width)


def angle_arc(axes, value: complex, radius: float = 0.55, colour: str = INK) -> Arc:
    """The arc from the positive real axis round to a number."""
    arc = Arc(radius=radius, start_angle=0, angle=np.angle(value), arc_center=axes.c2p(0, 0))
    return arc.set_stroke(colour, width=2.0, opacity=0.85)


def dashed_to_axes(axes, value: complex) -> VGroup:
    """The two guides dropping a point onto its coordinates."""
    spot = axes.c2p(value.real, value.imag)
    guides = VGroup(
        DashedLine(spot, axes.c2p(value.real, 0)),
        DashedLine(spot, axes.c2p(0, value.imag)),
    )
    return guides.set_stroke(ACCENT, width=1.6, opacity=0.55)


class GaussianPlane(Figure):
    """A complex number as a point of the plane, read off its two components."""

    file = "gaussian-plane"
    size = (420, 400)
    frame_h = 5.6

    def construct(self):
        board = plane()
        axes = board[0]
        z = complex(*SAMPLE)
        spot = axes.c2p(z.real, z.imag)

        self.add(
            fit(
                VGroup(
                    board,
                    dashed_to_axes(axes, z),
                    phasor(axes, z),
                    math("z = a + bi", 26, ACCENT).next_to(spot, UP + RIGHT, buff=0.1),
                    math("a", 24, ACCENT).next_to(axes.c2p(z.real, 0), DOWN, buff=0.16),
                    math("b", 24, ACCENT).next_to(axes.c2p(0, z.imag), LEFT, buff=0.16),
                ),
                self,
            )
        )


class PolarForm(Figure):
    """The same number by length and angle rather than by two components."""

    file = "polar-coordinates"
    size = (420, 400)
    frame_h = 5.6

    def construct(self):
        board = plane()
        axes = board[0]
        z = complex(*SAMPLE)
        arrow = phasor(axes, z)

        self.add(
            fit(
                VGroup(
                    board,
                    angle_arc(axes, z, colour=ACCENT),
                    arrow,
                    math("r", 26, ACCENT).next_to(arrow.get_center(), UP + LEFT, buff=0.12),
                    # Outside the arc rather than on it, on the angle's bisector.
                    math(r"\varphi", 26, ACCENT).move_to(axes.c2p(0.91, 0.52)),
                ),
                self,
            )
        )


class ConjugateAndNegation(Figure):
    """Conjugation mirrors in the real axis, negation turns through a half turn.

    Two different operations on one number, so they take two different colours:
    the number itself is ink, its conjugate accent, its negation blue.
    """

    file = "conjugate-and-negation"
    size = (440, 400)
    frame_h = 5.6

    def construct(self):
        board = plane()
        axes = board[0]
        z = complex(2.0, 1.4)

        # The real axis is the mirror, so this guide only has to cross it. A
        # guide for the half turn would lie under its own two arrows.
        mirror = DashedLine(axes.c2p(z.real, z.imag), axes.c2p(z.real, -z.imag))
        mirror.set_stroke(INK, width=1.4, opacity=0.45)

        self.add(
            fit(
                VGroup(
                    board,
                    mirror,
                    phasor(axes, z, INK, 2.6),
                    phasor(axes, z.conjugate(), ACCENT),
                    phasor(axes, -z, SERIES[1]),
                    math("z", 26).next_to(axes.c2p(z.real, z.imag), UP + RIGHT, buff=0.1),
                    math(r"\bar{z}", 26, ACCENT).next_to(axes.c2p(z.real, -z.imag), DOWN + RIGHT, buff=0.1),
                    math("-z", 26, SERIES[1]).next_to(axes.c2p(-z.real, -z.imag), DOWN + LEFT, buff=0.1),
                ),
                self,
            )
        )


class AdditionAndSubtraction(Figure):
    """The two operations that behave like arrows in the plane.

    The sum closes the parallelogram from the origin. The difference is the
    other diagonal: the arrow reaching from one tip to the other, which is why
    subtracting measures the gap between two numbers.
    """

    file = "addition-and-subtraction"
    size = (440, 400)
    frame_h = 5.6

    def construct(self):
        board = plane()
        axes = board[0]
        # A wide angle between the two numbers is what opens the parallelogram
        # enough for the difference and its label to sit inside it.
        first, second = complex(2.6, 0.6), complex(-0.4, 2.2)
        total = first + second

        def spot(value: complex) -> np.ndarray:
            return axes.c2p(value.real, value.imag)

        sides = VGroup(DashedLine(spot(first), spot(total)), DashedLine(spot(second), spot(total)))
        sides.set_stroke(INK, width=1.5, opacity=0.5)

        # A little buff at each end keeps this arrowhead off the one belonging
        # to the number it reaches.
        gap = Arrow(spot(second), spot(first), buff=0.1, tip_length=0.18)
        gap.set_color(SERIES[1]).set_stroke(width=2.4)

        # A parallelogram's diagonals bisect each other, so the difference
        # always crosses the sum halfway along. Its label goes past that point,
        # into the pocket between the difference and z_1.
        along = second + (first - second) * 0.55

        self.add(
            fit(
                VGroup(
                    board,
                    sides,
                    phasor(axes, first, INK, 2.4),
                    phasor(axes, second, INK, 2.4),
                    gap,
                    phasor(axes, total),
                    math("z_1", 24).next_to(spot(first), UP + RIGHT, buff=0.1),
                    math("z_2", 24).next_to(spot(second), UP + LEFT, buff=0.1),
                    math("z_1 + z_2", 26, ACCENT).next_to(spot(total), UP + RIGHT, buff=0.1),
                    math("z_1 - z_2", 24, SERIES[1]).next_to(spot(along), DOWN, buff=0.24),
                ),
                self,
            )
        )


def turn_figure(figure: Figure, first: complex, second: complex, result: complex, label: str) -> VGroup:
    """Two numbers and the number their product or quotient lands on.

    The three arcs are what the figure is for: the result's angle is the sum or
    the difference of the other two, and the arcs are drawn at three radii so
    all of them stay readable.
    """
    # Both figures live in the first quadrant, so the plane keeps only a stub of
    # each negative axis and gives the rest of its length to the arrows.
    board = plane((-0.6, 2.0), (-0.6, 2.6), unit=1.3)
    axes = board[0]
    arcs = VGroup(
        angle_arc(axes, first, 0.5),
        angle_arc(axes, second, 0.72),
        angle_arc(axes, result, 0.94, ACCENT),
    )

    def beyond(value: complex, reach: float) -> np.ndarray:
        out = value / abs(value) * (abs(value) + reach)
        return axes.c2p(out.real, out.imag)

    labels = VGroup(
        *(
            math(tag, 24, ACCENT if tag == label else INK).move_to(beyond(value, 0.42))
            for tag, value in (("z_1", first), ("z_2", second), (label, result))
        )
    )
    return fit(
        VGroup(
            board,
            arcs,
            phasor(axes, first, INK, 2.4),
            phasor(axes, second, INK, 2.4),
            phasor(axes, result),
            labels,
        ),
        figure,
    )


class Multiplication(Figure):
    """Multiplying multiplies the lengths and adds the angles."""

    file = "multiplication"
    size = (440, 400)
    frame_h = 5.4

    def construct(self):
        first = 1.5 * np.exp(1j * np.radians(22))
        second = 1.3 * np.exp(1j * np.radians(40))
        self.add(turn_figure(self, first, second, first * second, "z_1 z_2"))


class Division(Figure):
    """Dividing divides the lengths and subtracts the angles."""

    file = "division"
    size = (440, 400)
    frame_h = 5.4

    def construct(self):
        first = 2.1 * np.exp(1j * np.radians(72))
        second = 1.15 * np.exp(1j * np.radians(27))
        self.add(turn_figure(self, first, second, first / second, r"z_1 / z_2"))


class PowersOfI(Figure):
    """Multiplying by i is a quarter turn, so the powers of i close after four."""

    file = "powers-of-i"
    size = (400, 400)
    frame_h = 4.6

    def construct(self):
        radius = 1.35
        spots = [radius * np.exp(1j * k * TAU / 4) for k in range(4)]
        names = ["1", "i", "-1", "-i"]

        # The four quarter turns draw the circle themselves, so there is no ring
        # underneath them to double every stroke.
        marks, steps = VGroup(), VGroup()
        for k, (value, tag) in enumerate(zip(spots, names, strict=True)):
            here = point(value.real, value.imag)
            marks.add(Dot(here, radius=0.09, color=ACCENT))
            marks.add(math(tag, 28, ACCENT).move_to(here * 1.32))

            # Stroke first: a tip added beforehand keeps its own default colour
            # and comes out as an empty outline.
            turn = Arc(radius=radius, start_angle=k * TAU / 4 + 0.16, angle=TAU / 4 - 0.32)
            turn.set_stroke(INK, width=2.0, opacity=0.8)
            turn.add_tip(tip_length=0.16)
            steps.add(turn)

        self.add(fit(VGroup(steps, marks, math(r"\times\, i", 24).move_to(point(0, 0))), self))


class NthRoots(Figure):
    """The n-th roots sit at the corners of a regular n-gon.

    They share one modulus, so they lie on a circle, and successive roots differ
    by 2*pi/n in argument, so they are evenly spaced around it.
    """

    file = "nth-roots"
    size = (420, 420)
    frame_h = 5.0
    ROOTS = 5

    def construct(self):
        radius, start = 1.5, np.radians(100) / self.ROOTS

        def spoke(angle: float, length: float) -> np.ndarray:
            return point(length * np.cos(angle), length * np.sin(angle))

        ring = Circle(radius=radius).set_stroke(INK, width=1.6, opacity=0.45)
        corners = [spoke(start + k * TAU / self.ROOTS, radius) for k in range(self.ROOTS)]

        polygon = VGroup(
            *(Line(corners[k], corners[(k + 1) % self.ROOTS]) for k in range(self.ROOTS))
        ).set_stroke(ACCENT, width=1.8, opacity=0.4)
        marks = VGroup(*(Dot(spot, radius=0.09, color=ACCENT) for spot in corners))
        names = VGroup(*(math(f"z_{k}", 24, ACCENT).move_to(corners[k] * 1.28) for k in range(self.ROOTS)))

        # The first root's argument is measured from the positive real axis, so
        # that axis has to be on the page for the angle to mean anything.
        axis = Line(point(0, 0), spoke(0, radius * 1.2)).set_stroke(INK, width=1.4, opacity=0.45)
        guides = VGroup(Line(point(0, 0), corners[0]), Line(point(0, 0), corners[1]))
        guides.set_stroke(INK, width=1.4, opacity=0.4)

        first = Arc(radius=0.7, start_angle=0, angle=start).set_stroke(INK, width=2.0)
        spacing = Arc(radius=1.0, start_angle=start, angle=TAU / self.ROOTS).set_stroke(ACCENT, width=2.0)

        # Both angle labels ride their own arc's bisector, clear of the spokes
        # bounding them.
        self.add(
            fit(
                VGroup(
                    ring,
                    polygon,
                    axis,
                    guides,
                    first,
                    spacing,
                    marks,
                    names,
                    math(r"\tfrac{\varphi}{n}", 22).move_to(spoke(start / 2, 1.05)),
                    math(r"\tfrac{2\pi}{n}", 22, ACCENT).move_to(spoke(start + PI / self.ROOTS, 0.7)),
                ),
                self,
            )
        )


class EulerCircle(Animated):
    """e to the i phi walking the unit circle.

    The moving point is what Euler's formula says: its real part is cos(phi),
    its imaginary part is sin(phi), and the angle it has turned through is the
    exponent. The two guides are those coordinates being read off.
    """

    file = "euler-circle"
    size = (420, 420)
    frame_h = 5.2
    fps = 12
    hold_ms = 900

    def construct(self):
        board = plane((-1.8, 1.8), unit=1.06)
        axes = board[0]
        ring = Circle(radius=abs(axes.c2p(1, 0)[0] - axes.c2p(0, 0)[0]))
        ring.move_to(axes.c2p(0, 0)).set_stroke(INK, width=1.6, opacity=0.45)

        turned = ValueTracker(0.0)

        def at() -> complex:
            return np.exp(1j * turned.get_value())

        # No LaTeX inside an updater: a MathTex rebuilt every frame would run
        # LaTeX every frame. The label is built once and only moved.
        dot = always_redraw(lambda: Dot(axes.c2p(at().real, at().imag), radius=0.08, color=ACCENT))
        arrow = always_redraw(lambda: phasor(axes, at()))
        arc = always_redraw(
            lambda: Arc(
                radius=0.45, start_angle=0, angle=max(turned.get_value(), 1e-3), arc_center=axes.c2p(0, 0)
            ).set_stroke(ACCENT, width=2.0)
        )
        guides = always_redraw(lambda: dashed_to_axes(axes, at()))
        trace = always_redraw(
            lambda: Arc(
                radius=ring.width / 2,
                start_angle=0,
                angle=max(turned.get_value(), 1e-3),
                arc_center=axes.c2p(0, 0),
            ).set_stroke(ACCENT, width=3.0)
        )

        tag = math(r"e^{i\varphi}", 26, ACCENT)
        tag.add_updater(lambda m: m.move_to(axes.c2p(at().real * 1.42, at().imag * 1.42)))

        def fade(coordinate: float) -> float:
            """How visible a coordinate's label is, given how much of it is left.

            A label naming a coordinate that has shrunk to nothing sits on the
            origin with no distance to point at, so it fades out before it gets
            there rather than crossing the middle of the figure.
            """
            return float(min(abs(coordinate) / 0.4, 1.0))

        # Each label sits on the far side of its axis from the point, so it
        # never ends up lying on the guide it belongs to.
        cosine = math(r"\cos\varphi", 22, ACCENT)
        cosine.add_updater(
            lambda m: m.next_to(axes.c2p(at().real, 0), DOWN if at().imag >= 0 else UP, buff=0.14).set_opacity(
                fade(at().real)
            )
        )
        sine = math(r"\sin\varphi", 22, ACCENT)
        sine.add_updater(
            lambda m: m.next_to(
                axes.c2p(0, at().imag), LEFT if at().real >= 0 else RIGHT, buff=0.14
            ).set_opacity(fade(at().imag))
        )

        self.add(board, ring, arc, guides, trace, arrow, dot, tag, cosine, sine)
        self.wait(0.3)
        self.play(turned.animate.set_value(TAU), run_time=3.2, rate_func=lambda t: t)
        self.wait(0.3)
