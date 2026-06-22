<script lang="ts">
	import { fileTree, type TreeDir } from '$lib/vault';
</script>

<svelte:head>
	<title>notes</title>
</svelte:head>

<main>
	<div class="crumb"><span class="p">$</span> ls -R</div>
	<h1>Notes</h1>
	<div class="tree">
		{#each fileTree.dirs as dir (dir.name)}
			{@render branch(dir, 0)}
		{/each}
	</div>
</main>

{#snippet branch(dir: TreeDir, depth: number)}
	<div class="dir" style="padding-left: {depth * 16}px">{dir.name}/</div>
	{#each dir.dirs as sub (sub.name)}
		{@render branch(sub, depth + 1)}
	{/each}
	{#each dir.notes as note (note.slug)}
		<a href="/{note.slug}" style="padding-left: {(depth + 1) * 16}px">{note.title}</a>
	{/each}
{/snippet}

<style>
	main {
		max-width: var(--page-max);
		margin: 0 auto;
		padding: 28px 24px 90px;
	}
	h1 {
		font-size: 22px;
		font-weight: 600;
		margin: 0 0 20px;
	}
	.tree {
		display: flex;
		flex-direction: column;
		line-height: 1.9;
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
