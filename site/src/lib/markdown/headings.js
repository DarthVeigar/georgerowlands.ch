import { slugify } from './slug.js';

/** @typedef {{ type?: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[]; value?: string }} HastNode */

/** @param {HastNode} node @returns {boolean} */
const isMath = (node) => {
	const cls = node.properties?.className;
	return Array.isArray(cls) && cls.some((c) => /^(math|katex)/.test(String(c)));
};

// Skip inline-math subtrees (class `math-inline`, before KaTeX runs; `katex*`, after) so the
// id comes from the surrounding words only. That matches headingSlug in vault.ts, which strips
// `$…$` from the raw heading, so the TOC link and the rendered anchor agree.
/** @param {HastNode} node @returns {string} */
const textOf = (node) =>
	node.value ?? (isMath(node) ? '' : (node.children ?? []).map(textOf).join(''));

// Give h2/h3 slug ids so the table of contents can link to them.
export function rehypeHeadingIds() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		visit(tree);
	};
	/** @param {HastNode} node */
	function visit(node) {
		if ((node.tagName === 'h2' || node.tagName === 'h3') && node.properties && !node.properties.id) {
			node.properties.id = slugify(textOf(node));
		}
		if (node.children) for (const child of node.children) visit(child);
	}
}

// The page renders the title from frontmatter, so drop the note's leading <h1>.
export function rehypeDropTitle() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		const kids = tree.children ?? [];
		const i = kids.findIndex((n) => n.tagName === 'h1');
		if (i !== -1) kids.splice(i, 1);
	};
}
