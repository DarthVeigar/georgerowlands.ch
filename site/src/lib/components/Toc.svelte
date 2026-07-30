<script lang="ts">
	import type { Heading } from '$lib/vault';

	let { headings = [], slug = '' }: { headings?: Heading[]; slug?: string } = $props();
	let activeId = $state('');

	// Mirror each heading's own rendered HTML (which already includes KaTeX for inline math)
	// into the TOC, so the label matches the heading exactly with no re-rendering. Reading
	// `headings` re-runs this on navigation, after the new note's DOM is in place. Falls back
	// to the plain-text label until hydration (and for JS-off).
	let labels = $state<Record<string, string>>({});
	$effect(() => {
		const next: Record<string, string> = {};
		for (const h of headings) {
			const el = document.getElementById(h.id);
			if (el) next[h.id] = el.innerHTML;
		}
		labels = next;
	});

	// $effect (not onMount) so the scroll-spy re-initializes on every navigation: the [...path]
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

<div class="toc" data-pagefind-ignore>
	<div class="toc-h"><span class="p">$</span> man {slug}</div>
	<nav>
		{#each headings as h (h.id)}
			<a href="#{h.id}" class:active={h.id === activeId} class:lvl3={h.depth === 3}
				>{#if labels[h.id]}{@html labels[h.id]}{:else}{h.text}{/if}</a
			>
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
		--toc-indent: 0px;
		padding-left: calc(var(--toc-indent) + 8px);
		text-indent: -8px;
	}
	a:hover {
		color: var(--accent);
	}
	a.lvl3 {
		--toc-indent: 16px;
	}
	/* Inline math mirrored from the heading: match the TOC's own font size. */
	nav :global(.katex) {
		font-size: 1em;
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
