// Click any figure image to open a larger view in a lightbox overlay. The figure markup is
// emitted by rehype, so this is wired up client-side (like the matte-flip button). One shared
// overlay serves every figure in the note. Returns a cleanup that removes the listeners and the
// overlay. Works for any <img> — PNG, SVG, etc.
export function enhanceLightbox(root: HTMLElement): () => void {
	const images = [...root.querySelectorAll<HTMLImageElement>('figure.fig .fig-img img')];
	if (images.length === 0) return () => {};

	const overlay = document.createElement('div');
	overlay.className = 'fig-lightbox';
	overlay.setAttribute('role', 'dialog');
	overlay.setAttribute('aria-modal', 'true');
	overlay.setAttribute('aria-label', 'enlarged figure');
	const big = document.createElement('img');
	big.className = 'fig-lightbox-img';
	big.alt = '';
	overlay.appendChild(big);
	document.body.appendChild(overlay);

	const close = () => {
		if (!overlay.classList.contains('open')) return;
		overlay.classList.remove('open');
		big.removeAttribute('src');
		document.documentElement.style.removeProperty('overflow');
	};
	const open = (img: HTMLImageElement) => {
		big.src = img.currentSrc || img.src;
		big.alt = img.alt;
		overlay.classList.add('open');
		document.documentElement.style.overflow = 'hidden'; // freeze the page behind the modal
	};

	const onKey = (e: KeyboardEvent) => {
		if (e.key === 'Escape') close();
	};
	// A click anywhere on the overlay (backdrop or the enlarged image) dismisses it.
	overlay.addEventListener('click', close);
	document.addEventListener('keydown', onKey);

	const detachers = images.map((img) => {
		const onClick = () => open(img);
		img.addEventListener('click', onClick);
		return () => img.removeEventListener('click', onClick);
	});

	return () => {
		detachers.forEach((off) => off());
		overlay.removeEventListener('click', close);
		document.removeEventListener('keydown', onKey);
		close();
		overlay.remove();
	};
}
