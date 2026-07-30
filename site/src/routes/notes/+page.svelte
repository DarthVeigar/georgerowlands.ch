<script lang="ts">
	import Filenav from '$lib/components/Filenav.svelte';
	import Toc from '$lib/components/Toc.svelte';
	import KnowledgeGraph from '$lib/components/KnowledgeGraph.svelte';
	import { initConstellation } from '$lib/constellation';
	import { fileTree, hrefOf, type TreeDir, type Heading } from '$lib/vault';

	let kgTitle = $state('');
	let article = $state<HTMLElement>();

	const headings: Heading[] = [
		{ depth: 2, text: 'What this is', id: 'what-this-is' },
		{ depth: 2, text: 'Concepts and papers', id: 'concepts-and-papers' },
		{ depth: 2, text: 'All notes', id: 'all-notes' }
	];

	$effect(() => {
		if (!article) return;
		const canvases = article.querySelectorAll<HTMLCanvasElement>('canvas.sep-graph');
		const stops = [...canvases].map(initConstellation);
		return () => stops.forEach((stop) => stop());
	});
</script>

<svelte:head>
	<title>notes</title>
</svelte:head>

<main class="with-toc">
	<Filenav current="" />

	<article class="note" bind:this={article}>
		<div class="crumb"><span class="p">$</span> cd <a href="/">index</a> / notes</div>
		<h1>Notes</h1>
		<p>
			A personal machine-learning knowledge base: interlinked notes on the concepts and papers I
			work through, wired together as a graph.
		</p>

		<h2 id="what-this-is">What this is</h2>
		<p>
			Every page is a note. Notes link to each other, and those links form the knowledge graph you
			can wander from the home page, the sidebar of any note, or the links inside the prose. Maths
			is written in LaTeX and rendered inline; figures come straight from the source papers.
		</p>

		<div class="sep"><canvas class="sep-graph" aria-hidden="true"></canvas></div>

		<h2 id="concepts-and-papers">Concepts and papers</h2>
		<p>
			Concept notes are canonical: they carry the explanations, the maths, and the figures. Paper
			notes are deliberately thin, a short summary that stitches together the concepts a paper
			introduces or uses, linking into them rather than duplicating them.
		</p>

		<div class="sep"><canvas class="sep-graph" aria-hidden="true"></canvas></div>

		<h2 id="all-notes">All notes</h2>
		<div class="tree">
			{#each fileTree.dirs as dir (dir.name)}
				{@render branch(dir, 0)}
			{/each}
		</div>
	</article>

	<aside class="side">
		<Toc {headings} slug="notes" />
		<div class="kg">
			<div class="toc-h"><span class="p">$</span> wiki graph</div>
			<div class="kg-title">{kgTitle}</div>
			<div class="kg-stage"><KnowledgeGraph bind:title={kgTitle} /></div>
		</div>
	</aside>
</main>

{#snippet branch(dir: TreeDir, depth: number)}
	<div class="dir" style="padding-left: {depth * 16}px">{dir.name}/</div>
	{#each dir.notes as note (note.slug)}
		<a href={hrefOf(note.slug)} style="padding-left: {(depth + 1) * 16}px">{note.title}</a>
	{/each}
	{#each dir.dirs as sub (sub.name)}
		{@render branch(sub, depth + 1)}
	{/each}
{/snippet}

<style>
	.tree {
		display: flex;
		flex-direction: column;
		line-height: 1.9;
		margin-top: 8px;
	}
	.dir {
		color: var(--faint);
		margin-top: 8px;
	}
	.tree a {
		display: block;
		width: fit-content;
		color: var(--fg);
		border-bottom: none;
	}
	.tree a:hover {
		color: var(--accent);
	}
</style>
