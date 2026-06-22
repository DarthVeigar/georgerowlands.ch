// Insert a drifting-graph separator before each section heading (every h2 but the
// first). The canvas is initialised client-side by initConstellation in the note page.

/** @typedef {{ type: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[] }} HastNode */

/** @returns {HastNode} */
const separator = () => ({
	type: 'element',
	tagName: 'div',
	properties: { className: ['sep'] },
	children: [
		{
			type: 'element',
			tagName: 'canvas',
			properties: { className: ['sep-graph'], 'aria-hidden': 'true' },
			children: []
		}
	]
});

export function rehypeSeparators() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		/** @type {HastNode[]} */
		const out = [];
		let seenSection = false;
		for (const node of tree.children ?? []) {
			if (node.tagName === 'h2') {
				if (seenSection) out.push(separator());
				seenSection = true;
			}
			out.push(node);
		}
		tree.children = out;
	};
}
