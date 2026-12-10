// Code plates: wrap each fenced block in a figure with a terminal command bar
// ($ vi <filename>) plus a language badge, styled like the image figure plates. The bar's
// right end holds a copy button (code-copy.ts copies the code) and, for an embedded notebook
// cell, links to run the notebook (molab, Colab) and to its source on GitHub.
//
// mdsvex highlights code (Prism) into a raw `<pre>` HTML node and drops the fence's
// info string, so the filename is threaded through in two steps:
//   1. remarkCodeMeta runs before highlighting (user remark plugins run first in
//      mdsvex) and records each code block's filename onto vFile.data, in order.
//   2. rehypeCodeplate runs after highlighting and pairs each highlighted <pre> with
//      the recorded filename (same document order), falling back to example.<ext>.
// vFile is per-file, so this is safe under concurrent compiles. An embedded notebook cell's
// fence (written by notebook-embed.js) also carries `notebook="<path under notebooks/>"`.

import { siGithub, siGooglecolab } from 'simple-icons';
import { blobUrl, colabUrl, molabUrl } from '../config.js';
import { lucideSvgHtml } from './callout-icons.js';

/** @typedef {{ type: string; tagName?: string; properties?: Record<string, unknown>; children?: HastNode[]; value?: string; lang?: string; meta?: string; data?: Record<string, unknown> }} HastNode */

const text = (/** @type {string} */ value) => ({ type: 'text', value });

/** @param {string} tagName @param {Record<string, unknown>} properties @param {(HastNode | string)[]} children @returns {HastNode} */
const h = (tagName, properties, children) => ({
	type: 'element',
	tagName,
	properties,
	children: children.map((c) => (typeof c === 'string' ? text(c) : c))
});

// language -> file extension shown when no filename is given in the fence
/** @type {Record<string, string>} */
const EXT = {
	python: 'py', py: 'py', ipython: 'py',
	javascript: 'js', js: 'js', jsx: 'jsx',
	typescript: 'ts', ts: 'ts', tsx: 'tsx',
	rust: 'rs', rs: 'rs', go: 'go', c: 'c', cpp: 'cpp', 'c++': 'cpp',
	java: 'java', csharp: 'cs', ruby: 'rb', php: 'php',
	bash: 'sh', sh: 'sh', shell: 'sh', zsh: 'sh', console: 'sh',
	json: 'json', yaml: 'yml', yml: 'yml', toml: 'toml',
	html: 'html', css: 'css', scss: 'scss', svelte: 'svelte', vue: 'vue',
	sql: 'sql', graphql: 'gql', markdown: 'md', md: 'md',
	latex: 'tex', tex: 'tex', diff: 'diff', text: 'txt', plaintext: 'txt', plain: 'txt'
};

/** @typedef {{ file: string; notebook: string }} CodeMeta */

// filename from a fence info string: ```py train.py  /  ```py title="src/train.py"
function parseFile(/** @type {string | undefined} */ meta) {
	if (!meta) return '';
	const m = String(meta).match(/(?:title|file|filename)\s*=\s*["']?([^"'\s]+)["']?/i);
	return (m ? m[1] : String(meta).trim().split(/\s+/)[0]) || '';
}

/** @param {string | undefined} meta @returns {CodeMeta} */
function parseMeta(meta) {
	const notebook = String(meta ?? '').match(/\bnotebook\s*=\s*"([^"]+)"/);
	return { file: parseFile(meta), notebook: notebook ? notebook[1] : '' };
}

/** Remark: record each fenced block's filename in document order onto vFile.data. */
export function remarkCodeMeta() {
	/** @param {HastNode} tree @param {{ data?: Record<string, unknown> }} vFile */
	return function transform(tree, vFile) {
		/** @type {CodeMeta[]} */
		const metas = [];
		/** @param {HastNode} node */
		const walk = (node) => {
			if (node && node.type === 'code') metas.push(parseMeta(node.meta));
			if (node && node.children) node.children.forEach(walk);
		};
		walk(tree);
		(vFile.data || (vFile.data = {})).codeMetas = metas;
	};
}

