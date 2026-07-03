/** @typedef {{ tagName: string; properties: Record<string, string | number>; children?: IconElement[] }} IconElement */
/** @typedef {{ viewBox: string; children: IconElement[] }} IconDefinition */
/** @typedef {{ type: 'element'; tagName: string; properties: Record<string, unknown>; children: IconNode[] }} IconNode */

/** @type {Record<string, IconDefinition>} */
const ICONS = {
	rocket: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'path', properties: { d: 'M9 15 6 12l7.5-7.5c2.1-2.1 5-3 7.9-2.4.6 2.9-.3 5.8-2.4 7.9L12 17l-3-2z' } },
			{ tagName: 'path', properties: { d: 'M6 12 3.5 11.5 6.5 8.5l2 .5' } },
			{ tagName: 'path', properties: { d: 'M12 18 12.5 20.5l3-3-.5-2' } },
			{ tagName: 'path', properties: { d: 'M5 19c-1.2.5-2 .5-2 .5s0-.8.5-2c.4-.9 1.1-1.6 2-2 .4.9.4 1.7-.5 3.5z' } },
			{ tagName: 'circle', properties: { cx: 16, cy: 8, r: 1.5 } }
		]
	},
	info: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'circle', properties: { cx: 12, cy: 12, r: 9 } },
			{ tagName: 'path', properties: { d: 'M12 11v6' } },
			{ tagName: 'path', properties: { d: 'M12 7h.01' } }
		]
	},
	warning: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'path', properties: { d: 'M12 3 22 20H2L12 3z' } },
			{ tagName: 'path', properties: { d: 'M12 9v5' } },
			{ tagName: 'path', properties: { d: 'M12 17h.01' } }
		]
	},
	error: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'path', properties: { d: 'M8 2h8l6 6v8l-6 6H8l-6-6V8l6-6z' } },
			{ tagName: 'path', properties: { d: 'M9 9l6 6' } },
			{ tagName: 'path', properties: { d: 'M15 9l-6 6' } }
		]
	},
	beaker: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'path', properties: { d: 'M9 3h6' } },
			{ tagName: 'path', properties: { d: 'M10 3v5.5l-4.5 8A3 3 0 0 0 8.1 21h7.8a3 3 0 0 0 2.6-4.5l-4.5-8V3' } },
			{ tagName: 'path', properties: { d: 'M8 15h8' } }
		]
	},
	event: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'rect', properties: { x: 4, y: 5, width: 16, height: 15, rx: 2 } },
			{ tagName: 'path', properties: { d: 'M8 3v4' } },
			{ tagName: 'path', properties: { d: 'M16 3v4' } },
			{ tagName: 'path', properties: { d: 'M4 10h16' } },
			{ tagName: 'path', properties: { d: 'M8 15l2 2 5-5' } }
		]
	},
	law: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'path', properties: { d: 'M12 3v18' } },
			{ tagName: 'path', properties: { d: 'M5 7h14' } },
			{ tagName: 'path', properties: { d: 'M6 7l-3 6h6l-3-6z' } },
			{ tagName: 'path', properties: { d: 'M18 7l-3 6h6l-3-6z' } },
			{ tagName: 'path', properties: { d: 'M9 21h6' } }
		]
	},
	check: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'circle', properties: { cx: 12, cy: 12, r: 9 } },
			{ tagName: 'path', properties: { d: 'M8 12.5l2.5 2.5L16 9' } }
		]
	},
	question: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'circle', properties: { cx: 12, cy: 12, r: 9 } },
			{ tagName: 'path', properties: { d: 'M9.5 9a2.7 2.7 0 0 1 5.2 1c0 2-2.7 2.2-2.7 4' } },
			{ tagName: 'path', properties: { d: 'M12 17h.01' } }
		]
	},
	quote: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'path', properties: { d: 'M9 7H5v6h4v4l3-4V7z' } },
			{ tagName: 'path', properties: { d: 'M19 7h-4v6h4v4l3-4V7z' } }
		]
	},
	document: {
		viewBox: '0 0 24 24',
		children: [
			{ tagName: 'path', properties: { d: 'M6 3h9l3 3v15H6V3z' } },
			{ tagName: 'path', properties: { d: 'M15 3v4h4' } },
			{ tagName: 'path', properties: { d: 'M9 11h6' } },
			{ tagName: 'path', properties: { d: 'M9 15h6' } }
		]
	}
};

/** @type {Record<string, string>} */
const TYPE_TO_ICON = {
	default: 'rocket',
	note: 'info',
	info: 'info',
	tip: 'info',
	hint: 'info',
	success: 'check',
	check: 'check',
	done: 'check',
	warning: 'warning',
	caution: 'warning',
	attention: 'warning',
	danger: 'error',
	error: 'error',
	failure: 'error',
	bug: 'error',
	example: 'beaker',
	todo: 'event',
	proof: 'law',
	quote: 'quote',
	cite: 'quote',
	abstract: 'document',
	summary: 'document',
	question: 'question',
	faq: 'question',
	help: 'question'
};

/** @param {string | number} value */
const escapeAttr = (value) =>
	String(value)
		.replaceAll('&', '&amp;')
		.replaceAll('"', '&quot;')
		.replaceAll('<', '&lt;');

/**
 * @param {IconElement} element
 * @returns {string}
 */
const iconElementHtml = (element) => {
	const attrs = Object.entries(element.properties)
		.map(([key, value]) => `${key}="${escapeAttr(value)}"`)
		.join(' ');
	const children = (element.children ?? []).map(iconElementHtml).join('');
	return `<${element.tagName} ${attrs}>${children}</${element.tagName}>`;
};

/**
 * @param {string} type
 * @returns {IconDefinition}
 */
function iconForType(type) {
	return ICONS[TYPE_TO_ICON[type] ?? TYPE_TO_ICON.default];
}

/**
 * @param {string} type
 * @returns {string}
 */
export function calloutIconHtml(type) {
	const icon = iconForType(type);
	const children = icon.children.map(iconElementHtml).join('');
	return `<span class="callout-icon" aria-hidden="true"><svg viewBox="${icon.viewBox}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${children}</svg></span>`;
}

/**
 * @param {IconElement} element
 * @returns {IconNode}
 */
const iconElementNode = (element) => ({
	type: 'element',
	tagName: element.tagName,
	properties: element.properties,
	children: (element.children ?? []).map(iconElementNode)
});

/**
 * @param {string} type
 * @returns {IconNode}
 */
export function calloutIconNode(type) {
	const icon = iconForType(type);
	return {
		type: 'element',
		tagName: 'span',
		properties: { className: ['callout-icon'], 'aria-hidden': 'true' },
		children: [
			{
				type: 'element',
				tagName: 'svg',
				properties: {
					viewBox: icon.viewBox,
					fill: 'none',
					stroke: 'currentColor',
					'stroke-width': 2,
					'stroke-linecap': 'round',
					'stroke-linejoin': 'round'
				},
				children: icon.children.map(iconElementNode)
			}
		]
	};
}
