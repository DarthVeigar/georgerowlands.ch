import { mount, unmount } from 'svelte';
import Moon from '@lucide/svelte/icons/moon';
import Sun from '@lucide/svelte/icons/sun';

// Add the per-figure matte-flip button (the figure HTML comes from rehype, so the
// interactive control is attached client-side). Returns a cleanup.
export function enhanceFigures(root: HTMLElement): () => void {
	const stops: (() => void)[] = [];
	root.querySelectorAll<HTMLElement>('figure.fig').forEach((fig) => {
		if (fig.querySelector('.fig-flip')) return;
		const btn = document.createElement('button');
		btn.className = 'fig-flip';
		btn.setAttribute('aria-label', "flip this figure's background");
		const sun = mount(Sun, { target: btn, props: { class: 'i-sun', size: 13, strokeWidth: 2 } });
		const moon = mount(Moon, { target: btn, props: { class: 'i-moon', size: 13, strokeWidth: 2 } });
		const toggle = () => fig.classList.toggle('flip');
		btn.addEventListener('click', toggle);
		fig.prepend(btn);
		stops.push(() => {
			btn.removeEventListener('click', toggle);
			unmount(sun);
			unmount(moon);
			btn.remove();
		});
	});
	return () => stops.forEach((stop) => stop());
}