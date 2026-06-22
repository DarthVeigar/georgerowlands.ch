// Wrap each standalone image in the figure "plate": a `$ wiki render` command bar,
// the matted image, and a FIG.N caption linking to the source paper. Runs after the
// asset-path rewrite so the image src already points at /assets/<source>/<file>.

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

/** @param {HastNode} img @param {number} n @returns {HastNode} */
function figure(img, n) {
	const src = String(img.properties?.src ?? '');
	const file = src.split('/').pop() ?? '';
	const alt = String(img.properties?.alt ?? '');
	const source = src.match(/\/assets\/([^/]+)\//)?.[1] ?? '';

	/** @type {HastNode[]} */
	const figcaption = [h('span', { className: ['cap'] }, [h('span', { className: ['ix'] }, ['FIG.' + n]), ' ' + alt])];
	if (source) {
		figcaption.push(
			h('span', { className: ['src'] }, ['source ', h('a', { href: '/' + source }, [source])])
		);
	}

	return h('figure', { className: ['fig', 'v1'] }, [
		h('div', { className: ['fig-bar', 'cmd'] }, [
			h('span', { className: ['p'] }, ['$']),
			' wiki render fig/' + file,
			h('span', { className: ['cur'] }, [])
		]),
		h('div', { className: ['fig-img'] }, [img]),
		h('figcaption', {}, figcaption)
	]);
}

export function rehypeFigures() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		let n = 0;
		/** @param {HastNode} node */
		function visit(node) {
			if (!node.children) return;
			for (let i = 0; i < node.children.length; i++) {
				const img = imageOf(node.children[i]);
				if (img) node.children[i] = figure(img, ++n);
				else visit(node.children[i]);
			}
		}
		visit(tree);
	};
}
