// Markdown files compile to Svelte components through mdsvex (see svelte.config.js).
declare module '*.md' {
	import type { Component } from 'svelte';
	const component: Component;
	export default component;
	export const metadata: Record<string, unknown> | undefined;
}
