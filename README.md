# manim-wiki

Figures for the [llm-wiki](../llm-wiki) vault, drawn with [manim](https://www.manim.community/).

Every figure ships as a **transparent WebP**, lossless and about a third the
size of the equivalent PNG. The site paints figures on one of two mattes
(`#f6f6f4` or `#0e0e10`) and gives the reader a button to flip between them, so
the palette in `theme.py` is mid-tone throughout and never assumes a light or
dark background. Structure is grey, and the site's accent purple is reserved for
whatever the figure is about.

Manim has no vector output, so figures render at `scale` times their display
size to stay crisp on high-density screens.

Stills come from manim's last frame. Animated figures are ordinary manim scenes
using `self.play(...)`, rendered with `format="png"` so manim writes the frames
itself as a transparent PNG sequence, which `render.py` then packs into one
animated WebP. That last step is ours because manim has no animated format that
keeps a real alpha channel: GIF carries only one bit of it, and webm and mov are
video rather than images.

## Layout

| File | What it holds |
| --- | --- |
| `theme.py` | Palette, LaTeX text helpers, and the fill and stroke styling |
| `figure.py` | The `Figure` and `Animated` base classes, `point()`, `fit()`, and scene discovery |
| `shapes.py` | Drawing primitives used by more than one page: ovals, mapping arrows, relation matrices, digraphs, Hasse diagrams, panels, axes |
| `scenes/*.py` | One module per vault page, holding only that page's layouts |
| `render.py` | Renders figures and copies the WebP files into the vault |

`shapes.py` exists so a function can be drawn as the relation it is, and an
equivalence relation as the relation it is. A primitive moves there the moment a
second page needs it, rather than being imported from whichever page happened to
need it first.

`SERIES` in `theme.py` is matplotlib's tab10 with its purple swapped for the
site accent, so a matplotlib plot can share the same colour order through
`mpl_cycle()`. Accent marks whatever the figure is about, and `SERIES[1]` marks
a second result when one figure has two, such as a sum and a difference.

## Rendering

```bash
uv run render.py                 # every figure, copied into the vault
uv run render.py --only union    # one figure
uv run render.py --no-copy       # leave the renders in media/
uvx ruff check .                 # catches an undefined name before a render does
```

## Requirements

`uv sync` installs manim. Text is set with LaTeX, so a TeX distribution must be
on `PATH`:

- TeX Live 2026, installed to `C:/Users/George/texlive/2026`, from
  <https://www.tug.org/texlive/windows.html>
- the packages manim needs, added with
  `tlmgr install amsmath babel-english cbfonts-fd cm-super count1to ctex doublestroke dvisvgm everysel fontspec frcursive fundus-calligra gnu-freefont jknapltx latex-bin mathastext microtype multitoc physics prelim2e preview ragged2e relsize rsfs setspace standalone tipa wasy wasysym xcolor xetex xkeyval`

Python is pinned to 3.12, since manim's `glcontext` dependency has no 3.13
wheel and would otherwise need a C++ toolchain to build.

## Adding a figure

Subclass `Figure` in a module under `scenes/`, set `file`, `size` and
`frame_h`, and build the drawing in `construct`. Subclass `Animated` instead
for motion, and use `self.play(...)` as in any manim scene. Anything that names
its own `file` is picked up automatically, so an abstract base shared by several
figures is skipped. Register a new module in `MODULES` in `render.py` to say
which vault asset folder its files belong in.
