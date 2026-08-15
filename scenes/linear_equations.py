"""Figures for the vault's `linear-equations` page.

The page earns the word linear from the shape of the solution sets, so the
figures walk up the dimensions: a point on a line, a line in the plane, then
two lines and the three ways they can meet. All of them are drawn on the same
axes at the same scale, so the step from one to the next is a step in the
number of variables and nothing else.
"""

from __future__ import annotations

from manim import DOWN, LEFT, RIGHT, UP, DashedVMobject, Dot, VGroup

from figure import Figure, fit, point
from shapes import at, guide, plot_axes, real_line
from theme import ACCENT, DOT_R, INK, SERIES, STROKE, math, text


class OneVariableSolution(Figure):
    """One equation in one unknown picks out a single point.

    Everything else on the line fails it, which is what makes a solution set of
    size one look like this and not like a stretch of the line.
    """

    file = "one-variable-solution"
    size = (620, 180)
    frame_h = 2.0

    UNIT = 0.78

    def construct(self):
        spot = at(2.0, self.UNIT)
        self.add(
            fit(
                VGroup(
                    real_line((-2.0, 6.0), self.UNIT, ticks=range(-2, 7)),
                    Dot(spot, radius=DOT_R, color=ACCENT),
                    math("x = 2", 24, ACCENT).next_to(spot, UP, buff=0.3),
                ),
                self,
            )
        )


class SlopeAndIntercepts(Figure):
    """Every number in $y = -2x + 4$ read off the picture.

    The two intercepts are where the line meets each axis, and the step
    triangle is the slope: one across and two down, which is the $-2$.
    """

    file = "reading-slope-and-intercepts"
    size = (460, 400)
    frame_h = 5.2

    def construct(self):
        axes = plot_axes([-1, 4, 1], [-1, 5, 1], length=4.0, height=4.4)
        line = axes.plot(lambda x: -2 * x + 4, x_range=[-0.4, 2.6], color=ACCENT, stroke_width=STROKE)

        corner = axes.c2p(2, 2)
        step = VGroup(
            guide(axes.c2p(1, 2), corner, color=SERIES[1], opacity=0.9),
            guide(corner, axes.c2p(2, 0), color=SERIES[1], opacity=0.9),
            math("1", 22, SERIES[1]).next_to(axes.c2p(1.5, 2), UP, buff=0.1),
            math("-2", 22, SERIES[1]).next_to(axes.c2p(2, 1), RIGHT, buff=0.12),
        )

        crossings = VGroup()
        for spot, tag, side in (((0, 4), "(0, 4)", UP + RIGHT), ((2, 0), "(2, 0)", DOWN + RIGHT)):
            crossings.add(Dot(axes.c2p(*spot), radius=DOT_R, color=ACCENT))
            crossings.add(math(tag, 22, ACCENT).next_to(axes.c2p(*spot), side, buff=0.1))

        self.add(
            fit(
                VGroup(
                    axes,
                    line,
                    step,
                    crossings,
                    math("x", 22).next_to(axes.c2p(4, 0), DOWN + RIGHT, buff=0.08),
                    math("y", 22).next_to(axes.c2p(0, 5), UP + LEFT, buff=0.08),
                ),
                self,
            )
        )


class SystemSolution(Figure):
    """Two equations, one point on both lines.

    A crossing is only a solution because its coordinates satisfy both
    equations, and the guides are how those coordinates are read back off.
    """

    file = "reading-system-solution"
    size = (460, 400)
    frame_h = 5.2

    def construct(self):
        axes = plot_axes([-1, 5, 1], [-1, 5, 1], length=4.2, height=4.2)
        first = axes.plot(lambda x: 4 - x, x_range=[-0.6, 4.6], color=ACCENT, stroke_width=STROKE)
        second = axes.plot(lambda x: 2 * x - 2, x_range=[0.3, 3.3], color=SERIES[1], stroke_width=STROKE)

        meet = axes.c2p(2, 2)
        self.add(
            fit(
                VGroup(
                    axes,
                    first,
                    second,
                    guide(meet, axes.c2p(2, 0), opacity=0.6),
                    guide(meet, axes.c2p(0, 2), opacity=0.6),
                    Dot(meet, radius=DOT_R, color=INK),
                    math("(2, 2)", 22).next_to(meet, UP + RIGHT, buff=0.12),
                    math("x + y = 4", 22, ACCENT).next_to(axes.c2p(4.6, -0.6), UP + RIGHT, buff=0.02),
                    math("2x - y = 2", 22, SERIES[1]).next_to(axes.c2p(3.3, 4.6), UP, buff=0.05),
                ),
                self,
            )
        )


class ThreeSolutionCases(Figure):
    """The only three things two lines in a plane can do.

    Two solutions would mean two shared points, and two points already fix a
    line, so the lines would coincide and share every point instead. There is
    no case between one and infinitely many.
    """

    file = "three-solution-cases"
    size = (740, 400)
    frame_h = 4.6

    #: The page's own three systems, so the figure and the example beside it are
    #: the same pairs of lines. Each line is an equation, a slope and an
    #: intercept, and each pair records where the two meet if they do.
    CASES = [
        ((("x + y = 2", -1.0, 2.0), ("x - y = 0", 1.0, 0.0)), "one", (1.0, 1.0)),
        ((("x + y = 2", -1.0, 2.0), ("x + y = 3", -1.0, 3.0)), "none", None),
        ((("x + y = 2", -1.0, 2.0), ("2x + 2y = 4", -1.0, 2.0)), "infinitely many", None),
    ]
    PITCH = 3.0

    def construct(self):
        panels = VGroup()
        for k, (pair, verdict, meet) in enumerate(self.CASES):
            middle = (k - 1) * self.PITCH
            axes = plot_axes([-0.4, 2.6, 1], [-0.5, 3.4, 1], length=2.1, height=2.1)
            axes.move_to(point(middle, 0.75))
            drawn = VGroup(axes)
            for j, ((tex, slope, intercept), colour) in enumerate(zip(pair, (ACCENT, SERIES[1]), strict=True)):
                # Started at the axis and stopped short of its tip, so no line
                # ever runs over an arrowhead.
                plotted = axes.plot(lambda x, m=slope, c=intercept: m * x + c,
                                    x_range=[0.0, 2.3], color=colour, stroke_width=STROKE)
                # The coincident pair is one line written twice, so the second is
                # dashed: laid solid on the first it would simply hide it.
                drawn.add(DashedVMobject(plotted, num_dashes=16) if k == 2 and j else plotted)
                drawn.add(math(tex, 20, colour).move_to(point(middle, -0.75 - j * 0.45)))
            if meet:
                drawn.add(Dot(axes.c2p(*meet), radius=DOT_R, color=INK))
            panels.add(drawn, text(verdict, 22).move_to(point(middle, -1.85)))

        self.add(fit(panels, self))
