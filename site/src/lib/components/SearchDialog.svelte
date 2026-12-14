<script lang="ts">
	import { tick } from 'svelte';
	import { goto } from '$app/navigation';

	let { open = $bindable(false) }: { open?: boolean } = $props();

	type PagefindHit = { url: string; excerpt: string; meta?: { title?: string; dir?: string } };
	type Pagefind = {
		search: (query: string) => Promise<{ results: { data: () => Promise<PagefindHit> }[] }>;
	};
	type Hit = { url: string; title: string; dir: string; excerpt: string };

	// Pagefind indexes the built files, so it reports "/attention.html"; the app's
	// routes mirror the vault tree and [...path]/+page.ts resolves the path
	// in vaultPages, so an unstripped ".html" would 404 on client-side navigation.
	const routeOf = (url: string) => url.replace(/index\.html$/, '').replace(/\.html$/, '');

	let pagefind: Pagefind | undefined;
	let status = $state<'idle' | 'loading' | 'ready' | 'missing'>('idle');
	let query = $state('');
	let results = $state<Hit[]>([]);
	let active = $state(0);
	let inputEl = $state<HTMLInputElement>();
	let dialogEl = $state<HTMLElement>();
	let seq = 0;

	// The pagefind bundle only exists in the built site (vite build && pagefind --site build),
	// so it is imported lazily on first open; in vite dev the import fails and we degrade.
	$effect(() => {
		if (!open || status !== 'idle') return;
		status = 'loading';
		const path = '/pagefind/pagefind.js';
		import(/* @vite-ignore */ path)
			.then((mod) => {
				pagefind = mod as unknown as Pagefind;
				status = 'ready';
			})
			.catch(() => {
				status = 'missing';
			});
	});

	$effect(() => {
		if (open) tick().then(() => inputEl?.focus());
		else {
			query = '';
			results = [];
			active = 0;
		}
	});

	$effect(() => {
		const q = query.trim();
		if (!open || status !== 'ready' || !pagefind) return;
		if (!q) {
			results = [];
			active = 0;
			return;
		}
		const pf = pagefind;
		const id = ++seq;
		const timer = setTimeout(async () => {
			const res = await pf.search(q);
			if (id !== seq) return;
			const hits = await Promise.all(res.results.slice(0, 8).map((r) => r.data()));
			if (id !== seq) return;
			results = hits.map((h) => ({
				url: routeOf(h.url),
				title: h.meta?.title ?? routeOf(h.url),
				dir: h.meta?.dir ?? '',
				excerpt: h.excerpt
			}));
			active = 0;
		}, 150);
		return () => clearTimeout(timer);
	});

	$effect(() => {
		const onKey = (e: KeyboardEvent) => {
			if (e.key === 'Escape' && open) open = false;
		};
		window.addEventListener('keydown', onKey);
		return () => window.removeEventListener('keydown', onKey);
	});

	function scrollActive() {
		tick().then(() => {
			dialogEl
				?.querySelector('.hit.on')
				?.scrollIntoView({ block: 'nearest' });
		});
	}

	/// The one way this dialog navigates, shared by Enter and by clicking a result.
	function openHit(hit: Hit) {
		open = false;
		goto(hit.url);
	}

	function openActive() {
		const hit = results[active];
		if (!hit) return;
		openHit(hit);
	}

	function onInputKeydown(e: KeyboardEvent) {
		if (e.key === 'ArrowDown') {
			e.preventDefault();
			active = Math.min(active + 1, results.length - 1);
			scrollActive();
		} else if (e.key === 'ArrowUp') {
			e.preventDefault();
			active = Math.max(active - 1, 0);
			scrollActive();
		} else if (e.key === 'Enter') {
			e.preventDefault();
			openActive();
		}
	}
</script>

