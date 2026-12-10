// A Svelte markup preprocessor for notebook embeds. A concept page writes:
//
//     ```notebook byte-pair-encoding/explore.ipynb
//     cells: corpus, bpe-implementation, bpe-example
//     ```
//
// and this expands it, at build time, into one block per referenced cell: a fenced
// ```python source block (which flows through the normal Prism + code-plate pipeline,
// see codeplate.js) followed by a <div class="nb-output"> rendering the cell's stored
// outputs (stdout, matplotlib PNGs, HTML tables, tracebacks).
//
// The `cells:` list accepts, comma/space separated: a cell TAG (metadata.tags), a 1-based
// cell index, an index range `N-M`, or a tag range `first..last`. Indices count every cell
// as shown in Jupyter; only code cells within a range are embedded. Ranges are inclusive.
// Prefer tags: they survive reordering, whereas indices do not. The notebook is the executed
// .ipynb under <repo>/notebooks/; its outputs are read straight from the JSON, so the site
// builds with no Python runtime. Mirrors callout-syntax.js: runs before mdsvex, only on
// .md/.svx, and leaves directives inside outer fenced blocks alone.
//
// A marimo notebook is referenced by its .py source (`variational-autoencoders/explore.py`).
// Its cells are read from the .ipynb that notebooks/run.py exports next to it (with outputs),
// and a cell's tag is its marimo cell name (the cell function's name). With `interactive`, a
// marimo cell becomes a marimo island: the stored output is pre-rendered, and the islands
// runtime (loaded by notebook-islands.ts) runs the cell live in the browser through Pyodide.
// All island cells of one notebook on a page form ONE reactive marimo app, so every cell is
// emitted once per page: `setup:` cells run invisibly (they are only in the app's payload),
// and a slider in one embed can drive a plot in another.

import { readFileSync } from 'node:fs';
import path from 'node:path';
import { siGithub } from 'simple-icons';
import { blobUrl, colabUrl, molabUrl } from '../config.js';

// GitHub mark, shown in each embedded cell's header linking to the source notebook.
const GH_ICON = `<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="${siGithub.path}"/></svg>`;

