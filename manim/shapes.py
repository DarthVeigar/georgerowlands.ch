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

from collections.abc import Callable, Sequence

import numpy as np
from manim import (
    DEGREES,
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
    CubicBezier,
    DashedLine,
    DashedVMobject,
    Dot,
    DoubleArrow,
    Ellipse,
    Line,
    ManimColor,
    Matrix,
    NumberPlane,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Square,
    VGroup,
    VMobject,
    interpolate_color,
)

from figure import Figure, fit, point
from theme import (
    ACCENT,
    DOT_R,
    GUIDE,
    HAIRLINE,
    HEIGHT_RAMP,
    INK,
    STROKE,
    STROKE_MID,
    STROKE_THIN,
    TIP,
    VIOLET_RAMP,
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


def squiggle(start: np.ndarray, end: np.ndarray, seed: int, *, handles: Sequence[np.ndarray] | None = None,
             color: str = INK, width: float = STROKE, buff: float = 0.0, head: bool = True,
             opacity: float = 1.0) -> VGroup:
    """A wavy line for a path whose vertices in between are left out. A plain line or arrow is a single edge.

    The waves differ in length and height, because such a path could go anywhere. The seed fixes them, so the
    same part of a path looks the same in two panels. `handles` bends the line like a Bezier curve. In front
    of a head the line is straight, so that the head sits well.
    """
    if handles is None:
        start, end = _trim(start, end, buff)
        handles = (start + (end - start) / 3, start + 2 * (end - start) / 3)
    curve = CubicBezier(start, *handles, end)
    base = np.array([curve.point_from_proportion(t) for t in np.linspace(0, 1, 400)])
    along = np.gradient(base, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    walked = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))])
    dice = np.random.default_rng(seed)
    last = walked[-1] - (1.4 * TIP if head else 0)
    turns, heights, side = [0.0], [0.0], dice.choice([-1, 1])
    while turns[-1] < last - 0.45:
        step = dice.uniform(0.15, 0.4)
        turns.append(turns[-1] + step)
        heights.append(side * step * dice.uniform(0.2, 0.55))
        side = -side
    turns, heights = [*turns, last], [*heights, 0.0]
    # Between two turns the height follows half a cosine, so the peaks are round and both ends run out flat.
    wavy = np.searchsorted(walked, last)
    left = np.clip(np.searchsorted(turns, walked[:wavy], side="right") - 1, 0, len(turns) - 2)
    share = (walked[:wavy] - np.take(turns, left)) / (np.take(turns, left + 1) - np.take(turns, left))
    size = np.take(heights, left) + (np.take(heights, left + 1) - np.take(heights, left)) * (1 - np.cos(PI * share)) / 2
    # A long line also drifts to the sides, so that it doesn't look like a wave around a straight line.
    done = walked[:wavy] / last
    for bends in (1, 2, 3):
        size += min(0.05 * last, 0.2) / bends * dice.uniform(-1, 1) * np.sin(bends * PI * done) * np.sin(PI * done)
    spots = base[:wavy] + size[:, None] * np.stack([-along[:wavy, 1], along[:wavy, 0], np.zeros(wavy)], axis=1)
    body = VMobject().set_points_smoothly(spots[::4]).set_stroke(color, width=width, opacity=opacity)
    body.add_line_to(spots[-1])
    if not head:
        return VGroup(body)
    return VGroup(body, arrow(spots[-1], base[-1], color=color, width=width).set_opacity(opacity))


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


class CornerAxes(Axes):
    """L-shaped axes for a plot: they meet in the lower left corner, wherever zero is.

    `plot_axes` crosses its axes at zero, which is right for a coordinate plane.
    A density or a function on an interval has no use for that cross, and its
    vertical axis would cut through the curve. `across` and `up` are the ranges
    of the data, and both axes run a little further to make room for the tip.
    There are no ticks: a tick needs a number, and `numbered` draws the two
    together.
    """

    LEAD = 0.3

    def __init__(self, across: Span, up: Span, length: float, height: float) -> None:
        self.corner = (0.0, 0.0)
        wide = (across[1] - across[0]) * (1 + self.LEAD / length)
        tall = (up[1] - up[0]) * (1 + self.LEAD / height)
        super().__init__(
            x_range=[0, wide, 2 * wide], y_range=[0, tall, 2 * tall],
            x_length=length + self.LEAD, y_length=height + self.LEAD,
            axis_config=dict(AXIS_STYLE, include_ticks=False),
        )
        self.corner = (across[0], up[0])
        self.set_color(INK)

    def coords_to_point(self, x: float, y: float) -> np.ndarray:
        return super().coords_to_point(x - self.corner[0], y - self.corner[1])


