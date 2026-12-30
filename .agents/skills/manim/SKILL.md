---
name: manim
description: "Drawing vault figures with manim in the repo's `manim/` project: the house palette and stroke tiers, the Figure and Animated base classes, the shared primitives in shapes.py, rendering transparent WebP into the vault with render.py, and checking the result. Carries a Manim Community API reference in manimce/. Use whenever drawing, redrawing or changing a diagram, geometric sketch, function plot or animation for a vault page, or touching anything under manim/."
---

# Manim figures

Manim is the default way to draw a figure for the vault (the `figures` skill says when a figure comes from somewhere else instead). The code lives in `manim/`, a uv project of its own, and every figure ships as a transparent WebP in `vault/assets/<page>/`.

This skill has two layers:

- **The house rules below**, which make every figure look like part of the same site. They are binding.
- **The Manim Community API reference in `manimce/`**, copied from a public skill (see `manimce/README.md`). Read the file for whatever API you are using: `axes.md` and `graphing.md` for plots, `latex.md` for coloured formulas, `positioning.md` and `grouping.md` for layout, `animations.md`, `transform-animations.md`, `timing.md` and `updaters.md` for motion, `lines.md` and `shapes.md` for primitives. It was written for standalone videos, so **wherever it disagrees with this file, this file wins**. The overrides are listed in [What the reference gets wrong here](#what-the-reference-gets-wrong-here).

## Setup

Run everything from `manim/`:

```bash
uv sync                          # once: installs manim into manim/.venv
uv run render.py --only <file>   # render one figure and copy it into the vault
uv run render.py                 # render every figure
uv run render.py --no-copy       # leave renders in manim/media/webp/ only
uvx ruff check .                 # catches an undefined name before a render does
```

Python is pinned to 3.12 (manim's `glcontext` has no 3.13 wheel). Text is set with LaTeX, so `latex` and `dvisvgm` must be on `PATH`. If they are not, the README lists the TeX Live packages manim needs. `manim/` is deliberately not part of the `notebooks/` uv workspace, so its Python pin and TeX dependency stay out of the notebooks.

## Layout

| File | What it holds |
| --- | --- |
| `theme.py` | The palette, the LaTeX text helpers, the five stroke tiers, the arrowhead size, the dot radii |
| `figure.py` | The `Figure` and `Animated` base classes, `point()`, `fit()`, figure discovery |
| `shapes.py` | Primitives used by more than one page: arrows and guides, the restyled coordinate systems, real lines and intervals, ovals and mappings, relation matrices, digraphs, graphs, Hasse diagrams, two-panel layouts |
| `scenes/<page>.py` | One module per vault page, holding only that page's layouts |
| `render.py` | `MODULES` (scene module to asset folder), the shared manim config, the WebP writer |

## Adding a figure

1. **Find or create the page's module** in `scenes/`, named after the page with underscores (`absolute_value.py` for `absolute-value`). Its docstring says what the page claims and how the figures show it. Read `theme.py`, `shapes.py` and one or two neighbouring modules first, and reuse what is there.
2. **Subclass `Figure`** (or `Animated` for motion) and set:
   - `file`: the asset name, lowercase and hyphenated (`distance-on-the-line`). A class without its own `file` is treated as an abstract base and not rendered.
   - `size`: the display size in CSS pixels, `(width, height)`. `render.py` multiplies it by `scale` (3 for stills, 2 for animations) so it stays crisp on high-density screens.
   - `frame_h`: the world height that fills the frame, which sets the scale of world units.
   - a docstring saying what the figure shows and why.
3. **Build it in `construct`.** Lay positions out with `point(x, y)`, then pass the finished drawing through `fit(drawing, self)`, so a label added later shrinks the drawing instead of silently cropping it. Draw stills with `self.add(...)`. In an `Animated`, use `self.play(...)` as in any manim scene.
4. **Register a new module** in `MODULES` in `render.py`, mapped to the page's asset folder (normally the page slug). If a second page embeds the same figure, list that page's folder in the figure's `also` instead of copying the file by hand. `render.py` then writes it to both folders, so the copy can never go stale.
5. **Render and look at it.** Run `uv run render.py --only <file>`, then open the WebP in `vault/assets/<folder>/` with the Read tool and check it yourself: nothing cropped, no labels colliding, arrowheads clear of their targets, accent only on the subject. Before finishing, make sure it reads on both backgrounds, `#f6f6f4` and `#0e0e10`. Iterate until it is right. A figure you have not looked at is not done.
6. **Embed it** following the `figures` skill. Start the width hint at `size[0]`, the size the figure was drawn for, and lower it only if the page reads better that way: `![caption|620](../../../assets/absolute-value/distance-on-the-line.webp)`. The caption goes in the alt text, never inside the figure.
7. **Run `uvx ruff check .`** in `manim/`, then `wiki lint` from the repo root.

## House style

### Colour

The site shows each figure on a light or a dark background (`#f6f6f4` or `#0e0e10`), and the reader can flip between them. So every colour is mid-tone, and figures are always transparent.

- **`INK` is the structure**: outlines, axes, labels, scenery.
- **`ACCENT` (the site purple) is reserved for whatever the figure is about**: the shaded region, the result, the arrow the text is discussing. One figure has one subject. If everything is accented, nothing is.
- **`SERIES[1]` marks a second result** when one figure has two, such as a sum and a difference. Use the rest of `SERIES` in order for categories, `SERIES_SOFT` for a fill under a `SERIES` stroke, and `VIOLET_RAMP` for ordered quantities.
- Mark regions with `shade()`, outline subsets with `hull()`, and leave a shape unfilled with `outline()`.
- Never use manim's colour constants (`BLUE`, `WHITE`, `YELLOW_C`, ...), raw hex values in a scene, or a background of any kind (`background_color`, `BackgroundRectangle`, a filled frame).
- A matplotlib plot that sits beside manim figures takes the same colour order from `theme.mpl_cycle()`.

### Strokes, arrows, dots

- **Every stroke is one of the five tiers** in `theme.py`. `STROKE` is the subject (accented arrows, plotted curves, results), `STROKE_MID` ordinary arrows, `STROKE_THIN` outlines, axes, node circles and angle arcs, `GUIDE` dashed guides, Hasse edges and hulls, and `HAIRLINE` grids and table rules. Never write a literal `stroke_width`.
- **Every arrowhead comes from one place**: straight arrows through `shapes.arrow`, curved ones through `shapes.curved_arrow`, box-to-box arrows through `shapes.flow`, and axis tips through `AXIS_STYLE`. All of them use `TIP`. Never build a raw `Arrow` or `Vector` with its own tip.
- **A path whose vertices in between are left out is a `shapes.squiggle`**, and a straight line or arrow is always a single edge. Don't use dots (`\cdots`), empty circles or a plain arrow for the left-out part. The waves are irregular on purpose, because such a path could go anywhere: every squiggle gets its own seed, two routes next to each other are not mirror images, and the same part of a path keeps its seed across the panels of a figure. For a path in an undirected graph use `head=False`. A concrete graph where every vertex matters keeps its edges.
- Points use `DOT_R` for a point the figure is about and `DOT_SMALL` for scenery.

### Text and math

- Set all text with LaTeX through `theme.math` (math mode), `theme.text` (words), `theme.math_parts` (a formula whose pieces are coloured to match what they name in the drawing) and `theme.name` (the bold name of a set). Never use `Text` or `MarkupText`: those use system fonts, which do not match the page.
- Notation in a figure is the notation on the page and follows `writing/notation.md`. A symbol in the figure means the same thing it means in the text beside it.
- Labels name parts of the figure. A sentence about the figure as a whole is a caption and belongs in the alt text.

### Coordinate systems and plots

- Use the restyled systems in `shapes.py`: `plot_axes` for a function graph, `number_grid` for a plane, `complex_plane`, `real_line` for the number line, with `endpoint` and `stretch` for intervals. They are manim's own `Axes`, `NumberPlane` and `ComplexPlane` with `AXIS_STYLE` applied once.
- **A function is plotted from the function**, `axes.plot(lambda x: ...)` or `axes.plot_parametric_curve(...)`, which counts as real computation under the `figures` skill. Never place a curve's points by hand. A plot of measured or sampled data (training curves, a dataset, an experiment) still comes from a notebook or a matplotlib run, not from manim.

### Shared primitives

- A primitive moves into `shapes.py` as soon as a second page needs it. A scene module never imports from another scene module.
- Digraphs, graphs and Hasse diagrams are drawn by hand in `shapes.py` (`digraph_of`, `graph_of`, `hasse_of`), because manim's `Graph` cannot draw self-loops, merged two-way arrows, or edges trimmed clear of bare labels. Use those, not `Graph`.

### Animations

- Subclass `Animated` and use `self.play(...)`. Frames render at `scale = 2` and `fps = 15`, and `render.py` packs manim's transparent PNG frames into one looping animated WebP, with `hold_ms` of rest on the last frame. Manim has no animated format with real transparency, which is why the packing step is ours.
- Animate only when the motion is the point (a fold, a transform, a process unfolding), and keep it short: every frame is lossless, and the size `render.py` prints is what the reader downloads.

## What the reference gets wrong here

The `manimce/` files are good on the API, but in this project:

- **Do not render with the `manim` CLI** (`manim -pql scene.py Scene`, quality flags, `--format gif`) or add a `manim.cfg`. `render.py` sets the pixel size, frame size, transparency and output format for every figure, and only its output belongs in the vault.
- **Do not `from manim import *`.** Import names explicitly, as the existing modules do, so ruff catches a typo before a render does.
- **Ignore its colour, background, stroke-width and font advice** (`colors.md`, `config.md`'s background colours, `styling.md`'s stroke widths, `text.md`'s fonts). Use the house style above.
- **The default frame is not 14.2 × 8 here.** Each figure sets its own frame from `size` and `frame_h`, so position with `point()` and `fit()` rather than with edge constants like `to_edge` and `to_corner`.

## Changing shared code

Renders are deterministic: an unchanged figure re-renders to the same bytes. After you change `theme.py`, `shapes.py` or `figure.py`, run `uv run render.py` for everything, then `git status vault/assets`. That lists exactly the figures your change touched, so look at each one. Commit the manim source and the WebP files it produced together, in this repository.

## Before you finish

- The figure has a docstring, its own `file`, a `size` and a `frame_h`, and its module is in `MODULES`. A figure that a second page embeds lists that page's folder in `also`.
- Only theme colours, stroke tiers and the `shapes.py` arrow and axis factories are used. Accent marks the subject alone.
- You have looked at the rendered WebP: nothing is cropped or colliding, and it reads on both backgrounds.
- The embed has a width hint (normally `size[0]`), and the caption is in the alt text.
- `uvx ruff check .` in `manim/` and `wiki lint` both pass.
