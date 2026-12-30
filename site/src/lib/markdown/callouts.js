// Render callouts. A blockquote whose first line is `[!type] Optional title` becomes a
// styled callout box. Notes normally use the `:::type ... :::` container syntax, but the
// `> [!type]` Obsidian form is accepted too. Any type works; known types get a colour in
// app.css and a semantic icon from callout-icons.js. Unknown types fall back to the
// default icon and style with the type name as the title. Runs on hast, after
// wikilinks/math/code are already resolved.

import { calloutIconNode } from './callout-icons.js';
import { calloutLabel } from './callout-labels.js';

/** @typedef {{ type: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[]; value?: string }} HastNode */

const MARKER = /^\s*\[!(\w+)\]([+-]?)[ \t]*/;

/** @param {string} t */
const titleCase = (t) => t.charAt(0).toUpperCase() + t.slice(1);

/** @param {string} cls @param {HastNode[]} children @param {Record<string, unknown>} [props] @returns {HastNode} */
const div = (cls, children, props = {}) => ({
	type: 'element',
	tagName: 'div',
	properties: { className: cls.split(' '), ...props },
	children
});

/** Turn a blockquote into a callout, or return null if it has no `[!type]` marker. */
function toCallout(/** @type {HastNode} */ bq) {
	const kids = bq.children ?? [];
	const pIndex = kids.findIndex((c) => c.tagName === 'p');
	if (pIndex === -1) return null;
	const p = kids[pIndex];
	const children = p.children ?? [];
	const first = children[0];
	if (!first || first.type !== 'text' || typeof first.value !== 'string') return null;
	const m = first.value.match(MARKER);
	if (!m) return null;
	const type = m[1].toLowerCase();

	// Strip the marker, then split the first line (the title) from the body. The title is
	// plain text but may span the marker's text node and the next one, because some
	// parsers break the text right after `[!type]`. So collect text up to the first
	// newline as the title, and keep everything after it as the body's inline nodes.
	const rest = [{ ...first, value: first.value.slice(m[0].length) }, ...children.slice(1)];
	let title = '';
	let inBody = false;
	/** @type {HastNode[]} */
	const bodyInline = [];
	for (const node of rest) {
		if (inBody) {
			bodyInline.push(node);
		} else if (node.type === 'text') {
			const value = node.value ?? '';
			const nl = value.indexOf('\n');
			if (nl === -1) {
				title += value;
			} else {
				title += value.slice(0, nl);
				inBody = true;
				const after = value.slice(nl + 1);
				if (after !== '') bodyInline.push({ ...node, value: after });
			}
		} else {
			inBody = true;
			bodyInline.push(node);
		}
	}
	title = title.trim();

	/** @type {HastNode[]} */
	const content = [];
	if (bodyInline.length) content.push({ ...p, children: bodyInline });
	content.push(...kids.slice(pIndex + 1));

	const label = calloutLabel(type, title);
	/** @type {HastNode[]} */
	const titleNodes = [{ type: 'text', value: title || titleCase(type) }];
	if (label) {
		titleNodes.unshift(
			{
				type: 'element',
				tagName: 'span',
				properties: { className: ['callout-label'] },
				children: [{ type: 'text', value: label }]
			},
			{ type: 'text', value: ' ' }
		);
	}

	return div(`callout callout-${type}`, [
		div('callout-title', [
			calloutIconNode(type),
			{
				type: 'element',
				tagName: 'span',
				properties: { className: ['callout-title-text'] },
				children: titleNodes
			}
		]),
		div('callout-content', content)
	], { 'data-callout': type });
}

export function rehypeCallouts() {
	/** @param {HastNode} tree */
	return function transform(tree) {
		/** @param {HastNode} node */
		const visit = (node) => {
			if (!node.children) return;
			for (let i = 0; i < node.children.length; i++) {
				const child = node.children[i];
				if (child.tagName === 'blockquote') {
					const callout = toCallout(child);
					if (callout) {
						node.children[i] = callout;
						visit(callout); // allow nested callouts inside the content
						continue;
					}
				}
				visit(child);
			}
		};
		visit(tree);
	};
}
