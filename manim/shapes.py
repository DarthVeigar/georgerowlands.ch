"""Drawing primitives used by more than one figure module.

These are the shapes the vault's pages keep reaching for: a set as an oval of
labelled elements, a relation as a matrix or a digraph, a poset as a Hasse
diagram, and the coordinate systems. Keeping them here rather than in whichever
page happened to need one first is what lets a function be drawn as the
relation it is, and an equivalence relation as the relation it is.

Anything with an arrowhead goes through `arrow`, `curved_arrow` or the axis
style below, so every head in every figure is the same filled triangle at the
same size. Coordinate systems are manim's own (`Axes`, `NumberPlane`,
`ComplexPlane`) restyled once in `AXIS_STYLE`; digraphs and Hasse diagrams stay
hand-rolled because manim's `Graph` cannot draw the things these figures are
about (self-loops, merged two-way arrows, edges trimmed clear of bare labels).

The layout of any particular figure stays in its own module. Only the pieces
belong here.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Arc,
    ArcBetweenPoints,
    Arrow,
    Axes,
    Circle,
    ComplexPlane,
    DashedLine,
    Dot,
    DoubleArrow,
    Ellipse,
    Line,
    Matrix,
    NumberPlane,
    Polygon,
    RoundedRectangle,
    VGroup,
    VMobject,
)

from figure import Figure, fit, point
from theme import (
    ACCENT,
    DOT_R,
    GUIDE,
    HAIRLINE,
    INK,
    STROKE,
    STROKE_MID,
    STROKE_THIN,
    TIP,
    math,
    name,
    outline,
    text,
)

Pair = tuple[int, int]

NODE_R = 0.42

#: Panel captions share one height rather than following each panel's own
#: extent, which depends on how its arrows happen to run.
CAPTION_Y = -1.6


# --- arrows and guides, one style for all of them -----------------------------


def arrow(start: np.ndarray, end: np.ndarray, *, color: str = INK, width: float = STROKE_MID,
          buff: float = 0.0, both: bool = False) -> Arrow:
    """A straight arrow with the standard head.

    The length-ratio caps are lifted so a short arrow keeps the same head and
    stroke as a long one; consistency across figures is the whole point.
    set_color rather than set_stroke, so the head's fill is coloured too.
    """
    kind = DoubleArrow if both else Arrow
    drawn = kind(
        start,
        end,
        buff=buff,
        tip_length=TIP,
        max_tip_length_to_length_ratio=0.5,
        max_stroke_width_to_length_ratio=25.0,
    )
    return drawn.set_color(color).set_stroke(width=width)


def curved_arrow(start: np.ndarray, end: np.ndarray, angle: float, *, color: str = INK,
                 width: float = STROKE_THIN, opacity: float = 1.0) -> ArcBetweenPoints:
    """An arc between two points with the standard head, for cyclic steps.

    Stroke is set before the tip is added: a tip added first keeps its own
    default colour and comes out as an empty outline.
    """
    arc = ArcBetweenPoints(start, end, angle=angle)
    arc.set_stroke(color, width=width, opacity=opacity)
    # Width as well as length: add_tip on a bare arc falls back to manim's
    # oversized default width, which is what made curved heads squat.
    arc.add_tip(tip_length=TIP, tip_width=TIP)
    return arc


def guide(start: np.ndarray, end: np.ndarray, *, color: str = INK, opacity: float = 0.5) -> DashedLine:
    """A dashed guide: construction lines, mirrors, dropped coordinates."""
    return DashedLine(start, end).set_stroke(color, width=GUIDE, opacity=opacity)


# --- data-flow diagrams --------------------------------------------------------


def box(label: VMobject, centre: np.ndarray, *, width: float | None = None, height: float = 0.62,
        color: str = INK, fill: float = 0.0) -> VGroup:
    """A labelled step in a data-flow diagram: a rounded box around its label.

    The box grows to its label unless `width` is given, so a row of steps can
    share one width and line up. A faint fill in the stroke colour marks a box
    as the one the figure is about.
    """
    wide = width if width is not None else label.width + 0.4
    frame = RoundedRectangle(width=wide, height=height, corner_radius=0.1).move_to(centre)
    frame.set_stroke(color, width=STROKE_THIN).set_fill(color, opacity=fill)
    return VGroup(frame, label.move_to(centre))


def flow(source: VMobject, target: VMobject, *, color: str = INK, buff: float = 0.1) -> Arrow:
    """An arrow between two boxes, leaving and entering on the sides facing
    each other, whether the step runs across or down."""
    offset = target.get_center() - source.get_center()
    if abs(offset[0]) >= abs(offset[1]):
        forward = offset[0] > 0
        tail = source.get_right() if forward else source.get_left()
        head = target.get_left() if forward else target.get_right()
    else:
        downward = offset[1] < 0
        tail = source.get_bottom() if downward else source.get_top()
        head = target.get_top() if downward else target.get_bottom()
    return arrow(tail, head, color=color, buff=buff)


def route(points: Sequence[np.ndarray], *, color: str = INK, width: float = STROKE_MID) -> VGroup:
    """An arrow that turns corners: straight runs through `points`, with the
    standard head on the last run only, for a wire that has to go around a box."""
    runs = VGroup(*(Line(a, b).set_stroke(color, width=width) for a, b in zip(points[:-2], points[1:-1], strict=True)))
    return VGroup(runs, arrow(points[-2], points[-1], color=color, width=width))


def network(label: VMobject, centre: np.ndarray, *, length: float = 1.8, wide: float = 2.4, narrow: float = 1.2,
            widening: bool = False, color: str = INK, fill: float = 0.0) -> VGroup:
    """A neural network drawn the usual way, as a trapezoid: narrowing when it
    compresses (an encoder, a discriminator), widening when it expands (a
    decoder, a generator). The label sits in its middle."""
    left, right = (narrow, wide) if widening else (wide, narrow)
    x, y = centre[0], centre[1]
    shape = Polygon(
        point(x - length / 2, y + left / 2),
        point(x + length / 2, y + right / 2),
        point(x + length / 2, y - right / 2),
        point(x - length / 2, y - left / 2),
    ).round_corners(0.08)
    shape.set_stroke(color, width=STROKE_THIN).set_fill(color, opacity=fill)
    return VGroup(shape, label.move_to(centre))


def stacked(*parts: VMobject) -> VGroup:
    """Lines of a label stacked and centred, such as a step's name over its formula."""
    return VGroup(*parts).arrange(DOWN, buff=0.18)


