<script lang="ts">
	import { page } from '$app/state';
	import Moon from '@lucide/svelte/icons/moon';
	import Search from '@lucide/svelte/icons/search';
	import Sun from '@lucide/svelte/icons/sun';
	import SearchDialog from './SearchDialog.svelte';

	let route = $derived(page.route.id ?? '');
	let onNotes = $derived(route === '/[...path]' || route === '/notes');
	let searchOpen = $state(false);

	function toggleTheme() {
		const root = document.documentElement;
		const next = root.dataset.theme === 'light' ? 'dark' : 'light';
		root.dataset.theme = next;
		localStorage.setItem('theme', next);
	}
</script>

<header class="topbar">
	<div class="inner">
		<span class="brand">
			<a href="/"><b>GEORGE ROWLANDS</b></a>
			<span class="label">// personal system</span>
		</span>
		<nav class="nav">
			<a href="/" class:on={route === '/'}>root</a>
			<a href="/notes" class:on={onNotes}>notes</a>
			<a href="/lab" class:on={route === '/lab'}>lab</a>
			<a href="/user" class:on={route === '/user'}>user</a>
		</nav>
		<button class="search" onclick={() => (searchOpen = true)} aria-label="search notes">
			<Search size={15} strokeWidth={2} />
			<span class="kbd">⌘K</span>
		</button>
		<button class="toggle" onclick={toggleTheme} aria-label="toggle light or dark">
			<Sun class="i-sun" size={15} strokeWidth={2} />
			<Moon class="i-moon" size={15} strokeWidth={2} />
		</button>
	</div>
</header>

<SearchDialog bind:open={searchOpen} />

<style>
	.topbar {
		border-bottom: 1px solid var(--line);
		background: var(--bg);
	}
	.inner {
		max-width: var(--page-max);
		margin: 0 auto;
		padding: 12px 20px;
		display: flex;
		align-items: center;
		gap: 18px;
	}
	.brand {
		white-space: nowrap;
		margin-right: auto;
	}
	.brand b {
		font-weight: 600;
		letter-spacing: 0.04em;
	}
	.brand a {
		color: inherit;
		border-bottom: none;
	}
	.brand a:hover b {
		color: var(--accent);
	}
	.label {
		color: var(--muted);
		text-transform: uppercase;
		letter-spacing: 0.09em;
		font-size: 11px;
	}
	.nav {
		display: flex;
		gap: 2px 0;
	}
	.nav a {
		padding: 1px 8px;
		color: var(--faint);
		border-bottom: none;
	}
	.nav a:hover {
		color: var(--accent);
	}
	.nav a.on {
		color: var(--fg);
	}
	.nav a.on::before {
		content: '[';
		color: var(--accent);
	}
	.nav a.on::after {
		content: ']';
		color: var(--accent);
	}
	.toggle {
		background: transparent;
		border: none;
		color: var(--faint);
		padding: 2px;
		cursor: pointer;
		display: inline-flex;
		align-items: center;
	}
	.toggle:hover {
		color: var(--accent);
	}
	.toggle :global(svg) {
		display: block;
	}
	.search {
		background: transparent;
		border: none;
		color: var(--faint);
		padding: 2px;
		cursor: pointer;
		display: inline-flex;
		align-items: center;
		gap: 6px;
		font: inherit;
	}
	.search:hover {
		color: var(--accent);
	}
	.search :global(svg) {
		display: block;
	}
	.kbd {
		font-size: 10px;
		color: var(--muted);
		border: 1px solid var(--line);
		padding: 0 5px;
		line-height: 1.6;
	}
	.search:hover .kbd {
		color: var(--accent);
		border-color: var(--accent);
	}
	:global(html[data-theme='dark']) .toggle :global(.i-moon) {
		display: none;
	}
	:global(html[data-theme='light']) .toggle :global(.i-sun) {
		display: none;
	}
</style>
