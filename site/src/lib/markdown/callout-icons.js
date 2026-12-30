import { readFileSync } from 'node:fs';

/** @typedef {Record<string, string | number>} IconProperties */
/** @typedef {[string, IconProperties]} LucideElement */
/** @typedef {{ type: 'element'; tagName: string; properties: Record<string, unknown>; children: IconNode[] }} IconNode */

const ICON_DIR = new URL('../../../node_modules/@lucide/svelte/dist/icons/', import.meta.url);
const ICON_NODE = /const iconNode = (\[[\s\S]*?\]);/;

/** @type {Record<string, LucideElement[]>} */
const iconCache = {};

/** @type {Record<string, string>} */
const TYPE_TO_ICON = {
	default: 'rocket',
	note: 'info',
	info: 'info',
	tip: 'info',
	hint: 'info',
	success: 'circle-check',
	check: 'circle-check',
	done: 'circle-check',
	warning: 'triangle-alert',
	caution: 'triangle-alert',
	attention: 'triangle-alert',
	danger: 'octagon-x',
	error: 'octagon-x',
	failure: 'octagon-x',
	bug: 'octagon-x',
	example: 'flask-conical',
	todo: 'calendar-check',
	definition: 'landmark',
	theorem: 'sigma',
	proof: 'scale',
	quote: 'quote',
	cite: 'quote',
	abstract: 'file-text',
	summary: 'file-text',
	question: 'circle-question-mark',
	faq: 'circle-question-mark',
	help: 'circle-question-mark'
};

/** @param {string} name @returns {LucideElement[]} */
function loadIcon(name) {
	if (iconCache[name]) return iconCache[name];
	const source = readFileSync(new URL(`${name}.svelte`, ICON_DIR), 'utf-8');
	const match = source.match(ICON_NODE);
	if (!match) throw new Error(`Lucide icon node not found: ${name}`);
	iconCache[name] = JSON.parse(match[1]);
	return iconCache[name];
}

/** @param {string} type @returns {LucideElement[]} */
function iconForType(type) {
	return loadIcon(TYPE_TO_ICON[type] ?? TYPE_TO_ICON.default);
}

/** @param {string | number} value */
const escapeAttr = (value) =>
	String(value)
		.replaceAll('&', '&amp;')
		.replaceAll('"', '&quot;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;');

/**
 * @param {LucideElement} element
 * @returns {string}
 */
const iconElementHtml = ([tagName, properties]) => {
	const attrs = Object.entries(properties)
		.map(([key, value]) => `${key}="${escapeAttr(value)}"`)
		.join(' ');
	return `<${tagName} ${attrs}></${tagName}>`;
};

/**
 * A Lucide icon as an inline SVG string, e.g. for buttons built at render time.
 * @param {string} name @param {string} [className] @param {number} [size]
 * @returns {string}
 */
export function lucideSvgHtml(name, className = '', size = 14) {
	const children = loadIcon(name).map(iconElementHtml).join('');
	const cls = className ? ` class="${escapeAttr(className)}"` : '';
	return `<svg${cls} width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${children}</svg>`;
}

/**
 * @param {string} type
 * @returns {string}
 */
export function calloutIconHtml(type) {
	const children = iconForType(type).map(iconElementHtml).join('');
	return `<span class="callout-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${children}</svg></span>`;
}

/**
 * @param {LucideElement} element
 * @returns {IconNode}
 */
const iconElementNode = ([tagName, properties]) => ({
	type: 'element',
	tagName,
	properties,
	children: []
});

/**
 * @param {string} type
 * @returns {IconNode}
 */
export function calloutIconNode(type) {
	return {
		type: 'element',
		tagName: 'span',
		properties: { className: ['callout-icon'], 'aria-hidden': 'true' },
		children: [
			{
				type: 'element',
				tagName: 'svg',
				properties: {
					viewBox: '0 0 24 24',
					fill: 'none',
					stroke: 'currentColor',
					'stroke-width': 2,
					'stroke-linecap': 'round',
					'stroke-linejoin': 'round'
				},
				children: iconForType(type).map(iconElementNode)
			}
		]
	};
}
