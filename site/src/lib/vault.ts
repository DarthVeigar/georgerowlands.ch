import type { Component } from 'svelte';
import { headingSlug } from './markdown/slug.js';

type Note = { default: Component; metadata?: Record<string, unknown> };
type NoteLoader = () => Promise<Note>;

// import.meta.glob needs a string literal (Vite analyses it statically), so the pattern is repeated.
const components = import.meta.glob('../../../vault/{concepts,papers}/**/*.md') as Record<
	string,
	NoteLoader
>;
const rawFiles = import.meta.glob('../../../vault/{concepts,papers}/**/*.md', {
	query: '?raw',
	import: 'default',
	eager: true
}) as Record<string, string>;

const slugOf = (path: string) => path.split('/').pop()!.replace(/\.md$/, '');
const dirOf = (path: string) => path.replace(/^.*\/vault\//, '').replace(/\/[^/]+$/, '');
const titleOf = (md: string, fallback: string) =>
	(md.match(/^title:\s*(.+)$/m)?.[1] ?? fallback).trim();

export const vaultPages = new Map<string, NoteLoader>(
	Object.entries(components).map(([path, load]) => [slugOf(path), load])
);
export const vaultSlugs = [...vaultPages.keys()];

// ---- table of contents (h2/h3 of each note), matching the rehype heading ids ----
export type Heading = { depth: number; text: string; id: string };

function extractHeadings(md: string): Heading[] {
	const body = md.replace(/^---[\s\S]*?\n---/, '');
	const headings: Heading[] = [];
	let inCode = false;
	for (const line of body.split('\n')) {
		if (line.startsWith('```')) {
			inCode = !inCode;
			continue;
		}
		if (inCode) continue;
		const match = /^(#{2,3})\s+(.+?)\s*$/.exec(line);
		if (!match) continue;
		// `text` is a plain-text fallback (inline math dropped); the TOC replaces it with the
		// heading's own rendered HTML on the client. `id` matches the rehype-assigned anchor.
		const text = match[2].replace(/\$[^$]*\$/g, '').replace(/[*_`]/g, '').replace(/\s+/g, ' ').trim();
		headings.push({ depth: match[1].length, text, id: headingSlug(match[2]) });
	}
	return headings;
}

export const headingsBySlug = new Map<string, Heading[]>(
	Object.entries(rawFiles).map(([path, md]) => [slugOf(path), extractHeadings(md)])
);

// ---- file tree for the `$ ls -R` sidebar ----
export type TreeDir = { name: string; dirs: TreeDir[]; notes: { slug: string; title: string }[] };

function buildTree(): TreeDir {
	const root: TreeDir = { name: '', dirs: [], notes: [] };
	for (const [path, md] of Object.entries(rawFiles)) {
		let node = root;
		for (const segment of dirOf(path).split('/')) {
			let child = node.dirs.find((d) => d.name === segment);
			if (!child) {
				child = { name: segment, dirs: [], notes: [] };
				node.dirs.push(child);
			}
			node = child;
		}
		node.notes.push({ slug: slugOf(path), title: titleOf(md, slugOf(path)) });
	}
	const sort = (d: TreeDir) => {
		d.dirs.sort((a, b) => a.name.localeCompare(b.name));
		d.notes.sort((a, b) => a.title.localeCompare(b.title));
		d.dirs.forEach(sort);
	};
	sort(root);
	return root;
}

export const fileTree = buildTree();
