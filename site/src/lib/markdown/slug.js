// Heading slug shared by the rehype id plugin and the TOC extractor so anchors match.
/** @param {string} text */
export function slugify(text) {
	return text
		.toLowerCase()
		.replace(/[^\w\s-]/g, '')
		.trim()
		.replace(/\s+/g, '-');
}
