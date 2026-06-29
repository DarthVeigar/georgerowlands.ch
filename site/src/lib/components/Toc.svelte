<script lang="ts">
	import type { Heading } from '$lib/vault';

	let { headings = [], slug = '' }: { headings?: Heading[]; slug?: string } = $props();
	let activeId = $state('');

	// $effect (not onMount) so the scroll-spy re-initializes on every navigation: the [slug]
	// page component is reused across notes, so onMount would only ever run for the first page,
	// leaving the listener bound to the previous page's (detached) headings. Reading `headings`
	// makes this re-run whenever the note changes.
	$effect(() => {
		const heads = headings
			.map((h) => document.getElementById(h.id))
			.filter((el): el is HTMLElement => !!el);
		if (!heads.length) {
			activeId = '';
			return;
		}
		const update = () => {
			const doc = document.documentElement;
			const max = doc.scrollHeight - window.innerHeight; // furthest we can scroll
			const y = window.scrollY;

			// base: the last heading whose top has passed the reading line near the viewport top
			let idx = 0;
			for (let i = 0; i < heads.length; i++) if (heads[i].offsetTop <= y + 92) idx = i;

			// Trailing headings can sit below the reading line yet never reach it (the page ends
			// first), so the last entries would never activate. Over the final viewport of scroll,
			// distribute the remaining headings so each still gets a turn, ending on the last one
			// at the very bottom.
			if (max > 0 && idx < heads.length - 1) {
				const remaining = max - y;
				if (remaining <= window.innerHeight) {
					const frac = Math.min(1, Math.max(0, 1 - remaining / window.innerHeight));
					idx += Math.round(frac * (heads.length - 1 - idx));
				}
			}
			activeId = heads[idx].id;
		};
		update();
		window.addEventListener('scroll', update, { passive: true });
		window.addEventListener('resize', update);
		return () => {
			window.removeEventListener('scroll', update);
			window.removeEventListener('resize', update);
		};
	});
</script>

<div class="toc">
	<div class="toc-h"><span class="p">$</span> man {slug}</div>
	<nav>
		{#each headings as h (h.id)}
			<a href="#{h.id}" class:active={h.id === activeId} class:lvl3={h.depth === 3}>{h.text}</a>
		{/each}
	</nav>
</div>

<style>
	.toc {
		font-size: 12px;
	}
	nav {
		display: flex;
		flex-direction: column;
		line-height: 1.65;
	}
	a {
		display: block;
		color: var(--muted);
		border-bottom: none;
	}
	a:hover {
		color: var(--accent);
	}
	a.lvl3 {
		padding-left: 16px;
	}
	a::before {
		content: ' ';
	}
	a.active {
		color: var(--fg);
	}
	a.active::before {
		content: '[';
		color: var(--accent);
	}
	a.active::after {
		content: ']';
		color: var(--accent);
	}
</style>
