<script lang="ts">
	import '../app.css';
	import 'katex/dist/katex.min.css';
	import { page } from '$app/state';
	import Topbar from '$lib/components/Topbar.svelte';

	let { children } = $props();
	let routeKind = $derived(
		page.route.id === '/'
			? 'home'
			: page.route.id === '/[slug]' || page.route.id === '/notes'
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
