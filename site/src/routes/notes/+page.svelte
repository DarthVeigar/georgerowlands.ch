<script lang="ts">
	import Filenav from '$lib/components/Filenav.svelte';
	import Toc from '$lib/components/Toc.svelte';
	import DrawerBar from '$lib/components/DrawerBar.svelte';
	import { initConstellation } from '$lib/constellation';
	import { enhanceCodeCopy } from '$lib/code-copy';
	import { enhanceFigures } from '$lib/figure-flip';
	import { enhanceLightbox } from '$lib/figure-lightbox';
	import { enhanceNotebooks } from '$lib/notebook-interactive';
	import { extractHeadings } from '$lib/vault';
	// The welcome text is markdown so it runs through the same pipeline as the notes
	// (callouts, KaTeX, code plates, notebook embeds), and can show each feature live.
	import Welcome from './welcome.md';
	import welcomeSource from './welcome.md?raw';

	const headings = extractHeadings(welcomeSource);

	let article = $state<HTMLElement>();
	let drawer = $state<'' | 'files' | 'toc'>('');

	$effect(() => {
		if (!article) return;
		const canvases = article.querySelectorAll<HTMLCanvasElement>('canvas.sep-graph');
		const stops = [...canvases].map(initConstellation);
		const unflip = enhanceFigures(article);
		const unzoom = enhanceLightbox(article);
		const unmountNb = enhanceNotebooks(article);
		const uncopy = enhanceCodeCopy(article);
		return () => {
			stops.forEach((stop) => stop());
			unflip();
			unzoom();
			uncopy();
			unmountNb();
		};
	});
</script>

<svelte:head>
	<title>notes</title>
</svelte:head>

<main class="with-toc" data-drawer={drawer}>
	<DrawerBar bind:drawer tocLabel="man notes" />
	<Filenav current="" />

	<article class="note" bind:this={article}>
		<div class="crumb"><span class="p">$</span> cd <a href="/">index</a> / notes</div>
		<h1>Notes</h1>
		<Welcome />
	</article>

	<aside class="side">
		<Toc {headings} slug="notes" />
	</aside>
</main>
