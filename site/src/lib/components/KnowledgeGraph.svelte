<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { graph } from '$lib/graph';

	// `current` is the slug of the page this graph sits on ('' on the homepage).
	// The homepage graph auto-tours via an idle random walk; a note page highlights its own node.
	let { current = '', title = $bindable('') }: { current?: string; title?: string } = $props();

	let canvas: HTMLCanvasElement;

	onMount(() => {
		const ctx = canvas.getContext('2d')!;
		const dpr = window.devicePixelRatio || 1;
		const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
		const css = (v: string) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

		// On a note page (`current` set), restrict the sidebar graph to the current node and the
		// notes it links with directly; the homepage keeps the full graph.
		let nodes = graph.nodes;
		let edges = graph.edges;
		const curFull = nodes.findIndex((n) => n.slug === current);
		if (current && curFull >= 0) {
			const nbrs = new Set([curFull]);
			for (const [a, b] of edges) {
				if (a === curFull) nbrs.add(b);
				else if (b === curFull) nbrs.add(a);
			}
			const keep = [...nbrs];
			const local = new Map(keep.map((g, i) => [g, i]));
			nodes = keep.map((g) => graph.nodes[g]);
			edges = graph.edges
				.filter(([a, b]) => local.has(a) && local.has(b))
				.map(([a, b]) => [local.get(a)!, local.get(b)!] as [number, number]);
		}

		const adj: number[][] = nodes.map(() => []);
		for (const [a, b] of edges) {
			adj[a].push(b);
			adj[b].push(a);
		}

		// label connected components so the idle walk can jump only across them
		const comp = new Array<number>(nodes.length).fill(-1);
		let componentCount = 0;
		for (let i = 0; i < nodes.length; i++) {
			if (comp[i] !== -1) continue;
			const stack = [i];
			comp[i] = componentCount;
			while (stack.length) {
				const u = stack.pop()!;
				for (const v of adj[u])
					if (comp[v] === -1) {
						comp[v] = componentCount;
						stack.push(v);
					}
			}
			componentCount++;
		}
		const compSize = new Array<number>(componentCount).fill(0);
		for (const c of comp) compSize[c]++;
		// a lone node (its own component) lingers ~2s before jumping away; others pause briefly
		const dwellAt = (i: number) => (compSize[comp[i]] === 1 ? 120 : 16);

		const P = nodes.map(() => ({ x: 0, y: 0, vx: 0, vy: 0 }));
		const curIdx = nodes.findIndex((n) => n.slug === current);
		const idleTour = !current;
		let w = 0,
			h = 0,
			hovered = -1,
			placed = false,
			L = 60,
			REP = 900,
			spot = -1,
			raf = 0;
		let wFrom = -1,
			wTo = -1,
			wP = 0,
			wPrev = -1,
			dwell = 0,
			jumping = false;

		function resize() {
			const r = canvas.getBoundingClientRect();
			w = r.width;
			h = r.height;
			canvas.width = w * dpr;
			canvas.height = h * dpr;
			ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
			// The 40px floor keeps the sidebar graphs airy, but the whole vault on a phone-sized
			// canvas needs shorter edges, or repulsion pins most nodes against the walls.
			const floor = idleTour && w < 600 ? 16 : 40;
			L = Math.max(floor, Math.min(190, Math.sqrt((w * h) / Math.max(1, nodes.length)) * 0.62));
			REP = L * L * 0.55;
			if (!placed) {
				for (const p of P) {
					p.x = w * (0.2 + 0.6 * Math.random());
					p.y = h * (0.2 + 0.6 * Math.random());
				}
				placed = true;
			}
		}

		function sim() {
			const pad = 9,
				cx = w / 2,
				cy = h / 2;
			for (let i = 0; i < P.length; i++) {
				for (let j = i + 1; j < P.length; j++) {
					const dx = P[i].x - P[j].x,
						dy = P[i].y - P[j].y;
					const d2 = dx * dx + dy * dy + 0.01,
						d = Math.sqrt(d2);
					const f = REP / d2,
						fx = (dx / d) * f,
						fy = (dy / d) * f;
					P[i].vx += fx;
					P[i].vy += fy;
					P[j].vx -= fx;
					P[j].vy -= fy;
				}
			}
			for (const [a, b] of edges) {
				const dx = P[b].x - P[a].x,
					dy = P[b].y - P[a].y,
					d = Math.hypot(dx, dy) + 0.01;
				const f = (d - L) * 0.02,
					fx = (dx / d) * f,
					fy = (dy / d) * f;
				P[a].vx += fx;
				P[a].vy += fy;
				P[b].vx -= fx;
				P[b].vy -= fy;
			}
			for (const p of P) {
				p.vx += (cx - p.x) * 0.004 + (Math.random() - 0.5) * 0.05;
				p.vy += (cy - p.y) * 0.004 + (Math.random() - 0.5) * 0.05;
				p.vx *= 0.82;
				p.vy *= 0.82;
				const sp = Math.hypot(p.vx, p.vy);
				if (sp > 2) {
					p.vx *= 2 / sp;
					p.vy *= 2 / sp;
				}
				p.x = Math.max(pad, Math.min(w - pad, p.x + p.vx));
				p.y = Math.max(pad, Math.min(h - pad, p.y + p.vy));
			}
		}

		function draw() {
			const fg = css('--fg'),
				line = css('--line'),
				accent = css('--accent'),
				bg = css('--bg');
			const active = hovered >= 0 ? hovered : spot >= 0 ? spot : curIdx;
			ctx.clearRect(0, 0, w, h);
			ctx.lineWidth = 1;
			for (const [a, b] of edges) {
				const hot = active >= 0 && (a === active || b === active);
				ctx.strokeStyle = hot ? accent : line;
				ctx.globalAlpha = hot ? 0.95 : 0.72;
				ctx.beginPath();
				ctx.moveTo(P[a].x, P[a].y);
				ctx.lineTo(P[b].x, P[b].y);
				ctx.stroke();
			}
			ctx.globalAlpha = 1;
			nodes.forEach((node, i) => {
				if (i === active) {
					ctx.strokeStyle = accent;
					ctx.globalAlpha = 0.5;
					ctx.strokeRect(P[i].x - 5, P[i].y - 5, 10, 10);
					ctx.globalAlpha = 1;
					ctx.fillStyle = accent;
					ctx.fillRect(P[i].x - 2.5, P[i].y - 2.5, 5, 5);
				} else if (node.slug === current) {
					ctx.fillStyle = accent;
					ctx.fillRect(P[i].x - 2, P[i].y - 2, 4, 4);
				} else {
					ctx.fillStyle = fg;
					ctx.fillRect(P[i].x - 1.5, P[i].y - 1.5, 3, 3);
				}
			});

			if (idleTour && hovered < 0 && dwell === 0 && wTo >= 0 && wTo !== wFrom) {
				if (jumping) {
					ctx.strokeStyle = accent;
					ctx.globalAlpha = 0.3;
					ctx.setLineDash([2, 3]);
					ctx.beginPath();
					ctx.moveTo(P[wFrom].x, P[wFrom].y);
					ctx.lineTo(P[wTo].x, P[wTo].y);
					ctx.stroke();
					ctx.setLineDash([]);
					ctx.globalAlpha = 1;
				}
				const tx = P[wFrom].x + (P[wTo].x - P[wFrom].x) * wP;
				const ty = P[wFrom].y + (P[wTo].y - P[wFrom].y) * wP;
				ctx.fillStyle = accent;
				ctx.fillRect(tx - 2, ty - 2, 4, 4);
			}

			if (idleTour && active >= 0) {
				const p = P[active];
				const label = nodes[active].title;
				ctx.font = '12px ui-monospace, SFMono-Regular, Menlo, monospace';
				ctx.textBaseline = 'middle';
				const tw = ctx.measureText(label).width;
				let lx = p.x + 10;
				if (lx + tw > w - 6) lx = p.x - 10 - tw;
				const ly = Math.max(11, Math.min(h - 11, p.y));
				ctx.fillStyle = bg;
				ctx.globalAlpha = 0.7;
				ctx.fillRect(lx - 4, ly - 9, tw + 8, 18);
				ctx.globalAlpha = 1;
				ctx.fillStyle = accent;
				ctx.fillText(label, lx, ly);
				ctx.textBaseline = 'alphabetic';
			}
		}

		const JUMP = 0.1; // chance to leap to another connected component (only when one exists)
		function pickNext() {
			const nbrs = adj[wFrom];
			if (componentCount > 1 && (!nbrs.length || Math.random() < JUMP)) {
				const targets: number[] = [];
				for (let i = 0; i < nodes.length; i++) if (comp[i] !== comp[wFrom]) targets.push(i);
				wPrev = wFrom;
				wTo = targets[(Math.random() * targets.length) | 0];
				wP = 0;
				jumping = true;
				return;
			}
			jumping = false;
			if (!nbrs.length) {
				wTo = wFrom;
				wP = 1;
				return;
			}
			let pool = nbrs.filter((n) => n !== wPrev);
			if (!pool.length) pool = nbrs;
			wPrev = wFrom;
			wTo = pool[(Math.random() * pool.length) | 0];
			wP = 0;
		}

		function walkStep() {
			if (wFrom < 0) {
				wFrom = (Math.random() * nodes.length) | 0;
				spot = wFrom;
				wTo = -1;
				dwell = dwellAt(wFrom);
				return;
			}
			if (dwell > 0) {
				if (--dwell === 0) pickNext();
				return;
			}
			if (wTo < 0) {
				pickNext();
				return;
			}
			const dx = P[wTo].x - P[wFrom].x,
				dy = P[wTo].y - P[wFrom].y;
			const dist = Math.max(1, Math.hypot(dx, dy));
			// crawl speed scales with the layout size L, so a small sidebar graph isn't faster than the big one
			wP += jumping ? 0.1 : (L * 0.012) / dist;
			if (wP >= 1) {
				wFrom = wTo;
				wTo = -1;
				spot = wFrom;
				dwell = dwellAt(wFrom);
			} else spot = wP < 0.5 ? wFrom : wTo;
		}

		function nodeAt(e: MouseEvent, radius = 10) {
			const r = canvas.getBoundingClientRect();
			const mx = e.clientX - r.left,
				my = e.clientY - r.top;
			let best = -1,
				bd = radius;
			for (let i = 0; i < P.length; i++) {
				const d = Math.hypot(P[i].x - mx, P[i].y - my);
				if (d < bd) {
					bd = d;
					best = i;
				}
			}
			return best;
		}

		function onMove(e: MouseEvent) {
			const best = nodeAt(e);
			if (best === hovered) return;
			if (idleTour && best >= 0) {
				// anchor the walk to the hovered node so it resumes from here once the user moves off
				wFrom = best;
				wTo = -1;
				wPrev = -1;
				dwell = dwellAt(best);
				spot = best;
				jumping = false;
			}
			hovered = best;
			canvas.style.cursor = best >= 0 ? 'pointer' : 'default';
			title = best >= 0 ? nodes[best].title : curIdx >= 0 ? nodes[curIdx].title : '';
			if (reduce) draw();
		}
		function onLeave() {
			hovered = -1;
			canvas.style.cursor = 'default';
			title = curIdx >= 0 ? nodes[curIdx].title : '';
			if (reduce) draw();
		}
		// A finger is less precise than a cursor and has no hover to aim with, so a tap
		// searches a wider radius around the touch point.
		const coarse = window.matchMedia('(pointer: coarse)');
		function onClick(e: MouseEvent) {
			const hit = coarse.matches ? nodeAt(e, 24) : hovered;
			if (hit >= 0) goto(nodes[hit].url);
		}

		resize();
		if (curIdx >= 0) title = nodes[curIdx].title;
		const onResize = () => {
			placed = false;
			resize();
		};
		window.addEventListener('resize', onResize);
		canvas.addEventListener('mousemove', onMove);
		canvas.addEventListener('mouseleave', onLeave);
		canvas.addEventListener('click', onClick);

		if (reduce) {
			for (let k = 0; k < 280; k++) sim();
			draw();
		} else {
			const loop = () => {
				sim();
				if (idleTour && hovered < 0) walkStep();
				draw();
				raf = requestAnimationFrame(loop);
			};
			raf = requestAnimationFrame(loop);
		}

		return () => {
			cancelAnimationFrame(raf);
			window.removeEventListener('resize', onResize);
			canvas.removeEventListener('mousemove', onMove);
			canvas.removeEventListener('mouseleave', onLeave);
			canvas.removeEventListener('click', onClick);
		};
	});
</script>

<canvas bind:this={canvas} data-pagefind-ignore></canvas>

<style>
	canvas {
		display: block;
		width: 100%;
		height: 100%;
	}
</style>
