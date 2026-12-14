"""Figures for the vault's `denoising-diffusion-implicit-models` page.

Two claims carry DDIM, and each gets a figure.

Why it works: the DDPM loss only ever looks at the marginals q(x_t | x_0), one
noisy version of x_0 at a time. DDPM's forward process is a Markov chain, and
DDIM's is a different, non-Markovian process in which every step also looks at
x_0, but the two are built to have the same marginals. So a network trained for
one is a network trained for the other.

What a step does: with the noise prediction eps_theta, the current point splits
exactly into a predicted clean sample and predicted noise,
x_t = sqrt(abar_t) x0_hat + sqrt(1 - abar_t) eps_theta. The deterministic DDIM
step keeps both parts and only changes the mix, to abar_{t-1}, so it slides
along the curve sqrt(a) x0_hat + sqrt(1 - a) eps_theta. Jumping further along
the same curve is a skipped step. With x0_hat and eps_theta orthogonal and of
equal length, which in high dimensions they nearly are, that curve is a quarter
circle, and the figure draws it from that formula.
"""

from __future__ import annotations

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, ArcBetweenPoints, Circle, DashedVMobject, Dot, ParametricFunction, VGroup

from figure import Figure, fit, point
from shapes import NODE_R, arrow, curved_arrow, guide
from theme import ACCENT, DOT_R, DOT_SMALL, GUIDE, INK, STROKE, STROKE_THIN, math, text

SPACING = 1.55


def node(label: str, centre) -> VGroup:
    ring = Circle(radius=NODE_R).move_to(centre).set_stroke(INK, width=STROKE_THIN)
    return VGroup(ring, math(label, 28).move_to(centre))


def chain(x0: float) -> list[VGroup]:
    return [node(f"\\mathbf{{x}}_{t}", point(x0 + t * SPACING, 0)) for t in range(4)]


def edge(source: VGroup, target: VGroup) -> VGroup:
    """A straight step between neighbouring nodes, trimmed clear of both rings."""
    a, b = source.get_center(), target.get_center()
    along = (b - a) / np.linalg.norm(b - a)
    return arrow(a + along * NODE_R, b - along * NODE_R, buff=0.05)


def rim(centre, degrees: float):
    """The point of a node's ring at an angle, so arcs leave a node apart."""
    turn = np.deg2rad(degrees)
    return centre + NODE_R * np.array([np.cos(turn), np.sin(turn), 0.0])


def leap(source: VGroup, target: VGroup, k: int, bend: float) -> VGroup:
    """A step from x_0 arcing over the nodes between. Farther targets leave
    higher on the ring, so the arcs nest instead of crossing."""
    return curved_arrow(rim(source.get_center(), 30 + 24 * (k - 1)), rim(target.get_center(), 115), -bend)


def marginals(nodes: list[VGroup]) -> VGroup:
    """The marginals q(x_t | x_0) under the chain: dashed arcs from x_0 to each x_t,
    with no heads, since they are distributions the loss samples, not steps."""
    arcs = VGroup()
    for k, target in enumerate(nodes[1:], start=1):
        start = rim(nodes[0].get_center(), -30 - 24 * (k - 1))
        end = rim(target.get_center(), -115)
        arc = ArcBetweenPoints(start, end, angle=0.55 + 0.18 * k)
        arcs.add(DashedVMobject(arc, num_dashes=8 + 6 * k).set_stroke(ACCENT, width=STROKE_THIN))
    return arcs


class SameMarginals(Figure):
    """DDPM's forward process, a Markov chain, beside DDIM's, in which every step
    also depends on x_0. Their edges differ, but the dashed marginals under each
    chain are the same, and the marginals are all the training loss uses."""

    file = "same-marginals"
    size = (760, 330)
    frame_h = 5.0

    def construct(self):
        left, right = chain(-6.0), chain(0.9)
        ddpm = VGroup(*(edge(a, b) for a, b in zip(left[:-1], left[1:], strict=True)))
        ddim = VGroup(
            edge(right[3], right[2]),
            edge(right[2], right[1]),
            leap(right[0], right[1], 1, 1.1),
            leap(right[0], right[2], 2, 0.95),
            leap(right[0], right[3], 3, 0.85),
        )
        titles = VGroup(
            text("DDPM: a Markov chain", 26).move_to(VGroup(*left).get_center() + UP * 1.4),
            text(r"DDIM: every step also sees $\mathbf{x}_0$", 26).move_to(VGroup(*right).get_center() + UP * 1.4),
        )
        under_left, under_right = marginals(left), marginals(right)
        shared = math(r"q(\mathbf{x}_t \mid \mathbf{x}_0) = \mathcal{N}\big(\sqrt{\bar{\alpha}_t}\,\mathbf{x}_0,\ "
                      r"(1 - \bar{\alpha}_t)\,\mathbf{I}\big)", 28, ACCENT)
        shared.move_to(point(-0.6, -1.95))
        note = text("the same in both, and all the training loss sees", 24, ACCENT).next_to(shared, DOWN, buff=0.15)
        drawing = VGroup(*left, *right, ddpm, ddim, titles, under_left, under_right, shared, note)
        self.add(fit(drawing, self))


