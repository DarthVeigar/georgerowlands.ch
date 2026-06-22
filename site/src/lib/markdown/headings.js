import { slugify } from './slug.js';

/** @typedef {{ type?: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[]; value?: string }} HastNode */

/** @param {HastNode} node @returns {string} */
const textOf = (node) => node.value ?? (node.children ?? []).map(textOf).join('');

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
