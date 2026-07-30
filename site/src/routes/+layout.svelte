<script lang="ts">
	import '../app.css';
	import 'katex/dist/katex.min.css';
	import { page } from '$app/state';
	import { beforeNavigate } from '$app/navigation';
	import Topbar from '$lib/components/Topbar.svelte';
	import { thebeWasActivated } from '$lib/notebook-interactive';

	let { children } = $props();

	// Once an interactive notebook cell has loaded thebe's JupyterLab/Pyodide runtime, it has
	// polluted the page; SvelteKit's client-side navigation no longer renders cleanly. Force a
	// full document load when moving to a different page so every other page stays pristine.
	beforeNavigate((nav) => {
		if (!thebeWasActivated() || !nav.to || !nav.from) return;
		if (nav.to.url.pathname === nav.from.url.pathname) return; // same-page hash (e.g. TOC) is fine
		nav.cancel();
		window.location.href = nav.to.url.href;
	});
	let routeKind = $derived(
		page.route.id === '/'
			? 'home'
			: page.route.id === '/[...path]' || page.route.id === '/notes'
				? 'note'
				: 'default'
	);
</script>

<div class="app" data-route={routeKind}>
	<Topbar />
	{@render children()}
	<footer class="foot"><span>llm-wiki</span></footer>
</div>

<style>
	.foot {
		max-width: var(--page-max);
		margin: 0 auto;
		padding: 16px 20px 40px;
		color: var(--muted);
		font-size: 11px;
	}
</style>
