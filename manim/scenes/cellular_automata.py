"""Figures for the vault's `cellular-automata` page.

Every picture is the output of the rule that the page describes. A filled purple cell is black or alive. Orange marks
what the current step looks at or what it changes.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Collection, Iterable
from itertools import product

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Line, Polygon, Rectangle, Square, VGroup, VMobject

from figure import Animated, Figure, fit, point
from shapes import arrow
from theme import ACCENT, HAIRLINE, INK, SECOND, STROKE, STROKE_MID, STROKE_THIN, math, text

Cell = tuple[int, int]

# The eight neighbours of a cell, relative to the cell itself.
AROUND = [step for step in product((-1, 0, 1), repeat=2) if step != (0, 0)]


def elementary(rule: int, start: Collection[int], steps: int) -> list[set[int]]:
    """The black cells of a row after every step. Bit 4l + 2c + r of the rule is the next state of the cell."""
    rows = [set(start)]
    for _ in range(steps):
        now = rows[-1]
        near = {c + d for c in now for d in (-1, 0, 1)}
        rows.append({c for c in near if rule >> (4 * (c - 1 in now) + 2 * (c in now) + (c + 1 in now)) & 1})
    return rows


def life(alive: Collection[Cell]) -> set[Cell]:
    """One step of the Game of Life. A cell is (column, row), and the rows are counted downwards."""
    count = Counter((x + dx, y + dy) for x, y in alive for dx, dy in AROUND)
    return {cell for cell, n in count.items() if n == 3 or (n == 2 and cell in alive)}


def filled(cells: Iterable[Cell], size: float, corner: np.ndarray, colour: str = ACCENT, opacity: float = 0.85,
           gap: float = 0.0) -> VMobject:
    """All cells as one shape, with the top left corner of cell (0, 0) at `corner`."""
    shape = VMobject().set_stroke(width=0).set_fill(colour, opacity=opacity)
    for x, y in sorted(cells):
        left, right = corner[0] + size * (x + gap), corner[0] + size * (x + 1 - gap)
        top, bottom = corner[1] - size * (y + gap), corner[1] - size * (y + 1 - gap)
        corners = point(left, top), point(right, top), point(right, bottom), point(left, bottom)
        shape.add_subpath(Polygon(*corners).points)
    return shape


def lattice(columns: int, rows: int, size: float, corner: np.ndarray) -> VGroup:
    lines = VGroup()
    for x in range(columns + 1):
        lines.add(Line(corner + point(size * x, 0), corner + point(size * x, -size * rows)))
    for y in range(rows + 1):
        lines.add(Line(corner + point(0, -size * y), corner + point(size * columns, -size * y)))
    return lines.set_stroke(INK, width=HAIRLINE, opacity=0.6)


class Neighbourhoods(Figure):
    """The cells that the orange cell looks at. The faded cells are added when the radius goes from one to two."""

    file = "neighbourhoods"
    size = (720, 290)
    frame_h = 4.4

    def construct(self):
        count, side, gap = 7, 0.42, 0.85
        middle = count // 2
        square = set(product(range(-2, 3), repeat=2)) - {(0, 0)}
        manhattan = {step: abs(step[0]) + abs(step[1]) for step in square}
        largest = {step: max(abs(step[0]), abs(step[1])) for step in square}
        # A cell that turns black next to a black cell grows into exactly these shapes, one radius per step.
        for distance in (manhattan, largest):
            near = {step for step, d in distance.items() if d == 1}
            black = {(0, 0)}
            for radius in (1, 2):
                black |= {(x + dx, y + dy) for x, y in black for dx, dy in near}
                assert black - {(0, 0)} == {step for step, d in distance.items() if d <= radius}
        # Only the cells on the left, as for a fire with wind from that side.
        wind = {(-1, -1): 1, (-1, 0): 1, (-1, 1): 1, (-2, 0): 1}
        panels = VGroup()
        for distance, words in ((largest, "Moore"), (manhattan, "von Neumann"), (wind, "wind from the left")):
            corner, drawn = point(0, 0), VGroup()
            for radius, opacity in ((1, 0.85), (2, 0.32)):
                cells = {(x + middle, y + middle) for (x, y), d in distance.items() if d == radius}
                drawn.add(filled(cells, side, corner, opacity=opacity, gap=0.06))
            drawn.add(filled({(middle, middle)}, side, corner, SECOND, gap=0.06), lattice(count, count, side, corner))
            panels.add(drawn.add(text(words, 28).move_to(point(side * count / 2, -side * count - 0.35))))
        self.add(fit(panels.arrange(RIGHT, buff=gap, aligned_edge=UP), self))


class RowUpdate(Figure):
    """One step of rule 90, with the three cells that one new cell depends on, and the rule for all eight cases."""

    file = "row-update"
    size = (700, 340)
    frame_h = 5.6

    def construct(self):
        now = {1, 2, 5, 7, 8}
        after = elementary(90, now, 1)[1]
        looked, columns, side = 3, 11, 0.62
        case = (looked - 1 in now, looked in now, looked + 1 in now)
        assert case == (True, False, False) and looked in after
        left = -side * columns / 2
        drawn = VGroup()
        for cells, top, words in ((now, 2.4, r"step $t$"), (after, 0.95, r"step $t + 1$")):
            corner = point(left, top)
            drawn.add(filled({(c, 0) for c in cells if 0 <= c < columns}, side, corner, gap=0.08))
            drawn.add(lattice(columns, 1, side, corner).set_stroke(width=STROKE_THIN, opacity=1))
            drawn.add(text(words, 28).next_to(point(left, top - side / 2), LEFT, buff=0.35))
        parents = Rectangle(width=3 * side, height=side).move_to(point(left + side * (looked + 0.5), 2.4 - side / 2))
        child = Square(side).move_to(point(left + side * (looked + 0.5), 0.95 - side / 2))
        drawn.add(parents.set_stroke(SECOND, width=STROKE + 1), child.set_stroke(SECOND, width=STROKE + 1))
        drawn.add(arrow(parents.get_bottom(), child.get_top(), color=SECOND, width=STROKE, buff=0.08))

        small, pitch = 0.3, 1.24
        for k, bits in enumerate(product((True, False), repeat=3)):
            index = 4 * bits[0] + 2 * bits[1] + bits[2]
            becomes = bool(90 >> index & 1)
            middle = pitch * (k - 3.5)
            corner = point(middle - 1.5 * small, -0.75)
            under = point(middle - 0.5 * small, -0.75 - 1.45 * small)
            block = VGroup(filled({(i, 0) for i, bit in enumerate(bits) if bit}, small, corner, gap=0.08),
                           lattice(3, 1, small, corner).set_stroke(width=STROKE_THIN, opacity=1),
                           filled({(0, 0)} if becomes else (), small, under, gap=0.08),
                           lattice(1, 1, small, under).set_stroke(width=STROKE_THIN, opacity=1),
                           math(str(int(becomes)), 30, ACCENT if becomes else INK).move_to(point(middle, -1.85)))
            drawn.add(block)
            if bits == case:
                ring = Rectangle(width=4.1 * small, height=1.62).move_to(point(middle, -1.35))
                drawn.add(ring.set_stroke(SECOND, width=STROKE_MID))
        drawn.add(math(r"01011010_2 = 90", 30).move_to(point(0, -2.6)))
        assert int("01011010", 2) == 90
        self.add(fit(drawn, self))


class TwoRules(Figure):
    """Rule 90 and rule 30 from a single black cell. Every row is one step."""

    file = "rule-90-and-30"
    size = (760, 270)
    frame_h = 3.9

    def construct(self):
        steps = 63
        cell = 5.0 / (2 * steps + 1)
        panels = VGroup()
        for rule in (90, 30):
            rows = elementary(rule, {0}, steps)
            if rule == 90:
                # Pascal's triangle modulo 2.
                line = [1]
                for t, row in enumerate(rows):
                    assert row == {2 * k - t for k, value in enumerate(line) if value % 2}
                    line = [1, *(a + b for a, b in zip(line, line[1:], strict=False)), 1]
            cells = {(c + steps, t) for t, row in enumerate(rows) for c in row}
            panel = VGroup(filled(cells, cell, point(0, 0)))
            panels.add(panel.add(text(f"rule {rule}", 28).next_to(panel, DOWN, buff=0.22)))
        panels.arrange(RIGHT, buff=0.7, aligned_edge=UP)
        time = arrow(panels.get_corner(UP + LEFT) + point(-0.3, 0), panels.get_corner(UP + LEFT) + point(-0.3, -1.3))
        self.add(fit(VGroup(panels, time, text("time", 26).rotate(np.pi / 2).next_to(time, LEFT, buff=0.12)), self,
                     margin=0.12))


class LifeUpdate(Figure):
    """One step of the Game of Life on three cells in a row, with the number of living neighbours of every cell."""

    file = "life-update"
    size = (640, 300)
    frame_h = 5.0

    def construct(self):
        now = {(1, 2), (2, 2), (3, 2)}
        after = life(now)
        assert after == {(2, 1), (2, 2), (2, 3)} and life(after) == now
        side, panels = 0.78, VGroup()
        for cells, counted, words in ((now, True, "step $t$"), (after, False, "step $t + 1$")):
            corner, drawn = point(0, 0), VGroup()
            drawn.add(filled(cells, side, corner, opacity=0.35 if counted else 0.85, gap=0.06))
            drawn.add(lattice(5, 5, side, corner).set_stroke(width=STROKE_THIN))
            if counted:
                for x, y in product(range(5), repeat=2):
                    near = sum((x + dx, y + dy) in now for dx, dy in AROUND)
                    changes = ((x, y) in now) != ((x, y) in after)
                    spot = corner + point(side * (x + 0.5), -side * (y + 0.5))
                    colour = SECOND if changes else ACCENT if (x, y) in now else INK
                    drawn.add(math(str(near), 32, colour).move_to(spot))
                    if changes:
                        drawn.add(Square(0.86 * side).move_to(spot).set_stroke(SECOND, width=STROKE))
            panels.add(drawn.add(text(words, 28).next_to(drawn, DOWN, buff=0.25)))
        panels.arrange(RIGHT, buff=1.9, aligned_edge=UP)
        middle = panels[0].get_right() + panels[1].get_left()
        height = panels[1][1].get_center()[1]
        between = point(middle[0] / 2, height)
        self.add(fit(VGroup(panels, arrow(between + 0.55 * LEFT, between + 0.55 * RIGHT)), self))


class LifePatterns(Animated):
    """A still life, an oscillator and a spaceship, all stepped by the same rule."""

    file = "life-patterns"
    size = (680, 280)
    frame_h = 4.4
    fps = 3
    hold_ms = 600

    def construct(self):
        block = {(3, 3), (4, 3), (3, 4), (4, 4)}
        blinker = {(3, 4), (4, 4), (5, 4)}
        glider = {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}
        assert life(block) == block and life(life(blinker)) == blinker
        moved = glider
        for _ in range(4):
            moved = life(moved)
        assert moved == {(x + 1, y + 1) for x, y in glider}
        side, gap, count = 0.33, 0.75, 9
        # The glider crosses its grid once, from the top left to the bottom right corner.
        panels = [("block", block), ("blinker", blinker), ("glider", glider)]
        still, corners, x = VGroup(), [], 0.0
        for name, _ in panels:
            corners.append(point(x, 0))
            grid = lattice(count, count, side, corners[-1])
            still.add(grid, text(name, 28).move_to(point(x + side * count / 2, -side * count - 0.32)))
            x += side * count + gap
        shift = -still.get_center() + point(0, 0.35)
        still.shift(shift)
        self.add(still)
        states = [cells for _, cells in panels]
        for t in range(25):
            frame = VGroup(*(filled(cells, side, corner + shift, gap=0.05)
                             for cells, corner in zip(states, corners, strict=True)))
            frame.add(text(f"step {t}", 26).move_to(point(0, -1.93)))
            assert all(0 <= a < count and 0 <= b < count for cells in states for a, b in cells)
            self.add(frame)
            self.wait(1 / self.fps)
            self.remove(frame)
            states = [life(cells) for cells in states]


def gliders(alive: Collection[Cell]) -> set[Cell]:
    """The cells of every separate group that is itself again after four steps, one cell further right and down."""
    left, found = set(alive), set()
    while left:
        group = {left.pop()}
        edge = list(group)
        while edge:
            x, y = edge.pop()
            new = {(x + dx, y + dy) for dx, dy in AROUND} & left
            left -= new
            group |= new
            edge += new
        if life(life(life(life(group)))) == {(x + 1, y + 1) for x, y in group}:
            found |= group
    return found


class GliderGun(Animated):
    """The glider gun. After 30 steps the gun looks the same again and there is one more glider."""

    file = "glider-gun"
    size = (720, 400)
    frame_h = 5.0
    fps = 10
    hold_ms = 0

    GUN = """
