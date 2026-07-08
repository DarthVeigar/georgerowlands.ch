<script lang="ts">
	import { fileTree, type TreeDir } from '$lib/vault';

	let { current = '' }: { current?: string } = $props();
	let openDirs = $state<Set<string>>(new Set());
	let activeDirKeys = $derived(new Set(dirKeysForSlug(current)));

	function dirKeysForSlug(slug: string) {
		if (!slug) return [];
		for (const dir of fileTree.dirs) {
			const found = findDirKeys(dir, dir.name, slug, []);
			if (found) return found;
		}
		return [];
	}

	function findDirKeys(dir: TreeDir, key: string, slug: string, parents: string[]): string[] | null {
		const next = [...parents, key];
		if (dir.notes.some((note) => note.slug === slug)) return next;
		for (const child of dir.dirs) {
			const found = findDirKeys(child, `${key}/${child.name}`, slug, next);
			if (found) return found;
		}
		return null;
	}

	const isPinnedOpen = (key: string) => key === 'concepts' || activeDirKeys.has(key);
	const isOpen = (key: string) => isPinnedOpen(key) || openDirs.has(key);
	function toggleDir(key: string) {
		if (isPinnedOpen(key)) return;
		const next = new Set(openDirs);
		if (next.has(key)) next.delete(key);
		else next.add(key);
		openDirs = next;
	}
</script>

<nav class="ft" aria-label="notes">
	<div class="toc-h"><span class="p">$</span> ls -R</div>
	{#each fileTree.dirs as dir (dir.name)}
		{@render branch(dir, 0, dir.name)}
	{/each}
</nav>

{#snippet branch(dir: TreeDir, depth: number, key: string)}
	<button
		type="button"
		class="ft-dir"
		class:pinned={isPinnedOpen(key)}
		aria-expanded={isOpen(key)}
		aria-disabled={isPinnedOpen(key)}
		onclick={() => toggleDir(key)}
		style="padding-left: {depth * 14}px"
	>
		<span class="mark" aria-hidden="true">[{isOpen(key) ? '-' : '+'}]</span>
		<span class="label">{dir.name}/</span>
	</button>
	{#if isOpen(key)}
		{#each dir.dirs as sub (sub.name)}
			{@render branch(sub, depth + 1, `${key}/${sub.name}`)}
		{/each}
		{#each dir.notes as note (note.slug)}
			<a
				href="/{note.slug}"
				class:active={note.slug === current}
				style="padding-left: {(depth + 1) * 14}px"
			>
				<span class="mark" aria-hidden="true"></span><span class="label">{note.title}</span>
			</a>
		{/each}
	{/if}
{/snippet}

<style>
	.ft {
		position: sticky;
		top: 84px;
		max-height: calc(100vh - 104px);
		overflow-y: auto;
		overscroll-behavior: contain;
		scrollbar-gutter: stable;
		padding-right: 8px;
		font-size: 12px;
		display: flex;
		flex-direction: column;
		line-height: 1.5;
		scrollbar-width: thin;
		scrollbar-color: transparent transparent;
	}
	.ft:hover,
	.ft:focus-within {
		scrollbar-width: thin;
		scrollbar-color: var(--line) transparent;
	}
	.ft::-webkit-scrollbar {
		width: 9px;
	}
	.ft::-webkit-scrollbar-track {
		background: transparent;
	}
	.ft::-webkit-scrollbar-thumb {
		background: transparent;
		border-left: 1px solid transparent;
	}
	.ft:hover::-webkit-scrollbar-thumb,
	.ft:focus-within::-webkit-scrollbar-thumb {
		background: var(--line);
		border-left-color: var(--bg);
	}
	.ft:hover::-webkit-scrollbar-thumb:hover,
	.ft:focus-within::-webkit-scrollbar-thumb:hover {
		background: var(--accent);
	}
	.ft-dir {
		display: grid;
		grid-template-columns: 3ch minmax(0, 1fr);
		column-gap: 4px;
		align-items: start;
		width: 100%;
		border: none;
		background: transparent;
		font: inherit;
		text-align: left;
		color: var(--faint);
		margin-top: 5px;
		padding-top: 0;
		padding-right: 0;
		padding-bottom: 0;
		cursor: pointer;
	}
	.ft-dir.pinned {
		cursor: default;
	}
	.ft-dir:hover,
	.ft-dir:focus {
		color: var(--accent);
		outline: none;
	}
	.ft-dir.pinned:hover,
	.ft-dir.pinned:focus {
		color: var(--faint);
	}
	.ft a {
		display: grid;
		grid-template-columns: 3ch minmax(0, 1fr);
		column-gap: 4px;
		align-items: start;
		color: var(--muted);
		border-bottom: none;
		padding-top: 1px;
		padding-bottom: 1px;
	}
	.mark {
		white-space: nowrap;
		color: var(--faint);
	}
	.label {
		min-width: 0;
		overflow-wrap: anywhere;
	}
	.ft a:hover {
		color: var(--accent);
	}
	.ft a.active {
		color: var(--fg);
	}
	.ft a.active .mark::before {
		content: '[';
		color: var(--accent);
	}
	.ft a.active .label::after {
		content: ']';
		color: var(--accent);
	}
</style>
