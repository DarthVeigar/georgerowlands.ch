// Progressive enhancement for interactive notebook cells (`.nb-cell.nb-interactive`).
// Clicking "make interactive" lazily loads thebe + thebe-lite (a JupyterLite/Pyodide kernel)
// and runs the cell IN THE PAGE, so the real ipywidget renders into our own DOM (themeable),
// not an iframe. Mirrors enhanceFigures: scan the article, attach controls, return a cleanup.
// Nothing loads until the reader opts in.

interface ThebeNotebook {
	executeAll(stopOnError?: boolean): Promise<unknown>;
}
interface ThebeGlobal {
	bootstrap(opts: Record<string, unknown>): Promise<{ notebook: ThebeNotebook }>;
}

// thebe-lite MUST be side-loaded before thebe; both are self-hosted under /thebe/ (the docs
// note thebe-lite cannot be served from a CDN). Loaded once per page, only on first opt-in.
let thebePromise: Promise<ThebeGlobal> | null = null;
let bootstrapPromise: Promise<{ notebook: ThebeNotebook }> | null = null;

// thebe loads a heavy JupyterLab/Pyodide runtime that does not survive SvelteKit's client-side
// navigation cleanly (stale TOC, dead kernel on re-activation). Once activated, the layout
// forces a full reload on cross-page navigation so every other page stays pristine.
let activated = false;
export const thebeWasActivated = () => activated;

function loadScript(src: string): Promise<void> {
	return new Promise((resolve, reject) => {
		const s = document.createElement('script');
		s.src = src;
		s.async = false; // preserve execution order (thebe-lite before thebe)
		s.onload = () => resolve();
		s.onerror = () => reject(new Error(`failed to load ${src}`));
		document.head.appendChild(s);
	});
}

async function loadThebe(): Promise<ThebeGlobal> {
	if (!thebePromise) {
		thebePromise = (async () => {
			await loadScript('/thebe/thebe-lite.min.js');
			await loadScript('/thebe/index.js');
			const thebe = (window as unknown as { thebe?: ThebeGlobal; thebelab?: ThebeGlobal }).thebe;
			if (!thebe?.bootstrap) throw new Error('thebe did not initialise');
			return thebe;
		})();
	}
	return thebePromise;
}

// One kernel per page: bootstrap connects the in-browser kernel and renders every
// [data-executable] cell currently in the DOM.
function bootstrapOnce(thebe: ThebeGlobal) {
	if (!bootstrapPromise) {
		bootstrapPromise = thebe.bootstrap({
			useBinder: false,
			useJupyterLite: true,
			requestKernel: true,
			// no thebe chrome: we drive execution ourselves and show only the widget output
			mountActivateWidget: false,
			mountStatusWidget: false,
			mountRunButton: false,
			mountRunAllButton: false,
			mountRestartButton: false,
			mountRestartAllButton: false,
			kernelOptions: { kernelName: 'python' },
			selector: '[data-executable]'
		});
	}
	return bootstrapPromise;
}

function decodeBase64Utf8(b64: string): string {
	const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
	return new TextDecoder().decode(bytes);
}

// Wrap each executable cell so CSS can fully hide its thebe chrome: the setup cell is hidden
// entirely; the widget cell keeps only its output (the editor is hidden, the source is in the
// code plate above). thebe renders the <pre> in place, inside this wrapper.
function executableCell(source: string, wrapperClass: string): HTMLDivElement {
	const wrap = document.createElement('div');
	wrap.className = wrapperClass;
	const pre = document.createElement('pre');
	pre.className = 'thebe-src';
	pre.setAttribute('data-executable', 'true');
	pre.setAttribute('data-language', 'python');
	pre.textContent = source;
	wrap.appendChild(pre);
	return wrap;
}

export function enhanceNotebooks(root: HTMLElement): () => void {
	const stops: (() => void)[] = [];

	root.querySelectorAll<HTMLElement>('.nb-cell.nb-interactive').forEach((cell) => {
		const mount = cell.querySelector<HTMLElement>('.nb-live');
		if (!mount || mount.dataset.enhanced) return;
		mount.dataset.enhanced = '1';

		const btn = document.createElement('button');
		btn.type = 'button';
		btn.className = 'nb-run';
		btn.textContent = '▶ make interactive';
		const status = document.createElement('span');
		status.className = 'nb-run-status';
		mount.append(btn, status);

		const onClick = async () => {
			btn.disabled = true;
			activated = true; // thebe globals are about to load; pin full reloads on cross-page nav
			status.textContent = ' starting Python in your browser (one-time ~20s download)…';
			try {
				// Pyodide has no anywidget/ipywidgets preinstalled (unlike the notebook env), so
				// install them at runtime first; the authored cell stays clean for standalone use.
				mount.appendChild(
					executableCell('%pip install -q anywidget ipywidgets', 'nb-setup')
				);
				const setup = decodeBase64Utf8(cell.dataset.nbSetup ?? '');
				const source = decodeBase64Utf8(cell.dataset.nbSrc ?? '');
				// Run prerequisites and the invocation as one cell so setup failures surface
				// directly instead of appearing later as an undefined widget class.
				const liveSource = setup.trim() ? `${setup}\n\n${source}` : source;
				mount.appendChild(executableCell(liveSource, 'nb-widget'));

				const thebe = await loadThebe();
				const { notebook } = await bootstrapOnce(thebe);
				status.textContent = ' running…';
				await notebook.executeAll();
				status.textContent = '';
				btn.remove();
				cell.classList.add('nb-live-active');
			} catch (err) {
				status.textContent =
					' could not start: ' + (err instanceof Error ? err.message : String(err));
				btn.disabled = false;
			}
		};
		btn.addEventListener('click', onClick);
		stops.push(() => btn.removeEventListener('click', onClick));
	});

	return () => stops.forEach((stop) => stop());
}
