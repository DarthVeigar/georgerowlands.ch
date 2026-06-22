const SUN =
	'<svg class="i-sun" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M19.1 4.9l-1.4 1.4M4.9 19.1l1.4-1.4"/></svg>';
const MOON =
	'<svg class="i-moon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg>';

// Add the per-figure matte-flip button (the figure HTML comes from rehype, so the
// interactive control is attached client-side). Returns a cleanup.
export function enhanceFigures(root: HTMLElement): () => void {
	const stops: (() => void)[] = [];
	root.querySelectorAll<HTMLElement>('figure.fig').forEach((fig) => {
		if (fig.querySelector('.fig-flip')) return;
		const btn = document.createElement('button');
		btn.className = 'fig-flip';
		btn.setAttribute('aria-label', "flip this figure's background");
		btn.innerHTML = SUN + MOON;
		const toggle = () => fig.classList.toggle('flip');
		btn.addEventListener('click', toggle);
		fig.prepend(btn);
		stops.push(() => {
			btn.removeEventListener('click', toggle);
			btn.remove();
		});
	});
	return () => stops.forEach((stop) => stop());
}
