<script lang="ts">
	import '../app.css';
	import 'katex/dist/katex.min.css';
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
</script>

<div class="app">
	<Topbar />
	{@render children()}
</div>
