/**
 * The copy button in every code plate's bar (codeplate.js). It copies the plate's code; in a
 * live marimo island it copies what the island's editor holds, which the reader may have
 * changed. One listener on the note handles every button.
 */
export function enhanceCodeCopy(root: HTMLElement): () => void {
	const timers = new Map<HTMLButtonElement, number>();
	const onClick = async (event: MouseEvent) => {
		const button = (event.target as Element | null)?.closest<HTMLButtonElement>('.code-copy');
		if (!button || !root.contains(button)) return;
		const text = codeOf(button);
		if (text === null) return;
		const copied = await copyText(text);
		button.classList.toggle('copied', copied);
		button.title = copied ? 'copied' : 'could not copy';
		window.clearTimeout(timers.get(button));
		timers.set(
			button,
			window.setTimeout(() => {
				button.classList.remove('copied');
				button.title = 'copy code';
			}, 1500)
		);
	};
	root.addEventListener('click', onClick);
	return () => {
		root.removeEventListener('click', onClick);
		timers.forEach((timer) => window.clearTimeout(timer));
	};
}

function codeOf(button: Element): string | null {
	// a live island's editor is CodeMirror inside marimo's code editor element
	const editor = button
		.closest('.nb-island-cell')
		?.querySelector('marimo-code-editor')
		?.shadowRoot?.querySelector('.cm-content');
	const lines = editor ? [...editor.querySelectorAll('.cm-line')] : [];
	if (lines.length) return lines.map((line) => line.textContent ?? '').join('\n');
	const code = button.closest('figure.code')?.querySelector('pre')?.textContent;
	return code == null ? null : code.replace(/\n$/, '');
}

async function copyText(text: string): Promise<boolean> {
	try {
		await navigator.clipboard.writeText(text);
		return true;
	} catch {
		// no clipboard API (a page served over plain http): copy through a selection
		const area = document.createElement('textarea');
		area.value = text;
		area.style.position = 'fixed';
		area.style.opacity = '0';
		document.body.append(area);
		area.select();
		const copied = document.execCommand('copy');
		area.remove();
		return copied;
	}
}
