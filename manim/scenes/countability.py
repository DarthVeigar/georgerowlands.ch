"""Figures for the vault's `countability` page.

Every figure here answers one question: can these elements be put in a list? So
three of them build a list in front of the reader, a position at a time, since
an enumeration is a process and watching it run is what makes it believable.

Two shapes carry the page. `paired_rows` draws a pairing as two rows joined by
one arrow per column, with the map named beside it, so counting a finite set,
doubling, and enumerating the integers can be read against each other.
`Diagonalisation` draws a list, its diagonal, and the object built to differ
from every row, which is Cantor's argument once for digits and once for
membership. Both exist so that two figures making one point look like one
figure, rather than like two drawings that happen to be adjacent.
"""

from __future__ import annotations

from math import gcd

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
    STROKE_THIN,
    hull,
    math,
)


def marked(cell: VMobject) -> VMobject:
    """The box around one cell the diagonal passes through."""
    return hull(SurroundingRectangle(cell, buff=0.13, corner_radius=0.06)).set_fill(ACCENT, opacity=0.12)


def paired_rows(
    figure: Figure,
    counted: list[str],
    positions: list[str],
    names: tuple[str, str],
    rule: str,
    endless: bool = True,
    shared: frozenset[int] = frozenset(),
    pitch: float = 0.84,
    gap: float = 0.72,
) -> VGroup:
    """Two rows of values paired off by one arrow per column.

    Every bijection on the page runs the same way, from the set being counted
    down to the numbers counting it, with the map named on the right, so the
    three pairings can be compared. Accent marks the counted set throughout.

    `endless` appends the dots that say the rows run on, which is the one
    visible difference between counting a finite set and counting an infinite
    one. `shared` accents entries of the lower row that are themselves members
    of the upper one, which is how the even numbers are shown sitting inside
    the naturals they are being paired with.
    """
    columns = [(k - (len(counted) - 1) / 2) * pitch for k in range(len(counted))]
    drawing = VGroup()
    for k, (above, below) in enumerate(zip(counted, positions, strict=True)):
        drawing.add(math(above, 28, ACCENT).move_to(point(columns[k], gap)))
        drawing.add(math(below, 28, ACCENT if k in shared else INK).move_to(point(columns[k], -gap)))
        drawing.add(arrow(point(columns[k], gap - 0.26), point(columns[k], -gap + 0.26), width=STROKE_THIN))

    end = columns[-1]
    if endless:
        end += pitch
        drawing.add(math(r"\cdots", 28, ACCENT).move_to(point(end, gap)))
        drawing.add(math(r"\cdots", 28).move_to(point(end, -gap)))

    drawing.add(math(names[0], 30, ACCENT).next_to(point(columns[0] - 0.3, gap), LEFT, buff=0))
    drawing.add(math(names[1], 30).next_to(point(columns[0] - 0.3, -gap), LEFT, buff=0))
    drawing.add(math(rule, 24, ACCENT).move_to(point(end + 0.95, 0)))
    return fit(drawing, figure)


class FiniteCount(Figure):
    """Counting a finite set, which is a bijection onto an initial segment.

    Nothing here runs on, and that is the whole difference from the two figures
    after it: the pairing stops, and the number it stops at is the cardinality.
    """

    # Narrower than the two infinite pairings, since it has fewer columns and
    # they should come out the same size on the page.
    file = "finite-count"
    size = (560, 230)
    frame_h = 2.9

    def construct(self):
        self.add(
            paired_rows(
                self,
                ["a", "b", "c", "d", "e"],
                ["1", "2", "3", "4", "5"],
                names=("A", r"\{1,\ldots,5\}"),
                rule="|A| = 5",
                endless=False,
            )
        )


class EvensBijection(Figure):
    """Every even number paired with its half.

    The accented entries of the lower row are the upper row over again, so the
    figure counts a set using numbers it is itself a proper subset of. No
    finite set can do that, which is where counting by matching parts company
    with counting.
    """

    file = "evens-bijection"
    size = (660, 230)
    frame_h = 2.9

    COUNT = 7

    def construct(self):
        counting = [str(k) for k in range(1, self.COUNT + 1)]
        evens = [str(2 * k) for k in range(1, self.COUNT + 1)]
        self.add(
            paired_rows(
                self,
                evens,
                counting,
                names=("E", r"\mathbb{N}"),
                rule=r"2k \mapsto k",
                shared=frozenset(k for k in range(self.COUNT) if (k + 1) % 2 == 0),
            )
        )


