"""Figures for the vault's `walks-paths-cycles` page.

One directed acyclic graph, laid out in levels so that every arc points
downwards. Drawn by hand rather than by a layout engine because the point of the
figure is that the levels exist: an arc that went back up would be a cycle, and
the layout is what makes that visible.
"""

from __future__ import annotations

from figure import Figure, fit, point
from shapes import graph_of


class AcyclicGraph(Figure):
    """A DAG in levels, replacing the source's hierarchical vis-network widget."""

    file = "acyclic-graph"
    size = (560, 360)
    frame_h = 4.4

    def construct(self):
        # Index order follows the levels, so the labels are not 1..n.
        spots = (
            point(0.0, 1.65),    # 0  labelled 5, the only source
            point(-1.35, 0.55),  # 1  labelled 2
            point(1.35, 0.55),   # 2  labelled 6
            point(-2.3, -0.55),  # 3  labelled 1
            point(-0.7, -0.55),  # 4  labelled 4
            point(1.35, -0.55),  # 5  labelled 8
            point(-0.7, -1.65),  # 6  labelled 3
            point(0.6, -1.65),   # 7  labelled 7
            point(2.2, -1.65),   # 8  labelled 9
        )
        self.add(fit(graph_of(
            spots,
            [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (4, 6), (5, 7), (5, 8)],
            labels=("5", "2", "6", "1", "4", "8", "3", "7", "9"),
            directed=True,
        ), self))
