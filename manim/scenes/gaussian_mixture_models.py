"""Figures for the vault's `gaussian-mixture-models` page.

The loop figure is EM in the layout the k-means page uses for Lloyd's
algorithm, so the two read as the soft and the hard version of one loop.

The bound figure is the page's argument for why EM works, computed rather than
sketched. On a small one-dimensional dataset with two components of known
weights and widths, one mean mu_2 is held fixed and the other is the parameter
theta. The log-likelihood l(theta) is plotted with the bound B(theta; gamma)
built from the responsibilities at the current theta: the bound touches l
there (the E-step), its maximum is the M-step's theta', and l(theta') lies
above B(theta'), so the likelihood rose by at least as much as the bound did.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Dot, VGroup

from figure import Figure, fit
from shapes import flow, guide, plot_axes, stacked, step_boxes, two_step_loop
from theme import ACCENT, DOT_R, INK, STROKE, math, text

#: The dataset, and the fixed parts of the model: equal weights, unit widths,
#: and the second component's mean.
DATA = np.array([-2.9, -2.4, -1.8, -1.2, 0.9, 1.5, 2.1, 2.7])
MU_2, WEIGHT = -2.0, 0.5
OLD = -0.5  # the current theta, a poor guess for the first mean


def density(x: np.ndarray, mean: float) -> np.ndarray:
    return np.exp(-((x - mean) ** 2) / 2) / np.sqrt(2 * np.pi)


def log_likelihood(theta: float) -> float:
    return float(np.sum(np.log(WEIGHT * density(DATA, theta) + WEIGHT * density(DATA, MU_2))))


def responsibilities(theta: float) -> tuple[np.ndarray, np.ndarray]:
    first, second = WEIGHT * density(DATA, theta), WEIGHT * density(DATA, MU_2)
    return first / (first + second), second / (first + second)


def bound(theta: float, gamma: tuple[np.ndarray, np.ndarray]) -> float:
    """B(theta; gamma): the Jensen bound with the responsibilities held fixed."""
    g1, g2 = gamma
    own, other = WEIGHT * density(DATA, theta), WEIGHT * density(DATA, MU_2)
    return float(np.sum(g1 * np.log(own / g1) + g2 * np.log(other / g2)))


class EmLoop(Figure):
    """Initialize, then the E-step and the M-step in turn. The arc over the top
    carries the responsibilities to the M-step, the arc under the bottom
    carries the parameters back, until the log-likelihood stops rising."""

    file = "em-loop"
    size = (720, 270)
    frame_h = 4.2

    def construct(self):
        responsibility = (r"\gamma_{ik} = "
                          r"\frac{\pi_k \mathcal{N}(\mathbf{x}_i;\ \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)}"
                          r"{\sum_j \pi_j \mathcal{N}(\mathbf{x}_i;\ \boldsymbol{\mu}_j, \boldsymbol{\Sigma}_j)}")
        start, e_step, m_step = step_boxes([
            (stacked(text("initialize", 26), math(r"\theta", 28), text("e.g. by K-means", 24)), -4.8),
            (stacked(text("E-step", 26), math(responsibility, 28)), -1.15),
            (stacked(text("M-step", 26), math(r"\pi_k,\ \boldsymbol{\mu}_k,\ \boldsymbol{\Sigma}_k", 28),
                   text(r"weighted by $\gamma_{ik}$", 24)), 3.2),
        ])
        loop = two_step_loop(e_step, m_step, math(r"\gamma", 30, ACCENT), math(r"\theta", 30, ACCENT))
        until = text(r"until $\ell(\theta)$ stops rising", 24).next_to(loop[3], DOWN, buff=0.12)
        self.add(fit(VGroup(start, e_step, m_step, flow(start, e_step), loop, until), self))


class EmBound(Figure):
    """The log-likelihood and the EM bound at the current theta: tight there,
    maximized at theta', and below the log-likelihood everywhere."""

    file = "em-bound"
    size = (600, 330)
    frame_h = 4.6

    LOW, HIGH, FLOOR, CEIL = -2.2, 3.8, -42.0, -9.0

    def construct(self):
        gamma = responsibilities(OLD)
        g1 = gamma[0]
        new = float(np.sum(g1 * DATA) / np.sum(g1))

        axes = plot_axes([0, self.HIGH - self.LOW, 10], [0, self.CEIL - self.FLOOR, 100], length=5.6, height=3.2)

        def at(theta: float, value: float):
            return axes.c2p(theta - self.LOW, value - self.FLOOR)

        span = [0, self.HIGH - self.LOW]
        ell = axes.plot(lambda u: log_likelihood(u + self.LOW) - self.FLOOR, x_range=span, color=INK,
                        stroke_width=STROKE)
        low_end = self.LOW + 0.35  # the bound falls off the bottom before the left edge
        bnd = axes.plot(lambda u: bound(u + self.LOW, gamma) - self.FLOOR, x_range=[low_end - self.LOW, span[1]],
                        color=ACCENT, stroke_width=STROKE)

        touch = Dot(at(OLD, log_likelihood(OLD)), radius=DOT_R, color=INK)
        top = Dot(at(new, bound(new, gamma)), radius=DOT_R, color=ACCENT)
        rise = Dot(at(new, log_likelihood(new)), radius=DOT_R, color=INK)
        drops = VGroup(
            guide(at(OLD, self.FLOOR), at(OLD, log_likelihood(OLD)), opacity=0.45),
            guide(at(new, self.FLOOR), at(new, log_likelihood(new)), opacity=0.45),
        )
        ticks = VGroup(
            math(r"\theta", 28).next_to(at(OLD, self.FLOOR), DOWN, buff=0.15),
            math(r"\theta'", 28, ACCENT).next_to(at(new, self.FLOOR), DOWN, buff=0.15),
        )
        labels = VGroup(
            math(r"\ell(\theta)", 30).next_to(at(self.HIGH, log_likelihood(self.HIGH)), RIGHT, buff=0.15),
            math(r"B(\theta;\, \gamma)", 30, ACCENT).next_to(at(self.HIGH, bound(self.HIGH, gamma)), RIGHT, buff=0.15),
            text("E-step", 24).next_to(touch, UP + LEFT, buff=0.12),
            text("M-step", 24, ACCENT).move_to(at(new, -11.5)),
        )
        self.add(fit(VGroup(axes, drops, ell, bnd, touch, top, rise, ticks, labels), self))
