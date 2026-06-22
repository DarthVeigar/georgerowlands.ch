<script lang="ts">
	import { fileTree, type TreeDir } from '$lib/vault';

	let { current = '' }: { current?: string } = $props();
</script>

<nav class="ft">
	<div class="toc-h"><span class="p">$</span> ls -R</div>
	{#each fileTree.dirs as dir (dir.name)}
		{@render branch(dir, 0)}
	{/each}
</nav>

{#snippet branch(dir: TreeDir, depth: number)}
	<div class="ft-dir" style="padding-left: {depth * 14}px">{dir.name}/</div>
	{#each dir.dirs as sub (sub.name)}
		{@render branch(sub, depth + 1)}
	{/each}
	{#each dir.notes as note (note.slug)}
		<a
			href="/{note.slug}"
			class:active={note.slug === current}
			style="padding-left: {(depth + 1) * 14}px">{note.title}</a
		>
	{/each}
{/snippet}

<style>
	.ft {
		position: sticky;
		top: 84px;
		font-size: 12px;
		display: flex;
		flex-direction: column;
		line-height: 1.5;
	}
	.ft-dir {
		color: var(--faint);
		margin-top: 5px;
	}
	.ft a {
		display: block;
		color: var(--muted);
		border-bottom: none;
		padding-top: 1px;
		padding-bottom: 1px;
	}
	.ft a:hover {
		color: var(--accent);
	}
	.ft a::before {
		content: ' ';
	}
	.ft a.active {
		color: var(--fg);
	}
	.ft a.active::before {
		content: '[';
		color: var(--accent);
	}
	.ft a.active::after {
		content: ']';
		color: var(--accent);
	}
</style>
