<script lang="ts">
	import Filenav from '$lib/components/Filenav.svelte';
	import Toc from '$lib/components/Toc.svelte';
	import KnowledgeGraph from '$lib/components/KnowledgeGraph.svelte';
	import { initConstellation } from '$lib/constellation';
	import { enhanceFigures } from '$lib/figure-flip';

	let { data } = $props();
	let Note = $derived(data.component);
	let title = $derived((data.meta.title as string) ?? data.slug);
	let updated = $derived((data.meta.updated as string) ?? '');
	let tags = $derived((data.meta.tags as string[]) ?? []);
	let kgTitle = $state('');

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
		return () => {
			stops.forEach((stop) => stop());
			unflip();
		};
	});

	const swiss = (n: number) => n.toLocaleString('en-US').replace(/,/g, "'");
</script>

<svelte:head>
	<title>{title}</title>
</svelte:head>

<main class="with-toc">
	<Filenav current={data.slug} />

	<article class="note" bind:this={article}>
		<div class="note-head">
			<div class="head-text">
				<div class="crumb"><span class="p">$</span> cd <a href="/">index</a> / {data.slug}</div>
				<h1>{title}</h1>
			</div>
			<canvas class="head-graph" aria-hidden="true"></canvas>
		</div>
		<div class="meta">
			{#if updated}<span>updated: {updated}</span>{/if}
			<span>read: ~{readMin} min</span>
			<span>size: {swiss(sizeBytes)} B</span>
			{#if tags.length}
				<span>tags: [{#each tags as t, i (t)}<span class="tag">{t}</span>{#if i < tags.length - 1}, {/if}{/each}]</span>
			{/if}
		</div>
		<Note />
	</article>

	<aside class="side">
		<Toc headings={data.headings} slug={data.slug} />
		<div class="kg">
			<div class="toc-h"><span class="p">$</span> wiki graph</div>
			<div class="kg-title">{kgTitle}</div>
			<div class="kg-stage"><KnowledgeGraph current={data.slug} bind:title={kgTitle} /></div>
		</div>
	</aside>
</main>

<style>
	.with-toc {
		display: grid;
		grid-template-columns: 220px minmax(0, 1fr) 210px;
		gap: 34px;
		max-width: var(--page-max);
		margin: 0 auto;
		padding: 28px 24px 90px;
		align-items: start;
	}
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
	.side {
		position: sticky;
		top: 84px;
	}
	.kg {
		margin-top: 30px;
	}
	.kg :global(.toc-h) {
		margin-bottom: 6px;
	}
	.kg-stage {
		height: 210px;
	}
	@media (max-width: 760px) {
		.head-graph {
			display: none;
		}
	}
	@media (max-width: 1280px) {
		.with-toc {
			grid-template-columns: minmax(0, 1fr) 210px;
		}
		.with-toc :global(.ft) {
			display: none;
		}
	}
	@media (max-width: 940px) {
		.with-toc {
			grid-template-columns: 1fr;
		}
		.with-toc :global(.ft),
		.side {
			display: none;
		}
	}
</style>
