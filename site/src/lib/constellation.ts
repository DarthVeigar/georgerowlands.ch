type Node = { x: number; y: number; vx: number; vy: number };

// Decorative drifting mini-graph for the section separators: random nodes,
// proximity edges (no lone vertex), one pulsing accent node.
export function initConstellation(canvas: HTMLCanvasElement): () => void {
	const ctx = canvas.getContext('2d')!;
	const dpr = window.devicePixelRatio || 1;
	const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	const css = (v: string) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

	let w = 0,
		h = 0,
		nodes: Node[] = [],
		sel = 0,
		t = 0,
		raf = 0;

	function resize() {
		const r = canvas.getBoundingClientRect();
		w = r.width;
		h = r.height;
		canvas.width = w * dpr;
		canvas.height = h * dpr;
		ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
	}

	function build() {
		const n = Math.max(8, Math.min(26, Math.round((w + 2 * h) / 55)));
		nodes = Array.from({ length: n }, () => ({
			x: Math.random() * w,
			y: Math.random() * h,
			vx: (Math.random() - 0.5) * 0.18,
			vy: (Math.random() - 0.5) * 0.18
		}));
	}

	function step() {
		const fg = css('--fg'),
			line = css('--line'),
			accent = css('--accent');
		ctx.clearRect(0, 0, w, h);
		ctx.strokeStyle = line;
		ctx.lineWidth = 1;

		const degree = new Array(nodes.length).fill(0);
		for (let i = 0; i < nodes.length; i++) {
			for (let j = i + 1; j < nodes.length; j++) {
				const dx = nodes[i].x - nodes[j].x,
					dy = nodes[i].y - nodes[j].y;
				if (Math.hypot(dx, dy) < 96) {
					degree[i]++;
					degree[j]++;
					edge(nodes[i], nodes[j]);
				}
			}
		}
		// guarantee no lone vertex: connect any unconnected node to its nearest neighbour
		for (let i = 0; i < nodes.length; i++) {
			if (degree[i] > 0) continue;
			let best = -1,
				bestD = Infinity;
			for (let j = 0; j < nodes.length; j++) {
				if (i === j) continue;
				const dx = nodes[i].x - nodes[j].x,
					dy = nodes[i].y - nodes[j].y,
					d = dx * dx + dy * dy;
				if (d < bestD) {
					bestD = d;
					best = j;
				}
			}
			if (best >= 0) edge(nodes[i], nodes[best]);
		}
		ctx.globalAlpha = 1;

		nodes.forEach((n, i) => {
			if (!reduce) {
				n.x += n.vx;
				n.y += n.vy;
				if (n.x < 4 || n.x > w - 4) n.vx *= -1;
				if (n.y < 4 || n.y > h - 4) n.vy *= -1;
			}
			if (i === sel) {
				const pr = 3 + (Math.sin(t * 0.12) + 1) * 2.5;
				ctx.strokeStyle = accent;
				ctx.globalAlpha = 0.6;
				ctx.strokeRect(n.x - pr, n.y - pr, pr * 2, pr * 2);
				ctx.globalAlpha = 1;
				ctx.fillStyle = accent;
				ctx.fillRect(n.x - 2, n.y - 2, 4, 4);
			} else {
				ctx.fillStyle = fg;
				ctx.fillRect(n.x - 1.5, n.y - 1.5, 3, 3);
			}
		});

		t += 1;
		if (!reduce && t % 110 === 0) sel = (Math.random() * nodes.length) | 0;
	}

	function edge(a: Node, b: Node) {
		ctx.globalAlpha = 0.72;
		ctx.beginPath();
		ctx.moveTo(a.x, a.y);
		ctx.lineTo(b.x, b.y);
		ctx.stroke();
	}

	resize();
	build();
	step();
	const onResize = () => {
		resize();
		build();
		if (reduce) step();
	};
	window.addEventListener('resize', onResize);
	if (!reduce) {
		const loop = () => {
			step();
			raf = requestAnimationFrame(loop);
		};
		raf = requestAnimationFrame(loop);
	}

	return () => {
		cancelAnimationFrame(raf);
		window.removeEventListener('resize', onResize);
	};
}
