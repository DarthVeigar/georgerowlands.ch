---
name: figures
description: "Rules for figures in the vault: where images live and how they are embedded, figure widths, converting paper figures, when a figure comes from a source image, from manim (the default for anything drawn ourselves), or from a notebook or matplotlib run, captions, and source tables. Use whenever adding or changing a figure, diagram, plot or image on a page."
---

# Figures

Use this skill whenever a page gains, loses or changes a figure. The first question is always where the figure should come from:

- **The source already has it** (a paper's architecture diagram, a results plot, a table of numbers): use that image as-is.
- **It is a plot of data** (measurements, samples, a dataset, training curves): generate it from real computation, in a notebook cell when the code is worth keeping, otherwise with a one-time matplotlib script. Never draw it by hand.
- **Anything else we draw ourselves** (a schematic, an architecture, a data flow, a tree, a graph, a state machine, a Venn or geometric sketch, the graph of a function, an animation): draw it in **manim**, following the `manim` skill. This is the default.

The rules below say where the file goes, how it is embedded, and what each kind of figure must and must not contain.

## Images

- **Images:** store in `assets/`, one subfolder per **concept page** (`assets/attention/`, `assets/kv-cache/`), except figures pulled from a fetched paper, which live under the **paper slug** (`assets/attention-2017/`). Asset filenames follow the same lowercase-hyphenated style as pages (`qkv-projections.png`, never `attentionMechanism.png`); rename on import if the source uses another style. Embed with **standard relative markdown** using the correct depth from the page: `![alt text](../../../assets/figure.svg)` from a `concepts/<domain>/<track>/` page, `![alt text](../../../../assets/figure.svg)` from the deeper `concepts/<domain>/<area>/<track>/` (e.g. the `large-language-models/` tracks) or `<domain>/<track>/<subtrack>/`, and `![alt text](../assets/figure.svg)` from `papers/` (all render in Obsidian *and* the SvelteKit site). Do **not** use Obsidian-only `![[...]]` embeds for images. **Figure width is settable** with an Obsidian-style hint on the alt text, `![alt|560](../../../assets/figure.svg)`, which sets the rendered width in pixels (the trailing `|<number>`); omit it to use the default width. Use it for wide diagrams that would otherwise be squeezed; the number is capped by the column, and height follows the image's aspect ratio.

**Figures (important):** notes should be richly illustrated. A concept page that explains something visual (an architecture, a transformation, a results plot) **should include a figure or diagram**.
- Embeddable figures (png/jpg/svg) are already in `assets/<slug>/`; embed the relevant ones with `![alt](../assets/<slug>/<path>)`.
- Convertible figures (pdf/eps) must be converted into `assets/<slug>/` before embedding. On macOS: `sips -s format png in.pdf --out out.png`. If installed: `pdftocairo -png in.pdf out` or `pdftocairo -svg in.pdf out.svg`.
- When a custom **diagram** (a schematic, architecture, data-flow, state machine, tree, graph, Venn or geometric sketch) explains the idea better than the paper's raw figure, draw it in manim (see the `manim` skill).
- **Never hand-place the points of a plot** (line/scatter/bar chart, histogram, a density, a sampled point cloud, a curve such as $f(x)=x^{3/4}$). A hand-drawn plot is imprecise and easily hallucinated, misrepresenting the very data it claims to show. See Figures and plots below.
- Embed only figures you actually reference and explain; do not dump every figure. Run `wiki lint` afterward to catch any unresolved image paths.

## Figures and plots

Diagrams and plots are held to different standards.

- A **diagram**, a schematic, architecture, data-flow, state machine, tree, graph, Venn or geometric sketch, is drawn in **manim** (see the `manim` skill), which renders a transparent WebP in the site's palette. Hand-write an SVG only when manim genuinely cannot draw the figure, and say why in the log entry. Existing SVGs stay until their page is redrawn.
- A **plot**, a line chart, scatter, bar chart, histogram, a probability density, a sampled point cloud, or a curve such as $f(x) = x^{3/4}$, must **never** have its points placed by hand. Hand-placed points and curves are imprecise and easily hallucinated, misrepresenting the very data they claim to show. A plot must be produced from **real computation**, preferring, in order:
  1. an **existing image** from a source or the user, used as-is (never redraw a provided plot);
  2. for the **graph of a function**, a manim figure that plots the function itself (`axes.plot(lambda x: ...)`), which counts as real computation;
  3. for **data** (measurements, samples, an experiment), a **notebook** cell whose code generates the plot from a genuine example, task, or exploration, embedded via the notebook directive (see the `notebooks` skill), when the computation is worth keeping;
  4. otherwise a **one-time Python/matplotlib** run rendering a precise PNG into `assets/<slug>/`, when a standalone figure is not worth a notebook. Take its colours from `manim/theme.py`'s `mpl_cycle()` so it matches the manim figures.

If you find yourself typing the coordinates of a curve or a scatter of points, stop and compute them instead.

**No caption text inside a figure.** The markdown alt text *is* the caption, and the site renders it below the image. A figure that ends with its own summary line ("Each query halves the bracket, so...") produces two captions stacked on top of each other, and the one inside the image cannot be restyled, translated, or read by a screen reader as caption text. Keep inside the SVG only what labels its parts: axis names, box and arrow labels, short annotations that point at a specific element. Anything that reads as a sentence about the figure as a whole belongs in the alt text.

**A table of source data is an image, not retyped markdown.** Results tables from a paper follow the same rule as plots: reproduce the source image rather than hand-copying the numbers into a markdown table, which invites transcription errors and drops the original's structure (grouped rows, footnote markers, column headings). Retype a table only when you are building it yourself from several sources, or when it is a short conceptual comparison rather than reported measurements.

## Before you finish

- The figure file is in the right `assets/` subfolder, with a lowercase, hyphenated name.
- A figure we drew is a manim figure, rendered by `manim/render.py` and looked at (see the `manim` skill).
- The embed uses standard relative markdown with the right number of `../` for the page's depth.
- The alt text is the caption, and the image itself holds no caption sentence.
- Every figure on the page is referenced and explained in the text.
- `wiki lint` passes, so no image path is broken.
