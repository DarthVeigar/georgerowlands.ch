// `[[slug]]` collides with CommonMark: the parser reads it as `[` + a shortcut
// link reference `[slug]` + `]`, so remark sees three nodes rather than text we
// could regex. We reconstruct wikilinks from that pattern, which also means code
// spans (they never produce link references) are left alone for free.

/**
 * @typedef {{
 *   type: string; value?: string; label?: string; referenceType?: string;
 *   url?: string; data?: object; children?: AstNode[];
 * }} AstNode
 */

/** @param {{ resolve?: (slug: string) => string }} [options] */
export function remarkWikilinks(options = {}) {
	const resolve = options.resolve ?? ((slug) => `/${slug.trim()}`);

	/** @param {AstNode} tree */
	function transform(tree) {
		walk(tree);
	}
	return transform;

	/** @param {AstNode} node */
	function walk(node) {
		if (!node.children) return;
		node.children = mergeWikilinks(node.children);
		for (const child of node.children) walk(child);
	}

	/** @param {AstNode[]} children @returns {AstNode[]} */
	function mergeWikilinks(children) {
		/** @type {AstNode[]} */
		const out = [];
		let stripClosingBracket = false;
		for (let i = 0; i < children.length; i++) {
			let node = children[i];
			if (stripClosingBracket && node.type === 'text') {
				node = { ...node, value: (node.value ?? '').replace(/^\]/, '') };
				stripClosingBracket = false;
			}

			const prev = out[out.length - 1];
			const next = children[i + 1];
			const isWikilink =
				node.type === 'linkReference' &&
				(node.referenceType === 'shortcut' || node.referenceType === 'collapsed') &&
				prev?.type === 'text' &&
				prev.value?.endsWith('[') &&
				next?.type === 'text' &&
				next.value?.startsWith(']');

			if (isWikilink) {
				prev.value = (prev.value ?? '').slice(0, -1);
				if (!prev.value) out.pop();
				const [slug, alias] = splitLabel(node.label ?? '');
				out.push(linkNode(resolve(slug), alias ?? slug));
				stripClosingBracket = true;
			} else if (!(node.type === 'text' && node.value === '')) {
				out.push(node);
			}
		}
		return out;
	}

	/** @param {string} label @returns {[string, string | null]} */
	function splitLabel(label) {
		const sep = label.indexOf('|');
		if (sep === -1) return [label.trim(), null];
		return [label.slice(0, sep).trim(), label.slice(sep + 1).trim()];
	}

	/** @param {string} url @param {string} text @returns {AstNode} */
	function linkNode(url, text) {
		return {
			type: 'link',
			url,
			data: { hProperties: { className: ['wikilink'] } },
			children: [{ type: 'text', value: text.trim() }]
		};
	}
}
