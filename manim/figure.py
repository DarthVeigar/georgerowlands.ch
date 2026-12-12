"""Base class and geometry helpers shared by every figure module."""

from __future__ import annotations

from types import ModuleType

import numpy as np
from manim import ORIGIN, Mobject, Scene


class Figure(Scene):
    """A still figure, rendered from its last frame.

    Subclasses set `file` (the asset name), `size` (display size in CSS pixels,
    which render.py multiplies by `scale`) and `frame_h` (the world height that
    fills the frame, so world units are frame_h / size[1] pixels).
    """

    file = "figure"
    size = (420, 260)
    frame_h = 5.0
    scale = 3

    #: Extra vault asset folders that also embed this figure, beyond the one
    #: its module renders into. render.py copies the file to each, so a page
    #: reusing a figure never holds a stale duplicate.
    also: tuple[str, ...] = ()

    @classmethod
    def frame_w(cls) -> float:
        width, height = cls.size
        return cls.frame_h * width / height


class Animated(Figure):
    """A figure with motion, written as an ordinary manim scene.

    manim exports the frames itself as a transparent PNG sequence, and
    render.py packs them into an animated WebP. That last step is ours because
    manim has no animated format that keeps a real alpha channel: GIF carries
    only one bit of it, and webm and mov are video rather than images.

    Frames render at a lower `scale` than stills, since there are many of them
    and motion hides the difference.
    """

    scale = 2
    fps = 15

    #: Extra milliseconds on the final frame, so the loop has a beat of rest.
    hold_ms = 1400


def point(x: float, y: float) -> np.ndarray:
    """A manim position from plane coordinates."""
    return np.array([x, y, 0.0])


def fit(drawing: Mobject, figure: Figure, margin: float = 0.3) -> Mobject:
    """Centre a drawing, shrinking it if it would otherwise leave the frame.

    Positions inside a figure are written by hand, so a label added later can
    push the whole thing past an edge. Measuring the finished drawing and
    scaling once is what keeps that from silently cropping.
    """
    room_w = figure.frame_w() - 2 * margin
    room_h = figure.frame_h - 2 * margin
    factor = min(room_w / drawing.width, room_h / drawing.height, 1.0)
    return drawing.scale(factor).move_to(ORIGIN)


def figures_in(module: ModuleType) -> list[type[Figure]]:
    """Every Figure defined in `module`, in source order.

    A class counts only if it names its own `file`, which is what separates a
    renderable figure from an abstract base shared by several of them.
    """
    return [
        value
        for value in vars(module).values()
        if isinstance(value, type)
        and issubclass(value, Figure)
        and value.__module__ == module.__name__
        and "file" in vars(value)
    ]