{#if open}
	<!-- svelte-ignore a11y_click_events_have_key_events -->
	<div class="backdrop" role="presentation" onclick={() => (open = false)}>
		<div class="dialog" role="dialog" aria-modal="true" aria-label="search notes" tabindex="-1" bind:this={dialogEl} onclick={(e) => e.stopPropagation()}>
			<div class="bar">
				<span class="p">$</span>
				<span class="cmd">grep -i</span>
				<input
					bind:this={inputEl}
					bind:value={query}
					onkeydown={onInputKeydown}
					type="text"
					placeholder="query"
					spellcheck="false"
					aria-label="search query"
				/>
				<span class="esc">esc</span>
			</div>
			<!-- Rendered only when it has something to say, so an empty query leaves the
			     bar alone rather than trailing a blank strip under it. -->
			{#if status !== 'ready' || query.trim()}
				<div class="out">
					{#if status === 'loading' || status === 'idle'}
						<p class="note-line">loading index…</p>
					{:else if status === 'missing'}
						<p class="note-line">search index unavailable in dev — run <code>bun run build</code></p>
					{:else if results.length === 0}
						<p class="note-line">no matches</p>
					{:else}
						{#each results as hit, i (hit.url)}
							<a
								href={hit.url}
								class="hit"
								class:on={i === active}
								onmouseenter={() => (active = i)}
								onclick={(e) => {
									// Closing the dialog unmounts this anchor mid-click, so SvelteKit's
									// delegated router never sees it and the browser falls back to a full
									// page load. Navigate explicitly, exactly as Enter already does.
									e.preventDefault();
									openHit(hit);
								}}
							>
								<span class="hit-title">{hit.title}</span>
								{#if hit.dir}
									<span class="hit-dir">{hit.dir}</span>
								{/if}
								<span class="hit-excerpt">{@html hit.excerpt}</span>
							</a>
						{/each}
					{/if}
				</div>
			{/if}
		</div>
	</div>
{/if}

<style>
	.backdrop {
		position: fixed;
		inset: 0;
		z-index: 100;
		background: rgb(0 0 0 / 0.45);
		display: flex;
		justify-content: center;
		align-items: flex-start;
		padding: 14vh 16px 16px;
	}
	/* a phone's keyboard takes the lower half, so the dialog sits at the top */
	@media (max-width: 600px) {
		.backdrop {
			padding: 10px;
		}
	}
	.dialog {
		width: 100%;
		max-width: 560px;
		background: var(--bg);
		border: 1px solid var(--line);
		box-shadow: 0 12px 40px rgb(0 0 0 / 0.35);
	}
	.bar {
		display: flex;
		align-items: center;
		gap: 8px;
		padding: 10px 12px;
		border-bottom: 1px solid var(--line);
	}
	.cmd {
		color: var(--faint);
		white-space: nowrap;
	}
	input {
		flex: 1;
		min-width: 0;
		background: transparent;
		border: none;
		outline: none;
		font: inherit;
		color: var(--fg);
		caret-color: var(--accent);
	}
	input::placeholder {
		color: var(--muted);
	}
	.esc {
		font-size: 10px;
		color: var(--muted);
		border: 1px solid var(--line);
		padding: 0 5px;
		line-height: 1.6;
	}
	.out {
		max-height: 50vh;
		overflow-y: auto;
		padding: 6px;
	}
	.note-line {
		margin: 0;
		padding: 8px 10px;
		color: var(--muted);
		font-size: 12px;
	}
	.note-line code {
		color: var(--accent);
	}
	.hit {
		display: block;
		padding: 7px 10px;
		border-bottom: none;
		color: inherit;
	}
	.hit.on {
		outline: 1px solid var(--accent);
	}
	.hit-title {
		display: block;
		color: var(--fg);
	}
	.hit.on .hit-title {
		color: var(--accent);
	}
	/* Present but recessive: the path orients you without competing with the title. */
	.hit-dir {
		display: block;
		color: var(--faint);
		font-size: 11px;
		line-height: 1.4;
		margin-top: 1px;
		opacity: 0.75;
	}
	.hit-excerpt {
		display: block;
		color: var(--muted);
		font-size: 12px;
		line-height: 1.5;
		margin-top: 2px;
	}
	.hit-excerpt :global(mark) {
		background: transparent;
		color: var(--accent);
	}
</style>
