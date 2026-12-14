// Live marimo cells ("islands", emitted by notebook-embed.js for `interactive` cells of a
// marimo notebook). Each island shows its stored output first; this loads the marimo islands
// runtime as soon as a page has islands, which starts Python (Pyodide) in a web worker in the
// background and then runs the cells, making their outputs live and their code editable.
//
// The page carries one hidden payload element per notebook (all its cells, including invisible
// setup cells); the runtime reads it from a <script type="application/vnd.marimo.islands+json">,
// which we create here (Svelte can't hold a raw <script> in markup).
//
// The runtime is an ES module from the jsDelivr CDN, pinned to the marimo version that exported
// the notebook. It initialises itself when first imported; on later client-side navigations we
// call its `initialize()` again, and `stopApp()` when a page with islands goes away, so the
// SvelteKit router never needs a full reload (unlike thebe).

interface IslandsRuntime {
	initialize(): Promise<void>;
	stopApp(appId: string): Promise<void>;
}

const PAYLOAD_TYPE = 'application/vnd.marimo.islands+json';
const cdn = (version: string) => `https://cdn.jsdelivr.net/npm/@marimo-team/islands@${version}/dist`;

let runtime: Promise<IslandsRuntime> | null = null;

function decodeBase64Utf8(b64: string): string {
	const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
	return new TextDecoder().decode(bytes);
}

function ensureStylesheet(version: string) {
	if (document.querySelector('link[data-marimo-islands]')) return;
	const link = document.createElement('link');
	link.rel = 'stylesheet';
	link.href = `${cdn(version)}/style.css`;
	link.crossOrigin = 'anonymous';
	link.dataset.marimoIslands = version;
	document.head.appendChild(link);
}

export function enhanceIslands(root: HTMLElement): () => void {
	const holders = [...root.querySelectorAll<HTMLElement>('.nb-islands-payload')];
	if (!holders.length) return () => {};

	const appIds: string[] = [];
	const scripts: HTMLScriptElement[] = [];
	for (const holder of holders) {
		const appId = holder.dataset.appId ?? '';
		const payload = JSON.parse(decodeBase64Utf8(holder.dataset.payload ?? '{}'));
		// a visible cell's stored output ships once, inside its island; the runtime wants it in
		// the payload too (it re-materialises the island from there)
		for (const cell of payload.cells ?? []) {
			if (!cell.displayOutput) continue;
			const island = root.querySelector(
				`marimo-island[data-app-id="${CSS.escape(appId)}"][data-cell-id="${CSS.escape(cell.cellId)}"]`
			);
			cell.outputHtml = island?.querySelector('marimo-cell-output')?.innerHTML ?? '';
		}
		const script = document.createElement('script');
		script.type = PAYLOAD_TYPE;
		script.textContent = JSON.stringify(payload);
		holder.after(script);
		scripts.push(script);
		appIds.push(appId);
	}
	const cells = root.querySelectorAll<HTMLElement>('.nb-island-cell');

	// every notebook on a site build is exported by the same marimo, so the first version wins
	const version = holders[0].dataset.marimoVersion || '0.26.1';
	ensureStylesheet(version);

	let stopped = false;
	if (!runtime) {
		// first import: the module initialises every island already in the DOM by itself
		runtime = import(/* @vite-ignore */ `${cdn(version)}/main.js`) as Promise<IslandsRuntime>;
	} else {
		runtime
			.then((r) => {
				if (!stopped) return r.initialize();
			})
			.catch(() => {});
	}
	runtime.catch((err) => {
		console.error('marimo islands failed to load', err);
		runtime = null;
		cells.forEach((cell) => cell.classList.add('nb-island-failed'));
	});

	// Whether a cell is live is visible in the DOM: the runtime gives a connected island a
	// data-status (idle / queued / running), and app.css switches the cell over with :has().

	return () => {
		stopped = true;
		scripts.forEach((s) => s.remove());
		runtime?.then((r) => Promise.all(appIds.map((id) => r.stopApp(id).catch(() => {})))).catch(() => {});
	};
}
