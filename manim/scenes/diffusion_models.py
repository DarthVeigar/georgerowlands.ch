"""Figures for the vault's `diffusion-models` page.

The page's claim here is that noising a dataset is blurring its distribution:
each data point becomes a Gaussian bump, and the bumps of a whole dataset add up
to the data distribution convolved with a Gaussian. So the figure starts from a
dataset of three points and draws the exact marginal q(x_t) of the forward
process at growing noise levels, computed from the mixture formula rather than
sketched.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, UP, Dot, Line, VGroup

from figure import Figure, fit, point
from shapes import plot_axes
from theme import ACCENT, DOT_R, GUIDE, INK, STROKE, math

#: The dataset: three points on the line, two of them close together.
DATA = (-2.0, -1.2, 1.8)


def marginal(x: float, alpha_bar: float) -> float:
    """q(x_t) for the three-point dataset: a mixture of N(sqrt(abar) x_i, 1 - abar)."""
    mean_scale, var = np.sqrt(alpha_bar), 1.0 - alpha_bar
    return float(
        np.mean([np.exp(-((x - mean_scale * xi) ** 2) / (2 * var)) / np.sqrt(2 * np.pi * var) for xi in DATA])
    )


def component(x: float, xi: float, alpha_bar: float) -> float:
    """One data point's bump, weighted 1/3 like its share of the mixture."""
    mean, var = np.sqrt(alpha_bar) * xi, 1.0 - alpha_bar
    return float(np.exp(-((x - mean) ** 2) / (2 * var)) / np.sqrt(2 * np.pi * var) / len(DATA))


class DiffusedMarginals(Figure):
    """The data distribution, then the forward marginal q(x_t) at three noise levels.

    The first panel is the dataset itself, a spike per point. Each later panel
    is that set of spikes convolved with a Gaussian whose width grows with t,
    drawn as the faint bump of each point under the accented sum. By the last
    panel the three bumps have merged into the standard normal, and nothing of
    the data is left.
    """

    file = "diffused-marginals"
    size = (760, 205)
    frame_h = 2.65

    LEVELS = (0.98, 0.8, 0.0)
    SPAN = 3.4
    TOP = 1.0

    def axes(self):
        return plot_axes([-self.SPAN, self.SPAN, 1], [0, self.TOP, 0.5], length=2.15, height=1.35)

    def construct(self):
        panels = VGroup()

        data = self.axes()
        spikes = VGroup()
        for xi in DATA:
            foot = data.c2p(xi, 0)
            tip = data.c2p(xi, 0.85)
            spikes.add(Line(foot, tip).set_stroke(ACCENT, width=STROKE), Dot(tip, radius=DOT_R, color=ACCENT))
        panels.add(VGroup(data, spikes, math(r"q(x_0)", 26).next_to(data, DOWN, buff=0.18)))

        for alpha_bar in self.LEVELS:
            axes = self.axes()
            drawn = VGroup(axes)
            if alpha_bar > 0:
                for xi in DATA:
                    bump = axes.plot(lambda x, xi=xi, a=alpha_bar: component(x, xi, a), x_range=[-self.SPAN, self.SPAN],
                                     color=INK, stroke_width=GUIDE)
                    drawn.add(bump.set_stroke(opacity=0.9))
            drawn.add(axes.plot(lambda x, a=alpha_bar: marginal(x, a), x_range=[-self.SPAN, self.SPAN], color=ACCENT,
                                stroke_width=STROKE))
            label = rf"\bar{{\alpha}}_t = {alpha_bar:g}" if alpha_bar > 0 else r"\bar{\alpha}_t = 0"
            drawn.add(math(label, 24).next_to(axes, DOWN, buff=0.18))
            panels.add(drawn)

        panels.arrange(buff=0.35, aligned_edge=UP)
        self.add(fit(panels.move_to(point(0, 0)), self))
