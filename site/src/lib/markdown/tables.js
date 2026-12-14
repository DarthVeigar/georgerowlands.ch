// Wrap every markdown table in <div class="table-wrap">, the scroll container that app.css
// gives `overflow-x: auto`. A table too wide for the column then scrolls in place, like a code
// plate or display math, instead of running past the column; the table itself keeps
// `width: 100%`, so a narrow table still spans the column.

/** @typedef {{ type?: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[] }} HastNode */

export function rehypeTables() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		visit(tree);
	};
	/** @param {HastNode} node */
	function visit(node) {
		if (!node.children) return;
		node.children = node.children.map((child) => {
			if (child.type === 'element' && child.tagName === 'table') {
				return {
					type: 'element',
					tagName: 'div',
					properties: { className: ['table-wrap'] },
					children: [child]
				};
			}
			visit(child);
			return child;
		});
	}
}
