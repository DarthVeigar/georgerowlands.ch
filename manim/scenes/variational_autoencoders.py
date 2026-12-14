"""Figures for the vault's `variational-autoencoders` page.

The architecture figure is the page's opening claim: the encoder outputs a
distribution rather than a point, a code is sampled from it through the
reparameterization, and the decoder maps the code back. It also marks where the
two terms of the ELBO attach, the reconstruction across the whole network and
the KL divergence at the encoder's output. The conditional VAE is the same
drawing with the condition fed to both networks. In both, one standard normal
is the prior p(z) and the source of the reparameterization's noise.
"""

from __future__ import annotations

from manim import DOWN, RIGHT, UP, Rectangle, RoundedRectangle, VGroup

from figure import Figure, fit, point
from shapes import arrow, box, network, route
from theme import ACCENT, GUIDE, INK, STROKE_THIN, math, text

ENCODER_X, DECODER_X, SAMPLE_X, STATS_X = -3.75, 2.15, 0.0, -1.85
DATA_X, RECON_X = -5.4, 3.95
BAR_H = 2.6
PRIOR_Y = 1.5


def data_bar(label: str, x: float) -> VGroup:
    """A data vector drawn as a tall bar, the way inputs and outputs usually are."""
    bar = Rectangle(width=0.5, height=BAR_H).move_to(point(x, 0))
    bar.set_stroke(INK, width=STROKE_THIN).set_fill(INK, opacity=0.07)
    return VGroup(bar, math(label, 32).move_to(point(x, 0)))


def coder(name: str, formula: str, x: float, widening: bool) -> VGroup:
    """The encoder or the decoder, named and labelled with its distribution."""
    label = VGroup(text(name, 26), math(formula, 28)).arrange(DOWN, buff=0.12)
    return network(label, point(x, 0), length=1.9, wide=BAR_H, narrow=1.3, widening=widening)


def pipeline(encoder: str, decoder: str, sample_colour: str) -> tuple[VGroup, dict]:
    """Input, encoder, the mean and standard deviation, the sampled code, decoder
    and reconstruction, with every arrow between them. Returns the drawing and
    its parts by name, so a figure can attach more to them."""
    x_in = data_bar(r"\mathbf{x}", DATA_X)
    enc = coder("encoder", encoder, ENCODER_X, widening=False)
    mu = box(math(r"\boldsymbol{\mu}", 30), point(STATS_X, 0.5), width=0.62, height=0.55)
    sigma = box(math(r"\boldsymbol{\sigma}", 30), point(STATS_X, -0.5), width=0.62, height=0.55)
    # the mean and standard deviation together are one distribution, q_phi(z | x)
    stats = RoundedRectangle(width=0.98, height=1.75, corner_radius=0.12).move_to(point(STATS_X, 0))
    stats.set_stroke(INK, width=GUIDE, opacity=0.75)
    z = box(math(r"\mathbf{z}", 32, sample_colour), point(SAMPLE_X, 0), width=0.62, height=0.6, color=sample_colour,
            fill=0.1 if sample_colour == ACCENT else 0.0)
    # one standard normal is both the prior p(z) and the source of the noise epsilon
    prior = box(math(r"p(\mathbf{z}) = \mathcal{N}(\mathbf{0}, \mathbf{I})", 26), point(SAMPLE_X, PRIOR_Y), height=0.55)
    draw = arrow(prior.get_bottom(), z.get_top(), buff=0.08, color=sample_colour)
    epsilon = math(r"\boldsymbol{\epsilon}", 30, sample_colour).next_to(draw, RIGHT, buff=0.12)
    dec = coder("decoder", decoder, DECODER_X, widening=True)
    x_out = data_bar(r"\hat{\mathbf{x}}", RECON_X)

    enc_right = ENCODER_X + 0.95
    links = VGroup(
        arrow(point(DATA_X + 0.25, 0), point(ENCODER_X - 0.95, 0), buff=0.06),
        arrow(point(enc_right, 0.5), mu.get_left(), buff=0.06),
        arrow(point(enc_right, -0.5), sigma.get_left(), buff=0.06),
        arrow(mu.get_right(), z.get_left() + UP * 0.12, buff=0.08, color=sample_colour),
        arrow(sigma.get_right(), z.get_left() + DOWN * 0.12, buff=0.08, color=sample_colour),
        draw,
        arrow(z.get_right(), point(DECODER_X - 0.95, 0), buff=0.06),
        arrow(point(DECODER_X + 0.95, 0), point(RECON_X - 0.25, 0), buff=0.06),
    )
    parts = {"x": x_in, "stats": stats, "z": z, "x_hat": x_out, "prior": prior}
    return VGroup(x_in, enc, stats, mu, sigma, z, prior, epsilon, dec, x_out, links), parts


