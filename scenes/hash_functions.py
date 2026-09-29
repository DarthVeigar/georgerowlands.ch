"""Figures for the vault's `cryptographic-hash-functions` page.

The avalanche grid is computed, not drawn: the bits are SHA-1's real output
for two inputs one letter apart, straight from hashlib. The other two figures
are the Merkle-Damgard chain and the compression function inside one link of
it, drawn with the same boxes so the second reads as a zoom into the first.
"""

from __future__ import annotations

import hashlib

from manim import LEFT, PI, RIGHT, UP, Line, Square, VGroup

from figure import Figure, fit, point
from shapes import arrow, box, flow
from theme import ACCENT, HAIRLINE, INK, STROKE_MID, math, text

COLUMNS, ROWS = 16, 10  # 160 bits


def digest_bits(message: bytes) -> str:
    return bin(int(hashlib.sha1(message).hexdigest(), 16))[2:].zfill(160)


def bit_grid(bits: str, centre, colour: str, cell: float = 0.22) -> VGroup:
    """160 bits as a 16 by 10 grid, read row by row, a filled cell for each 1."""
    grid = VGroup()
    for k, bit in enumerate(bits):
        row, col = divmod(k, COLUMNS)
        square = Square(side_length=cell * 0.86)
        square.move_to(centre + point((col - (COLUMNS - 1) / 2) * cell, ((ROWS - 1) / 2 - row) * cell))
        square.set_stroke(INK, width=HAIRLINE, opacity=0.35)
        square.set_fill(colour, opacity=0.85 if bit == "1" else 0.0)
        grid.add(square)
    return grid


class Avalanche(Figure):
    """SHA-1 of "abc" and of "abd", and the bits where they differ."""

    file = "avalanche"
    size = (720, 250)
    frame_h = 3.7

    def construct(self):
        first, second = digest_bits(b"abc"), digest_bits(b"abd")
        flipped = "".join("1" if p != q else "0" for p, q in zip(first, second, strict=True))
        count = flipped.count("1")

        spots = (point(-4.1, -0.1), point(0, -0.1), point(4.1, -0.1))
        grids = VGroup(
            bit_grid(first, spots[0], INK),
            bit_grid(second, spots[1], INK),
            bit_grid(flipped, spots[2], ACCENT),
        )
        titles = VGroup(
            math(r"\mathrm{SHA\text{-}1}(\texttt{abc})", 28),
            math(r"\mathrm{SHA\text{-}1}(\texttt{abd})", 28),
            text(f"{count} of 160 bits differ", 26, ACCENT),
        )
        for title, grid in zip(titles, grids, strict=True):
            title.next_to(grid, UP, buff=0.22)
        self.add(fit(VGroup(grids, titles), self))


class MerkleDamgard(Figure):
    """The state threaded through one compression per block, the last block
    carrying the padding, and whatever state is left at the end as the hash."""

    file = "merkle-damgard"
    size = (660, 240)
    frame_h = 3.6

    def construct(self):
        xs = (-3.0, -0.9, 1.2, 3.3)
        chain_y, block_y = -0.55, 1.0

        start = math("H_0", 30).move_to(point(-4.65, chain_y))
        steps = [box(math("f", 30), point(x, chain_y), width=0.8) for x in (xs[0], xs[1], xs[3])]
        dots = math(r"\cdots", 30).move_to(point(xs[2], chain_y))
        result = math("h(M)", 30, ACCENT).move_to(point(5.0, chain_y))

        blocks = [
            box(math("M_1", 28), point(xs[0], block_y), width=1.2),
            box(math("M_2", 28), point(xs[1], block_y), width=1.2),
            box(math(r"M_k \,\|\, \text{pad}", 28), point(xs[3], block_y), width=2.0),
        ]
        states = VGroup(
            math("H_1", 26).move_to(point((xs[0] + xs[1]) / 2, chain_y + 0.32)),
            math("H_2", 26).move_to(point((xs[1] + xs[2]) / 2 - 0.1, chain_y + 0.32)),
            math("H_{k-1}", 26).move_to(point((xs[2] + xs[3]) / 2 + 0.1, chain_y + 0.32)),
        )

        links = VGroup(
            flow(start, steps[0]),
            flow(steps[0], steps[1]),
            flow(steps[1], dots, buff=0.2),
            flow(dots, steps[2], buff=0.2),
            flow(steps[2], result, color=ACCENT),
            *(flow(block, step) for block, step in zip(blocks, steps, strict=True)),
        )
        drawing = VGroup(start, *steps, dots, result, *blocks, states, links)
        self.add(fit(drawing, self))


