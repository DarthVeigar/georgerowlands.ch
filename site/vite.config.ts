import { readFileSync } from 'node:fs';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig, type Plugin } from 'vite';

const HIDDEN = /^---\n[\s\S]*?^hidden:\s*true\s*$[\s\S]*?^---/m;
// What a hidden note is replaced with. It keeps the flag, so $lib/vault and $lib/graph still
// recognise it and leave it out, but none of the note's text reaches the bundle.
const STUB = '---\nhidden: true\n---\n';

/// Notes marked `hidden: true` are not published. Leaving them out of pages, the sidebar and
/// the graph is not enough, because the notes are also imported as raw text for the graph,
/// the table of contents and titles, and the bundler would ship that text to the browser.
/// This plugin swaps a hidden note for a stub before anything else reads it.
function hiddenNotes(): Plugin {
	return {
		name: 'hidden-notes',
		enforce: 'pre',
		load(id) {
			const [file, query] = id.split('?');
			if (!file.endsWith('.md') || !file.includes('/vault/')) return null;
			let source: string;
			try {
				source = readFileSync(file, 'utf8');
			} catch {
				return null;
			}
			if (!HIDDEN.test(source)) return null;
			return query?.split('&').includes('raw') ? `export default ${JSON.stringify(STUB)};` : STUB;
		}
	};
}

export default defineConfig({
	plugins: [hiddenNotes(), sveltekit()],
	// notes live in ../vault, outside the app root
	server: { fs: { allow: ['..'] } }
});