def describe(axes: Axes, across: str = "", up: str = "", *, below: float = 0.2, beside: float = 0.2,
             size: float = 26) -> VGroup:
    """What the two axes show, centred along them, the vertical one rotated.

    `below` and `beside` move a description out past labels that mark single
    positions on its axis.
    """
    drawn = VGroup()
    if across:
        drawn.add(text(across, size).next_to(axes.x_axis, DOWN, buff=below))
    if up:
        drawn.add(text(up, size).rotate(90 * DEGREES).next_to(axes.y_axis, LEFT, buff=beside))
    return drawn


def numbered(axes: CornerAxes, across: Sequence[float] = (), up: Sequence[float] = (), size: float = 22) -> VGroup:
    """Ticks with their numbers, for the few values that a reader should be able to read off."""
    left, low = axes.corner
    drawn = VGroup()
    for spots, side, nudge in (([axes.c2p(x, low) for x in across], DOWN, UP), ([axes.c2p(left, y) for y in up], LEFT,
                                                                               RIGHT)):
        for value, spot in zip(across if side is DOWN else up, spots, strict=True):
            tick = Line(spot - 0.06 * nudge, spot + 0.06 * nudge).set_stroke(INK, width=STROKE_THIN)
            drawn.add(tick, math(f"{value:g}", size).next_to(tick, side, buff=0.1))
    return drawn


def legend(entries: Sequence[tuple[str, str, bool]], size: float = 24) -> VGroup:
    """Line samples with their names: (words, colour, dashed). For curves that overlap too much to be labelled."""
    rows = VGroup()
    for words, colour, dashed in entries:
        sample = (DashedLine if dashed else Line)(point(0, 0), point(0.55, 0)).set_stroke(colour, width=STROKE)
        rows.add(VGroup(sample, text(words, size, colour).next_to(sample, RIGHT, buff=0.15)))
    return rows.arrange(DOWN, buff=0.18, aligned_edge=LEFT)


def patch(color: str, opacity: float) -> Rectangle:
    """The sample of a shaded region in a legend."""
    return Rectangle(width=0.5, height=0.24).set_stroke(width=0).set_fill(color, opacity=opacity)


def keyed(entries: Sequence[tuple[VMobject, str, str]], size: float = 24, *, across: bool = False) -> VGroup:
    """A legend whose samples can be anything, such as a dot or a `patch`: (sample, words, colour)."""
    rows = VGroup()
    for sample, words, colour in entries:
        rows.add(VGroup(sample.move_to(point(0, 0)), text(words, size, colour).next_to(
            point(max(sample.width / 2, 0 if across else 0.28), 0), RIGHT, buff=0.15)))
    if across:
        return rows.arrange(RIGHT, buff=0.55)
    # Shifted instead of arranged, so the samples stay centred above each other and the words line up.
    for k, row in enumerate(rows):
        row.shift(k * 0.0165 * size * DOWN)
    return rows


def ramp_at(ramp: Sequence[str], level: float) -> ManimColor:
    """A colour ramp read off continuously, from 0 at its start to 1 at its end."""
    spot = min(max(level, 0), 1) * (len(ramp) - 1)
    k = min(int(spot), len(ramp) - 2)
    return interpolate_color(ManimColor(ramp[k]), ManimColor(ramp[k + 1]), spot - k)


