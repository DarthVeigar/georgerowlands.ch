"""Drawing primitives used by more than one figure module.

These are the shapes the vault's pages keep reaching for: a set as an oval of
labelled elements, a relation as a matrix or a digraph, a poset as a Hasse
diagram, and a pair of axes. Keeping them here rather than in whichever page
happened to need one first is what lets a function be drawn as the relation it
is, and an equivalence relation as the relation it is.

The layout of any particular figure stays in its own module. Only the pieces
belong here.
"""

from __future__ import annotations

import numpy as np
from manim import (
    LEFT,
    PI,
    RIGHT,
    UP,
    Arc,
    Arrow,
    Axes,
    Circle,
    DoubleArrow,
    Ellipse,
    Line,
    Matrix,
    VGroup,
)

from figure import Figure, fit, point
from theme import ACCENT, INK, STROKE_THIN, math, name, outline, text

Pair = tuple[int, int]

NODE_R = 0.42

#: Panel captions share one height rather than following each panel's own
#: extent, which depends on how its arrows happen to run.
CAPTION_Y = -1.6


# --- sets drawn as ovals of elements ------------------------------------------


def oval(items: list[str], centre: np.ndarray, tag: str, height: float = 3.1) -> tuple[VGroup, list]:
    """A set drawn as an oval of labelled elements, with its name above.

    Returns the drawing and the element labels, so a caller can colour one,
    draw an arrow from it, or fit an outline around a few of them.
    """
    shell = outline(Ellipse(width=1.25, height=height).move_to(centre), STROKE_THIN)
    group = VGroup(shell, name(tag, 34).next_to(shell, UP, buff=0.18))
    spots = []
    for k, item in enumerate(items):
        spot = centre + point(0, (len(items) - 1) / 2 * 0.62 - k * 0.62)
        label = math(item, 28).move_to(spot)
        spots.append(label)
        group.add(label)
    return group, spots


def link(source, target, accent: bool = False) -> Arrow:
    """One arrow of a mapping diagram, from an element to an element.

    Each end leaves from the side facing the other, so an arrow drawn back from
    the right-hand set reads as cleanly as one drawn out from the left.
    """
    rightwards = target.get_center()[0] >= source.get_center()[0]
    tail = source.get_right() if rightwards else source.get_left()
    head = target.get_left() if rightwards else target.get_right()
    arrow = Arrow(tail, head, buff=0.16, tip_length=0.16)
    return arrow.set_color(ACCENT if accent else INK).set_stroke(width=2.0)


def mapping(
    pairs: list[Pair],
    inputs: list[str],
    outputs: list[str],
    centre: np.ndarray,
    height: float = 2.5,
    accents: frozenset[Pair] = frozenset(),
    tags: tuple[str, str] = ("A", "B"),
) -> tuple[VGroup, list, list]:
    """Two ovals joined by one arrow per pair."""
    left, from_a = oval(inputs, centre + LEFT * 1.15, tags[0], height)
    right, to_b = oval(outputs, centre + RIGHT * 1.15, tags[1], height)
    arrows = VGroup(*(link(from_a[i], to_b[j], accent=(i, j) in accents) for i, j in pairs))
    return VGroup(left, right, arrows), from_a, to_b


# --- relations drawn as matrices and digraphs ---------------------------------


def matrix_of(rows: list[list[int]], accents: set[Pair] = frozenset()) -> VGroup:
    """A relation matrix with its row and column headers.

    Accented cells are the ones the property under discussion constrains, which
    is what turns the matrix from a table into something to look *at*.
    """
    labels = [str(k + 1) for k in range(len(rows))]
    grid = Matrix(
        [[str(value) for value in row] for row in rows],
        h_buff=0.95,
        v_buff=0.8,
        bracket_h_buff=0.12,
        element_to_mobject_config={"font_size": 34},
    )
    grid.set_color(INK)
    for i, row in enumerate(rows):
        for j in range(len(row)):
            if (i, j) in accents:
                grid.get_entries()[i * len(row) + j].set_color(ACCENT)

    # Headers sit against the grid's outer edge rather than against a row or a
    # column, which would put them under the brackets.
    headers = VGroup()
    above, beside = grid.get_top()[1] + 0.34, grid.get_left()[0] - 0.42
    for j, label in enumerate(labels):
        headers.add(math(label, 28).move_to(point(grid.get_columns()[j].get_center()[0], above)))
    for i, label in enumerate(labels):
        headers.add(math(label, 28).move_to(point(beside, grid.get_rows()[i].get_center()[1])))
    return VGroup(grid, headers)