def step_boxes(contents: list[tuple[VMobject, float]], pad: float = 0.45) -> list[VGroup]:
    """A row of boxes, one per (label, x), each as wide as its label and all as
    tall as the tallest one needs, so arrows between them leave and land level."""
    tall = max(label.height for label, _ in contents) + pad
    return [box(label, point(x, 0), width=label.width + 0.5, height=tall) for label, x in contents]


def two_step_loop(first: VGroup, second: VGroup, handed: VMobject, returned: VMobject, *,
                  color: str = ACCENT, bend: float = 0.9) -> VGroup:
    """Two steps run in turn: an arc over the top carries the first step's
    result to the second, and one under the bottom carries the second's back.
    The two hand-offs are labelled with what passes along them."""
    over = curved_arrow(first.get_top() + RIGHT * 0.25, second.get_top() + LEFT * 0.25, -bend, color=color,
                        width=STROKE_MID)
    under = curved_arrow(second.get_bottom() + LEFT * 0.25, first.get_bottom() + RIGHT * 0.25, -bend, color=color,
                         width=STROKE_MID)
    handed.next_to(over, UP, buff=0.08)
    returned.next_to(under, DOWN, buff=0.08)
    return VGroup(over, under, handed, returned)


# --- coordinate systems, manim's own restyled once ----------------------------

