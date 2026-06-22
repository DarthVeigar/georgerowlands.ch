<script lang="ts">
	import KnowledgeGraph from '$lib/components/KnowledgeGraph.svelte';
	import Loader from '$lib/components/Loader.svelte';
</script>

<svelte:head>
	<title>George Rowlands</title>
</svelte:head>

<main class="home">
	<section class="hero">
		<div class="prompt"><span class="p">$</span> whoami</div>
		<h1>George Rowlands</h1>
		<p class="tagline">
			A place for my machine-learning notes and the maths behind them.<span class="cursor">█</span>
		</p>
	</section>

	<section class="graph-stage">
		<KnowledgeGraph />
	</section>
</main>

<Loader />

<style>
	.home {
		max-width: var(--page-max);
		margin: 0 auto;
		padding: 36px 24px 80px;
	}
	.hero {
		margin-bottom: 20px;
	}
	.prompt {
		color: var(--muted);
		font-size: 13px;
		margin-bottom: 12px;
	}
	.prompt .p {
		color: var(--accent);
	}
	.hero h1 {
		font-size: 24px;
		font-weight: 600;
		margin: 0 0 8px;
	}
	.tagline {
		color: var(--faint);
		font-size: 14px;
		line-height: 1.5;
		margin: 0;
	}
	.cursor {
		color: var(--accent);
		animation: blink 1.1s steps(1) infinite;
	}
	@keyframes blink {
		50% {
			opacity: 0;
		}
	}
	.graph-stage {
		position: relative;
		height: 640px;
	}
	@media (max-width: 760px) {
		.graph-stage {
			height: 460px;
		}
	}
</style>
