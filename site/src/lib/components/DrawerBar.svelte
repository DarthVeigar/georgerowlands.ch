<script lang="ts">
	// On narrow screens the three-column `.with-toc` layout has no room for its side columns, so
	// app.css turns the left column (`.ft`, the file tree) and the right one (`.side`, the TOC and
	// graph) into slide-in drawers. This is the sticky bar that opens them, plus the scrim behind
	// an open drawer. The page owns `drawer` and puts it on `<main data-drawer>`, which is what
	// the drawer CSS keys on, so the columns stay the same DOM at every width.
	import { afterNavigate } from '$app/navigation';

	type Drawer = '' | 'files' | 'toc';
	let {
		drawer = $bindable<Drawer>(''),
		files = true,
		filesLabel = 'ls -R',
		tocLabel = 'man'
	}: { drawer?: Drawer; files?: boolean; filesLabel?: string; tocLabel?: string } = $props();

	const toggle = (which: Drawer) => (drawer = drawer === which ? '' : which);
	const close = () => (drawer = '');

	afterNavigate(close);

	$effect(() => {
		if (!drawer) return;
		// Open on the reader's place: the current note in the tree, the current section in the TOC.
		const panel = document.querySelector<HTMLElement>(
			drawer === 'files' ? '.with-toc > .ft' : '.with-toc > .side'
		);
		const here = panel?.querySelector<HTMLElement>('a.active');
		if (panel && here) {
			const top = here.getBoundingClientRect().top - panel.getBoundingClientRect().top;
			panel.scrollTop += top - panel.clientHeight / 3;
		}
		// Keep the page still behind the drawer. Close on Escape; once a link inside the drawer is
		// followed (a TOC jump stays on the page, so afterNavigate alone misses it); and once the
		// window grows past the drawer's breakpoint in app.css, where it is a column again and
		// would otherwise leave the page locked behind a drawer that is gone.
		const root = document.documentElement;
		const prevOverflow = root.style.overflow;
		root.style.overflow = 'hidden';
		const onKey = (e: KeyboardEvent) => e.key === 'Escape' && close();
		const onClick = (e: MouseEvent) => {
			if ((e.target as Element).closest('.ft a, .side a')) close();
		};
		const narrow = window.matchMedia(`(max-width: ${drawer === 'files' ? 1280 : 940}px)`);
		window.addEventListener('keydown', onKey);
		document.addEventListener('click', onClick);
		narrow.addEventListener('change', close);
		return () => {
			root.style.overflow = prevOverflow;
			window.removeEventListener('keydown', onKey);
			document.removeEventListener('click', onClick);
			narrow.removeEventListener('change', close);
		};
	});
</script>

<div class="drawer-bar" class:no-files={!files} data-pagefind-ignore>
	{#if files}
		<button
			type="button"
			class="files cmd-toggle"
			aria-expanded={drawer === 'files'}
			onclick={() => toggle('files')}
		>
			<span class="p">$</span> <span class="cmd">{filesLabel}</span>
		</button>
	{/if}
	<button
		type="button"
		class="toc cmd-toggle"
		aria-expanded={drawer === 'toc'}
		onclick={() => toggle('toc')}
	>
		<span class="p">$</span> <span class="cmd">{tocLabel}</span>
	</button>
</div>

{#if drawer}
	<button type="button" class="scrim" aria-label="close" onclick={close}></button>
{/if}

<style>
	.drawer-bar {
		display: none;
	}
	.scrim {
		display: none;
	}
	@media (max-width: 1280px) {
		.drawer-bar {
			display: flex;
			justify-content: space-between;
			gap: 12px;
			position: sticky;
			top: 0;
			z-index: 20;
			grid-column: 1 / -1;
			/* full-bleed: cancel the grid's top and side padding */
			margin: calc(-1 * var(--top)) calc(-1 * var(--gutter)) 24px;
			padding: 0 calc(var(--gutter) - 8px);
			background: var(--bg);
			border-bottom: 1px solid var(--line);
		}
		.scrim {
			display: block;
			position: fixed;
			inset: 0;
			z-index: 40;
			border: none;
			padding: 0;
			background: rgb(0 0 0 / 0.45);
			cursor: default;
		}
	}
	.cmd-toggle {
		background: transparent;
		border: none;
		font: inherit;
		font-size: 12px;
		padding: 10px 8px;
	}
	/* Between 940px and 1280px the TOC still has its own column; only the file tree is hidden.
	   `not … (max-width: 940px)` is the exact complement of app.css's breakpoint, so no
	   fractional width (desktop zoom, display scaling) falls between the two. */
	@media not all and (max-width: 940px) {
		.toc,
		.no-files {
			display: none;
		}
	}
	.no-files {
		justify-content: flex-end;
	}
</style>