class IntegersListed(Animated):
    """The integers walked in alternating steps and filed into positions.

    Walking outward from 0 is what makes the list valid: every integer is
    reached after finitely many hops, where walking off in one direction only
    would never come back for the other half. The strip underneath is the same
    pairing the other two figures draw, with the page's own formula naming it.
    """

    file = "integers-listed"
    size = (700, 430)
    frame_h = 6.0
    fps = 15

    ORDER = [0, 1, -1, 2, -2, 3, -3]
    UNIT = 1.05
    #: Low enough that the widest arc, the one reaching from 3 to -3, still
    #: clears the top of the frame.
    LINE_Y = 1.55
    VALUE_Y = 0.0
    INDEX_Y = -1.2

    def hop(self, here: int, there: int) -> VMobject:
        """The arc from one integer to the next one visited.

        A fixed turning angle makes each arc as tall as its jump is long, so the
        widening zigzag is the walk reaching further out each time.
        """
        heading = 1 if there > here else -1
        start = point(here * self.UNIT + 0.1 * heading, self.LINE_Y)
        end = point(there * self.UNIT - 0.1 * heading, self.LINE_Y)
        return curved_arrow(start, end, angle=-1.3 * heading, color=ACCENT, opacity=0.8)

    def construct(self):
        spots = {}
        line = VGroup(arrow(point(-4.0, self.LINE_Y), point(4.0, self.LINE_Y), width=STROKE_THIN, both=True))
        for k in range(-3, 4):
            spots[k] = Dot(point(k * self.UNIT, self.LINE_Y), radius=DOT_SMALL, color=INK)
            line.add(spots[k], math(str(k), 24).next_to(spots[k], DOWN, buff=0.22))

        strip = VGroup(
            math(r"\mathbb{Z}", 28, ACCENT).move_to(point(-3.95, self.VALUE_Y)),
            math(r"\mathbb{N}", 28).move_to(point(-3.95, self.INDEX_Y)),
            math(r"\cdots", 26, ACCENT).move_to(point(3.9, self.VALUE_Y)),
            math(r"\cdots", 26).move_to(point(3.9, self.INDEX_Y)),
            math(r"f(n) = \begin{cases} 2n & n \geq 1 \\ -2n + 1 & n \leq 0 \end{cases}", 24, ACCENT)
            .move_to(point(0, self.INDEX_Y - 1.15)),
        )

        self.add(line, strip)
        self.wait(0.4)

        for step, value in enumerate(self.ORDER):
            x = (step - 3) * self.UNIT
            landed = VGroup(
                math(str(value), 26, ACCENT).move_to(point(x, self.VALUE_Y)),
                arrow(point(x, self.VALUE_Y - 0.26), point(x, self.INDEX_Y + 0.26), width=STROKE_THIN),
                math(str(step + 1), 26).move_to(point(x, self.INDEX_Y)),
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

    Each line marks the multiples of one power of ten, and each magnification
    opens the gap between two neighbouring marks. The drawing is exact about
    what it claims: that gap holds nothing at the resolution above it and nine
    marks at the next, and the same happens again a level down, forever. These
    are only the decimal fractions, a thin sliver of Q, and even they never run
    out. Nothing here distinguishes Q from R, which is the point.
    """

    file = "zooming-the-rationals"
    size = (520, 430)
    frame_h = 5.8

    LENGTH = 6.2
    #: Window, the denominator whose multiples are drawn across it, and the two
    #: end labels. Each denominator is ten times the last, matching the zoom, so
    #: the two marks bounding one window reappear with nine between them.
    LEVELS = [
        ((0.0, 1.0), 10, ("0", "1")),
        ((0.3, 0.4), 100, ("0.3", "0.4")),
        ((0.33, 0.34), 1000, ("0.33", "0.34")),
    ]
    HEIGHTS = (1.85, 0.0, -1.85)

    def place(self, value: float, window: tuple[float, float], y: float) -> np.ndarray:
        low, high = window
        return point((value - low) / (high - low) * self.LENGTH - self.LENGTH / 2, y)

    @staticmethod
    def marks(window: tuple[float, float], denominator: int) -> list[float]:
        """The multiples of 1/denominator lying in the window."""
        low, high = window
        return [k / denominator for k in range(round(low * denominator), round(high * denominator) + 1)]

    def construct(self):
        drawing = VGroup()
        for level, ((window, denominator, ends), y) in enumerate(zip(self.LEVELS, self.HEIGHTS, strict=True)):
            below = self.LEVELS[level + 1][0] if level + 1 < len(self.LEVELS) else None
            drawing.add(Line(self.place(window[0], window, y), self.place(window[1], window, y))
                        .set_stroke(INK, width=STROKE_THIN))

            # Accent marks the two the next line pulls apart. They are
            # neighbours here, with nothing whatever between them.
            for value in self.marks(window, denominator):
                inside = below is not None and below[0] <= value <= below[1]
                drawing.add(Dot(self.place(value, window, y), radius=DOT_SMALL, color=ACCENT if inside else INK))

            for end, label in zip(window, ends, strict=True):
                drawing.add(math(label, 22).next_to(self.place(end, window, y), DOWN, buff=0.24))
            # Above the middle of the line, which is the one place on it that
            # neither an end label nor a magnifying line ever reaches.
            drawing.add(math(rf"\tfrac{{k}}{{{denominator}}}", 22)
                        .next_to(self.place(sum(window) / 2, window, y), UP, buff=0.22))

            if below is None:
                continue

            # A tick at each end of the stretch about to be magnified, and a
            # line carrying it down to the full width of the next.
            for end, side in zip(below, (-1, 1), strict=True):
                corner = self.place(end, window, y)
                drawing.add(Line(corner + point(0, -0.19), corner + point(0, 0.19))
                            .set_stroke(ACCENT, width=STROKE_THIN))
                drawing.add(guide(corner + point(0, -0.19),
                                  point(side * self.LENGTH / 2, self.HEIGHTS[level + 1] + 0.19),
                                  color=ACCENT, opacity=0.45))

        self.add(fit(drawing, self))


class Diagonalisation(Animated):
    """A list, its diagonal, and the thing built to differ from every row.

    Both of Cantor's arguments are this figure. The list is granted first, one
    row at a time, and only then is the diagonal walked, so the construction is
    watched answering a list that already exists rather than racing it.

    The subclasses supply what a cell holds and what disagreeing with one means.
    Everything else is fixed here, including the column pitch, the row step and
    the frame, so the two figures come out at one scale and the second reads as
    the first one again rather than as a different drawing.
    """

    size = (560, 470)
    frame_h = 5.6
    fps = 15

    PITCH = 0.78
    STEP = 0.66
    FONT = 28

    #: The listed rows, the label beside each, the optional column headers, and
    #: the label on the row built to differ from all of them.
    CELLS: list[list[str]] = []
    LABELS: list[str] = []
    HEADERS: list[str] = []
    ANSWER = ""

    def flip(self, value: str) -> str:
        """The cell that disagrees with `value`."""
        raise NotImplementedError

    def construct(self):
        rows, columns = len(self.CELLS), len(self.CELLS[0])
        labels = [math(text, self.FONT) for text in [*self.LABELS, self.ANSWER]]
        widest = max(label.width for label in labels)

        # Columns sit either side of the middle, then the whole table slides so
        # the row labels on the left and the dots on the right balance.
        xs = [(j - (columns - 1) / 2) * self.PITCH for j in range(columns)]
        shift = (widest + 0.3 - self.PITCH) / 2
        xs = [x + shift for x in xs]
        edge, tail = xs[0] - 0.3, xs[-1] + self.PITCH

        head = self.STEP if self.HEADERS else 0.0
        drop = (0.62, 0.45, 0.55)  # to the vertical dots, the rule, the answer
        top = (head + (rows - 1) * self.STEP + sum(drop)) / 2 - head
        ys = [top - i * self.STEP for i in range(rows)]
        dots_y = ys[-1] - drop[0]
        rule_y, answer_y = dots_y - drop[1], dots_y - drop[1] - drop[2]

        if self.HEADERS:
            self.add(VGroup(*(math(t, self.FONT).move_to(point(xs[j], top + head))
                              for j, t in enumerate(self.HEADERS))))

        cells = []
        for i, row in enumerate(self.CELLS):
            drawn = [math(value, self.FONT).move_to(point(xs[j], ys[i])) for j, value in enumerate(row)]
            cells.append(drawn)
            self.play(
                FadeIn(
                    VGroup(labels[i].next_to(point(edge, ys[i]), LEFT, buff=0), *drawn,
                           math(r"\cdots", 26).move_to(point(tail, ys[i]))),
                    shift=RIGHT * 0.16,
                ),
                run_time=0.3,
            )

        self.play(
            FadeIn(
                VGroup(
                    math(r"\vdots", 26).move_to(point(edge - widest / 2, dots_y)),
                    Line(point(edge - widest - 0.15, rule_y), point(tail + 0.3, rule_y))
                    .set_stroke(INK, width=HAIRLINE, opacity=0.45),
                    labels[-1].set_color(ACCENT).next_to(point(edge, answer_y), LEFT, buff=0),
                    math(r"\cdots", 26, ACCENT).move_to(point(tail, answer_y)),
                )
            ),
            run_time=0.35,
        )
        self.wait(0.4)

        for i in range(rows):
            found = self.CELLS[i][i]
            # Swapped in rather than morphed: growing one glyph into another
            # passes through shapes that are neither, and that is visible here.
            lit = math(rf"\boldsymbol{{{found}}}", self.FONT, ACCENT).move_to(cells[i][i])
            cells[i][i].set_opacity(0)
            self.add(lit)
            self.play(
                FadeIn(marked(lit)),
                FadeIn(math(rf"\boldsymbol{{{self.flip(found)}}}", self.FONT, ACCENT)
                       .move_to(point(xs[i], answer_y)), scale=0.7),
                labels[i].animate.set_color(ACCENT),
                run_time=0.4,
            )
            self.play(labels[i].animate.set_color(INK), run_time=0.12)

        self.wait(0.7)


class DiagonalArgument(Diagonalisation):
    """Cantor's diagonal, walked down a list of reals that was supposed to be
    complete.

    Each step changes one digit of one number, and that single digit is enough
    to rule out the whole row it came from.
    """

    file = "diagonal-argument"

    #: Five listed reals, five digits each. Three of the diagonal digits are 5,
    #: so both branches of the rule are exercised.
    CELLS = [list(row) for row in ("37104", "65293", "14086", "92751", "48365")]
    LABELS = [rf"x_{{{i + 1}}} = 0." for i in range(5)]
    ANSWER = "y = 0."

    def flip(self, value: str) -> str:
        return "5" if value != "5" else "4"


class PowerSetDiagonal(Diagonalisation):
    """Cantor's theorem as the same table, with membership where the digits were.

    Each row is the subset one element was assigned and each column asks about
    one element, so answering the opposite down the diagonal builds a subset
    that disagrees with every row about one element: its own.
    """

    file = "power-set-diagonal"

    #: f(a_1) = {a_1, a_3}, f(a_2) = {a_3}, f(a_3) holds all four, f(a_4) = {a_2}.
    CELLS = [
        [r"\in", r"\notin", r"\in", r"\notin"],
        [r"\notin", r"\notin", r"\in", r"\notin"],
        [r"\in", r"\in", r"\in", r"\in"],
        [r"\notin", r"\in", r"\notin", r"\notin"],
    ]
    LABELS = [rf"f(a_{{{i + 1}}})" for i in range(4)]
    HEADERS = [rf"a_{{{j + 1}}}" for j in range(4)]
    ANSWER = "D"

    def flip(self, value: str) -> str:
        return r"\notin" if value == r"\in" else r"\in"
