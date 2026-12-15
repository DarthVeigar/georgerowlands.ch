import { readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import adapter from '@sveltejs/adapter-static';
import { mdsvex } from 'mdsvex';
import remarkMath from 'remark-math';
import rehypeKatexSvelte from 'rehype-katex-svelte';
import { remarkWikilinks } from './src/lib/markdown/wikilinks.js';
import { rehypeVaultAssets } from './src/lib/markdown/vault-assets.js';
import { rehypeHeadingIds, rehypeDropTitle } from './src/lib/markdown/headings.js';
import { rehypeFigures } from './src/lib/markdown/figures.js';
import { rehypeSeparators } from './src/lib/markdown/separators.js';
import { rehypeTables } from './src/lib/markdown/tables.js';
import { rehypeCallouts } from './src/lib/markdown/callouts.js';
import { remarkCodeMeta, rehypeCodeplate } from './src/lib/markdown/codeplate.js';
import { calloutSyntax } from './src/lib/markdown/callout-syntax.js';
import { notebookEmbed } from './src/lib/markdown/notebook-embed.js';
import { rehypePagefindIgnore } from './src/lib/markdown/pagefind.js';

// slug -> vault-relative route ("concepts/mathematics/linear-algebra/least-squares").
// Wikilinks address notes by slug, but routes mirror the folder tree, so resolving a
// link needs the path. A slug that is absent has no page and renders as unresolved.
// This walks the vault directly because svelte.config.js cannot import $lib/vault.ts.
function vaultNotePaths() {
	const paths = new Map();
	const root = fileURLToPath(new URL('../vault/', import.meta.url));
	const walk = (/** @type {string} */ dir) => {
		for (const entry of readdirSync(dir, { withFileTypes: true })) {
			const full = `${dir}/${entry.name}`;
			if (entry.isDirectory()) walk(full);
			else if (entry.name.endsWith('.md')) {
				// A hidden note has no page, so a link to it renders as unresolved.
				if (/^---\n[\s\S]*?^hidden:\s*true\s*$[\s\S]*?^---/m.test(readFileSync(full, 'utf8'))) continue;
				const slug = entry.name.replace(/\.md$/, '');
				// `concepts/` is the implied default and shows as `notes/`; see routeOfDir in $lib/vault.
				const route = full
					.slice(root.length)
					.replace(/\.md$/, '')
					.replace(/^concepts\//, 'notes/');
				paths.set(slug, route);
			}
		}
	};
	for (const sub of ['concepts', 'papers']) {
		walk(fileURLToPath(new URL(`../vault/${sub}`, import.meta.url)));
	}
	return paths;
}
const notePaths = vaultNotePaths();

// mdsvex is pinned to the old unified ecosystem, so math needs remark-math@3 and
// rehype-katex-svelte, which escapes KaTeX's `{ }` output so Svelte won't read it
// as expressions. KaTeX CSS is imported in +layout.svelte.
const mdsvexConfig = {
	extensions: ['.svx', '.md'],
	remarkPlugins: [
		remarkMath,
		[
			remarkWikilinks,
			{
				exists: (/** @type {string} */ slug) => notePaths.has(slug.trim()),
				resolve: (/** @type {string} */ slug) => `/${notePaths.get(slug.trim())}`
			}
		],
		remarkCodeMeta
	],
	rehypePlugins: [
		// Before KaTeX: rehype-katex-svelte replaces inline math with raw HTML, so heading ids
		// must be derived while math is still a `.math-inline` element that can be skipped cleanly.
		rehypeHeadingIds,
		rehypeKatexSvelte,
		rehypeVaultAssets,
		rehypeCallouts,
		[rehypeFigures, { resolve: (/** @type {string} */ s) => `/${notePaths.get(s) ?? s}` }],
		rehypeCodeplate,
		rehypeSeparators,
		rehypeTables,
		rehypePagefindIgnore,
		rehypeDropTitle
	]
};

/** @type {import('@sveltejs/kit').Config} */
const config = {
	extensions: ['.svelte', '.svx', '.md'],
	// notebookEmbed expands ```notebook directives into ```python fences + raw output HTML,
	// so it must run before calloutSyntax/mdsvex parse and highlight that generated markdown.
	preprocess: [notebookEmbed(), calloutSyntax(), mdsvex(mdsvexConfig)],
	kit: {
		adapter: adapter(),
		// a wiki has dangling [[wikilinks]] to unwritten pages; warn instead of failing the build
		prerender: { handleHttpError: 'warn' }
	}
};

export default config;
