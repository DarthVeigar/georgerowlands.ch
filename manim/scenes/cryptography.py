"""Figures for the vault's `cryptography` page.

Both figures read left to right as a message's journey: plaintext, a keyed
step, ciphertext, a keyed step, plaintext again. Keeping that one shape is what
lets the public-key figure be read as the symmetric one with its single key
split in two.

Private keys are drawn in the accent, since the whole page is about who holds
the secret, and public keys in blue.
"""

from __future__ import annotations

from itertools import pairwise

from manim import DOWN, UP, VGroup

from figure import Figure, fit, point
from shapes import arrow, box, flow, guide
from theme import ACCENT, INK, SERIES, math, text

PUBLIC = SERIES[1]


def word(letters: str, color: str = INK):
    """A message written out, in the typewriter face ciphertext is usually shown in."""
    return math(rf"\texttt{{{letters}}}", 30, color)


def journey(keys: tuple[str, str], colours: tuple[str, str], y: float, cipher: str = "KHOOR") -> VGroup:
    """Plaintext through encrypt and decrypt, each keyed from above."""
    xs = (-4.1, -2.0, 0.0, 2.0, 4.1)
    start = word("HELLO").move_to(point(xs[0], y))
    enc = box(text("encrypt", 26), point(xs[1], y), width=1.5)
    middle = word(cipher, ACCENT).move_to(point(xs[2], y))
    dec = box(text("decrypt", 26), point(xs[3], y), width=1.5)
    end = word("HELLO").move_to(point(xs[4], y))

    steps = (start, enc, middle, dec, end)
    drawing = VGroup(*steps)
    for left, right in pairwise(steps):
        drawing.add(flow(left, right, buff=0.14))

    for step, key, colour in zip((enc, dec), keys, colours, strict=True):
        label = math(key, 30, colour).next_to(step, UP, buff=0.55)
        drawing.add(label, arrow(label.get_bottom(), step.get_top(), color=colour, buff=0.08))
    return drawing


class SymmetricEncryption(Figure):
    """One shared key on both sides, and an eavesdropper who sees only the
    ciphertext in the middle."""

    file = "symmetric-encryption"
    size = (640, 230)
    frame_h = 3.6

    def construct(self):
        flowing = journey(("k", "k"), (ACCENT, ACCENT), 0.2)
        middle = flowing[2]
        eve = text("Eve", 26).move_to(point(0, -1.35))
        sides = VGroup(
            text("Alice", 26).move_to(point(-3.05, -1.35)),
            text("Bob", 26).move_to(point(3.05, -1.35)),
        )
        watch = guide(eve.get_top() + UP * 0.08, middle.get_bottom() + DOWN * 0.1)
        self.add(fit(VGroup(flowing, eve, sides, watch), self))


class PublicKeyDirections(Figure):
    """The same journey twice with the key pair used in opposite orders.

    Top: encrypt with Bob's public key, and only Bob's private key opens it.
    Bottom: encrypt with Alice's private key, and anyone holding her public key
    can open it, which is what proves she wrote it.
    """

    file = "public-key-directions"
    size = (640, 360)
    frame_h = 5.6

    def construct(self):
        secret = journey((r"\mathit{pk}_B", r"\mathit{sk}_B"), (PUBLIC, ACCENT), 1.05, cipher="x7@Q!")
        signed = journey((r"\mathit{sk}_A", r"\mathit{pk}_A"), (ACCENT, PUBLIC), -1.75, cipher="Rk2\#p")
        tags = VGroup(
            text("only Bob can read it", 24).move_to(point(0, 0.25)),
            text("only Alice could have written it", 24).move_to(point(0, -2.55)),
        )
        self.add(fit(VGroup(secret, signed, tags), self))