class Sha1Compression(Figure):
    """One compression: the five state words are copied into registers a to e,
    stirred for 80 rounds with the block's words mixed in, and then added back
    onto the words they started as. That feed-forward is what keeps the step
    from being run backwards."""

    file = "sha1-compression"
    size = (560, 470)
    frame_h = 6.6

    def construct(self):
        xs = [-2.0 + 0.9 * k for k in range(5)]
        top_y, reg_y, rounds_y, out_y, add_y, new_y = 2.7, 1.55, 0.3, -0.95, -1.95, -2.95

        def word_row(labels, y, colour=INK, fill=0.0):
            return VGroup(*(box(math(lab, 26, colour), point(x, y), width=0.72, height=0.5, color=colour, fill=fill)
                            for lab, x in zip(labels, xs, strict=True)))

        old = word_row(["H_0", "H_1", "H_2", "H_3", "H_4"], top_y)
        registers = word_row(["a", "b", "c", "d", "e"], reg_y)
        rounds = box(text("80 rounds", 28), point(xs[2], rounds_y), width=4.3, height=0.75, color=ACCENT, fill=0.08)
        stirred = word_row(["a'", "b'", "c'", "d'", "e'"], out_y)
        adding = box(math(r"H_j + (\cdot) \bmod 2^{32}", 26), point(xs[2], add_y), width=4.3, height=0.6)
        new = word_row(["H_0", "H_1", "H_2", "H_3", "H_4"], new_y, ACCENT)

        block = box(math(r"W_0, \ldots, W_{79}", 26), point(3.55, rounds_y), width=1.9, height=0.62)
        source = math(r"M_i \ (512 \text{ bits})", 24).next_to(block, UP, buff=0.35)

        down = VGroup()
        for k in range(5):
            shift = RIGHT * (xs[k] - xs[2])
            down.add(
                arrow(old[k].get_bottom(), registers[k].get_top(), buff=0.06),
                arrow(registers[k].get_bottom(), rounds.get_top() + shift, buff=0.06),
                arrow(rounds.get_bottom() + shift, stirred[k].get_top(), buff=0.06),
                arrow(stirred[k].get_bottom(), adding.get_top() + shift, buff=0.06),
                arrow(adding.get_bottom() + shift, new[k].get_top(), color=ACCENT, buff=0.06),
            )

        # The feed-forward: the old words also run down the left, into the adder.
        rail_x = xs[0] - 0.8
        feed = VGroup(
            Line(old[0].get_left() + LEFT * 0.06, point(rail_x, top_y)),
            Line(point(rail_x, top_y), point(rail_x, add_y)),
        ).set_stroke(INK, width=STROKE_MID)
        feed.add(arrow(point(rail_x, add_y), adding.get_left(), buff=0.06))
        feed_tag = text("feed-forward", 22).rotate(PI / 2).next_to(feed[1], LEFT, buff=0.12)

        into = arrow(block.get_left(), rounds.get_right(), buff=0.08)
        read = arrow(source.get_bottom(), block.get_top(), buff=0.06)

        drawing = VGroup(old, registers, rounds, stirred, adding, new, block, source, down, feed, feed_tag, into, read)
        self.add(fit(drawing, self))
