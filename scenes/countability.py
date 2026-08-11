"""Figures for the vault's `countability` page.

Every figure here answers one question: can these elements be put in a list? So
three of them build a list in front of the reader, a position at a time, since
an enumeration is a process and watching it run is what makes it believable.

The two diagonal figures are laid out the same way on purpose. Cantor's theorem
is the diagonal argument again with membership in place of the digits, and
drawing the membership table like the digit table is what makes that visible
rather than merely stated.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import count
from math import ceil, gcd

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    Dot,
    FadeIn,
    Line,
    SurroundingRectangle,
    VGroup,
    VMobject,
)

from figure import Animated, Figure, fit, point
from shapes import arrow, curved_arrow, guide
from theme import (
    ACCENT,
    DOT_SMALL,
    GUIDE,
    HAIRLINE,
    INK,
    STROKE,
    STROKE_THIN,
    hull,
    math,
)


def marked(cell: VMobject) -> VMobject:
    """The box around one cell the diagonal passes through.

    Both diagonal figures use it, which is the point: the two arguments are one
    argument, so the digit it changes and the membership it flips are marked the
    same way.
    """
    box = SurroundingRectangle(cell, buff=0.13, corner_radius=0.06)
    return hull(box).set_fill(ACCENT, opacity=0.12)


class EvensBijection(Figure):
    """Every natural number paired with its double.

    The accented entries in the top row are the same numbers as the whole
    bottom row, so the drawing pairs a set off with a proper subset of itself.
    No finite set can do that, which is why this is where counting by matching
    stops agreeing with counting.
    """

    file = "evens-bijection"
    size = (660, 230)
    frame_h = 2.9

    COUNT = 7
    STEP = 0.84

    def construct(self):
        top, bottom = 0.72, -0.72
        far = (self.COUNT - 1) / 2 * self.STEP

        rows = VGroup()
        for k in range(1, self.COUNT + 1):
            x = (k - 1) * self.STEP - far
            # Accent means "even" in both rows, so the top row's marked entries
            # read as the bottom row's list, sitting inside N.
            rows.add(math(str(k), 28, ACCENT if k % 2 == 0 else INK).move_to(point(x, top)))
            rows.add(math(str(2 * k), 28, ACCENT).move_to(point(x, bottom)))
            rows.add(arrow(point(x, top - 0.26), point(x, bottom + 0.26), width=STROKE_THIN))

        ends = far + self.STEP
        self.add(
            fit(
                VGroup(
                    rows,
                    math(r"\cdots", 28).move_to(point(ends, top)),
                    math(r"\cdots", 28, ACCENT).move_to(point(ends, bottom)),
                    math(r"\mathbb{N}", 30).move_to(point(-far - self.STEP, top)),
                    math(r"2\mathbb{N}", 30, ACCENT).move_to(point(-far - self.STEP, bottom)),
                    math(r"k \mapsto 2k", 24, ACCENT).move_to(point(ends + 0.1, 0)),
                ),
                self,
            )
        )


class IntegersListed(Animated):
    """The integers walked in alternating steps and filed into positions.

    Walking outward from 0 is what makes the list valid: every integer is
    reached after finitely many hops, where walking off in one direction only
    would never come back for the other half.
    """

    file = "integers-listed"
    size = (700, 335)
    frame_h = 4.4
    fps = 15

    ORDER = [0, 1, -1, 2, -2, 3, -3]
    UNIT = 1.05
    #: Low enough that the widest arc, the one reaching from 3 to -3, still
    #: clears the top of the frame.
    LINE_Y = 0.85

    def hop(self, here: int, there: int) -> object:
        """The arc from one integer to the next one visited.

        A fixed turning angle makes each arc as tall as its jump is long, so the
        widening zigzag is the walk reaching further out each time.
        """
        heading = 1 if there > here else -1
        start = point(here * self.UNIT + 0.1 * heading, self.LINE_Y)
        end = point(there * self.UNIT - 0.1 * heading, self.LINE_Y)
        return curved_arrow(start, end, angle=-1.3 * heading, color=ACCENT, opacity=0.8)

    def construct(self):
        value_y, index_y = -0.75, -1.55
        spots = {}

        line = VGroup(arrow(point(-4.0, self.LINE_Y), point(4.0, self.LINE_Y), width=STROKE_THIN, both=True))
        for k in range(-3, 4):
            spots[k] = Dot(point(k * self.UNIT, self.LINE_Y), radius=DOT_SMALL, color=INK)
            line.add(spots[k], math(str(k), 24).next_to(spots[k], DOWN, buff=0.22))

        rows = VGroup(
            math(r"\mathbb{Z}", 28).move_to(point(-3.95, value_y)),
            math(r"\mathbb{N}", 28).move_to(point(-3.95, index_y)),
            math(r"\cdots", 26, ACCENT).move_to(point(3.9, value_y)),
            math(r"\cdots", 26).move_to(point(3.9, index_y)),
        )

        self.add(line, rows)
        self.wait(0.4)

        for step, value in enumerate(self.ORDER):
            x = (step - 3) * self.UNIT
            landed = VGroup(
                math(str(value), 26, ACCENT).move_to(point(x, value_y)),
                math(str(step + 1), 26).move_to(point(x, index_y)),
            )
            moves = [FadeIn(landed, scale=0.75), spots[value].animate.set_color(ACCENT).scale(1.3)]
            if step:
                moves.append(Create(self.hop(self.ORDER[step - 1], value)))
            self.play(*moves, run_time=0.44)

        self.wait(0.6)


class RationalsDiagonalWalk(Animated):
    """The grid of fractions walked along its diagonals.

    Each diagonal is finite, so every fraction is reached after finitely many
    steps. Walking a row instead would spend forever on 1/q and never start the
    second row, which is the whole reason the order is diagonal.
    """

    file = "rationals-diagonal-walk"
    size = (540, 540)
    frame_h = 6.5
    fps = 15

    SIDE = 4
    CELL = 1.3
    #: The grid alone is square, but the row of dots to its right and the column
    #: below it are not, so the whole thing is nudged back to the middle.
    OFFSET = (-0.5, 0.55)

    def centre(self, p: int, q: int) -> np.ndarray:
        """Where p/q sits: numerator down the rows, denominator across."""
        middle = (self.SIDE + 1) / 2
        return point((q - middle) * self.CELL + self.OFFSET[0], (middle - p) * self.CELL + self.OFFSET[1])

    def construct(self):
        entries = {}
        grid = VGroup()
        for p in range(1, self.SIDE + 1):
            for q in range(1, self.SIDE + 1):
                entries[(p, q)] = math(rf"\tfrac{{{p}}}{{{q}}}", 30).move_to(self.centre(p, q)).set_opacity(0.45)
                grid.add(entries[(p, q)])

        # The grid is a corner of an infinite one, so every row runs on and
        # every column runs down.
        for k in range(1, self.SIDE + 1):
            grid.add(math(r"\cdots", 26).move_to(self.centre(k, self.SIDE + 1)).set_opacity(0.45))
            grid.add(math(r"\vdots", 26).move_to(self.centre(self.SIDE + 1, k)).set_opacity(0.45))
        grid.add(math(r"\ddots", 26).move_to(self.centre(self.SIDE + 1, self.SIDE + 1)).set_opacity(0.45))

        self.add(grid)
        self.wait(0.4)

        position = 0
        for total in range(2, 2 * self.SIDE + 1):
            walk = [(p, total - p) for p in range(1, total) if 1 <= total - p <= self.SIDE and p <= self.SIDE]
            if len(walk) > 1:
                path = VGroup(
                    *(
                        arrow(self.centre(*walk[k]), self.centre(*walk[k + 1]), color=ACCENT, width=STROKE_THIN,
                              buff=0.42)
                        for k in range(len(walk) - 1)
                    )
                )
                self.play(Create(path), run_time=0.26)

            for p, q in walk:
                entry = entries[(p, q)]
                if gcd(p, q) == 1:
                    position += 1
                    # Up and left of the fraction, across the diagonal rather
                    # than along it, so a badge never sits under an arrow.
                    badge = math(str(position), 20, ACCENT).move_to(self.centre(p, q) + point(-0.36, 0.2))
                    self.play(
                        entry.animate.set_color(ACCENT).set_opacity(1.0),
                        FadeIn(badge, scale=0.7),
                        run_time=0.24,
                    )
                else:
                    # Already listed in lower terms, so the walk passes over it.
                    # The stroke is cut to the fraction's own corners: any longer
                    # and it reads as one more arrow crossing the grid.
                    strike = Line(entry.get_corner(DOWN + LEFT) + point(-0.05, -0.05),
                                  entry.get_corner(UP + RIGHT) + point(0.05, 0.05))
                    self.play(
                        Create(strike.set_stroke(INK, width=GUIDE, opacity=0.7)),
                        entry.animate.set_opacity(0.22),
                        run_time=0.2,
                    )

        self.wait(0.7)


class ZoomingTheRationals(Figure):
    """The rationals under a microscope, magnified a hundredfold in two steps.

    Each window looks nearly empty from the level above and turns out to be as
    crowded as the one before it, which is what density looks like. The dots are
    rationals throughout, so this is not a picture of what separates R from Q.
    """

    file = "zooming-the-rationals"
    size = (520, 420)
    frame_h = 5.8

    LENGTH = 6.2
    #: Each window and its two end labels, every step a tenfold magnification.
    LEVELS = [
        ((Fraction(0), Fraction(1)), ("0", "1")),
        ((Fraction(3, 10), Fraction(2, 5)), ("0.3", "0.4")),
        ((Fraction(33, 100), Fraction(17, 50)), ("0.33", "0.34")),
    ]
    HEIGHTS = (1.85, 0.0, -1.85)
    PARTS = 22

    def place(self, value: Fraction, window: tuple[Fraction, Fraction], y: float) -> np.ndarray:
        low, high = window
        return point(float((value - low) / (high - low)) * self.LENGTH - self.LENGTH / 2, y)

    @staticmethod
    def simplest(low: Fraction, high: Fraction) -> Fraction:
        """The fraction with the smallest denominator in the interval.

        Drawing every fraction below some denominator would not do here: at a
        hundredfold magnification those bunch up around 1/3 and leave most of
        the line bare, which is a fact about that cutoff and not about Q. One
        point per equal part of the window says the true thing instead, that
        no part of the line, however small, is without rationals.
        """
        for q in count(1):
            p = ceil(low * q)
            if p <= high * q:
                return Fraction(p, q)
        raise AssertionError("unreachable: every interval holds a rational")

    def marks(self, window: tuple[Fraction, Fraction]) -> list[Fraction]:
        low, high = window
        span = (high - low) / self.PARTS
        found = [self.simplest(low + k * span, low + (k + 1) * span) for k in range(self.PARTS)]
        return list(dict.fromkeys(found))

    def construct(self):
        drawing = VGroup()
        for level, ((window, ends), y) in enumerate(zip(self.LEVELS, self.HEIGHTS, strict=True)):
            drawing.add(Line(self.place(window[0], window, y), self.place(window[1], window, y))
                        .set_stroke(INK, width=STROKE_THIN))

            # The points stay grey on all three lines: accent belongs to the
            # magnifying here, and the figure is about the three lines being
            # equally crowded, which a change of colour would only muddle.
            for value in self.marks(window):
                drawing.add(Dot(self.place(value, window, y), radius=DOT_SMALL, color=INK))

            for end, label in zip(window, ends, strict=True):
                drawing.add(math(label, 22).next_to(self.place(end, window, y), DOWN, buff=0.24))

            if level + 1 == len(self.LEVELS):
                continue

            # The stretch about to be magnified, and the two lines carrying its
            # ends down to the full width of the next.
            below, next_y = self.LEVELS[level + 1][0], self.HEIGHTS[level + 1]
            corners = [self.place(end, window, y) for end in below]
            drawing.add(Line(*corners).set_stroke(ACCENT, width=STROKE))
            for corner, side in zip(corners, (-1, 1), strict=True):
                drawing.add(Line(corner + point(0, -0.17), corner + point(0, 0.17))
                            .set_stroke(ACCENT, width=STROKE_THIN))
                drawing.add(guide(corner + point(0, -0.17),
                                  point(side * self.LENGTH / 2, next_y + 0.17), color=ACCENT, opacity=0.45))

        first = self.LEVELS[0][0]
        top = math(r"\mathbb{Q}", 26).next_to(self.place(first[0], first, self.HEIGHTS[0]), RIGHT, buff=0.1)
        self.add(fit(VGroup(drawing, top.shift(point(0, 0.42))), self))


class DiagonalArgument(Animated):
    """Cantor's diagonal, walked down a list that was supposed to be complete.

    The list is built first, so the number underneath is answering a list that
    already exists. Each step changes one digit of one number, and that single
    digit is enough to rule out the whole row it came from.
    """

    file = "diagonal-argument"
    size = (500, 480)
    frame_h = 5.6
    fps = 15

    #: Five listed reals, five digits each. Three of the diagonal digits are 5,
    #: so both branches of the rule are exercised.
    ROWS = ["37104", "65293", "14086", "92751", "48365"]
    COLUMN = 0.62
    STEP = 0.65

    def digit(self, value: str, x: float, y: float, lit: bool = False) -> object:
        expr = rf"\mathbf{{{value}}}" if lit else value
        return math(expr, 28, ACCENT if lit else INK).move_to(point(x, y))

    def column_x(self, index: int) -> float:
        return -1.15 + index * self.COLUMN

    def construct(self):
        tail = self.column_x(len(self.ROWS) - 1) + 0.68
        prefixes, cells = [], []

        for i, row in enumerate(self.ROWS):
            y = 1.9 - i * self.STEP
            prefix = math(rf"x_{{{i + 1}}} = 0.", 28).next_to(point(-1.45, y), LEFT, buff=0)
            digits = [self.digit(value, self.column_x(j), y) for j, value in enumerate(row)]
            prefixes.append(prefix)
            cells.append(digits)
            self.play(
                FadeIn(VGroup(prefix, *digits, math(r"\cdots", 26).move_to(point(tail, y))), shift=RIGHT * 0.16),
                run_time=0.3,
            )

        answer_y = 1.9 - len(self.ROWS) * self.STEP - 0.95
        rule = Line(point(-2.65, answer_y + 0.5), point(tail + 0.3, answer_y + 0.5))
        self.play(
            FadeIn(
                VGroup(
                    math(r"\vdots", 26).move_to(point(-1.95, 1.9 - len(self.ROWS) * self.STEP - 0.05)),
                    rule.set_stroke(INK, width=HAIRLINE, opacity=0.45),
                    math("y = 0.", 28, ACCENT).next_to(point(-1.45, answer_y), LEFT, buff=0),
                    math(r"\cdots", 26, ACCENT).move_to(point(tail, answer_y)),
                )
            ),
            run_time=0.35,
        )
        self.wait(0.4)

        for i, row in enumerate(self.ROWS):
            found = row[i]
            lit = self.digit(found, self.column_x(i), 1.9 - i * self.STEP, lit=True)
            # Swapped in rather than morphed: growing one glyph into another
            # passes through shapes that are neither, and that is visible here.
            cells[i][i].set_opacity(0)
            self.add(lit)
            self.play(
                FadeIn(marked(lit)),
                FadeIn(self.digit("5" if found != "5" else "4", self.column_x(i), answer_y, lit=True), scale=0.7),
                prefixes[i].animate.set_color(ACCENT),
                run_time=0.4,
            )
            self.play(prefixes[i].animate.set_color(INK), run_time=0.12)

        self.wait(0.7)


class PowerSetDiagonal(Figure):
    """Cantor's theorem as a table, with membership where the digits were.

    Each row is the subset one element was assigned, each column asks about one
    element, and D is read off the diagonal by answering the opposite. So D
    disagrees with row i in column i, and is therefore none of the rows.
    """

    file = "power-set-diagonal"
    size = (540, 380)
    frame_h = 5.6

    #: f(a_1) = {a_1, a_3}, f(a_2) = {a_3}, f(a_3) = everything, f(a_4) = {a_2}.
    ASSIGNED = [(1, 0, 1, 0), (0, 0, 1, 0), (1, 1, 1, 1), (0, 1, 0, 0)]
    COLUMN = 1.25
    STEP = 0.8

    def cell(self, member: bool, x: float, y: float, accent: bool = False) -> object:
        return math(r"\in" if member else r"\notin", 28, ACCENT if accent else INK).move_to(point(x, y))

    def construct(self):
        side = len(self.ASSIGNED)
        column_x = [(j - (side - 1) / 2) * self.COLUMN for j in range(side)]
        row_y = [1.15 - i * self.STEP for i in range(side)]
        answer_y = row_y[-1] - 1.0
        left = column_x[0] - 1.45

        table = VGroup(*(math(f"a_{j + 1}", 26).move_to(point(x, row_y[0] + 0.85)) for j, x in enumerate(column_x)))
        for i, assigned in enumerate(self.ASSIGNED):
            table.add(math(f"f(a_{i + 1})", 26).move_to(point(left, row_y[i])))
            for j, member in enumerate(assigned):
                table.add(self.cell(bool(member), column_x[j], row_y[i], accent=i == j))

        boxes = VGroup(
            *(
                marked(self.cell(bool(self.ASSIGNED[k][k]), column_x[k], row_y[k]))
                for k in range(side)
            )
        )

        answer = VGroup(math("D", 26, ACCENT).move_to(point(left, answer_y)))
        for k in range(side):
            answer.add(self.cell(not self.ASSIGNED[k][k], column_x[k], answer_y, accent=True))

        rule = Line(point(left - 0.6, answer_y + 0.5), point(column_x[-1] + 0.55, answer_y + 0.5))
        self.add(fit(VGroup(boxes, table, rule.set_stroke(INK, width=HAIRLINE, opacity=0.45), answer), self))
