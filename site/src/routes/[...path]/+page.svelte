<script lang="ts">
	import Filenav from '$lib/components/Filenav.svelte';
	import Toc from '$lib/components/Toc.svelte';
	import DrawerBar from '$lib/components/DrawerBar.svelte';
	import Sources from '$lib/components/Sources.svelte';
	import KnowledgeGraph from '$lib/components/KnowledgeGraph.svelte';
	import { initConstellation } from '$lib/constellation';
	import { enhanceCodeCopy } from '$lib/code-copy';
	import { enhanceFigures } from '$lib/figure-flip';
	import { enhanceLightbox } from '$lib/figure-lightbox';
	import { enhanceNotebooks } from '$lib/notebook-interactive';
	import { enhanceIslands } from '$lib/notebook-islands';

	let { data } = $props();
	let Note = $derived(data.component);
	let title = $derived((data.meta.title as string) ?? data.slug);
	let updated = $derived((data.meta.updated as string) ?? '');
	let tags = $derived((data.meta.tags as string[]) ?? []);
	let kgTitle = $state('');
	let drawer = $state<'' | 'files' | 'toc'>('');

	let article = $state<HTMLElement>();
	let readMin = $state(0);
	let sizeBytes = $state(0);

	$effect(() => {
		Note; // recompute when navigating between notes
		const text = article?.textContent ?? '';
		sizeBytes = text.length;
		readMin = Math.max(1, Math.round(text.trim().split(/\s+/).filter(Boolean).length / 200));
	});

	$effect(() => {
		Note; // re-run after the note (re)renders
		if (!article) return;
		const canvases = article.querySelectorAll<HTMLCanvasElement>(
			'canvas.head-graph, canvas.sep-graph'
		);
		const stops = [...canvases].map(initConstellation);
		const unflip = enhanceFigures(article);
		const unzoom = enhanceLightbox(article);
		const unmountNb = enhanceNotebooks(article);
		const unmountIslands = enhanceIslands(article);
		const uncopy = enhanceCodeCopy(article);
		return () => {
			stops.forEach((stop) => stop());
			unflip();
			unzoom();
			uncopy();
			unmountNb();
			unmountIslands();
		};
	});

	const swiss = (n: number) => n.toLocaleString('en-US').replace(/,/g, "'");
</script>

<svelte:head>
	<title>{title}</title>
</svelte:head>

<main class="with-toc" data-drawer={drawer}>
	<DrawerBar bind:drawer tocLabel={`man ${data.slug}`} />
	<Filenav current={data.slug} />

	<!-- data-pagefind-meta puts the vault folder in the index, so a search hit can
	     show where the note lives without the dialog needing its own lookup table. -->
	<article
		class="note"
		data-pagefind-body
		data-pagefind-meta={`dir:${data.dir}`}
		bind:this={article}
	>
		<div class="note-head" data-pagefind-ignore>
			<div class="head-text">
				<div class="crumb">
					<span class="p">$</span> cd <a href="/">index</a>{#each data.dir.split('/') as seg}<span
						>&nbsp;/ {seg}</span
					>{/each}&nbsp;/ {data.slug}
				</div>
				<h1>{title}</h1>
			</div>
			<canvas class="head-graph" aria-hidden="true"></canvas>
		</div>
		<div class="meta" data-pagefind-ignore>
			{#if updated}<span>updated: {updated}</span>{/if}
			<span>read: ~{readMin} min</span>
			<span>size: {swiss(sizeBytes)} B</span>
			{#if tags.length}
				<span>tags: [{#each tags as t, i (t)}<span class="tag">{t}</span>{#if i < tags.length - 1}, {/if}{/each}]</span>
			{/if}
		</div>
		<Note />
		<Sources sources={data.sources} />
	</article>

	<aside class="side">
		<Toc headings={data.headings} slug={data.slug} />
		<div class="kg">
			<div class="toc-h"><span class="p">$</span> wiki graph --neighbours</div>
			<div class="kg-title">{kgTitle}</div>
			<!-- keyed: the graph builds its neighbourhood once on mount, so a new note needs a new one -->
			<div class="kg-stage">
				{#key data.slug}<KnowledgeGraph current={data.slug} bind:title={kgTitle} />{/key}
			</div>
		</div>
	</aside>
</main>

<style>
	.note-head {
		display: flex;
		align-items: flex-end;
		gap: 28px;
		margin-bottom: 6px;
	}
	.head-text {
		flex: none;
		min-width: 0;
	}
	.note-head :global(.crumb) {
		margin-bottom: 14px;
	}
	.note-head :global(h1) {
		margin-bottom: 0;
	}
	.head-graph {
		display: block;
		flex: 1;
		height: 64px;
		min-width: 0;
	}
	@media (max-width: 760px) {
		.head-graph {
			display: none;
		}
		.head-text {
			flex: 1;
		}
	}
</style>
