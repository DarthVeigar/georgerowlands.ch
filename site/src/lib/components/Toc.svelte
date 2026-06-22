<script lang="ts">
	import { onMount } from 'svelte';
	import type { Heading } from '$lib/vault';

	let { headings = [], slug = '' }: { headings?: Heading[]; slug?: string } = $props();
	let activeId = $state('');

	onMount(() => {
		const heads = headings
			.map((h) => document.getElementById(h.id))
			.filter((el): el is HTMLElement => !!el);
		if (!heads.length) return;

		function update() {
			const y = window.scrollY + 92;
			let current = heads[0].id;
			for (const h of heads) if (h.offsetTop <= y) current = h.id;
			activeId = current;
		}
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