def bracket(ends: list, level: float, middle: float) -> VGroup:
    """A bracket joining the two things an ELBO term compares: from its label's
    spot on the bar at `level`, an arm runs along and turns into each end, with
    a head pointing at it."""
    return VGroup(*(route([point(middle, level), point(end[0], level), end], width=STROKE_THIN) for end in ends))


class VaeArchitecture(Figure):
    """The VAE end to end. The accent follows the sample: the mean and standard
    deviation the encoder outputs, the noise, and the code they make together.
    One standard normal serves twice, as the prior p(z) and as the source of
    the noise. The ELBO's two terms are brackets pointing at what each compares:
    the regularizer at the encoder's output distribution (the mean and standard
    deviation together, framed as one) and the prior, over the top, and the
    reconstruction at x and x-hat, along the bottom."""

    file = "vae-architecture"
    size = (760, 420)
    frame_h = 6.3

    def construct(self):
        encoder, decoder = r"q_\phi(\mathbf{z} \mid \mathbf{x})", r"p_\theta(\mathbf{x} \mid \mathbf{z})"
        drawing, parts = pipeline(encoder, decoder, ACCENT)
        reparam = math(r"\mathbf{z} = \boldsymbol{\mu} + \boldsymbol{\sigma} \odot \boldsymbol{\epsilon}", 28, ACCENT)
        reparam.next_to(parts["z"], DOWN, buff=0.3)

        # regularizer: the encoder's distribution against the prior, over the top
        top = PRIOR_Y + 0.85
        over = (STATS_X + SAMPLE_X) / 2
        regular = bracket([parts["stats"].get_top(), parts["prior"].get_top()], top, over)
        regular_label = math(r"\text{regularizer} \quad "
                             r"D_{\mathrm{KL}}\big(q_\phi(\mathbf{z} \mid \mathbf{x}) \,\|\, p(\mathbf{z})\big)", 26)
        regular_label.next_to(point(over, top), UP, buff=0.12)

        # reconstruction: x-hat against x, along the bottom
        bottom = -2.0
        under = (DATA_X + RECON_X) / 2
        recon = bracket([parts["x"].get_bottom(), parts["x_hat"].get_bottom()], bottom, under)
        recon_label = math(r"\text{reconstruction} \quad \hat{\mathbf{x}} \approx \mathbf{x} \quad "
                           r"\mathbb{E}_{q_\phi}\big[\log p_\theta(\mathbf{x} \mid \mathbf{z})\big]", 26)
        recon_label.next_to(point(under, bottom), DOWN, buff=0.12)
        self.add(fit(VGroup(drawing, reparam, regular, regular_label, recon, recon_label), self))


class CvaeArchitecture(Figure):
    """The conditional VAE: the same network, with the condition c fed to the
    encoder and to the decoder. The accent follows the condition."""

    file = "cvae-architecture"
    size = (760, 350)
    frame_h = 5.3

    def construct(self):
        drawing, _ = pipeline(r"q_\phi(\mathbf{z} \mid \mathbf{x}, c)", r"p_\theta(\mathbf{x} \mid \mathbf{z}, c)", INK)
        low = -2.15
        condition = box(math("c", 32, ACCENT), point((ENCODER_X + DECODER_X) / 2 - 0.4, low), width=0.62, height=0.55,
                        color=ACCENT, fill=0.1)
        bottom = -(BAR_H + 1.3) / 4  # where the slanted bottom edge crosses each network's centre
        wires = VGroup(
            route([condition.get_left(), point(ENCODER_X, low), point(ENCODER_X, bottom)], color=ACCENT),
            route([condition.get_right(), point(DECODER_X, low), point(DECODER_X, bottom)], color=ACCENT),
        )
        self.add(fit(VGroup(drawing, condition, wires), self))
