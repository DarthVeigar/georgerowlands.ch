<script lang="ts">
	let { data } = $props();
	let Note = $derived(data.component);
	let title = $derived((data.meta.title as string) ?? '');
</script>

<svelte:head>
	<title>{title}</title>
</svelte:head>

<main>
	<article class="note">
		<Note />
	</article>
</main>

<style>
	main {
		padding: 28px 20px 90px;
	}
</style>
