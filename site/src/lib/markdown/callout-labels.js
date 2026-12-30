// The word in front of a callout title that says what kind of statement it is, as in
// "Definition: Closed walk". Only these types get one. The titles of notes and warnings are
// mostly whole statements, and their colour and icon already say what they are.

/** @type {Record<string, { label: string, said: RegExp }>} */
const LABELS = {
	definition: { label: 'Definition', said: /\bdefinition\b/i },
	theorem: { label: 'Theorem', said: /\b(theorem|lemma|corollary)\b/i },
	proof: { label: 'Proof', said: /\bproof\b/i },
	example: { label: 'Example', said: /\bexample\b/i }
};

/**
 * The label for a callout, or '' if it gets none: other types, callouts without a title
 * (they already show their type), and titles that say it themselves ("Hall's theorem").
 * @param {string} type @param {string} title @returns {string}
 */
export function calloutLabel(type, title) {
	const entry = LABELS[type];
	if (!entry || !title || entry.said.test(title)) return '';
	return `${entry.label}:`;
}