def on_curve(abar: float, clean: np.ndarray, noise: np.ndarray) -> np.ndarray:
    """sqrt(abar) x0_hat + sqrt(1 - abar) eps: the point with noise level abar."""
    return np.sqrt(abar) * clean + np.sqrt(1 - abar) * noise


class DdimStep(Figure):
    """One deterministic DDIM step. The current point x_t splits into the
    predicted clean sample and the predicted noise (the dashed parallelogram).
    The step keeps both and lowers the noise share from abar_t to abar_{t-1},
    sliding along the curve of all such mixes towards x0_hat. A larger jump
    along the same curve, to some earlier s, skips the steps between."""

    file = "ddim-step"
    size = (600, 440)
    frame_h = 6.0

    RADIUS = 3.6
    LEVELS = {"t": 0.3, "t-1": 0.45, "s": 0.85}

    def construct(self):
        turn = np.deg2rad(8)
        clean = self.RADIUS * np.array([np.cos(turn), np.sin(turn), 0.0])
        noise = self.RADIUS * np.array([-np.sin(turn), np.cos(turn), 0.0])
        origin = point(0, 0)

        axes = VGroup(
            arrow(origin, clean, width=STROKE_THIN),
            arrow(origin, noise, width=STROKE_THIN),
        )
        axis_labels = VGroup(
            math(r"\hat{\mathbf{x}}_0", 32).next_to(clean, RIGHT, buff=0.15),
            math(r"\boldsymbol{\epsilon}_\theta(\mathbf{x}_t, t)", 30).next_to(noise, UP, buff=0.15),
        )
        ends = VGroup(
            math(r"\bar{\alpha} = 1", 24).next_to(clean, DOWN, buff=0.25),
            math(r"\bar{\alpha} = 0", 24).next_to(noise, LEFT, buff=0.25),
        )
        # every mix of the two parts: a quarter circle, since they are orthogonal and equally long
        curve = DashedVMobject(ParametricFunction(lambda a: on_curve(a, clean, noise), t_range=[0, 1]), num_dashes=46)
        curve.set_stroke(INK, width=GUIDE, opacity=0.6)

        here = on_curve(self.LEVELS["t"], clean, noise)
        nxt = on_curve(self.LEVELS["t-1"], clean, noise)
        far = on_curve(self.LEVELS["s"], clean, noise)

        # x_t split into its two parts
        clean_part = np.sqrt(self.LEVELS["t"]) * clean
        noise_part = np.sqrt(1 - self.LEVELS["t"]) * noise
        split = VGroup(guide(here, clean_part, opacity=0.6), guide(here, noise_part, opacity=0.6))
        feet = VGroup(Dot(clean_part, radius=DOT_SMALL, color=INK), Dot(noise_part, radius=DOT_SMALL, color=INK))
        part_labels = VGroup(
            math(r"\sqrt{\bar{\alpha}_t}\,\hat{\mathbf{x}}_0", 26).next_to(clean_part, DOWN, buff=0.2),
            math(r"\sqrt{1 - \bar{\alpha}_t}\,\boldsymbol{\epsilon}_\theta", 26).next_to(noise_part, LEFT, buff=0.2),
        )

        def slide(start, end, scale):
            angle = -np.arccos(np.clip(np.dot(start, end) / (np.linalg.norm(start) * np.linalg.norm(end)), -1, 1))
            return curved_arrow(start * scale, end * scale, angle, color=ACCENT, width=STROKE)

        # two alternatives from x_t: the next step, and a skip further along the same curve
        steps = VGroup(slide(here, nxt, 1.09), slide(here, far, 1.3))
        dots = VGroup(
            Dot(here, radius=DOT_R, color=INK),
            Dot(nxt, radius=DOT_R, color=ACCENT),
            Dot(far, radius=DOT_R, color=ACCENT),
        )
        def inside(v, by):
            return v * (1 - by / np.linalg.norm(v))

        point_labels = VGroup(
            math(r"\mathbf{x}_t", 30).next_to(here, UP + LEFT, buff=0.08),
            math(r"\mathbf{x}_{t-1}", 30, ACCENT).move_to(inside(nxt, 0.5) + RIGHT * 0.3),
            math(r"\mathbf{x}_s", 30, ACCENT).move_to(inside(far, 0.45)),
        )
        step_labels = VGroup(
            text("one step", 24, ACCENT).move_to(on_curve(0.45, clean, noise) * 1.2),
            text("a skip to $s < t - 1$", 24, ACCENT).next_to(on_curve(0.66, clean, noise) * 1.33, RIGHT, buff=0.15),
        )
        drawing = VGroup(curve, axes, split, feet, steps, dots, axis_labels, ends, part_labels, point_labels,
                         step_labels, Dot(origin, radius=DOT_SMALL, color=INK))
        self.add(fit(drawing, self))