........................O...........
......................O.O...........
............OO......OO............OO
...........O...O....OO............OO
OO........O.....O...OO..............
OO........O...O.OO....O.O...........
..........O.....O.......O...........
...........O...O....................
............OO......................
"""

    def construct(self):
        columns, rows, warm = 52, 28, 300
        gun = {(x + 2, y + 1) for y, line in enumerate(self.GUN.split()) for x, sign in enumerate(line) if sign == "O"}

        def seen(cells: Collection[Cell]) -> set[Cell]:
            return {(x, y) for x, y in cells if 0 <= x < columns and 0 <= y < rows}

        cells, sizes = gun, []
        for t in range(warm):
            if t % 30 == 0:
                sizes.append(len(cells))
            cells = life(cells)
        assert all(b - a == 5 for a, b in zip(sizes[1:], sizes[2:], strict=False)), sizes  # one glider has five cells
        side = 8.6 / columns
        corner = point(-4.3, side * rows / 2)
        frame = Rectangle(width=side * columns, height=side * rows).set_stroke(INK, width=HAIRLINE, opacity=0.6)
        self.add(frame)
        first = seen(cells)
        for _ in range(30):
            flying = gliders(cells)
            shape = VGroup(filled(seen(cells - flying), side, corner, gap=0.06),
                           filled(seen(flying), side, corner, SECOND, gap=0.06))
            self.add(shape)
            self.wait(1 / self.fps)
            self.remove(shape)
            cells = life(cells)
        assert seen(cells) == first  # so the loop has no jump
