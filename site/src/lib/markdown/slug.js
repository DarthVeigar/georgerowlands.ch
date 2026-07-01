// Heading slug shared by the rehype id plugin and the TOC extractor so anchors match.
/** @param {string} text */
export function slugify(text) {
	return text
		.toLowerCase()
		.replace(/[^\w\s-]/g, '')
		.trim()
		.replace(/\s+/g, '-');
}

// A heading may contain inline `$…$` math. The math renders in the <h2>/<h3> and the TOC,
// but it is dropped from the slug so ids stay simple and, crucially, identical on both
// sides: the TOC calls headingSlug on the raw markdown, and rehypeHeadingIds slugifies the
// heading text with the rendered KaTeX subtree skipped, which leaves the same math-free text.
/** @param {string} text */
export function headingSlug(text) {
	return slugify(text.replace(/\$[^$]*\$/g, ' '));
}