#: One axis style for every coordinate system, so an axis in one figure is an
#: axis in all of them: same stroke, same ticks, same tip as `arrow`. NumberLine
#: sizes its tip with `tip_width`/`tip_height`, not `tip_length`; passing the
#: wrong key is silently ignored and falls back to manim's oversized default.
AXIS_STYLE = {
    "stroke_width": STROKE_THIN,
    "include_ticks": True,
    "tick_size": 0.06,
    "include_tip": True,
    "tip_width": TIP,
    "tip_height": TIP,
}

#: How the background grid of a plane is drawn, faint under everything else.
GRID_STYLE = {"stroke_color": INK, "stroke_width": HAIRLINE}


def plot_axes(x_range: list[float], y_range: list[float], length: float = 4.2, height: float | None = None) -> Axes:
    """Plain axes for a function graph.

    `height` defaults to `length`. Passing it lets an axis run further than the
    other without changing the scale, which is how a figure crops away empty
    space while keeping angles true.
    """
    axes = Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=length,
        y_length=length if height is None else height,
        axis_config=dict(AXIS_STYLE),
    )
    axes.set_color(INK)
    return axes


Span = tuple[float, float]


def number_grid(across: Span, up: Span | None = None, unit: float = 1.0, grid_opacity: float = 0.3) -> NumberPlane:
    """The plane as manim's NumberPlane: themed axes over a faint unit grid.

    One `unit` fixes the screen length of 1 on both axes, so the scale stays
    uniform however far each axis runs and an angle on the page is the angle in
    the data. Giving the axes different spans is then just cropping: it trims a
    stretch of axis nothing is drawn on.
    """
    up = up or across
    plane = NumberPlane(
        x_range=[*across, 1],
        y_range=[*up, 1],
        x_length=(across[1] - across[0]) * unit,
        y_length=(up[1] - up[0]) * unit,
        axis_config=dict(AXIS_STYLE),
        background_line_style=dict(GRID_STYLE, stroke_opacity=grid_opacity),
        faded_line_ratio=0,
    )
    plane.axes.set_color(INK)
    return plane


def complex_plane(across: Span = (-3.0, 3.0), up: Span | None = None, unit: float = 0.73,
                  grid_opacity: float = 0.22) -> ComplexPlane:
    """The complex plane, with Re and Im named and `n2p` taking a complex number.

    Built on manim's ComplexPlane so positions come straight from the numbers,
    at one uniform `unit` for the same reason as `number_grid`: half the
    complex figures are about angles, and a stretched axis would quietly
    misdraw every one of them.
    """
    up = up or across
    plane = ComplexPlane(
        x_range=[*across, 1],
        y_range=[*up, 1],
        x_length=(across[1] - across[0]) * unit,
        y_length=(up[1] - up[0]) * unit,
        axis_config=dict(AXIS_STYLE),
        background_line_style=dict(GRID_STYLE, stroke_opacity=grid_opacity),
        faded_line_ratio=0,
    )
    plane.axes.set_color(INK)
    plane.add(
        math(r"\mathrm{Re}", 24).next_to(plane.x_axis.get_end(), DOWN + RIGHT, buff=0.08),
        math(r"\mathrm{Im}", 24).next_to(plane.y_axis.get_end(), UP + LEFT, buff=0.08),
    )
    return plane


def at(value: float, unit: float = 1.0, y: float = 0.0) -> np.ndarray:
    """Where a real number sits on a line drawn by `real_line`."""
    return point(value * unit, y)


def endpoint(spot: np.ndarray, included: bool, colour: str = ACCENT) -> VMobject:
    """A filled dot where a value belongs to a set, a hollow ring where it does not.

    The ring is left unpainted rather than filled with the background, since
    these figures are transparent and there is no background colour to use. A
    line reaching a hollow end is trimmed to the ring instead of running under it.
    """
    if included:
        return Dot(spot, radius=DOT_R, color=colour)
    return Circle(radius=DOT_R).move_to(spot).set_stroke(colour, width=STROKE_THIN).set_fill(opacity=0)


