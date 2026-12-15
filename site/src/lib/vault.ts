import type { Component } from 'svelte';
import navigation from '../../../vault/navigation.json';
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

// A note with `hidden: true` in its frontmatter stays in the vault but is not published:
// no page, no place in the sidebar, the graph or search, and wikilinks to it render as
// unresolved. It keeps its entry in navigation.json, so un-hiding it restores its place.
const HIDDEN = /^---\n[\s\S]*?^hidden:\s*true\s*$[\s\S]*?^---/m;
const hiddenPaths = new Set(Object.keys(rawFiles).filter((path) => HIDDEN.test(rawFiles[path])));
for (const path of hiddenPaths) {
	delete rawFiles[path];
	delete components[path];
}
export const hiddenSlugs = new Set([...hiddenPaths].map((path) => path.split('/').pop()!.replace(/\.md$/, '')));

const slugOf = (path: string) => path.split('/').pop()!.replace(/\.md$/, '');
const dirOf = (path: string) => path.replace(/^.*\/vault\//, '').replace(/\/[^/]+$/, '');
const titleOf = (md: string, fallback: string) =>
	(md.match(/^title:\s*(.+)$/m)?.[1] ?? fallback).trim();

type NoteInfo = { slug: string; title: string; dir: string };

const noteRecords: NoteInfo[] = Object.entries(rawFiles).map(([path, md]) => ({
	slug: slugOf(path),
	title: titleOf(md, slugOf(path)),
	dir: dirOf(path)
}));

const notesBySlug = new Map<string, NoteInfo>();
for (const note of noteRecords) {
	const existing = notesBySlug.get(note.slug);
	if (existing) {
		throw new Error(
			`Duplicate vault slug "${note.slug}" in ${existing.dir} and ${note.dir}; filenames must be globally unique.`
		);
	}
	notesBySlug.set(note.slug, note);
}

export const vaultPages = new Map<string, NoteLoader>(
	Object.entries(components).map(([path, load]) => [slugOf(path), load])
);
export const vaultSlugs = [...vaultPages.keys()];

/// Vault folder -> route. Concepts are the wiki's substance, so they live under
/// `/notes/…` and the `concepts/` segment is implied rather than spelled out;
/// everything else (papers) keeps its folder name.
export const routeOfDir = (dir: string) =>
	dir === 'concepts' ? 'notes' : dir.replace(/^concepts\//, 'notes/');

/// Folder of each note as it appears in the URL (e.g.
/// "notes/mathematics/linear-algebra"), shown under search results so a hit
/// carries its place in the tree.
export const dirBySlug = new Map<string, string>(
	noteRecords.map((note) => [note.slug, routeOfDir(note.dir)])
);

/// The route of each note, mirroring its place in the vault
/// ("notes/mathematics/linear-algebra/least-squares"). The slug stays the
/// identity — wikilinks and the graph resolve by slug — but every URL is built
/// from here so the address bar matches the folder structure.
export const pathBySlug = new Map<string, string>(
	noteRecords.map((note) => [note.slug, `${routeOfDir(note.dir)}/${note.slug}`])
);

/// Reverse of `pathBySlug`, for the router turning a URL back into a note.
export const slugByPath = new Map<string, string>(
	[...pathBySlug].map(([slug, path]) => [path, slug])
);

/// Href for a note, by slug. Unknown slugs fall back to a bare `/slug` so a
/// dangling link is still inspectable rather than silently dropped.
export const hrefOf = (slug: string) => `/${pathBySlug.get(slug) ?? slug}`;
export const titleBySlug = (slug: string) => notesBySlug.get(slug)?.title.replace(/^"(.*)"$/, '$1') ?? slug;

// ---- table of contents (h2/h3 of each note), matching the rehype heading ids ----
export type Heading = { depth: number; text: string; id: string };

export function extractHeadings(md: string): Heading[] {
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

// ---- configured file tree for the `$ ls -R` sidebar ----
export type TreeDir = { name: string; dirs: TreeDir[]; notes: { slug: string; title: string }[] };

type NavDirConfig = { label: string; pages: string[]; children: NavDirConfig[] };

function strings(value: unknown, trail: string): string[] {
	if (value === undefined) return [];
	if (!Array.isArray(value) || value.some((item) => typeof item !== 'string')) {
		throw new Error(`vault/navigation.json ${trail} must be an array of page slugs.`);
	}
	return value as string[];
}

function asNavDir(value: unknown, trail: string): NavDirConfig {
	if (!value || typeof value !== 'object') {
		throw new Error(`vault/navigation.json ${trail} must be an object.`);
	}
	const record = value as Record<string, unknown>;
	if (typeof record.label !== 'string' || !record.label.trim()) {
		throw new Error(`vault/navigation.json ${trail}.label must be a non-empty string.`);
	}
	const rawChildren = record.children;
	if (rawChildren !== undefined && !Array.isArray(rawChildren)) {
		throw new Error(`vault/navigation.json ${trail}.children must be an array.`);
	}
	return {
		label: record.label,
		pages: strings(record.pages, `${trail}.pages`),
		children: (rawChildren ?? []).map((child, index) => asNavDir(child, `${trail}.children[${index}]`))
	};
}

function configuredSections(): NavDirConfig[] {
	const root = navigation as Record<string, unknown>;
	if (!Array.isArray(root.sections)) {
		throw new Error('vault/navigation.json sections must be an array.');
	}
	return root.sections.map((section, index) => asNavDir(section, `sections[${index}]`));
}

function noteFor(slug: string, configured: Set<string>) {
	if (configured.has(slug)) {
		throw new Error(`vault/navigation.json lists "${slug}" more than once.`);
	}
	const note = notesBySlug.get(slug);
	if (!note && hiddenSlugs.has(slug)) {
		configured.add(slug);
		return null;
	}
	if (!note) {
		throw new Error(`vault/navigation.json lists missing page "${slug}".`);
	}
	configured.add(slug);
	return { slug: note.slug, title: note.title };
}

function buildConfiguredDir(config: NavDirConfig, configured: Set<string>): TreeDir {
	return {
		name: config.label,
		dirs: config.children.map((child) => buildConfiguredDir(child, configured)),
		notes: config.pages
			.map((slug) => noteFor(slug, configured))
			.filter((note) => note !== null)
	};
}

function sortFilesystemDir(dir: TreeDir) {
	dir.dirs.sort((a, b) => a.name.localeCompare(b.name));
	dir.notes.sort((a, b) => a.title.localeCompare(b.title));
	dir.dirs.forEach(sortFilesystemDir);
}

function buildFallbackTree(notes: NoteInfo[]): TreeDir {
	const root: TreeDir = { name: 'unlisted', dirs: [], notes: [] };
	for (const note of notes) {
		let node = root;
		for (const segment of note.dir.split('/')) {
			let child = node.dirs.find((d) => d.name === segment);
			if (!child) {
				child = { name: segment, dirs: [], notes: [] };
				node.dirs.push(child);
			}
			node = child;
		}
		node.notes.push({ slug: note.slug, title: note.title });
	}
	sortFilesystemDir(root);
	return root;
}

/// Sections listed in navigation.json but kept out of the nav tree. Papers are a
/// backing layer for concepts rather than a reading destination, so they stay
/// browsable by URL, search and wikilink while being absent from the sidebar.
/// They are still walked below, so their pages count as configured and do not
/// resurface under "unlisted".
const HIDDEN_SECTIONS = new Set(['papers']);

function buildTree(): TreeDir {
	const configured = new Set<string>();
	const dirs = configuredSections()
		.map((section) => ({ section, dir: buildConfiguredDir(section, configured) }))
		.filter(({ section }) => !HIDDEN_SECTIONS.has(section.label))
		.map(({ dir }) => dir);
	const root: TreeDir = { name: '', dirs, notes: [] };
	const unlisted = noteRecords.filter((note) => !configured.has(note.slug));
	if (unlisted.length) root.dirs.push(buildFallbackTree(unlisted));
	return root;
}

export const fileTree = buildTree();
