<script lang="ts">
	import { onMount } from 'svelte';

	const cols = 38;
	const rows = 11;

	let field = $state('');
	let msg = $state('indexing graph');

	const messages = [
		'running floyd-warshall',
		'computing max-flow',
		'running dijkstra',
		'exploring breadth-first',
		'running tarjan',
		'iterating pagerank',
		'building spanning tree',
		'sorting topologically',
		'detecting cycles',
		'resolving wikilinks',
		'indexing nodes'
	];
	const glyphs = '01<>/\\{}=+*[]:;'.split('');
	const esc = (c: string) => (c === '<' ? '&lt;' : c === '>' ? '&gt;' : c === '&' ? '&amp;' : c);

	onMount(() => {
		// No animation for reduced motion, nor below 760px, where the loader is hidden (see style).
		if (window.matchMedia('(prefers-reduced-motion: reduce), (max-width: 760px)').matches) return;

		const C = cols,
			R = rows,
			tail = 6;
		const heads = Array.from({ length: C }, () => Math.random() * R);
		const buf: string[][] = Array.from({ length: R }, () => Array(C).fill(' '));
		const purple: boolean[][] = Array.from({ length: R }, () => Array(C).fill(false));

		function frame() {
			for (let x = 0; x < C; x++) {
				heads[x] += 0.45 + 0.5 * (((x * 37) % 7) / 7);
				const hy = Math.floor(heads[x]) % (R + 8);
				if (hy < R) {
					buf[hy][x] = glyphs[(Math.random() * glyphs.length) | 0];
					purple[hy][x] = Math.random() < 0.16;
				}
			}
			let out = '';
			for (let y = 0; y < R; y++) {
				for (let x = 0; x < C; x++) {
					const d = (Math.floor(heads[x]) % (R + 8)) - y;
					if (d >= 0 && d < tail && buf[y][x] !== ' ') {
						const ch = esc(buf[y][x]);
						out += purple[y][x] ? `<span class="drop">${ch}</span>` : ch;
					} else out += ' ';
				}
				out += '\n';
			}
			field = out;
		}
		frame();
		const rain = setInterval(frame, 95);

		let last = -1;
		const status = setInterval(() => {
			let n;
			do {
				n = (Math.random() * messages.length) | 0;
			} while (n === last);
			msg = messages[(last = n)];
		}, 1700);

		return () => {
			clearInterval(rain);
			clearInterval(status);
		};
	});
</script>

<div class="loader" aria-hidden="true">
	<div class="lo-msg">{msg}</div>
	<pre class="lo-ascii">{@html field}</pre>
</div>

<style>
	.loader {
		position: fixed;
		right: 18px;
		bottom: 14px;
		z-index: 5;
		pointer-events: none;
		text-align: right;
	}
	/* On a phone there is no empty corner for it: it would sit on top of the graph. */
	@media (max-width: 760px) {
		.loader {
			display: none;
		}
	}
	.lo-msg {
		margin: 0 0 4px;
		font-size: 11px;
		color: var(--accent);
	}
	.lo-ascii {
		margin: 0;
		font-size: 11px;
		line-height: 1.05;
		color: var(--muted);
		opacity: 0.65;
		white-space: pre;
	}
	.lo-ascii :global(.drop) {
		color: var(--accent);
	}
</style>
