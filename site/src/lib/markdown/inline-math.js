import katex from 'katex';

/** @param {string} s */
const escapeHtml = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// The preprocessor's output is compiled by Svelte, so any literal `{`/`}` (KaTeX emits them
// as glyph text, e.g. from `\{`, and a plain title may contain them too) must become entities
// or Svelte reads them as expression delimiters. This is the same job rehype-katex-svelte
// does for body math.
/** @param {string} s */
const escapeBraces = (s) => s.replace(/\{/g, '&#123;').replace(/\}/g, '&#125;');

/**
 * Render a short one-line string that may contain inline `$…$` math to HTML. Non-math text is
 * HTML-escaped; each `$…$` span is rendered with KaTeX (html output). Used for callout titles,
 * which are injected as raw markup by the `:::` preprocessor and so never pass through
 * remark-math. Returns brace-safe HTML ready to embed in Svelte markup.
 * @param {string} raw
 */
export function renderInlineMath(raw) {
	let out = '';
	let last = 0;
	const re = /\$([^$]+?)\$/g;
	let m;
	while ((m = re.exec(raw))) {
		out += escapeHtml(raw.slice(last, m.index));
		out += katex.renderToString(m[1], { throwOnError: false, output: 'html' });
		last = re.lastIndex;
	}
	out += escapeHtml(raw.slice(last));
	return escapeBraces(out);
}
