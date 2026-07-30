// Wrap each standalone image in the figure "plate": a `$ wiki render` command bar,
// the matted image, and a FIG.N caption linking to the source paper. Runs after the
// asset-path rewrite so the image src already points at /assets/<source>/<file>.

import { renderInlineMath } from './inline-math.js';

/** @typedef {{ type: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[]; value?: string }} HastNode */

/** @param {string} value @returns {HastNode} */
const text = (value) => ({ type: 'text', value });

/**
 * @param {string} tagName
 * @param {Record<string, unknown>} properties
 * @param {(HastNode | string)[]} children
 * @returns {HastNode}
 */
const h = (tagName, properties, children) => ({
	type: 'element',
	tagName,
	properties,
	children: children.map((c) => (typeof c === 'string' ? text(c) : c))
});

/** @param {HastNode} node @returns {HastNode | null} */
function imageOf(node) {
	if (node.tagName === 'p' && node.children?.length === 1 && node.children[0].tagName === 'img') {
		return node.children[0];
	}
	return null;
}

/**
 * @param {HastNode} img
 * @param {number} n
 * @param {(slug: string) => string} resolve slug -> href for the source note
 * @returns {HastNode}
 */
function figure(img, n, resolve) {
	const src = String(img.properties?.src ?? '');
	const file = src.split('/').pop() ?? '';
	// Obsidian-style size hint: `![alt|560](src)` sets the image max width (px). The default
	// image max width lives in app.css; this only overrides it for figures that need it.
	const rawAlt = String(img.properties?.alt ?? '');
	const sizeMatch = rawAlt.match(/^(.*?)\s*\|\s*(\d{2,4})\s*$/);
	const alt = sizeMatch ? sizeMatch[1].trim() : rawAlt;
	const width = sizeMatch ? Number(sizeMatch[2]) : null;
	// The <img alt> attribute must be plain text: Svelte reads `{…}` in an attribute as an
	// expression, so strip the TeX delimiters/braces from any `$…$` for a readable fallback,
	// and swap double quotes for single ones (a `"` would close the alt="…" attribute and
	// break the generated markup). The visible caption keeps the original text and math
	// (rendered below via renderInlineMath).
	const altText = alt
		.replace(/\$([^$]+?)\$/g, (_, t) => t.replace(/[\\{}$_^]/g, ''))
		.replace(/[{}]/g, '')
		.replace(/"/g, "'");
	img.properties = { ...img.properties, alt: altText };
	const source = src.match(/\/assets\/([^/]+)\//)?.[1] ?? '';

	/** @type {HastNode[]} */
	const figcaption = [
		h('span', { className: ['cap'] }, [
			h('span', { className: ['ix'] }, ['FIG.' + n]),
			' ',
			// Render inline `$…$` math in the caption (KaTeX, brace-safe), like callout titles.
			{ type: 'raw', value: renderInlineMath(alt) }
		])
	];
	if (source) {
		figcaption.push(
			h('span', { className: ['src'] }, [
				'source ',
				h('a', { href: resolve(source) }, [source])
			])
		);
	}

	/** @type {Record<string, unknown>} */
	const figProps = { className: ['fig', 'v1'] };
	if (width) figProps.style = `--fig-img-max: ${width}px`;

	return h('figure', figProps, [
		h('div', { className: ['fig-bar', 'cmd'] }, [
			h('span', { className: ['p'] }, ['$']),
			' wiki render fig/' + file,
			h('span', { className: ['cur'] }, [])
		]),
		h('div', { className: ['fig-img'] }, [img]),
		h('figcaption', {}, figcaption)
	]);
}

/**
 * @param {{ resolve?: (slug: string) => string }} [options]
 *   `resolve` maps a source slug to its href; routes mirror the vault tree, so
 *   the bare slug is not a valid URL on its own.
 */
export function rehypeFigures(options = {}) {
	const resolve = options.resolve ?? ((slug) => `/${slug}`);
	/** @param {HastNode} tree */
	return function transform(tree) {
		let n = 0;
		/** @param {HastNode} node */
		function visit(node) {
			if (!node.children) return;
			for (let i = 0; i < node.children.length; i++) {
				const img = imageOf(node.children[i]);
				if (img) node.children[i] = figure(img, ++n, resolve);
				else visit(node.children[i]);
			}
		}
		visit(tree);
	};
}