#: An endpoint is in the set, out of it, or infinitely far off.
IN, OUT, AWAY = "in", "out", "away"


def stretch(left: np.ndarray, right: np.ndarray, kinds: tuple[str, str], colour: str = ACCENT,
            reach: float = 0.9) -> VGroup:
    """One interval drawn between two positions, with the marks its ends deserve.

    An infinite end runs past the position given and finishes in an arrowhead,
    an excluded end stops at its ring, and an included end runs into its dot.
    """
    away = [left - point(reach, 0), right + point(reach, 0)]
    start = away[0] if kinds[0] == AWAY else left + point(DOT_R if kinds[0] == OUT else 0, 0)
    end = away[1] if kinds[1] == AWAY else right - point(DOT_R if kinds[1] == OUT else 0, 0)

    if kinds == (AWAY, AWAY):
        drawn = VGroup(arrow(start, end, color=colour, width=STROKE, both=True))
    elif kinds[0] == AWAY:
        drawn = VGroup(arrow(end, start, color=colour, width=STROKE))
    elif kinds[1] == AWAY:
        drawn = VGroup(arrow(start, end, color=colour, width=STROKE))
    else:
        drawn = VGroup(Line(start, end).set_stroke(colour, width=STROKE))

    for spot, kind in ((left, kinds[0]), (right, kinds[1])):
        if kind != AWAY:
            drawn.add(endpoint(spot, kind == IN, colour))
    return drawn


def real_line(across: Span, unit: float = 1.0, y: float = 0.0, ticks: Sequence[float] = (),
              size: float = 22, reach: float = 0.45) -> VGroup:
    """The real line: one two-headed axis, with a labelled tick per value given.

    Hand-rolled rather than built on manim's NumberLine, which draws its
    arrowhead at one end only. Every figure reaching for this is about a line
    that runs on in both directions, and the head at each end is what says so.
    """
    drawing = VGroup(
        arrow(at(across[0], unit, y) - point(reach, 0), at(across[1], unit, y) + point(reach, 0),
              width=STROKE_THIN, both=True)
    )
    for value in ticks:
        spot = at(value, unit, y)
        drawing.add(Line(spot + point(0, 0.09), spot - point(0, 0.09)).set_stroke(INK, width=STROKE_THIN))
        drawing.add(math(f"{value:g}", size).next_to(spot, DOWN, buff=0.2))
    return drawing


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
    return arrow(tail, head, color=ACCENT if accent else INK, buff=0.16)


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