const escAttr = (/** @type {string} */ s) =>
	s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const brandSvg = (/** @type {string} */ path) =>
	`<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="${path}"/></svg>`;
const link = (/** @type {string} */ cls, /** @type {string} */ href, /** @type {string} */ label, /** @type {string} */ icon) =>
	`<a class="${cls}" href="${href}" target="_blank" rel="noopener" title="${escAttr(label)}" aria-label="${escAttr(label)}">${icon}</a>`;

const COPY_BUTTON =
	'<button type="button" class="code-copy" title="copy code" aria-label="copy code">' +
	lucideSvgHtml('copy', 'icon-copy') +
	lucideSvgHtml('check', 'icon-check') +
	'</button>';

/**
 * The right end of a code bar: for a notebook cell, links that run the notebook (a marimo
 * notebook in molab, its Jupyter version in Colab), then the copy button and the GitHub
 * source link; otherwise just the copy button.
 * @param {string} notebook path under notebooks/, e.g. variational-autoencoders/explore.py
 */
function barTools(notebook) {
	if (!notebook) return `<span class="code-tools">${COPY_BUTTON}</span>`;
	const base = notebook.split('/').pop() ?? notebook;
	let run = '';
	if (notebook.endsWith('.py')) {
		// both open the files from the repository's main branch on GitHub
		const jupyter = notebook.replace(/\.py$/, '_jupyter.ipynb');
		run =
			'<span class="code-run">' +
			link('code-molab', molabUrl(`notebooks/${notebook}`), `open ${base} in molab, marimo's hosted notebooks`, '<span class="icon-marimo" aria-hidden="true"></span>') +
			link('code-colab', colabUrl(`notebooks/${jupyter}`), `open ${jupyter.split('/').pop()}, its Jupyter version (fixed sliders), in Google Colab`, brandSvg(siGooglecolab.path)) +
			'</span><span class="code-sep" aria-hidden="true"></span>';
	}
	const github = link('code-gh', blobUrl(`notebooks/${notebook}`), `view ${base} on GitHub`, brandSvg(siGithub.path));
	return `<span class="code-tools">${run}${COPY_BUTTON}${github}</span>`;
}

// a raw node beginning with `<pre ... class="… language-xxx …">`
const PRE_LANG = /^\s*<pre[^>]*\bclass="[^"]*language-([\w.+-]+)/;

/** @param {HastNode} raw @param {string} lang @param {CodeMeta} meta @returns {HastNode} */
function plate(raw, lang, meta) {
	const clean = lang && lang !== 'undefined' ? lang : '';
	const ext = EXT[clean] ?? (clean || 'txt');
	const name = meta.file || `example.${ext}`;
	const bar = h('div', { className: ['code-bar', 'cmd'] }, [
		h('span', { className: ['code-title'] }, [
			h('span', { className: ['p'] }, ['$']),
			` vi ${name}`,
			h('span', { className: ['cur'] }, [])
		]),
		{ type: 'raw', value: barTools(meta.notebook) }
	]);
	return h('figure', { className: ['code'] }, [bar, h('div', { className: ['code-body'] }, [raw])]);
}

/** Rehype: wrap each highlighted <pre> raw node in a code plate, pairing filenames. */
export function rehypeCodeplate() {
	/** @param {HastNode} tree @param {{ data?: Record<string, unknown> }} vFile */
	return function transform(tree, vFile) {
		const metas = /** @type {CodeMeta[]} */ ((vFile && vFile.data && vFile.data.codeMetas) || []);
		let idx = 0;
		/** @param {HastNode} node */
		const visit = (node) => {
			if (!node.children) return;
			for (let i = 0; i < node.children.length; i++) {
				const child = node.children[i];
				if (child && child.type === 'raw' && typeof child.value === 'string') {
					const m = child.value.match(PRE_LANG);
					if (m) {
						node.children[i] = plate(child, m[1], metas[idx++] ?? { file: '', notebook: '' });
						continue;
					}
				}
				visit(child);
			}
		};
		visit(tree);
	};
}
