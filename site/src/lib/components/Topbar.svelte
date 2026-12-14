<script lang="ts">
	import { page } from '$app/state';
	import Moon from '@lucide/svelte/icons/moon';
	import Search from '@lucide/svelte/icons/search';
	import Sun from '@lucide/svelte/icons/sun';
	import SearchDialog from './SearchDialog.svelte';
	import Logo from './Logo.svelte';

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
		<a class="brand" href="/" aria-label="George Rowlands, home"><Logo size={26} /></a>
		<nav class="nav">
			<a href="/" class:on={route === '/'}>root</a>
			<a href="/notes" class:on={onNotes}>notes</a>
			<a href="/lab" class:on={route === '/lab'}>lab</a>
			<a href="/user" class:on={route === '/user'}>user</a>
		</nav>
		<button class="search" onclick={() => (searchOpen = true)} aria-label="search notes">
			<Search size={15} strokeWidth={2} />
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
		margin: -4px auto -4px 0;
		color: var(--fg);
		border-bottom: none;
	}
	.brand:hover {
		color: var(--accent);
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
	}
	.search:hover {
		color: var(--accent);
	}
	.search :global(svg) {
		display: block;
	}
	/* Small screens: tighter spacing, so logo, nav and buttons stay on one line down to a
	   320px phone. */
	@media (max-width: 760px) {
		.inner {
			gap: 14px;
			padding: 12px 16px;
		}
		.search,
		.toggle {
			padding: 6px;
			margin: -6px -2px;
		}
	}
	@media (max-width: 420px) {
		.inner {
			gap: 8px;
		}
		.nav a {
			padding: 4px 6px;
		}
	}
	:global(html[data-theme='dark']) .toggle :global(.i-moon) {
		display: none;
	}
	:global(html[data-theme='light']) .toggle :global(.i-sun) {
		display: none;
	}
</style>
