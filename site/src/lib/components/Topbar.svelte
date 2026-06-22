<script lang="ts">
	import { page } from '$app/state';

	let route = $derived(page.route.id ?? '');
	let onNotes = $derived(route === '/[slug]' || route === '/notes');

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
		<button class="toggle" onclick={toggleTheme} aria-label="toggle light or dark">
			<svg class="i-sun" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M4.9 19.1l1.4-1.4" /></svg>
			<svg class="i-moon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z" /></svg>
		</button>
	</div>
</header>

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
	.toggle svg {
		display: block;
	}
	:global(html[data-theme='dark']) .i-moon {
		display: none;
	}
	:global(html[data-theme='light']) .i-sun {
		display: none;
	}
</style>
