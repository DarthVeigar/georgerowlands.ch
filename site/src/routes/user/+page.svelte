<script lang="ts">
	import Toc from '$lib/components/Toc.svelte';
	import DrawerBar from '$lib/components/DrawerBar.svelte';
	import { initConstellation } from '$lib/constellation';
	import { extractHeadings } from '$lib/vault';
	// The text is markdown so it gets the same typography, spacing and section separators
	// as the notes. The page only adds the layout around it.
	import About from './about.md';
	import aboutSource from './about.md?raw';

	const headings = extractHeadings(aboutSource);

	let article = $state<HTMLElement>();
	let drawer = $state<'' | 'files' | 'toc'>('');

	$effect(() => {
		if (!article) return;
		const canvases = article.querySelectorAll<HTMLCanvasElement>('canvas.sep-graph');
		const stops = [...canvases].map(initConstellation);
		return () => stops.forEach((stop) => stop());
	});
</script>

<svelte:head>
	<title>user</title>
</svelte:head>

<main class="with-toc" data-drawer={drawer}>
	<DrawerBar bind:drawer files={false} tocLabel="man user" />
	<!-- Where the notes show their `$ ls -R` file tree. -->
	<nav class="photo-col" aria-label="about me">
		<div class="toc-h"><span class="p">$</span> whoami</div>
		<img class="portrait" src="/george-rowlands.jpg" alt="George Rowlands" width="600" height="900" />
	</nav>

	<article class="note about" bind:this={article}>
		<div class="crumb"><span class="p">$</span> cd <a href="/">index</a> / user</div>
		<h1>George Rowlands</h1>
		<!-- Below 1280px the left column is hidden, so the photo is shown here instead. -->
		<img class="portrait inline" src="/george-rowlands.jpg" alt="George Rowlands" width="600" height="900" />
		<About />
	</article>

	<aside class="side">
		<Toc {headings} slug="user" />
	</aside>
</main>

<style>
	.photo-col {
		position: sticky;
		top: 84px;
	}
	.portrait {
		display: block;
		width: 100%;
		height: auto;
		border: 1px solid var(--line);
	}
	.portrait.inline {
		display: none;
		max-width: 240px;
		margin: 0 0 24px;
	}
	/* Tighter than a note: an entry is a heading, its date line and a short description. */
	.about :global(h3) {
		margin: 26px 0 4px;
	}
	.about :global(h3 + p) {
		margin-bottom: 8px;
		color: var(--muted);
	}
	.about :global(p) {
		margin-bottom: 14px;
	}
	.about :global(ul li) {
		margin-bottom: 4px;
	}
	.about :global(ul) {
		margin-bottom: 14px;
	}
	@media (max-width: 1280px) {
		.photo-col {
			display: none;
		}
		.portrait.inline {
			display: block;
		}
	}
</style>
