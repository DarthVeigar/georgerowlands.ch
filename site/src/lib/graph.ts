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

// Papers back the concepts rather than being read on their own, so they are left
// out of the graph entirely — nodes and any edge touching them. They remain
// reachable by URL, search and wikilink.
const dirOfPath = (path: string) => path.replace(/^.*\/vault\//, '').replace(/\/[^/]+$/, '');
// Hidden notes (`hidden: true` in the frontmatter) are not published, so they are left out too.
const HIDDEN = /^---\n[\s\S]*?^hidden:\s*true\s*$[\s\S]*?^---/m;
const inGraph = (path: string) => !dirOfPath(path).startsWith('papers') && !HIDDEN.test(raw[path]);

const nodes: GraphNode[] = [];
const indexBySlug = new Map<string, number>();
for (const [path, text] of Object.entries(raw)) {
	if (!inGraph(path)) continue;
	const slug = slugOf(path);
	indexBySlug.set(slug, nodes.length);
	// Routes mirror the vault tree, with `concepts/` shown as `notes/`.
	const route = path
		.replace(/^.*\/vault\//, '')
		.replace(/\.md$/, '')
		.replace(/^concepts\//, 'notes/');
	nodes.push({ slug, title: titleOf(text, slug), url: `/${route}` });
}

const edges: [number, number][] = [];
const seen = new Set<string>();
for (const [path, text] of Object.entries(raw)) {
	if (!inGraph(path)) continue;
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
