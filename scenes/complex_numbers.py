"""Figures for the vault's `complex-numbers` page.

Every figure here is drawn on one plane with one scale, so the same number can
be recognised from figure to figure: z = 1 + sqrt(3) i appears in Cartesian
form, then in polar form, and it is the same arrow both times.

The plane is manim's ComplexPlane, restyled in `shapes.complex_plane`, so a
position always comes straight from the number via `n2p`. It always draws both
axes at one scale: angles are the subject of half these figures, and a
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
    Circle,
    Dot,
    Line,
    ValueTracker,
    VGroup,
    always_redraw,
)

from figure import Animated, Figure, fit, point
from shapes import arrow, complex_plane, curved_arrow, guide
from theme import ACCENT, DOT_R, GUIDE, INK, SERIES, STROKE, STROKE_MID, STROKE_THIN, math

#: The number carried across the Cartesian and polar figures: modulus 2, angle
#: 60 degrees, which is the page's own worked example.
SAMPLE = (1.0, np.sqrt(3.0))


def phasor(plane, value: complex, colour: str = ACCENT, width: float = STROKE):
    """The arrow from the origin to a number."""
    return arrow(plane.n2p(0), plane.n2p(value), color=colour, width=width)


def angle_arc(plane, value: complex, radius: float = 0.55, colour: str = INK) -> Arc:
    """The arc from the positive real axis round to a number."""
    arc = Arc(radius=radius, start_angle=0, angle=np.angle(value), arc_center=plane.n2p(0))
    return arc.set_stroke(colour, width=STROKE_THIN, opacity=0.85)


def dashed_to_axes(plane, value: complex) -> VGroup:
    """The two guides dropping a point onto its coordinates."""
    spot = plane.n2p(value)
    return VGroup(
        guide(spot, plane.n2p(value.real), color=ACCENT, opacity=0.55),
        guide(spot, plane.n2p(value.imag * 1j), color=ACCENT, opacity=0.55),
    )


class GaussianPlane(Figure):
    """A complex number as a point of the plane, read off its two components."""

    file = "gaussian-plane"
    size = (420, 400)
    frame_h = 5.6

    def construct(self):
        board = complex_plane()
        z = complex(*SAMPLE)

        self.add(
            fit(
                VGroup(
                    board,
                    dashed_to_axes(board, z),
                    phasor(board, z),
                    math("z = a + bi", 26, ACCENT).next_to(board.n2p(z), UP + RIGHT, buff=0.1),
                    math("a", 24, ACCENT).next_to(board.n2p(z.real), DOWN, buff=0.16),
                    math("b", 24, ACCENT).next_to(board.n2p(z.imag * 1j), LEFT, buff=0.16),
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
        board = complex_plane()
        z = complex(*SAMPLE)
        drawn = phasor(board, z)

        self.add(
            fit(
                VGroup(
                    board,
                    angle_arc(board, z, colour=ACCENT),
                    drawn,
                    math("r", 26, ACCENT).next_to(drawn.get_center(), UP + LEFT, buff=0.12),
                    # Outside the arc rather than on it, on the angle's bisector.
                    math(r"\varphi", 26, ACCENT).move_to(board.n2p(0.91 + 0.52j)),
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
        board = complex_plane()
        z = complex(2.0, 1.4)

        # The real axis is the mirror, so this guide only has to cross it. A
        # guide for the half turn would lie under its own two arrows.
        mirror = guide(board.n2p(z), board.n2p(z.conjugate()), opacity=0.45)

        self.add(
            fit(
                VGroup(
                    board,
                    mirror,
                    phasor(board, z, INK, STROKE_MID),
                    phasor(board, z.conjugate(), ACCENT),
                    phasor(board, -z, SERIES[1]),
                    math("z", 26).next_to(board.n2p(z), UP + RIGHT, buff=0.1),
                    math(r"\bar{z}", 26, ACCENT).next_to(board.n2p(z.conjugate()), DOWN + RIGHT, buff=0.1),
                    math("-z", 26, SERIES[1]).next_to(board.n2p(-z), DOWN + LEFT, buff=0.1),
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
        board = complex_plane()
        # A wide angle between the two numbers is what opens the parallelogram
        # enough for the difference and its label to sit inside it.
        first, second = complex(2.6, 0.6), complex(-0.4, 2.2)
        total = first + second

        sides = VGroup(
            guide(board.n2p(first), board.n2p(total)),
            guide(board.n2p(second), board.n2p(total)),
        )

        # A little buff at each end keeps this arrowhead off the one belonging
        # to the number it reaches.
        gap = arrow(board.n2p(second), board.n2p(first), color=SERIES[1], width=STROKE, buff=0.1)

        # A parallelogram's diagonals bisect each other, so the difference
        # always crosses the sum halfway along. Its label goes past that point,
        # into the pocket between the difference and z_1.
        along = second + (first - second) * 0.55

        self.add(
            fit(
                VGroup(
                    board,
                    sides,
                    phasor(board, first, INK, STROKE_MID),
                    phasor(board, second, INK, STROKE_MID),
                    gap,
                    phasor(board, total),
                    math("z_1", 24).next_to(board.n2p(first), UP + RIGHT, buff=0.1),
                    math("z_2", 24).next_to(board.n2p(second), UP + LEFT, buff=0.1),
                    math("z_1 + z_2", 26, ACCENT).next_to(board.n2p(total), UP + RIGHT, buff=0.1),
                    math("z_1 - z_2", 24, SERIES[1]).next_to(board.n2p(along), DOWN, buff=0.24),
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
    board = complex_plane((-0.6, 2.0), (-0.6, 2.6), unit=1.3)
    arcs = VGroup(
        angle_arc(board, first, 0.5),
        angle_arc(board, second, 0.72),
        angle_arc(board, result, 0.94, ACCENT),
    )

    def beyond(value: complex, reach: float) -> np.ndarray:
        return board.n2p(value / abs(value) * (abs(value) + reach))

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
            phasor(board, first, INK, STROKE_MID),
            phasor(board, second, INK, STROKE_MID),
            phasor(board, result),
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
            marks.add(Dot(here, radius=DOT_R, color=ACCENT))
            marks.add(math(tag, 28, ACCENT).move_to(here * 1.32))

            trim = 0.16 / radius  # the same gap at each end, as an angle
            start = radius * np.exp(1j * (k * TAU / 4 + trim))
            end = radius * np.exp(1j * ((k + 1) * TAU / 4 - trim))
            turn = curved_arrow(
                point(start.real, start.imag), point(end.real, end.imag), angle=TAU / 4 - 2 * trim, opacity=0.8
            )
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

        ring = Circle(radius=radius).set_stroke(INK, width=GUIDE, opacity=0.45)
        corners = [spoke(start + k * TAU / self.ROOTS, radius) for k in range(self.ROOTS)]

        polygon = VGroup(
            *(Line(corners[k], corners[(k + 1) % self.ROOTS]) for k in range(self.ROOTS))
        ).set_stroke(ACCENT, width=GUIDE, opacity=0.4)
        marks = VGroup(*(Dot(spot, radius=DOT_R, color=ACCENT) for spot in corners))
        names = VGroup(*(math(f"z_{k}", 24, ACCENT).move_to(corners[k] * 1.28) for k in range(self.ROOTS)))

        # The first root's argument is measured from the positive real axis, so
        # that axis has to be on the page for the angle to mean anything.
        axis = Line(point(0, 0), spoke(0, radius * 1.2)).set_stroke(INK, width=GUIDE, opacity=0.45)
        guides = VGroup(Line(point(0, 0), corners[0]), Line(point(0, 0), corners[1]))
        guides.set_stroke(INK, width=GUIDE, opacity=0.4)

        first = Arc(radius=0.7, start_angle=0, angle=start).set_stroke(INK, width=STROKE_THIN)
        spacing = Arc(radius=1.0, start_angle=start, angle=TAU / self.ROOTS).set_stroke(ACCENT, width=STROKE_THIN)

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
        board = complex_plane((-1.8, 1.8), unit=1.06)
        ring = Circle(radius=np.linalg.norm(board.n2p(1) - board.n2p(0)))
        ring.move_to(board.n2p(0)).set_stroke(INK, width=GUIDE, opacity=0.45)

        turned = ValueTracker(0.0)

        def at() -> complex:
            return np.exp(1j * turned.get_value())

        # No LaTeX inside an updater: a MathTex rebuilt every frame would run
        # LaTeX every frame. The label is built once and only moved.
        dot = always_redraw(lambda: Dot(board.n2p(at()), radius=DOT_R, color=ACCENT))
        drawn = always_redraw(lambda: phasor(board, at()))
        arc = always_redraw(
            lambda: Arc(
                radius=0.45, start_angle=0, angle=max(turned.get_value(), 1e-3), arc_center=board.n2p(0)
            ).set_stroke(ACCENT, width=STROKE_THIN)
        )
        guides = always_redraw(lambda: dashed_to_axes(board, at()))
        trace = always_redraw(
            lambda: Arc(
                radius=ring.width / 2,
                start_angle=0,
                angle=max(turned.get_value(), 1e-3),
                arc_center=board.n2p(0),
            ).set_stroke(ACCENT, width=STROKE)
        )

        tag = math(r"e^{i\varphi}", 26, ACCENT)
        tag.add_updater(lambda m: m.move_to(board.n2p(at() * 1.42)))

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
            lambda m: m.next_to(board.n2p(at().real), DOWN if at().imag >= 0 else UP, buff=0.14).set_opacity(
                fade(at().real)
            )
        )
        sine = math(r"\sin\varphi", 22, ACCENT)
        sine.add_updater(
            lambda m: m.next_to(
                board.n2p(at().imag * 1j), LEFT if at().real >= 0 else RIGHT, buff=0.14
            ).set_opacity(fade(at().imag))
        )

        self.add(board, ring, arc, guides, trace, drawn, dot, tag, cosine, sine)
        self.wait(0.3)
        self.play(turned.animate.set_value(TAU), run_time=3.2, rate_func=lambda t: t)
        self.wait(0.3)
