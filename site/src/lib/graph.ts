// The knowledge graph derived from the vault: a node per note, an edge per
// [[wikilink]] between two notes. Built once at module load from the raw markdown.

type GraphNode = { slug: string; title: string; url: string };

const raw = import.meta.glob('../../../vault/{concepts,papers}/**/*.md', {
	query: '?raw',
	import: 'default',
	eager: true
}) as Record<string, string>;

const WIKILINK = /\[\[([^\]|]+)(?:\|[^\]]+)?\]\]/g;

const slugOf = (path: string) => path.split('/').pop()!.replace(/\.md$/, '');
const titleOf = (text: string, fallback: string) =>
	(text.match(/^title:\s*(.+)$/m)?.[1] ?? fallback).trim();

const nodes: GraphNode[] = [];
const indexBySlug = new Map<string, number>();
for (const [path, text] of Object.entries(raw)) {
	const slug = slugOf(path);
	indexBySlug.set(slug, nodes.length);
	nodes.push({ slug, title: titleOf(text, slug), url: `/${slug}` });
}

const edges: [number, number][] = [];
const seen = new Set<string>();
for (const [path, text] of Object.entries(raw)) {
	const from = indexBySlug.get(slugOf(path))!;
	for (const match of text.matchAll(WIKILINK)) {
		const to = indexBySlug.get(match[1].trim().split('#')[0]);
		if (to === undefined || to === from) continue;
		const key = from < to ? `${from}:${to}` : `${to}:${from}`;
		if (seen.has(key)) continue;
		seen.add(key);
		edges.push([from, to]);
	}
}

export const graph = { nodes, edges };
