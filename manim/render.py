"""Render the wiki figures and copy them into the vault.

Everything ships as WebP: lossless, transparent, and about a third the size of
the equivalent PNG. Stills come from manim's last frame, and animations from
the transparent PNG sequence manim writes, packed into one animated file.

Manim has no vector output, so figures render at `scale` times their display
size to stay crisp on high-density screens.

    uv run render.py                 # every figure, copied into the vault
    uv run render.py --only union    # one figure
    uv run render.py --no-copy       # leave the renders in media/
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import numpy as np
from manim import tempconfig
from PIL import Image

from figure import Animated, Figure, figures_in
from scenes import (
    absolute_value,
    bipartite,
    breadth_first_search,
    cellular_automata,
    centrality,
    communities,
    complex_numbers,
    connected_components,
    connectivity,
    countability,
    cryptography,
    depth_first_search,
    diffie_hellman,
    diffusion,
    diffusion_models,
    elliptic_curves,
    equivalence,
    functions,
    graphs,
    hash_functions,
    inner_product,
    intervals,
    linear_equations,
    multirelational,
    network_reduction,
    number_sets,
    orders,
    pumping_lemma,
    real_numbers,
    relations,
    sets,
    shortest_path,
    supremum_infimum,
    vectors,
    walks_paths_cycles,
)

VAULT = Path(__file__).parent.parent / "vault" / "assets"
OUT = Path(__file__).parent / "media" / "webp"

#: Figure module to the vault asset folder its files belong in.
MODULES = {
    sets: "sets",
    relations: "relations",
    equivalence: "equivalence-relations",
    orders: "order-relations",
    functions: "functions",
    complex_numbers: "complex-numbers",
    countability: "countability",
    number_sets: "number-sets",
    real_numbers: "real-numbers",
    absolute_value: "absolute-value",
    intervals: "intervals",
    supremum_infimum: "supremum-and-infimum",
    vectors: "vectors",
    inner_product: "inner-product",
    linear_equations: "linear-equations",
    graphs: "graphs",
    walks_paths_cycles: "walks-paths-cycles",
    connected_components: "connected-components",
    breadth_first_search: "breadth-first-search",
    depth_first_search: "depth-first-search",
    shortest_path: "shortest-path",
    multirelational: "multirelational-graphs",
    bipartite: "bipartite-graphs",
    network_reduction: "network-reduction",
    cellular_automata: "cellular-automata",
    centrality: "centrality",
    communities: "communities",
    connectivity: "connectivity",
    pumping_lemma: "pumping-lemma",
    cryptography: "cryptography",
    hash_functions: "cryptographic-hash-functions",
    diffie_hellman: "diffie-hellman",
    elliptic_curves: "elliptic-curve-cryptography",
    diffusion_models: "diffusion-models",
    diffusion: "diffusion",
}


def settings(scene: type[Figure]) -> dict:
    """The manim config every figure shares."""
    width, height = (side * scene.scale for side in scene.size)
    return {
        "pixel_width": width,
        "pixel_height": height,
        "frame_height": scene.frame_h,
        "frame_width": scene.frame_w(),
        "background_opacity": 0.0,
        "format": "png",
        "output_file": scene.file,
        "verbosity": "ERROR",
        "movie_file_extension": ".mov",
    }


def straight(path: Path | str) -> Image.Image:
    """Read a rendered frame with its real colours.

    Cairo multiplies every colour by its alpha and manim writes those numbers
    out unchanged, so a translucent fill comes out darker than the palette:
    grey on the light background and close to invisible on the dark one.
    Dividing by the alpha again gives back the colour the figure asked for.
    """
    pixels = np.asarray(Image.open(path).convert("RGBA")).astype(float)
    alpha = np.maximum(pixels[..., 3:], 1.0)
    pixels[..., :3] = np.minimum(pixels[..., :3] * 255 / alpha, 255)
    return Image.fromarray(pixels.round().astype("uint8"), "RGBA")


def frames(scene: type[Figure]) -> list[Image.Image]:
    """Render a figure and return its frames, one for a still."""
    config = settings(scene)
    if issubclass(scene, Animated):
        # A shorter re-render overwrites frame 0 onward and leaves the old tail
        # behind, so the sequence starts from an empty directory every time.
        shutil.rmtree(Path("media") / scene.file, ignore_errors=True)
        config |= {"frame_rate": scene.fps, "media_dir": str(Path("media") / scene.file)}
    else:
        config |= {"save_last_frame": True, "write_to_movie": False}

    with tempconfig(config):
        instance = scene()
        instance.render()
        if not issubclass(scene, Animated):
            return [straight(instance.renderer.file_writer.image_file_path)]

    written = sorted((Path("media") / scene.file / "images").rglob("*.png"))
    return [straight(path) for path in written]


def save(images: list[Image.Image], scene: type[Figure], destination: Path) -> Path:
    """Write one WebP, animated when there is more than one frame."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    options = {"format": "WEBP", "lossless": True, "quality": 100, "method": 6}

    if len(images) > 1:
        step = round(1000 / scene.fps)
        durations = [step] * (len(images) - 1) + [step + scene.hold_ms]
        options |= {
            "save_all": True,
            "append_images": images[1:],
            "duration": durations,
            "loop": 0,
            "minimize_size": True,
        }

    images[0].save(destination, **options)
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", help="render just the figure with this file name")
    parser.add_argument("--no-copy", action="store_true", help="skip copying into the vault")
    args = parser.parse_args()

    rendered = 0
    for module, folder in MODULES.items():
        for scene in figures_in(module):
            if args.only and args.only != scene.file:
                continue
            rendered += 1
            images = frames(scene)
            built = save(images, scene, OUT / folder / f"{scene.file}.webp")
            size_kb = built.stat().st_size / 1024
            count = f"{len(images):3d} frames" if len(images) > 1 else "      still"
            if args.no_copy:
                print(f"{scene.file:26} {count} {size_kb:7.1f} kB  {built}")
                continue
            # A figure lands in its module's folder plus any `also` folders, so
            # a page reusing it never holds a stale duplicate.
            for destination in (folder, *scene.also):
                (VAULT / destination).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(built, VAULT / destination / built.name)
            print(f"{scene.file:26} {count} {size_kb:7.1f} kB  -> {', '.join((folder, *scene.also))}/{built.name}")

    if args.only and not rendered:
        raise SystemExit(f"no figure named {args.only!r}")


if __name__ == "__main__":
    main()