def chain_mapping(
    stations: list[tuple[str, list[str]]],
    hops: list[tuple[list[Pair], frozenset[Pair]]],
    centre: np.ndarray,
    height: float = 2.6,
    spread: float = 2.6,
) -> tuple[VGroup, list[VGroup], list[list]]:
    """A row of ovals joined by one family of arrows per hop.

    This is how a composition is drawn, of relations and of functions alike:
    `stations` names each set and its elements, and each hop gives its pairs
    with the ones to accent. Returns the drawing, the ovals, and the element
    labels per station, so a caller can hang its own tags and arrows on the
    result.
    """
    ovals, elements = [], []
    for k, (tag, items) in enumerate(stations):
        drawn, spots = oval(items, centre + RIGHT * spread * (k - (len(stations) - 1) / 2), tag, height)
        ovals.append(drawn)
        elements.append(spots)

    arrows = VGroup()
    for k, (pairs, accents) in enumerate(hops):
        for i, j in pairs:
            arrows.add(link(elements[k][i], elements[k + 1][j], accent=(i, j) in accents))
    return VGroup(*ovals, arrows), ovals, elements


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
    so it does not collide with the arrows arriving there.

    manim's Graph cannot draw these at all, which is one of the reasons the
    digraphs here are hand-rolled. Stroke before tip, as in `curved_arrow`.
    """
    bearing = np.arctan2(outward[1], outward[0])
    arc = Arc(radius=0.3, start_angle=bearing + 1.2 * PI, angle=1.6 * PI, arc_center=centre + 0.62 * outward)
    arc.set_stroke(ACCENT if accent else INK, width=STROKE if accent else STROKE_THIN)
    arc.add_tip(tip_length=TIP, tip_width=TIP)
    return arc


def digraph_of(
    positions: tuple[np.ndarray, ...],
    edges: set[Pair],
    accents: set[Pair] = frozenset(),
    labels: tuple[str, ...] | None = None,
) -> VGroup:
    """Nodes as circles, pairs as arrows, and (a, a) as a loop.

    Deliberately not manim's DiGraph: these figures need self-loops, and a
    symmetric pair merged into one two-headed arrow rather than two arrows
    lying on top of each other. `labels` names the nodes when they are not
    simply 1 to n, which is what a graph drawn for one part of a larger set
    needs.
    """
    middle = np.mean(positions, axis=0)
    graph = VGroup()
    for start, end in sorted(edges):
        lit = (start, end) in accents
        colour, width = (ACCENT, STROKE) if lit else (INK, STROKE_MID)
        if start == end:
            away = positions[start] - middle
            graph.add(loop_at(positions[start], away / np.linalg.norm(away), lit))
        elif (end, start) in edges and start < end:
            graph.add(arrow(positions[start], positions[end], color=colour, width=width, buff=NODE_R + 0.04, both=True))
        elif (end, start) not in edges:
            graph.add(arrow(positions[start], positions[end], color=colour, width=width, buff=NODE_R + 0.04))

    names = labels or tuple(str(k + 1) for k in range(len(positions)))
    for index, spot in enumerate(positions):
        graph.add(outline(Circle(radius=NODE_R).move_to(spot), STROKE_THIN))
        graph.add(math(names[index], 30).move_to(spot))
    return graph


def _trim(start: np.ndarray, end: np.ndarray, buff: float) -> tuple[np.ndarray, np.ndarray]:
    """Both endpoints pulled in by `buff`, so a curve clears its node circles."""
    along = end - start
    length = np.linalg.norm(along)
    if length <= 2 * buff:
        return start, end
    step = along / length * buff
    return start + step, end - step


def graph_of(
    positions: Sequence[np.ndarray],
    edges: Sequence[Pair],
    *,
    labels: Sequence[str] | None = None,
    directed: bool = False,
    weights: Sequence[str] | None = None,
    accents: Sequence[Pair] = (),
    lit: Sequence[int] = (),
    outside: bool = False,
    bends: Sequence[float] | None = None,
    colours: Sequence[str] | None = None,
    node_colours: Sequence[str] | None = None,
) -> VGroup:
    """A graph of the kind the graph-theory pages draw, rather than a relation.

    `digraph_of` renders a relation, so every pair becomes an arrow and a
    symmetric pair merges into a two-headed one. Graph pages need the other
    reading: an undirected edge is a plain segment with no head at all, edges
    carry weights, and a subset of the vertices is often lit to mark a
    component, a tree or a visited set. `outside` puts the name beside a small
    dot instead of inside a circle, which is what a vertex called `Michael`
    rather than `3` needs.

    `edges` is a sequence rather than a set, so the same pair may appear more
    than once: a multigraph needs parallel edges, and `bends` then curves them
    apart. `weights` and `colours` are indexed the same way, one entry per edge,
    which a set could not support.
    """
    accented = set(accents)
    highlighted = set(lit)
    radius = DOT_R if outside else NODE_R
    graph = VGroup()

    drawn = set(edges)
    for index, (start, end) in enumerate(edges):
        on = (start, end) in accented or (end, start) in accented
        colour, width = (ACCENT, STROKE) if on else (INK, STROKE_MID)
        if colours is not None:
            colour = colours[index]
        buff = radius + 0.06
        bend = bends[index] if bends is not None else 0.0
        mutual = directed and (end, start) in drawn and not bend
        if mutual and start > end:
            continue  # drawn once, from the lower index, with a head at each end

        head, tail = positions[start], positions[end]
        along = tail - head
        sideways = np.array([-along[1], along[0], 0.0])
        sideways /= np.linalg.norm(sideways)

        if bend:
            # Parallel edges are pulled off the straight line so they read as
            # separate roads rather than one thick one.
            first, last = _trim(head, tail, buff)
            drawing = ArcBetweenPoints(first, last, angle=bend)
            drawing.set_stroke(colour, width=width)
            if directed:
                drawing.add_tip(tip_length=TIP, tip_width=TIP)
        elif directed:
            drawing = arrow(head, tail, color=colour, width=width, buff=buff, both=mutual)
        else:
            drawing = Line(head, tail, buff=buff).set_stroke(colour, width=width)
        graph.add(drawing)

        if weights is not None and weights[index]:
            # Taking the midpoint off the drawn edge rather than off the straight
            # line is what puts a curved edge's label on the side it bulges to.
            spot = drawing.point_from_proportion(0.5) if bend else (head + tail) / 2
            nudge = np.sign(bend) if bend else 1.0
            graph.add(math(weights[index], 24, colour).move_to(spot + nudge * 0.26 * sideways))

    names = labels or tuple(str(k + 1) for k in range(len(positions)))
    middle = np.mean(positions, axis=0)
    for index, spot in enumerate(positions):
        colour = ACCENT if index in highlighted else INK
        if node_colours is not None:
            colour = node_colours[index]
        if outside:
            # The label sits on the side of the vertex facing away from the rest
            # of the drawing, which is the one side no edge can leave along.
            away = spot - middle
            length = np.linalg.norm(away)
            bearing = away / length if length > 1e-6 else DOWN
            graph.add(Dot(spot, radius=DOT_R).set_color(colour))
            graph.add(math(rf"\text{{{names[index]}}}", 26, colour).next_to(spot, bearing, buff=0.14))
        else:
            graph.add(outline(Circle(radius=NODE_R).move_to(spot), STROKE_THIN, colour))
            graph.add(math(names[index], 30, colour).move_to(spot))
    return graph


def hasse_of(
    places: dict[str, np.ndarray],
    covers: list[tuple[str, str]],
    accents: frozenset[str] = frozenset(),
    size: float = 28,
) -> VGroup:
    """Labels at their positions, joined by an edge for each cover.

    No arrowheads: a Hasse diagram lets height carry the direction. Each edge
    is trimmed to its own labels' extents along its own direction, so a wide
    label such as a subset and a bare digit both get the same clearance, and a
    steep edge and a shallow one clear their labels equally.
    """

    def reach(label, along: np.ndarray) -> float:
        """Distance from a label's centre to its edge along a direction."""
        halves = ((0, label.width / 2), (1, label.height / 2))
        spans = [half / abs(along[axis]) for axis, half in halves if abs(along[axis]) > 1e-6]
        return min(spans) + 0.16

    labels = {t: math(t, size, ACCENT if t in accents else INK).move_to(spot) for t, spot in places.items()}
    edges = VGroup()
    for lower, upper in covers:
        start, end = places[lower], places[upper]
        along = (end - start) / np.linalg.norm(end - start)
        edges.add(Line(start + along * reach(labels[lower], along), end - along * reach(labels[upper], along)))
    edges.set_stroke(INK, width=GUIDE, opacity=0.7)

    return VGroup(edges, VGroup(*labels.values()))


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
    return Line(point(0, height), point(0, -height)).set_stroke(INK, width=HAIRLINE, opacity=0.35)


def two_panels(left: VGroup, right: VGroup, words: tuple[str, str], figure: Figure) -> VGroup:
    """A holds-and-fails pair, captioned on one baseline and fitted.

    Captions sit under their own panel's centre, however wide each panel
    happens to be.
    """
    return fit(
        VGroup(
            left,
            right,
            divider(),
            caption(words[0], left.get_center()[0]),
            caption(words[1], right.get_center()[0], accent=True),
        ),
        figure,
    )
