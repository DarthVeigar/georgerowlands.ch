"""Figures for the vault's `variational-inference` page, embedded as they are by
the other pages that use variational inference (variational-autoencoders,
diffusion-models).

They use the general latent-variable notation, a latent z and an observation x,
so one drawing serves every page: variational inference searches a family of
tractable distributions for the member closest to the posterior p(z | x), and
the ELBO it maximizes is the evidence minus that closeness.

The ELBO landscape is computed, not sketched. The posterior is a mixture of two
Gaussians and the family holds Gaussians of one fixed width, so a member can sit
on either mode: the ELBO, the evidence minus the exact KL divergence (by
quadrature), has a global and a local maximum, and neither reaches the evidence.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, PI, RIGHT, UP, Dot, Ellipse, VGroup, VMobject

from figure import Figure, fit, point
from shapes import arrow, guide, plot_axes
from theme import ACCENT, DOT_R, INK, STROKE, STROKE_THIN, math, text

# --- the ELBO landscape: a bimodal posterior and a family of narrow Gaussians ---

GRID = np.linspace(-8, 8, 4001)
STEP = GRID[1] - GRID[0]
WIDTH = 0.75  # the family's fixed standard deviation, wider than either mode


def normal(x: np.ndarray, mean: float, sd: float) -> np.ndarray:
    return np.exp(-((x - mean) ** 2) / (2 * sd**2)) / (np.sqrt(2 * np.pi) * sd)


POSTERIOR = 0.62 * normal(GRID, -1.5, 0.4) + 0.38 * normal(GRID, 1.7, 0.45)


def kl(mean: float) -> float:
    """KL(q || p(z | x)) for the member q = N(mean, WIDTH^2), by quadrature."""
    q = normal(GRID, mean, WIDTH)
    return float(np.sum(q * (np.log(q + 1e-300) - np.log(POSTERIOR + 1e-300))) * STEP)


def best_near(start: float) -> float:
    """The member with the smallest KL near `start`: a local maximum of the ELBO."""
    means = np.linspace(start - 0.6, start + 0.6, 241)
    return float(means[np.argmin([kl(m) for m in means])])


class VariationalFamily(Figure):
    """The family Q as a region of distributions. The optimization starts at
    q_init in the middle of it, wanders, and stops at q*, the member nearest the
    posterior p(z | x). The posterior lies outside the family, and the KL
    divergence left between them is the price of the family."""

    file = "variational-family"
    size = (500, 290)
    frame_h = 4.3

    def construct(self):
        centre, a, b = point(-0.5, -0.2), 2.4, 1.55
        region = Ellipse(width=2 * a, height=2 * b).move_to(centre)
        region.set_stroke(INK, width=STROKE_THIN).set_fill(INK, opacity=0.07)
        family = math(r"\mathcal{Q}", 34).move_to(centre + point(-a * 0.72, b * 0.88))

        # q* is where the rim is nearest the posterior, which sits just outside
        posterior = centre + point(a * 0.98, b * 1.12)
        angles = np.linspace(0, 2 * PI, 4000)
        rim = np.column_stack([centre[0] + a * np.cos(angles), centre[1] + b * np.sin(angles), np.zeros_like(angles)])
        nearest = rim[np.argmin(np.linalg.norm(rim - posterior, axis=1))]

        # the path is an optimizer's: gradient ascent with momentum on an elongated
        # quadratic peaked at q*, whose axes are turned against the line to q*, so
        # it zigzags across the narrow direction while it creeps along the wide one
        origin = centre + point(-0.35, -0.25)
        turn = np.deg2rad(40)
        rotate = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]])
        curvature = rotate @ np.diag([0.07, 2.2]) @ rotate.T
        here, velocity, visited = origin[:2].copy(), np.zeros(2), [origin.copy()]
        for _ in range(220):
            velocity = 0.88 * velocity + 0.07 * (curvature @ (nearest[:2] - here))
            here = here + velocity
            visited.append(point(*here))
        path = VMobject().set_points_smoothly(visited).set_stroke(ACCENT, width=STROKE)

        start_dot = Dot(origin, radius=DOT_R, color=ACCENT)
        best_dot = Dot(nearest, radius=DOT_R, color=ACCENT)
        target_dot = Dot(posterior, radius=DOT_R, color=INK)
        link = guide(nearest, posterior, opacity=0.8)

        start_label = math(r"q_{\mathrm{init}}", 30, ACCENT).next_to(start_dot, DOWN, buff=0.15)
        best_label = math(r"q^*", 30, ACCENT).next_to(best_dot, DOWN + RIGHT, buff=0.06)
        target_label = math(r"p(\mathbf{z} \mid \mathbf{x})", 30).next_to(target_dot, RIGHT, buff=0.15)
        gap_label = math(r"D_{\mathrm{KL}}\big(q^* \,\|\, p(\mathbf{z} \mid \mathbf{x})\big)", 26)
        gap_label.next_to(target_dot, UP, buff=0.2).align_to(target_dot, RIGHT).shift(RIGHT * 0.6)
        drawing = VGroup(region, family, path, link, start_dot, best_dot, target_dot, start_label, best_label,
                         target_label, gap_label)
        self.add(fit(drawing, self))


class ElboGap(Figure):
    """The evidence log p(x) as a flat line, since it does not depend on q, and
    the ELBO as a curve under it with two maxima, one per mode of the posterior.
    At every q the gap is the KL divergence to the posterior. The global maximum
    q* leaves the smallest gap, the local one a larger gap, and neither closes it,
    because no single Gaussian of the family is the bimodal posterior."""

    file = "elbo-gap"
    size = (600, 340)
    frame_h = 4.9

    LOW, HIGH = -2.45, 2.8
    EVIDENCE = 5.0  # the evidence's height above the bottom axis
    TOP = 5.5

    def construct(self):
        span = self.HIGH - self.LOW
        axes = plot_axes([0, span, 10], [0, self.TOP, 10], length=5.8, height=3.6)

        def at(mean: float, value: float):
            return axes.c2p(mean - self.LOW, value)

        def elbo(mean: float) -> float:
            return self.EVIDENCE - kl(mean)

        flat = axes.plot(lambda u: self.EVIDENCE, x_range=[0, span], color=INK, stroke_width=STROKE)
        curve = axes.plot(lambda u: elbo(u + self.LOW), x_range=[0, span], color=ACCENT, stroke_width=STROKE)

        best, other = best_near(-1.5), best_near(1.7)
        best_dot = Dot(at(best, elbo(best)), radius=DOT_R, color=ACCENT)
        other_dot = Dot(at(other, elbo(other)), radius=DOT_R, color=ACCENT)

        # the gap at the global maximum, and the larger one at the local maximum
        gap = arrow(at(best, elbo(best)), at(best, self.EVIDENCE), both=True, width=STROKE_THIN, buff=0.06)
        gap_label = math(r"D_{\mathrm{KL}}\big(q(\mathbf{z}) \,\|\, p(\mathbf{z} \mid \mathbf{x})\big)", 26)
        gap_label.next_to(gap, RIGHT, buff=0.15).shift(DOWN * 0.05)
        other_gap = arrow(at(other, elbo(other)), at(other, self.EVIDENCE), both=True, width=STROKE_THIN, buff=0.06)

        best_label = math(r"q^*", 28, ACCENT).next_to(best_dot, DOWN, buff=0.18)
        other_label = text("local maximum", 22, ACCENT).next_to(other_dot, RIGHT, buff=0.25).shift(UP * 0.12)

        evidence_label = math(r"\log p(\mathbf{x})", 30).next_to(at(self.HIGH, self.EVIDENCE), RIGHT, buff=0.15)
        elbo_label = math(r"\mathrm{ELBO}(q)", 30, ACCENT).next_to(at(self.HIGH, elbo(self.HIGH)), RIGHT, buff=0.15)
        axis_label = math(r"q \in \mathcal{Q}", 28).next_to(axes.x_axis.get_end(), DOWN, buff=0.15)
        drawing = VGroup(axes, flat, curve, gap, other_gap, best_dot, other_dot, gap_label, best_label, other_label,
                         evidence_label, elbo_label, axis_label)
        self.add(fit(drawing, self))

