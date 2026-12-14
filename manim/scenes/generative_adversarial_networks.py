"""Figures for the vault's `generative-adversarial-networks` page.

The architecture figure is the game the page sets up: noise goes through the
generator to become a sample, the discriminator sees real and generated samples
and outputs the probability that its input is real, and the generator learns
only through that verdict, by backpropagating through the discriminator. The
accent follows the generated sample, out and back.
"""

from __future__ import annotations

from manim import DOWN, UP, VGroup

from figure import Figure, fit, point
from shapes import arrow, box, network, route
from theme import ACCENT, math, text

GEN_X, SAMPLE_X, DISC_X, OUT_X = -2.75, -0.2, 2.35, 5.1
NOISE_X = -5.15
TOP, BOTTOM = 1.1, -1.1


def player(name: str, symbol: str, x: float, y: float, widening: bool) -> VGroup:
    label = VGroup(text(name, 26), math(symbol, 30)).arrange(DOWN, buff=0.12)
    return network(label, point(x, y), length=1.9, wide=2.0, narrow=1.0, widening=widening)


class GanArchitecture(Figure):
    """Noise, generator and generated sample along the bottom, a real sample
    above, both fed to the discriminator, whose verdict is the only signal the
    generator learns from: the gradient runs back through the discriminator
    to the generator's parameters."""

    file = "gan-architecture"
    size = (760, 330)
    frame_h = 5.0

    def construct(self):
        noise = box(math(r"\mathbf{z} \sim p(\mathbf{z})", 28), point(NOISE_X, BOTTOM), height=0.6)
        generator = player("generator", r"G_\theta", GEN_X, BOTTOM, widening=True)
        fake = box(math(r"G_\theta(\mathbf{z})", 28, ACCENT), point(SAMPLE_X, BOTTOM), height=0.6, color=ACCENT,
                   fill=0.1)
        real = box(math(r"\mathbf{x} \sim p(\mathbf{x})", 28), point(SAMPLE_X, TOP), height=0.6)
        discriminator = player("discriminator", r"D_\phi", DISC_X, 0, widening=False)
        verdict = VGroup(math(r"D_\phi(\cdot) \in [0, 1]", 28), text("real or generated?", 24))
        verdict.arrange(DOWN, buff=0.12)
        verdict.move_to(point(OUT_X, 0))

        # what each input to the discriminator is
        kinds = VGroup(
            text("real", 24).next_to(real, UP, buff=0.15),
            text("generated", 24, ACCENT).next_to(fake, DOWN, buff=0.15),
        )

        disc_left = DISC_X - 0.95
        links = VGroup(
            arrow(noise.get_right(), point(GEN_X - 0.95, BOTTOM), buff=0.08),
            arrow(point(GEN_X + 0.95, BOTTOM), fake.get_left(), buff=0.08, color=ACCENT),
            route([real.get_right(), point(disc_left - 0.35, TOP), point(disc_left - 0.35, 0.45),
                   point(disc_left, 0.45)]),
            route([fake.get_right(), point(disc_left - 0.35, BOTTOM), point(disc_left - 0.35, -0.45),
                   point(disc_left, -0.45)], color=ACCENT),
            arrow(point(DISC_X + 0.95, 0), verdict.get_left(), buff=0.12),
        )

        # the training signal: the verdict's gradient, back through D to G's parameters
        low = BOTTOM - 1.15
        under = -(1.0 + 2.0) / 4 + BOTTOM  # the generator's bottom edge at its centre
        feedback = route([verdict.get_bottom(), point(OUT_X, low), point(GEN_X, low), point(GEN_X, under)],
                         color=ACCENT)
        feedback_label = math(r"\nabla_\theta \text{ through } D_\phi", 26, ACCENT)
        feedback_label.move_to(point((OUT_X + GEN_X) / 2 + 0.6, low - 0.3))
        drawing = VGroup(noise, generator, fake, real, kinds, discriminator, verdict, links, feedback, feedback_label)
        self.add(fit(drawing, self))

