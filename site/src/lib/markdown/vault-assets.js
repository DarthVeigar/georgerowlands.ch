// Vault images are written relative to each note (e.g. ../../assets/x.png). Rewrite
// them to a site-absolute /assets/... URL, served from the synced copy of vault/assets.

/** @typedef {{ tagName?: string; properties?: Record<string, unknown>; children?: HastNode[] }} HastNode */

export function rehypeVaultAssets() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		visit(tree);
	};

	/** @param {HastNode} node */
	function visit(node) {
		if (node.tagName === 'img' && typeof node.properties?.src === 'string') {
			node.properties.src = toAssetUrl(node.properties.src);
		}
		if (node.children) for (const child of node.children) visit(child);
	}

	/** @param {string} src */
	function toAssetUrl(src) {
		const i = src.indexOf('assets/');
		return i === -1 ? src : '/' + src.slice(i);
	}
}
