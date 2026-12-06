<script lang="ts">
	import type { ShownSource } from '$lib/sources';

	let { sources }: { sources: ShownSource[] } = $props();
</script>

{#if sources.length}
	<!-- Closed by default: the sources are there to check, not to read through. Kept out of
	     the search index so a hit lands on the note's own text. -->
	<details class="sources" data-pagefind-ignore>
		<summary>
			<span class="p">$</span> cat sources <span class="count">({sources.length})</span>
		</summary>
		<ul>
			{#each sources as s (s.private + s.kind + s.title + (s.part ?? '') + (s.url ?? s.href ?? ''))}
				<li>
					<span class="kind">{s.kind}</span>
					<span class="title">
						{#if s.url}
							<a href={s.url} target="_blank" rel="noopener noreferrer">{s.title}</a>
						{:else if s.href}
							<a href={s.href}>{s.title}</a>
						{:else}
							{s.title}
						{/if}
						{#if s.private}<span class="private">private</span>{/if}
						{#if s.part}<span class="part">{s.part}</span>{/if}
					</span>
					{#if s.ids.length}
						<span class="ids" title="SHA-256 of the source file, first 10 hex characters">
							{#each s.ids as id (id)}<code>{id}</code>{/each}
						</span>
					{/if}
				</li>
			{/each}
		</ul>
	</details>
{/if}

<style>
	.sources {
		margin-top: 48px;
		border: 1px solid var(--line);
		font-size: 13px;
	}
	summary {
		cursor: pointer;
		padding: 8px 12px;
		color: var(--muted);
		list-style: none;
		user-select: none;
	}
	summary::-webkit-details-marker {
		display: none;
	}
	summary::after {
		content: ' +';
		color: var(--accent);
	}
	.sources[open] summary::after {
		content: ' −';
	}
	summary:hover {
		color: var(--fg);
	}
	.p {
		color: var(--accent);
	}
	.count {
		color: var(--faint);
	}
	ul {
		list-style: none;
		margin: 0;
		padding: 4px 12px 10px;
		border-top: 1px solid var(--line);
	}
	li {
		display: grid;
		grid-template-columns: 64px 1fr auto;
		gap: 12px;
		align-items: baseline;
		padding: 5px 0;
	}
	.kind {
		color: var(--faint);
		font-size: 11px;
		text-transform: uppercase;
		letter-spacing: 0.04em;
	}
	.title {
		color: var(--fg);
		min-width: 0;
	}
	.part {
		display: block;
		color: var(--muted);
		font-size: 12px;
	}
	.private {
		margin-left: 8px;
		font-size: 11px;
		color: var(--faint);
		border: 1px solid var(--line);
		padding: 0 5px;
	}
	.ids {
		display: flex;
		flex-wrap: wrap;
		justify-content: flex-end;
		gap: 2px 6px;
		max-width: 180px;
	}
	.ids code {
		font-size: 11px;
		color: var(--faint);
		background: none;
		border: none;
		padding: 0;
	}
	@media (max-width: 640px) {
		li {
			grid-template-columns: 1fr;
			gap: 2px;
		}
		.ids {
			justify-content: flex-start;
			max-width: none;
		}
	}
</style>