const FENCE_OPEN = /^([ \t]*)(`{3,}|~{3,})[ \t]*(.*)$/;
// A closing fence uses the opening fence's character and is at least as long (CommonMark),
// so a ```` block can show a ``` directive as an example without it being expanded.
const isClose = (/** @type {string} */ line, /** @type {string} */ fence) =>
	new RegExp(`^[ \\t]*${fence[0] === '~' ? '~' : '`'}{${fence.length},}[ \\t]*$`).test(line);

const ANSI = /\x1b\[[0-9;]*m/g;
const asText = (/** @type {unknown} */ v) => (Array.isArray(v) ? v.join('') : String(v ?? ''));

// Escape for raw HTML that Svelte will also parse: &,<,> as usual, plus { } (Svelte reads
// them as expressions) via named entities. Newlines are kept: Svelte preserves real
// newlines inside <pre> (entities like &#10; get collapsed instead).
const esc = (/** @type {string} */ s) =>
	s
		.replace(ANSI, '')
		.replace(/&/g, '&amp;')
		.replace(/</g, '&lt;')
		.replace(/>/g, '&gt;')
		.replace(/\{/g, '&lbrace;')
		.replace(/\}/g, '&rbrace;');

// Content for a <pre>: keep real newlines (so the block renders multi-line), but turn any
// blank line into a zero-width entity. A genuinely blank line would otherwise terminate the
// surrounding markdown HTML block early. One trailing newline is dropped to avoid a dangling
// blank line at the end.
const preText = (/** @type {string} */ s) =>
	esc(s.replace(/\n$/, ''))
		.split('\n')
		.map((line) => (/^\s*$/.test(line) ? '&#8203;' : line))
		.join('\n');

// Attribute values: no newlines, and escape quotes.
const escAttr = (/** @type {string} */ s) => esc(s).replace(/\r?\n/g, ' ').replace(/"/g, '&quot;');

/** Resolve a directive path against <repo>/notebooks/, from the .md's filename. */
function resolveNotebook(/** @type {string | undefined} */ filename, /** @type {string} */ rel) {
	const norm = (filename ?? '').replace(/\\/g, '/');
	const vaultIdx = norm.indexOf('/vault/');
	const repoRoot =
		vaultIdx >= 0 ? norm.slice(0, vaultIdx) : path.resolve(process.cwd(), '..').replace(/\\/g, '/');
	return path.join(repoRoot, 'notebooks', rel);
}

/** Decode the HTML entities marimo writes into attribute values. */
const unescHtml = (/** @type {string} */ s) =>
	s
		.replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
		.replace(/&#x([\da-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
		.replace(/&quot;/g, '"')
		.replace(/&lt;/g, '<')
		.replace(/&gt;/g, '>')
		.replace(/&amp;/g, '&');

/**
 * A plot inside a mixed marimo output (e.g. mo.vstack([slider, figure])) is stored as a
 * <marimo-mime-renderer>, which only draws once marimo's JavaScript runs. Swap each image
 * bundle for a plain <img>, so the stored output shows without it (a live run replaces it).
 */
function staticMimeBundles(/** @type {string} */ html) {
	return html.replace(
		/<marimo-mime-renderer data-mime='([^']*)' data-data='([^']*)'><\/marimo-mime-renderer>/g,
		(all, mime, data) => {
			try {
				if (JSON.parse(unescHtml(mime)) !== 'application/vnd.marimo+mimebundle') return all;
				const bundle = JSON.parse(JSON.parse(unescHtml(data)));
				const png = bundle['image/png'];
				if (typeof png !== 'string' || !png.startsWith('data:image/png;base64,')) return all;
				// shown at the width marimo meant (as its own renderer does), capped by the column
				const width = Number(bundle.__metadata__?.['image/png']?.width);
				const style = width > 0 ? ` style="width: ${Math.round(width)}px"` : '';
				return `<img class="nb-mimg" alt="notebook output" src="${png}"${style} />`;
			} catch {
				return all;
			}
		}
	);
}

/** Render one cell's stored outputs into a single-line raw-HTML string (no blank lines). */
function renderOutputs(/** @type {any} */ cell) {
	/** @type {string[]} */
	const parts = [];
	for (const out of cell.outputs ?? []) {
		const type = out.output_type;
		if (type === 'stream') {
			const cls = out.name === 'stderr' ? 'nb-stream nb-stderr' : 'nb-stream';
			parts.push(`<pre class="${cls}">${preText(asText(out.text))}</pre>`);
		} else if (type === 'error') {
			parts.push(`<pre class="nb-error">${preText((out.traceback ?? []).join('\n'))}</pre>`);
		} else if (type === 'execute_result' || type === 'display_data') {
			const data = out.data ?? {};
			if (data['image/png']) {
				const b64 = asText(data['image/png']).replace(/\s+/g, '');
				const alt = escAttr(asText(data['text/plain']) || 'notebook output');
				// a retina figure records the width it is meant to be shown at (marimo always does,
				// Jupyter with the retina backend); otherwise .nb-img's default cap applies
				const width = Number(out.metadata?.['image/png']?.width);
				const style = width > 0 ? ` style="max-width: ${Math.round(width)}px"` : '';
				parts.push(`<img class="nb-img" alt="${alt}" src="data:image/png;base64,${b64}"${style} />`);
			} else if (data['text/html']) {
				// real HTML (e.g. a pandas table). Drop any notebook-supplied <style> (pandas
				// ships a scoped block; we theme tables ourselves and its CSS braces would
				// otherwise be mangled), then keep tags and only neutralise braces/newlines.
				const html = staticMimeBundles(asText(data['text/html']))
					.replace(/<style[\s\S]*?<\/style>/gi, '')
					.replace(/\{/g, '&lbrace;')
					.replace(/\}/g, '&rbrace;')
					.replace(/\r?\n/g, '');
				parts.push(`<div class="nb-html">${html}</div>`);
			} else if (data['text/plain']) {
				parts.push(`<pre class="nb-result">${preText(asText(data['text/plain']))}</pre>`);
			}
		}
	}
	return parts.join('');
}

/** True for a marimo notebook reference (its .py source); its cells live in the sibling .ipynb. */
const isMarimo = (/** @type {string} */ rel) => rel.endsWith('.py');

/** The marimo cell name of an exported cell (marimo writes it to metadata.marimo.name). */
const marimoName = (/** @type {any} */ cell) => cell?.metadata?.marimo?.name;

/** All tags a cell answers to: its Jupyter tags, plus its marimo cell name. */
const cellTags = (/** @type {any} */ cell) => [
	...(cell?.metadata?.tags ?? []),
	...(marimoName(cell) && marimoName(cell) !== '_' ? [marimoName(cell)] : [])
];

/** The island app id of a notebook: one reactive marimo app per notebook per page. */
const appIdOf = (/** @type {string} */ rel) => rel.replace(/\.py$/, '').replace(/[^\w-]+/g, '-');

/**
 * The marimo code editor an island shows once live, so the reader can edit the cell; the copy
 * and re-run buttons live on the output, so the editor's own copy button is off. Its id only
 * has to be unique.
 * @param {string} source @param {string} id
 */
const islandEditor = (source, id) =>
	`<marimo-ui-element object-id="${id}" random-id="${id}"><marimo-code-editor data-initial-value="${escAttr(JSON.stringify(source))}" data-label="null" data-language="&quot;python&quot;" data-placeholder="&quot;&quot;" data-disabled="false" data-show-copy-button="false" data-debounce="false"></marimo-code-editor></marimo-ui-element>`;

/**
 * Per-page island state: for each marimo notebook, the cells of its app in notebook order.
 * @typedef {{ rel: string, version: string, cells: Map<number, { cell: any, visible: boolean }> }} IslandApp
 * @typedef {Map<string, IslandApp>} IslandApps
 */

/** One hidden element per island app carrying its payload (base64 JSON), placed at page end. */
function islandPayloads(/** @type {IslandApps} */ apps) {
	/** @type {string[]} */
	const out = [];
	for (const [appId, app] of apps) {
		const cells = [...app.cells.entries()]
			.sort(([a], [b]) => a - b)
			.map(([, { cell, visible }]) => ({
				cellId: marimoName(cell),
				code: asText(cell.source),
				// a visible cell's stored output is already in its island element on the page;
				// notebook-islands.ts copies it in here, so it is not shipped twice
				outputHtml: '',
				outputMimetype: 'text/html',
				reactive: true,
				displayCode: false,
				displayOutput: visible
			}));
		const payload = { schemaVersion: 1, appId, cells };
		const b64 = Buffer.from(JSON.stringify(payload), 'utf-8').toString('base64');
		out.push(`<div class="nb-islands-payload" hidden data-app-id="${appId}" data-marimo-version="${escAttr(app.version)}" data-payload="${b64}"></div>`, '');
	}
	return out;
}

/** A non-fatal, visible placeholder when a notebook/tag can't be resolved. */
function missing(/** @type {string} */ msg) {
	return [`<div class="nb-cell nb-missing">notebook embed: ${esc(msg)}</div>`, ''];
}

/** Expand one `notebook` directive into markdown + raw HTML lines. */
function expand(
	/** @type {string} */ rel,
	/** @type {string[]} */ body,
	/** @type {string | undefined} */ filename,
	/** @type {IslandApps} */ apps
) {
	const joined = body.join('\n');
	const m = joined.match(/cells\s*:\s*(.+)/);
	if (!m) return missing(`${rel}: missing "cells:" line`);
	const tokens = m[1].split(/[\s,]+/).filter(Boolean);
	if (!tokens.length) return missing(`${rel}: no cells listed`);
	// an `interactive` line opts the cell into a live, in-page kernel (thebe-lite) mounted
	// client-side by notebook-interactive.ts; the widget can't render statically.
	const interactive = /(^|\n)[ \t]*interactive[ \t]*(:.*)?$/m.test(joined);
	// Interactive cells may reuse earlier notebook cells without copying their source. The
	// setup cells execute invisibly in the same browser kernel before the visible widget cell.
	const setupMatch = joined.match(/(?:^|\n)[ \t]*setup\s*:\s*(.+)/);
	const setupTokens = setupMatch ? setupMatch[1].split(/[\s,]+/).filter(Boolean) : [];

	// a marimo notebook's cells (and stored outputs) come from the .ipynb exported next to it
	const marimo = isMarimo(rel);
	const file = resolveNotebook(filename, marimo ? rel.replace(/\.py$/, '.ipynb') : rel);
	/** @type {any} */
	let nb;
	try {
		nb = JSON.parse(readFileSync(file, 'utf-8'));
	} catch {
		return missing(`${rel}: notebook not found (run notebooks/run.py to execute it)`);
	}
	const cells = /** @type {any[]} */ (nb.cells ?? []);
	const isCode = (/** @type {any} */ c) => c && c.cell_type === 'code';
	const firstTag = (/** @type {any} */ c) => cellTags(c)[0];
	/** @param {string} t @returns {number} 0-based position of the code cell tagged `t`, or -1 */
	const posOfTag = (t) => cells.findIndex((c) => isCode(c) && cellTags(c).includes(t));
	const base = rel.split('/').pop() ?? rel;
	// links in each embedded cell's header: the source notebook on GitHub, and for a marimo
	// notebook two places to run all of it: molab (marimo's hosted notebooks) opens the .py,
	// Colab opens the Jupyter version run.py writes beside it (no sliders: fixed figures)
	const outLink = (/** @type {string} */ href, /** @type {string} */ label, /** @type {string} */ title) =>
		`<a class="nb-open" href="${href}" target="_blank" rel="noopener" title="${escAttr(title)}">${label}</a>`;
	const jupyterRel = rel.replace(/\.py$/, '.jupyter.ipynb');
	const runLinks = marimo
		? outLink(molabUrl(`notebooks/${rel}`), 'molab', `run ${base} in molab, marimo's hosted notebooks`) +
			outLink(colabUrl(`notebooks/${jupyterRel}`), 'colab', `run ${jupyterRel.split('/').pop()}, its Jupyter version, in Google Colab`)
		: '';
	const ghLink = `<span class="nb-links">${runLinks}<a class="nb-gh" href="${blobUrl(`notebooks/${rel}`)}" target="_blank" rel="noopener" title="view ${escAttr(base)} on GitHub" aria-label="view ${escAttr(base)} on GitHub">${GH_ICON}</a></span>`;

	// interactive marimo cells become islands of this notebook's page-wide app
	const islands = interactive && marimo;
	const appId = appIdOf(rel);
	/** @type {IslandApp | undefined} */
	let app;
	if (islands) {
		// the islands runtime must match the marimo version that exported the notebook
		const version = String(nb.metadata?.marimo?.marimo_version ?? '');
		app = apps.get(appId) ?? { rel, version, cells: new Map() };
		apps.set(appId, app);
	}

	/** @type {string[]} */
	const out = [];
	const setupSources = [];
	for (const tag of setupTokens) {
		const p = posOfTag(tag);
		if (p < 0) out.push(...missing(`${rel}: no setup cell tagged "${tag}"`));
		else if (app) {
			if (!app.cells.has(p)) app.cells.set(p, { cell: cells[p], visible: false });
		} else setupSources.push(asText(cells[p].source));
	}
	const setupSource = setupSources.join('\n\n');
	/** Emit one resolved code cell (code plate, plus static output or a live slot). */
	const render = (/** @type {any} */ cell, /** @type {string} */ label) => {
		const source = asText(cell.source);
		// a fence long enough to survive any backtick run inside the source
		const longest = Math.max(0, ...[...source.matchAll(/`+/g)].map((x) => x[0].length));
		const fence = '`'.repeat(Math.max(3, longest + 1));
		const plate = [`${fence}python title="${base}:${label}"`, source, fence, ''];
		if (app) {
			// a marimo island: the stored output is shown until the islands runtime has run the
			// cell in the browser; from then on it is live (and the code is editable)
			const name = marimoName(cell);
			const pos = cells.indexOf(cell);
			if (app.cells.get(pos)?.visible) {
				out.push(...missing(`${rel}: cell "${name}" is already shown live on this page`));
				return;
			}
			app.cells.set(pos, { cell, visible: true });
			const island =
				`<marimo-island data-app-id="${appId}" data-cell-id="${escAttr(name)}">` +
				`<marimo-cell-output>${renderOutputs(cell)}</marimo-cell-output>` +
				islandEditor(source, `${appId}-${name}-editor`) +
				`</marimo-island>`;
			out.push(`<div class="nb-cell nb-island-cell" data-nb-app="${appId}">${ghLink}`, '', ...plate);
			out.push(`<div class="nb-output nb-island-out"><div class="nb-out-bar">out<span class="nb-island-state"></span></div>${island}</div>`, '');
			out.push('</div>', '');
		} else if (interactive) {
			// runs live client-side (notebook-interactive.ts) from this base64 source; a live
			// ipywidget has no static output, so just mount a slot for it. Optional setup cells
			// are executed first in the same kernel but remain hidden.
			const b64 = Buffer.from(source, 'utf-8').toString('base64');
			const setupAttr = setupSource
				? ` data-nb-setup="${Buffer.from(setupSource, 'utf-8').toString('base64')}"`
				: '';
			out.push(`<div class="nb-cell nb-interactive" data-nb-src="${b64}"${setupAttr}>${ghLink}`, '', ...plate, '<div class="nb-live"></div>', '', '</div>', '');
		} else {
			const outputs = renderOutputs(cell);
			out.push(`<div class="nb-cell">${ghLink}`, '', ...plate);
			if (outputs) out.push(`<div class="nb-output"><div class="nb-out-bar">out</div>${outputs}</div>`, '');
			out.push('</div>', '');
		}
	};
	/** Render every code cell in the inclusive 0-based position span [lo, hi]. */
	const renderSpan = (/** @type {number} */ lo, /** @type {number} */ hi, /** @type {string} */ token) => {
		let any = false;
		for (let p = lo; p <= hi; p++) {
			if (isCode(cells[p])) {
				render(cells[p], firstTag(cells[p]) ?? `#${p + 1}`);
				any = true;
			}
		}
		if (!any) out.push(...missing(`${rel}: no code cell at ${token}`));
	};

	for (const token of tokens) {
		const idx = token.match(/^(\d+)(?:-(\d+))?$/); // "N" or "N-M", 1-based over all cells
		if (idx) {
			let lo = Number(idx[1]);
			let hi = idx[2] ? Number(idx[2]) : lo;
			if (lo > hi) [lo, hi] = [hi, lo];
			if (lo < 1 || hi > cells.length) out.push(...missing(`${rel}: cell ${token} out of range (1-${cells.length})`));
			else renderSpan(lo - 1, hi - 1, token);
		} else if (token.includes('..')) {
			const [a, b] = token.split('..').map((s) => s.trim());
			const pa = posOfTag(a);
			const pb = posOfTag(b);
			if (pa < 0) out.push(...missing(`${rel}: no cell tagged "${a}"`));
			else if (pb < 0) out.push(...missing(`${rel}: no cell tagged "${b}"`));
			else renderSpan(Math.min(pa, pb), Math.max(pa, pb), token);
		} else {
			const p = posOfTag(token);
			if (p < 0) out.push(...missing(`${rel}: no cell tagged "${token}"`));
			else render(cells[p], token);
		}
	}
	return out;
}

export function notebookEmbed() {
	return {
		name: 'notebook-embed',
		/** @param {{ content: string, filename?: string }} arg */
		markup({ content, filename }) {
			if (filename && !/\.(md|svx)$/.test(filename)) return;
			if (!content.includes('```notebook') && !content.includes('~~~notebook')) return;

			const lines = content.split(/\r?\n/);
			/** @type {string[]} */
			const result = [];
			let inFrontmatter = false;
			/** @type {IslandApps} */
			const apps = new Map();

			for (let i = 0; i < lines.length; i++) {
				const line = lines[i];

				if (i === 0 && line.trim() === '---') {
					inFrontmatter = true;
					result.push(line);
					continue;
				}
				if (inFrontmatter) {
					result.push(line);
					if (line.trim() === '---') inFrontmatter = false;
					continue;
				}

				const open = line.match(FENCE_OPEN);
				if (!open) {
					result.push(line);
					continue;
				}
				const fence = open[2];
				const info = open[3].trim();

				if (/^notebook(\s|$)/.test(info)) {
					const rel = info.replace(/^notebook\s*/, '').trim();
					/** @type {string[]} */
					const body = [];
					let j = i + 1;
					while (j < lines.length && !isClose(lines[j], fence)) body.push(lines[j++]);
					result.push(...(rel ? expand(rel, body, filename, apps) : missing('directive has no path')));
					i = j; // skip the directive block (and its closing fence)
				} else {
					// ordinary fenced block: pass through verbatim to its closing fence
					result.push(line);
					let j = i + 1;
					for (; j < lines.length; j++) {
						result.push(lines[j]);
						if (isClose(lines[j], fence)) break;
					}
					i = j;
				}
			}

			// each island app's payload (all its cells, visible and setup) goes at the end
			if (apps.size) result.push('', ...islandPayloads(apps));
			return { code: result.join('\n') };
		}
	};
}