def loop_at(centre: np.ndarray, outward: np.ndarray, accent: bool = False) -> Arc:
    """A self-loop, hung on the far side of its node from the rest of the graph
    so it does not collide with the arrows arriving there."""
    bearing = np.arctan2(outward[1], outward[0])
    arc = Arc(radius=0.3, start_angle=bearing + 1.2 * PI, angle=1.6 * PI, arc_center=centre + 0.62 * outward)
    arc.set_stroke(ACCENT if accent else INK, width=2.4 if accent else 2.0)
    arc.add_tip(tip_length=0.17)
    return arc


def digraph_of(
    positions: tuple[np.ndarray, ...],
    edges: set[Pair],
    accents: set[Pair] = frozenset(),
    labels: tuple[str, ...] | None = None,
) -> VGroup:
    """Nodes as circles, pairs as arrows, and (a, a) as a loop.

    `labels` names the nodes when they are not simply 1 to n, which is what a
    graph drawn for one part of a larger set needs.
    """
    middle = np.mean(positions, axis=0)
    graph = VGroup()
    for start, end in sorted(edges):
        lit = (start, end) in accents
        colour, width = (ACCENT, 2.8) if lit else (INK, 2.0)
        if start == end:
            away = positions[start] - middle
            graph.add(loop_at(positions[start], away / np.linalg.norm(away), lit))
        elif (end, start) in edges and start < end:
            arrow = DoubleArrow(positions[start], positions[end], buff=NODE_R + 0.04, tip_length=0.18)
            graph.add(arrow.set_color(colour).set_stroke(width=width))
        elif (end, start) not in edges:
            arrow = Arrow(positions[start], positions[end], buff=NODE_R + 0.04, tip_length=0.18)
            graph.add(arrow.set_color(colour).set_stroke(width=width))

    names = labels or tuple(str(k + 1) for k in range(len(positions)))
    for index, spot in enumerate(positions):
        graph.add(outline(Circle(radius=NODE_R).move_to(spot), STROKE_THIN))
        graph.add(math(names[index], 30).move_to(spot))
    return graph


def hasse_of(
    places: dict[str, np.ndarray],
    covers: list[tuple[str, str]],
    accents: frozenset[str] = frozenset(),
    size: float = 28,
) -> VGroup:
    """Labels at their positions, joined by an edge for each cover.

    No arrowheads: a Hasse diagram lets height carry the direction. Each edge
    is trimmed along its own direction rather than by a fixed vertical gap, so
    a steep edge and a shallow one clear their labels equally.
    """
    edges = VGroup()
    for lower, upper in covers:
        start, end = places[lower], places[upper]
        along = (end - start) / np.linalg.norm(end - start)
        edges.add(Line(start + along * 0.34, end - along * 0.34))
    edges.set_stroke(INK, width=1.8, opacity=0.7)

    labels = VGroup(
        *(math(t, size, ACCENT if t in accents else INK).move_to(spot) for t, spot in places.items())
    )
    return VGroup(edges, labels)


# --- arranging and captioning --------------------------------------------------


def side_by_side(left: VGroup, right: VGroup, gap: float = 1.3) -> VGroup:
    """Two drawings of one object, shown together."""
    right.next_to(left, RIGHT, buff=gap)
    return VGroup(left, right).move_to(point(0, 0))


def caption(words: str, centre_x: float, accent: bool = False) -> VGroup:
    """The one word saying which case a panel is."""
    return text(words, 26, ACCENT if accent else INK).move_to(point(centre_x, CAPTION_Y))


def divider(height: float = 2.1) -> Line:
    """The rule between two panels."""
    return Line(point(0, height), point(0, -height)).set_stroke(INK, width=1, opacity=0.35)


def two_panels(left: VGroup, right: VGroup, words: tuple[str, str], figure: Figure) -> VGroup:
    """A holds-and-fails pair, captioned on one baseline and fitted."""
    return fit(
        VGroup(left, right, divider(), caption(words[0], -2.6), caption(words[1], 2.6, accent=True)),
        figure,
    )


# --- plots ---------------------------------------------------------------------


def plot_axes(x_range: list[float], y_range: list[float], length: float = 4.2, height: float | None = None) -> Axes:
    """Axes styled to match everything else, with tips and small ticks.

    `height` defaults to `length`. Passing it lets an axis run further than the
    other without changing the scale, which is how a figure crops away empty
    space while keeping angles true.
    """
    axes = Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=length,
        y_length=length if height is None else height,
        tips=True,
        axis_config={"stroke_width": 2.0, "tip_length": 0.18, "include_ticks": True, "tick_size": 0.06},
    )
    axes.set_color(INK)
    return axes
