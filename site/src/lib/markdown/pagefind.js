// Keep noise out of the Pagefind search index by tagging rendered math and code
// blocks with data-pagefind-ignore:
//   - math: rehype-katex-svelte leaves the .math-inline/.math-display element in
//     place and only swaps its children for a raw `{@html …}` string, so the
//     attribute can still be set on the element itself.
//   - code: mdsvex emits every fence as a raw `<pre class="language-…">` node that
//     rehypeCodeplate has already wrapped in <figure class="code">, so ignoring the
//     figure drops the whole plate (command bar + highlighted body) from the index.
// Must run after rehypeKatexSvelte and rehypeCodeplate.

/** @typedef {{ type?: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[] }} HastNode */

/** @param {HastNode} node @param {string[]} names @returns {boolean} */
const hasClass = (node, names) => {
	const cls = node.properties?.className;
	return Array.isArray(cls) && names.some((name) => cls.includes(name));
};

export function rehypePagefindIgnore() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		visit(tree);
	};
	/** @param {HastNode} node */
	function visit(node) {
		if (
			node.tagName === 'pre' ||
			hasClass(node, ['math-inline', 'math-display', 'katex', 'code'])
		) {
			node.properties = { ...node.properties, 'data-pagefind-ignore': '' };
		}
		if (node.children) for (const child of node.children) visit(child);
	}
}
