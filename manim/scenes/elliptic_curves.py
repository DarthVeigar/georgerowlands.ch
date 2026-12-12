"""Figures for the vault's `elliptic-curve-cryptography` page.

Both curve figures are computed. The real curve is y^2 = x^3 - 2x + 2, traced
from its equation, with G = (-1, sqrt 3) and every chord, tangent and third
intersection worked out from the addition formulas. The finite curve is
y^2 = x^3 + 3x + 2 over the integers mod 97, the curve of the page's notebook,
and its points are found by trying every (x, y).

The two generator diagrams share one layout, so Dual EC reads as the generic
generator with its two one-way functions replaced by multiplying points.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Create, Dot, FadeIn, Line, VGroup, VMobject

from figure import Animated, Figure, fit, point
from shapes import arrow, box, curved_arrow, flow, guide, plot_axes
from theme import ACCENT, DOT_R, DOT_SMALL, INK, STROKE, STROKE_MID, math, text

# --- the curve over the reals ----------------------------------------------------

A_REAL, B_REAL = -2.0, 2.0
X_END = 2.45


def cubic(x: float) -> float:
    return x**3 + A_REAL * x + B_REAL


def add_real(p1, p2):
    """Chord-and-tangent addition, returning the sum, the third intersection
    before reflecting, and the slope of the line through the two points."""
    (x1, y1), (x2, y2) = p1, p2
    slope = (3 * x1 * x1 + A_REAL) / (2 * y1) if np.allclose(p1, p2) else (y2 - y1) / (x2 - x1)
    x3 = slope**2 - x1 - x2
    third = (x3, y1 + slope * (x3 - x1))
    return (x3, -third[1]), third, slope


def real_curve(axes) -> VMobject:
    """The curve traced from its equation. Samples bunch up near the root,
    where the curve turns vertical, so the join of the two halves stays smooth."""
    root = min(r.real for r in np.roots([1, 0, A_REAL, B_REAL]) if abs(r.imag) < 1e-9)
    xs = root + (X_END - root) * np.linspace(0, 1, 240) ** 2
    ys = np.sqrt(np.clip([cubic(x) for x in xs], 0, None))
    lower = [axes.c2p(x, -y) for x, y in zip(xs[::-1], ys[::-1], strict=True)]
    upper = [axes.c2p(x, y) for x, y in zip(xs[1:], ys[1:], strict=True)]
    return VMobject().set_points_smoothly(lower + upper).set_stroke(INK, width=STROKE)


def line_through(axes, anchor, slope: float, x_from: float, x_to: float) -> Line:
    """The straight line with this slope through `anchor`, clipped to [x_from, x_to]."""
    x0, y0 = anchor
    return Line(axes.c2p(x_from, y0 + slope * (x_from - x0)), axes.c2p(x_to, y0 + slope * (x_to - x0)))


class PointAddition(Animated):
    """G, then 2G by the tangent at G, then 3G by the chord through G and 2G.

    Each line meets the curve in exactly one more point, and the sum is that
    point reflected in the x-axis.
    """

    file = "point-addition"
    size = (460, 470)
    frame_h = 6.4
    fps = 12
    hold_ms = 2000

    def construct(self):
        axes = plot_axes([-2.4, 2.8, 1], [-3.7, 3.7, 1], length=5.2 * 5.2 / 7.4, height=5.2)
        axes.move_to(point(0, -0.1))
        curve = real_curve(axes)
        equation = math(r"y^2 = x^3 - 2x + 2", 26).move_to(point(-1.45, 2.85))
        self.add(axes, curve, equation)

        g = (-1.0, np.sqrt(3.0))
        g2, third1, slope1 = add_real(g, g)
        g3, third2, slope2 = add_real(g, g2)

        def marker(spot, label: str, side, colour=ACCENT):
            dot = Dot(axes.c2p(*spot), radius=DOT_R, color=colour)
            return VGroup(dot, math(label, 28, colour).next_to(dot, side, buff=0.1))

        g_mark = marker(g, "G", UP)
        self.play(FadeIn(g_mark), run_time=0.6)

        tangent = line_through(axes, g, slope1, -2.3, 2.55).set_stroke(INK, width=STROKE_MID)
        hit1 = Dot(axes.c2p(*third1), radius=DOT_SMALL, color=INK)
        self.play(Create(tangent), run_time=0.9)
        self.play(FadeIn(hit1), run_time=0.3)
        drop1 = guide(axes.c2p(*third1), axes.c2p(*g2), opacity=0.7)
        g2_mark = marker(g2, "2G", RIGHT)
        self.play(Create(drop1), run_time=0.6)
        self.play(FadeIn(g2_mark), run_time=0.4)
        self.wait(0.4)

        self.play(tangent.animate.set_stroke(opacity=0.3), drop1.animate.set_stroke(opacity=0.3),
                  hit1.animate.set_opacity(0.4), run_time=0.4)
        chord = line_through(axes, g, slope2, -1.75, 2.45).set_stroke(INK, width=STROKE_MID)
        hit2 = Dot(axes.c2p(*third2), radius=DOT_SMALL, color=INK)
        self.play(Create(chord), run_time=0.9)
        self.play(FadeIn(hit2), run_time=0.3)
        drop2 = guide(axes.c2p(*third2), axes.c2p(*g3), opacity=0.7)
        g3_mark = marker(g3, "3G", RIGHT)
        self.play(Create(drop2), run_time=0.5)
        self.play(FadeIn(g3_mark), run_time=0.4)
        self.wait(0.3)


# --- the curve over a finite field -------------------------------------------------

P_MOD, A_MOD, B_MOD = 97, 3, 2


def add_mod(p1, p2):
    """The same addition formulas, with every division a modular inverse."""
    if p1 is None:
        return p2
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2 and (y1 + y2) % P_MOD == 0:
        return None
    if p1 == p2:
        slope = (3 * x1 * x1 + A_MOD) * pow(2 * y1, -1, P_MOD)
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, P_MOD)
    x3 = (slope * slope - x1 - x2) % P_MOD
    return (x3, (slope * (x1 - x3) - y1) % P_MOD)


class CurveModP(Figure):
    """Every point of y^2 = x^3 + 3x + 2 mod 97, with the first multiples of
    G = (0, 14) joined in order. The mirror symmetry survives, about the line
    y = 97/2, but the multiples jump about with no visible pattern."""

    file = "curve-mod-p"
    size = (460, 470)
    frame_h = 6.2

    STEPS = 6

    def construct(self):
        axes = plot_axes([0, 100, 10], [0, 100, 10], length=5.0)
        points = [(x, y) for x in range(P_MOD) for y in range(P_MOD)
                  if (y * y - (x**3 + A_MOD * x + B_MOD)) % P_MOD == 0]
        cloud = VGroup(*(Dot(axes.c2p(x, y), radius=DOT_SMALL * 0.8, color=INK) for x, y in points))

        mirror = guide(axes.c2p(0, P_MOD / 2), axes.c2p(99, P_MOD / 2), opacity=0.45)
        names = VGroup(
            math("x", 26).next_to(axes.x_axis.get_end(), DOWN, buff=0.12),
            math("y", 26).next_to(axes.y_axis.get_end(), LEFT, buff=0.12),
            math("0", 22).next_to(axes.c2p(0, 0), DOWN + LEFT, buff=0.08),
        )

        multiples, current = [], (0, 14)
        for _ in range(self.STEPS):
            multiples.append(current)
            current = add_mod(current, (0, 14))

        hops = VGroup(*(arrow(axes.c2p(*a), axes.c2p(*b), color=ACCENT, width=STROKE_MID * 0.8, buff=0.16)
                        for a, b in zip(multiples, multiples[1:], strict=False)))
        # Each label sits on the side its arrows leave free.
        sides = (DOWN + RIGHT, RIGHT, UP, DOWN, UP + LEFT, RIGHT)
        marks = VGroup()
        for k, (spot, side) in enumerate(zip(multiples, sides, strict=True), start=1):
            dot = Dot(axes.c2p(*spot), radius=DOT_R, color=ACCENT)
            label = "G" if k == 1 else f"{k}G"
            marks.add(dot, math(label, 24, ACCENT).next_to(dot, side, buff=0.06))

        self.add(fit(VGroup(axes, mirror, cloud, hops, marks, names), self))


# --- random number generators ------------------------------------------------------


def step(source, target, label: str, colour: str = INK, side=UP) -> VGroup:
    """An arrow between two boxes with the operation it performs written beside it."""
    drawn = flow(source, target, color=colour)
    return VGroup(drawn, math(label, 24, colour).next_to(drawn, side, buff=0.08))


class GeneratorLoop(Figure):
    """A cryptographic random number generator: a secret state, one one-way
    function producing output from it, another producing the next state, and
    real entropy seeding the state whenever some is available."""

    file = "generator-loop"
    size = (620, 290)
    frame_h = 4.4

    def construct(self):
        state = box(math("s_t", 30), point(-2.8, 0.5), width=1.0, color=ACCENT)
        output_fn = box(math("g", 30), point(-0.2, 0.5), width=0.8)
        output = text("output bits", 26).move_to(point(2.5, 0.5))
        update_fn = box(math("f", 30), point(-0.2, -1.0), width=0.8)
        next_state = box(math("s_{t+1}", 30), point(2.5, -1.0), width=1.2, color=ACCENT)
        entropy = text("entropy", 24).move_to(point(-2.8, 1.85))

        wiring = VGroup(
            flow(state, output_fn),
            flow(output_fn, output),
            arrow(state.get_bottom(), update_fn.get_left(), buff=0.1),
            flow(update_fn, next_state),
            arrow(entropy.get_bottom(), state.get_top(), buff=0.1),
            curved_arrow(next_state.get_bottom() + DOWN * 0.08, state.get_bottom() + DOWN * 0.08 + LEFT * 0.3,
                         angle=-1.1, opacity=0.6),
        )
        tags = VGroup(
            text("one-way", 22).next_to(output_fn, UP, buff=0.12),
            text("one-way", 22).next_to(update_fn, UP, buff=0.12),
        )
        self.add(fit(VGroup(state, output_fn, output, update_fn, next_state, entropy, wiring, tags), self))


class DualEcBackdoor(Figure):
    """Dual EC's two steps, and the shortcut whoever knows e takes.

    Normal use (grey): s times P gives r, r times Q gives the output after its
    top 16 bits are dropped, and r times P gives the next state. The backdoor
    (purple): guess the 16 dropped bits to recover rQ, multiply by the secret
    e, and since P = eQ that is rP, whose x-coordinate is the next state.
    """

    file = "dual-ec-backdoor"
    size = (680, 330)
    frame_h = 4.9

    def construct(self):
        top, low = 1.0, -1.05
        state = box(math("s", 30), point(-4.2, top), width=0.8)
        r = box(math("r = x(sP)", 26), point(-1.8, top), width=1.9)
        rq = box(math("x(rQ)", 26), point(0.9, top), width=1.4)
        output = box(text("output", 24), point(3.7, top), width=1.4)
        nxt = box(math("s' = x(rP)", 26), point(-1.8, low), width=1.9, color=ACCENT, fill=0.1)
        guess = box(math(r"rQ", 26, ACCENT), point(2.3, low), width=1.0, color=ACCENT)

        normal = VGroup(
            step(state, r, r"\times P"),
            step(r, rq, r"\times Q"),
            step(rq, output, r"\text{drop 16 bits}"),
            step(r, nxt, r"\times P", side=LEFT),
        )
        backdoor = VGroup(
            arrow(output.get_bottom(), guess.get_top() + RIGHT * 0.2, color=ACCENT, buff=0.08),
            math(r"2^{16} \text{ guesses}", 22, ACCENT).move_to(point(3.9, 0.0)),
            step(guess, nxt, r"\times e", colour=ACCENT),
        )
        reason = math(r"e \cdot (rQ) = r \cdot (eQ) = rP", 24, ACCENT).next_to(backdoor[2], DOWN, buff=0.28)
        self.add(fit(VGroup(state, r, rq, output, nxt, guess, normal, backdoor, reason), self))
