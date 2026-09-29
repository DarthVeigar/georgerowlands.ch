"""Figures for the vault's `diffie-hellman` page.

The protocol figures share one layout: a column per party, with the public
area in the middle whenever there is one, so the reader always knows who holds
what. The paint figure is the colour analogy from the Computerphile video, with
each blob labelled by the number it stands for, so the analogy and the
mathematics are read off the same picture.

The clock figure is computed: its hops are the powers of 5 modulo 23, the
page's worked example.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    RIGHT,
    UP,
    Circle,
    Create,
    Dot,
    FadeIn,
    Line,
    Transform,
    VGroup,
)

from figure import Animated, Figure, fit, point
from shapes import arrow, box, flow, guide
from theme import ACCENT, DOT_R, DOT_SMALL, GUIDE, HAIRLINE, INK, SERIES, STROKE, math, text

PUBLIC_KEY = SERIES[1]

# Paint colours. Mid-tones, so each blob reads on both mattes.
YELLOW = "#d9ae2c"
RED = SERIES[4]
BLUE = SERIES[1]
ORANGE = SERIES[3]
GREEN = SERIES[2]
BROWN = SERIES[6]
OLIVE = "#8f8f3a"


def columns(names: tuple[str, ...], secrets: tuple[str, ...], xs: tuple[float, ...], top: float,
            bottom: float, accents: tuple[bool, ...] = ()) -> VGroup:
    """Party names, what each keeps private written under the name, and a
    faint lifeline running down from there."""
    drawing = VGroup()
    for k, (label, secret, x) in enumerate(zip(names, secrets, xs, strict=True)):
        colour = ACCENT if k < len(accents) and accents[k] else INK
        heading = text(label, 28).move_to(point(x, top))
        kept = math(secret, 28, colour).move_to(point(x, top - 0.55))
        drawing.add(heading, kept, guide(point(x, top - 0.9), point(x, bottom), opacity=0.3))
    return drawing


def message(label: str, start_x: float, end_x: float, y: float, color: str = INK) -> VGroup:
    """A message between lifelines, its contents written above the arrow."""
    shaft = arrow(point(start_x, y), point(end_x, y), color=color)
    words = math(label, 26, color).next_to(shaft, UP, buff=0.08)
    return VGroup(shaft, words)


# --- the colour-mixing analogy --------------------------------------------------


def blob(colour: str, label: str, spot) -> VGroup:
    """A drop of paint, named by the number it stands for."""
    drop = Circle(radius=0.3).set_stroke(width=0).set_fill(colour, opacity=0.95).move_to(spot)
    return VGroup(drop, math(label, 24).next_to(drop, DOWN, buff=0.08))


class PaintMixing(Animated):
    """Diffie-Hellman as paint.

    Everyone sees the shared yellow. Each side mixes in a secret colour and
    sends the mixture across in public. Each side then mixes its own secret
    into what arrived and both reach the same brown, while anyone mixing the
    two public mixtures reaches a different colour.
    """

    file = "paint-mixing"
    size = (620, 430)
    frame_h = 6.0
    fps = 12
    hold_ms = 2200

    def construct(self):
        alice_x, bob_x = -3.0, 3.0
        rows = (1.55, 0.3, -0.95, -2.2)

        heads = VGroup(
            text("Alice", 28).move_to(point(alice_x, 2.55)),
            text("public", 28).move_to(point(0, 2.55)),
            text("Bob", 28).move_to(point(bob_x, 2.55)),
        )
        walls = VGroup(
            guide(point(-1.5, 2.3), point(-1.5, -2.75), opacity=0.4),
            guide(point(1.5, 2.3), point(1.5, -2.75), opacity=0.4),
        )
        self.add(heads, walls)

        g = blob(YELLOW, "g", point(0, rows[0]))
        a = blob(RED, "a", point(alice_x - 0.7, rows[0]))
        b = blob(BLUE, "b", point(bob_x + 0.7, rows[0]))
        self.play(FadeIn(g), run_time=0.6)
        self.play(FadeIn(a), FadeIn(b), run_time=0.6)

        # Each side takes a copy of g and mixes its secret in.
        g_left, g_right = g.copy(), g.copy()
        self.play(
            g_left.animate.move_to(point(alice_x + 0.7, rows[0])),
            g_right.animate.move_to(point(bob_x - 0.7, rows[0])),
            run_time=0.8,
        )
        ga = blob(ORANGE, "g^a", point(alice_x, rows[1]))
        gb = blob(GREEN, "g^b", point(bob_x, rows[1]))
        a_keep, b_keep = a.copy(), b.copy()
        self.add(a_keep, b_keep)
        self.play(
            Transform(VGroup(a, g_left), ga),
            Transform(VGroup(b, g_right), gb),
            run_time=0.9,
        )
        self.wait(0.3)

        # The mixtures are sent in the clear: a copy stays in the public column.
        seen_a = blob(ORANGE, "g^a", point(-0.55, rows[1]))
        seen_b = blob(GREEN, "g^b", point(0.55, rows[1]))
        travelling_a, travelling_b = ga.copy(), gb.copy()
        self.play(
            Transform(ga.copy(), seen_a),
            Transform(gb.copy(), seen_b),
            travelling_a.animate.move_to(point(bob_x - 0.7, rows[2])),
            travelling_b.animate.move_to(point(alice_x + 0.7, rows[2])),
            run_time=1.2,
        )
        self.add(seen_a, seen_b)

        # Each side adds its own secret to what arrived.
        a_again = a_keep.copy()
        b_again = b_keep.copy()
        self.play(
            a_again.animate.move_to(point(alice_x - 0.7, rows[2])),
            b_again.animate.move_to(point(bob_x + 0.7, rows[2])),
            run_time=0.7,
        )
        left_key = blob(BROWN, "g^{ab}", point(alice_x, rows[3]))
        right_key = blob(BROWN, "g^{ab}", point(bob_x, rows[3]))
        self.play(
            Transform(VGroup(a_again, travelling_b), left_key),
            Transform(VGroup(b_again, travelling_a), right_key),
            run_time=0.9,
        )
        self.wait(0.4)

        # The eavesdropper can only mix the two public mixtures together.
        attempt = blob(OLIVE, "g^{a+b}", point(0, rows[3]))
        tries = VGroup(seen_a.copy(), seen_b.copy())
        self.play(Transform(tries, attempt), run_time=0.9)
        self.wait(0.3)


# --- modular exponentiation on a clock ------------------------------------------


class ClockExponentiation(Animated):
    """The powers of 5 on a 23-hour clock.

    Each hop multiplies by 5 and wraps around, so successive powers land in no
    visible order: where 5^k sits says nothing about k. After 22 hops the walk
    is back at 1, since 5 generates every nonzero position.
    """

    file = "clock-exponentiation"
    size = (440, 470)
    frame_h = 6.3
    fps = 12
    hold_ms = 1800

    MODULUS, BASE = 23, 5
    RADIUS = 2.1

    def spot(self, value: int, radius: float | None = None):
        angle = np.pi / 2 - 2 * np.pi * value / self.MODULUS
        r = self.RADIUS if radius is None else radius
        return point(r * np.cos(angle), r * np.sin(angle) - 0.25)

    def construct(self):
        p, g = self.MODULUS, self.BASE
        face = Circle(radius=self.RADIUS).move_to(point(0, -0.25)).set_stroke(INK, width=GUIDE, opacity=0.6)
        ticks = VGroup(*(Dot(self.spot(v), radius=DOT_SMALL, color=INK) for v in range(p)))
        numbers = VGroup(*(math(str(v), 20).move_to(self.spot(v, self.RADIUS + 0.33)) for v in range(p)))
        self.add(face, ticks, numbers)

        powers = [pow(g, k, p) for k in range(p)]
        readouts = [math(rf"5^{{{k}}} \bmod 23 = {powers[k]}", 30, ACCENT).move_to(point(0, 3.0))
                    for k in range(p)]

        walker = Dot(self.spot(powers[1]), radius=DOT_R * 1.3, color=ACCENT)
        shown = readouts[1]
        self.play(FadeIn(walker), FadeIn(shown), run_time=0.5)

        trail = []
        for k in range(2, p):
            chord = Line(self.spot(powers[k - 1]), self.spot(powers[k])).set_stroke(ACCENT, width=STROKE)
            for old in trail:
                old.set_stroke(INK, opacity=0.45, width=HAIRLINE)
            self.play(Create(chord), walker.animate.move_to(self.spot(powers[k])), run_time=0.32)
            self.remove(shown)
            shown = readouts[k]
            self.add(shown)
            trail.append(chord)
            self.wait(0.12)
        self.wait(0.3)


# --- the man in the middle -------------------------------------------------------


class ManInTheMiddle(Figure):
    """Eve answers each side as if she were the other, and ends up sharing one
    key with Alice and another with Bob."""

    file = "man-in-the-middle"
    size = (640, 360)
    frame_h = 5.2

    def construct(self):
        xs = (-3.6, 0.0, 3.6)
        lanes = columns(("Alice", "Eve", "Bob"), ("a", "s", "b"), xs, 2.3, -1.55, accents=(False, True))
        messages = VGroup(
            message("g^a", xs[0], xs[1], 1.05),
            message("g^s", xs[1], xs[0], 0.25, ACCENT),
            message("g^s", xs[1], xs[2], -0.3, ACCENT),
            message("g^b", xs[2], xs[1], -1.1),
        )
        keys = VGroup(
            math("g^{as}", 30, ACCENT).move_to(point(xs[0], -2.05)),
            math(r"g^{as}, \ g^{sb}", 30, ACCENT).move_to(point(xs[1], -2.05)),
            math("g^{sb}", 30, ACCENT).move_to(point(xs[2], -2.05)),
        )
        self.add(fit(VGroup(lanes, messages, keys), self))


# --- digital signatures ------------------------------------------------------------


class DigitalSignature(Figure):
    """Hash, pad and sign on one side, and on the other the same hash and pad
    compared against what the public key recovers from the signature."""

    file = "digital-signature"
    size = (680, 340)
    frame_h = 5.0

    def construct(self):
        xs = (-4.2, -2.55, -1.0, 1.0, 3.2)
        top, bottom = 1.1, -1.25

        def lane(y):
            return (
                box(text("document", 24), point(xs[0], y), width=1.6),
                box(math("h", 28), point(xs[1], y), width=0.8),
                box(text("pad", 24), point(xs[2], y), width=0.9),
            )

        doc, hashed, padded = lane(top)
        sign = box(text("sign", 24), point(xs[3], top), width=1.1, color=ACCENT)
        sigma = math(r"\sigma", 34, ACCENT).move_to(point(xs[4], top))
        signer = VGroup(doc, hashed, padded, sign, sigma,
                        flow(doc, hashed), flow(hashed, padded), flow(padded, sign), flow(sign, sigma, color=ACCENT))
        secret = math(r"\mathit{sk}", 28, ACCENT).next_to(sign, UP, buff=0.4)
        signer.add(secret, arrow(secret.get_bottom(), sign.get_top(), color=ACCENT, buff=0.06))

        doc2, hashed2, padded2 = lane(bottom)
        match = box(math(r"=?", 30), point(xs[3], bottom), width=0.9)
        check = box(text("verify", 24), point(xs[4], bottom), width=1.2, color=PUBLIC_KEY)
        verifier = VGroup(doc2, hashed2, padded2, match, check,
                          flow(doc2, hashed2), flow(hashed2, padded2), flow(padded2, match), flow(check, match))
        public = math(r"\mathit{pk}", 28, PUBLIC_KEY).next_to(check, RIGHT, buff=0.45)
        verifier.add(public, arrow(public.get_left(), check.get_right(), color=PUBLIC_KEY, buff=0.06))

        sent = VGroup(
            guide(doc.get_bottom() + DOWN * 0.08, doc2.get_top() + UP * 0.08, opacity=0.6),
            arrow(sigma.get_bottom() + DOWN * 0.08, check.get_top(), color=ACCENT, buff=0.06),
        )
        names = VGroup(
            text("signer", 24).next_to(doc, UP, buff=0.25),
            text("verifier", 24).next_to(doc2, DOWN, buff=0.25),
        )
        self.add(fit(VGroup(signer, verifier, sent, names), self))


class SignedExchange(Figure):
    """Diffie-Hellman with Bob's half signed. Alice checks the signature with
    the public key in Bob's certificate before trusting g^b, which is exactly
    the step Eve cannot fake."""

    file = "signed-exchange"
    size = (640, 360)
    frame_h = 5.2

    def construct(self):
        xs = (-3.4, 3.4)
        lanes = columns(("Alice", "Bob"), ("a", r"b, \ \mathit{sk}_B"), xs, 2.3, -1.3)
        hello = message("g^a", xs[0], xs[1], 1.05)
        reply = message(
            r"g^b, \ \mathrm{cert}_B, \ \sigma = \mathrm{Sign}_{\mathit{sk}_B}(g^a \,\|\, g^b)",
            xs[1], xs[0], 0.05, PUBLIC_KEY,
        )
        verify = math(r"\mathrm{Verify}_{\mathit{pk}_B}(\sigma) \ \checkmark", 26, PUBLIC_KEY)
        verify.next_to(point(xs[0], -0.55), RIGHT, buff=0.15)
        keys = VGroup(
            math("g^{ab}", 30, ACCENT).move_to(point(xs[0], -1.75)),
            math("g^{ab}", 30, ACCENT).move_to(point(xs[1], -1.75)),
        )
        self.add(fit(VGroup(lanes, hello, reply, verify, keys), self))
