import { readdirSync } from 'node:fs';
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
import { rehypeCallouts } from './src/lib/markdown/callouts.js';
import { remarkCodeMeta, rehypeCodeplate } from './src/lib/markdown/codeplate.js';
import { calloutSyntax } from './src/lib/markdown/callout-syntax.js';
import { notebookEmbed } from './src/lib/markdown/notebook-embed.js';
import { rehypePagefindIgnore } from './src/lib/markdown/pagefind.js';

// the slugs that have a note page, so wikilinks to anything else render as unresolved
function vaultNoteSlugs() {
	const slugs = new Set();
	const walk = (/** @type {string} */ dir) => {
		for (const entry of readdirSync(dir, { withFileTypes: true })) {
			if (entry.isDirectory()) walk(`${dir}/${entry.name}`);
			else if (entry.name.endsWith('.md')) slugs.add(entry.name.replace(/\.md$/, ''));
		}
	};
	for (const sub of ['concepts', 'papers']) {
		walk(fileURLToPath(new URL(`../vault/${sub}`, import.meta.url)));
	}
	return slugs;
}
const noteSlugs = vaultNoteSlugs();

// mdsvex is pinned to the old unified ecosystem, so math needs remark-math@3 and
// rehype-katex-svelte, which escapes KaTeX's `{ }` output so Svelte won't read it
// as expressions. KaTeX CSS is imported in +layout.svelte.
const mdsvexConfig = {
	extensions: ['.svx', '.md'],
	remarkPlugins: [remarkMath, [remarkWikilinks, { exists: (slug) => noteSlugs.has(slug) }], remarkCodeMeta],
	rehypePlugins: [
		// Before KaTeX: rehype-katex-svelte replaces inline math with raw HTML, so heading ids
		// must be derived while math is still a `.math-inline` element that can be skipped cleanly.
		rehypeHeadingIds,
		rehypeKatexSvelte,
		rehypeVaultAssets,
		rehypeCallouts,
		rehypeFigures,
		rehypeCodeplate,
		rehypeSeparators,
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