class Relief(VGroup):
    """The graph of a function of two inputs, as a surface over a square floor.

    Drawn as flat patches from back to front, so the front ones cover the back
    ones and no 3D camera is needed. The first input runs along the front left
    edge and the second one along the front right edge, which puts the diagonal
    of the floor across the page, where a stretched surface is easy to see.

    `mesh` holds the inputs of the patch corners, with shape (rows, columns, 2).
    A mesh along the level sets gives a density a smooth outline and bands of
    equal height. The colour shows the height, on `HEIGHT_RAMP`.
    """

    def __init__(self, function: Callable[[float, float], float], mesh: np.ndarray, span: Span, top: float, *,
                 width: float = 2.8, depth: float = 0.95, height: float = 1.4) -> None:
        super().__init__()
        self.span, self.top, self.sizes = span, top, (width, depth, height)
        low, high = span
        floor = Polygon(*(self.place(a, b) for a, b in ((low, low), (high, low), (high, high), (low, high))))
        self.add(outline(floor, HAIRLINE, INK))
        values = np.array([[function(*spot) for spot in row] for row in mesh])
        cells = [((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)) for i, j in np.ndindex(*np.subtract(values.shape, 1))]
        # The far corner is where the first input is small and the second one large.
        for corners in sorted(cells, key=lambda cell: sum(mesh[c][0] - mesh[c][1] for c in cell)):
            colour = ramp_at(HEIGHT_RAMP, float(np.mean([values[c] for c in corners])) / top)
            patch = Polygon(*(self.place(*mesh[c], values[c]) for c in corners))
            self.add(patch.set_fill(colour, opacity=1).set_stroke(colour, width=0.6))

    def place(self, first: float, second: float, value: float = 0.0) -> np.ndarray:
        """Where a point of the graph lies on the page, before the drawing is moved."""
        low, high = self.span
        a, b = (first - low) / (high - low), (second - low) / (high - low)
        width, depth, height = self.sizes
        return point((a + b - 1) * width / 2, (b - a) * depth / 2 + value / self.top * height)

    def described(self, first: str, second: str, up: str, size: float = 26) -> VGroup:
        """The names of the two inputs at their edges, and the vertical axis with its description.

        Call it before the surface is moved, and move both together.
        """
        low, high = self.span
        middle = (low + high) / 2
        foot = self.place(low, low)
        axis = arrow(foot, foot + point(0, self.sizes[2] + 0.25), width=STROKE_THIN)
        return VGroup(
            axis, text(up, size).rotate(90 * DEGREES).next_to(axis, LEFT, buff=0.14),
            text(first, size).move_to(self.place(middle, low) + point(-0.22, -0.2)),
            text(second, size).move_to(self.place(high, middle) + point(0.22, -0.2)),
        )


def heatmap(values: np.ndarray, cell: float) -> VGroup:
    """A matrix as coloured cells on the violet ramp, from its smallest to its largest entry."""
    low, high = float(values.min()), float(values.max())
    drawn = VGroup()
    for (row, column), value in np.ndenumerate(values):
        colour = ramp_at(VIOLET_RAMP[1:], (value - low) / (high - low))
        spot = Square(cell).move_to(point(column * cell, -row * cell))
        drawn.add(spot.set_fill(colour, opacity=1).set_stroke(colour, width=0.6))
    return drawn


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


def matrix_of(rows: list[list[int]], accents: set[Pair] = frozenset(), names: Sequence[str] | None = None) -> VGroup:
    """A relation matrix with its row and column headers, numbered unless `names` are given.

    Accented cells are the ones the property under discussion constrains, which
    is what turns the matrix from a table into something to look *at*.
    """
    labels = names or [str(k + 1) for k in range(len(rows))]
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


def enclosure(spots: Sequence[np.ndarray], colour: str, radius: float = 0.62) -> DashedVMobject:
    """A dashed outline around some vertices: the convex hull of a circle around each of them."""
    turns = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    cloud = sorted({(round(s[0] + radius * np.cos(t), 4), round(s[1] + radius * np.sin(t), 4))
                    for s in spots for t in turns})

    def half(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
        kept: list[tuple[float, float]] = []
        for p in points:
            while len(kept) > 1 and ((kept[-1][0] - kept[-2][0]) * (p[1] - kept[-2][1])
                                     - (kept[-1][1] - kept[-2][1]) * (p[0] - kept[-2][0])) <= 0:
                kept.pop()
            kept.append(p)
        return kept[:-1]

    shape = Polygon(*(point(x, y) for x, y in half(cloud) + half(cloud[::-1])))
    shape.set_stroke(colour, width=GUIDE).set_fill(opacity=0)
    return DashedVMobject(shape, num_dashes=max(12, int(shape.get_arc_length() / 0.2)))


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
