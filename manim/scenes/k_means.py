"""Figures for the vault's `k-means` page.

The loop figure is the algorithm as the page states it: initialize the
centroids, then alternate the assignment step and the update step, each
handing its result to the other. The Gaussian mixture page draws EM in the
same layout, so the two read as the hard and the soft version of one loop.
"""

from __future__ import annotations

from manim import DOWN, VGroup

from figure import Figure, fit
from shapes import flow, stacked, step_boxes, two_step_loop
from theme import ACCENT, math, text


class KMeansLoop(Figure):
    """Initialize, then the assignment step and the update step in turn. The
    arc over the top carries the assignments z to the update, the arc under the
    bottom carries the centroids back, until the assignments stop changing."""

    file = "k-means-loop"
    size = (720, 270)
    frame_h = 4.2

    def construct(self):
        start, assign, update = step_boxes([
            (stacked(text("initialize", 26), math(r"\boldsymbol{\mu}_1, \dots, \boldsymbol{\mu}_K", 28)), -4.7),
            (stacked(text("assignment step", 26),
                   math(r"z_i = \arg\min_k \lVert \mathbf{x}_i - \boldsymbol{\mu}_k \rVert^2", 28)), -1.2),
            (stacked(text("update step", 26),
                   math(r"\boldsymbol{\mu}_k = \frac{1}{N_k} \sum_{i:\, z_i = k} \mathbf{x}_i", 28)), 3.1),
        ])
        loop = two_step_loop(assign, update, math(r"\mathbf{z}", 30, ACCENT), math(r"\boldsymbol{\mu}", 30, ACCENT))
        until = text("until no assignment changes", 24).next_to(loop[3], DOWN, buff=0.12)
        self.add(fit(VGroup(start, assign, update, flow(start, assign), loop, until), self))
