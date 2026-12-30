// A Svelte markup preprocessor for callouts. Notes write:
//
//     :::proof Optional title
//     Plain markdown body: **bold**, `code`, lists, fenced code, and display math:
//
//     $$ a = b $$
//     :::
//
// It rewrites each `:::type ... :::` block into raw <div> wrappers, with blank lines around
// the body so the body is parsed as ordinary markdown. That is the key difference from a
// `>`-blockquote: display math, code blocks, and lists all render correctly inside. Runs
// before mdsvex, only on .md/.svx files, and leaves `:::` inside fenced code / frontmatter
// alone. The Obsidian `> [!type]` blockquote form is still handled by rehypeCallouts, but
// without display-math support, so prefer `:::`.
import { renderInlineMath } from './inline-math.js';
import { calloutIconHtml } from './callout-icons.js';
import { calloutLabel } from './callout-labels.js';

const OPEN = /^[ \t]*(:{3,})[ \t]*([A-Za-z][\w-]*)[ \t]*(.*)$/;
const CLOSE = /^[ \t]*:{3,}[ \t]*$/;
const FENCE = /^[ \t]*(```+|~~~+)/;

const titleCase = (/** @type {string} */ t) => t.charAt(0).toUpperCase() + t.slice(1);

export function calloutSyntax() {
	return {
		name: 'callout-syntax',
		/** @param {{ content: string, filename?: string }} arg */
		markup({ content, filename }) {
			if (filename && !/\.(md|svx)$/.test(filename)) return;
			if (!content.includes(':::')) return;

			const lines = content.split(/\r?\n/); // tolerate CRLF (\r breaks the line regexes)
			/** @type {string[]} */
			const out = [];
			let inFence = false;
			let fenceChar = '';
			let inCallout = false;
			let inFrontmatter = false;

			const openCallout = (/** @type {string} */ type, /** @type {string} */ given) => {
				const label = calloutLabel(type, given);
				const labelHtml = label ? `<span class="callout-label">${label}</span> ` : '';
				const title = renderInlineMath(given || titleCase(type));
				out.push(`<div class="callout callout-${type}" data-callout="${type}">`);
				out.push(`<div class="callout-title">${calloutIconHtml(type)}<span class="callout-title-text">${labelHtml}${title}</span></div>`);
				out.push('<div class="callout-content">');
				out.push(''); // blank line: body below parses as markdown
				inCallout = true;
			};
			const closeCallout = () => {
				out.push(''); // blank line: body above parses as markdown
				out.push('</div>');
				out.push('</div>');
				inCallout = false;
			};

			for (let i = 0; i < lines.length; i++) {
				const line = lines[i];

				if (i === 0 && line.trim() === '---') {
					inFrontmatter = true;
					out.push(line);
					continue;
				}
				if (inFrontmatter) {
					out.push(line);
					if (line.trim() === '---') inFrontmatter = false;
					continue;
				}

				const fence = line.match(FENCE);
				if (fence) {
					const ch = fence[1][0];
					if (!inFence) {
						inFence = true;
						fenceChar = ch;
					} else if (ch === fenceChar) {
						inFence = false;
					}
					out.push(line);
					continue;
				}
				if (inFence) {
					out.push(line);
					continue;
				}

				if (!inCallout) {
					const m = line.match(OPEN);
					if (m) openCallout(m[2].toLowerCase(), m[3].trim());
					else out.push(line);
				} else if (CLOSE.test(line)) {
					closeCallout();
				} else {
					out.push(line);
				}
			}
			if (inCallout) closeCallout(); // tolerate a missing closing :::

			return { code: out.join('\n') };
		}
	};
}
