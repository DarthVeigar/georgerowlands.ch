import type { Component } from 'svelte';

type Note = { default: Component; metadata?: Record<string, unknown> };
type NoteLoader = () => Promise<Note>;

// notes are addressed by slug (filename), so folder placement never affects URLs
const modules = import.meta.glob('../../../vault/{concepts,papers}/**/*.md') as Record<
	string,
	NoteLoader
>;

const slugOf = (path: string) => path.split('/').pop()!.replace(/\.md$/, '');

export const vaultPages = new Map<string, NoteLoader>(
	Object.entries(modules).map(([path, load]) => [slugOf(path), load])
);

export const vaultSlugs = [...vaultPages.keys()];
