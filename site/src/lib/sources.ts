// Resolve a note's `sources:` frontmatter into the list its "sources" dropdown shows.
//
// Pages cite raw sources by registry id (`src:<id>`, see vault/sources.json) and papers by
// wikilink (`[[attention-2017]]`). Paper pages are not shown on the site, so a paper source
// links out to the paper itself. Private sources show only their general label (the course
// they come from), hidden ones (my own earlier notes) are left out, and several files of
// one work collapse into one line (a paper's PDF and LaTeX, a course's decks), while the
// chapters of a book stay separate lines, each naming its chapter and linking as close to
// it as the book allows.
import registry from '../../../vault/sources.json';
import { hiddenSlugs, hrefOf, titleBySlug } from './vault';

type Entry = {
	kind: string;
	title: string;
	part?: string;
	url?: string;
	private?: boolean;
	hidden?: boolean;
};
const sources = registry as Record<string, Entry>;

export type ShownSource = {
	kind: string;
	title: string;
	/** the chapter or section, when the source is one part of a larger work */
	part?: string;
	/** external link (arXiv, a book's page, a video) */
	url?: string;
	/** internal link, for a wikilinked page that is a note rather than a paper */
	href?: string;
	private: boolean;
	/** registry ids of every file behind this line */
	ids: string[];
};

const paperFiles = import.meta.glob('../../../vault/papers/*.md', {
	query: '?raw',
	import: 'default',
	eager: true
}) as Record<string, string>;

const field = (md: string, key: string) =>
	md
		.match(new RegExp(`^${key}:\\s*(.+)$`, 'm'))?.[1]
		.trim()
		.replace(/^"(.*)"$/, '$1');

const papers = new Map(
	Object.entries(paperFiles).map(([path, md]) => {
		const raw = field(md, 'raw');
		return [
			path.split('/').pop()!.replace(/\.md$/, ''),
			{ title: field(md, 'title') ?? '', url: field(md, 'url'), id: raw?.replace(/^src:/, '') }
		];
	})
);

const KIND_ORDER = ['paper', 'book', 'article', 'video', 'lecture', 'note'];

export function resolveSources(cited: unknown): ShownSource[] {
	const shown = new Map<string, ShownSource>();
	const add = (s: Omit<ShownSource, 'ids'>, id?: string) => {
		const key = `${s.private}|${s.kind}|${s.title}|${s.part ?? ''}|${s.url ?? s.href ?? ''}`;
		const line = shown.get(key) ?? { ...s, ids: [] };
		if (id && !line.ids.includes(id)) line.ids.push(id);
		shown.set(key, line);
	};

	for (const cite of Array.isArray(cited) ? cited : []) {
		if (typeof cite !== 'string') continue;
		const id = cite.match(/^src:(\w+)$/)?.[1];
		if (id) {
			const entry = sources[id];
			if (!entry || entry.hidden) continue;
			add(
				{
					kind: entry.kind,
					title: entry.title,
					part: entry.part,
					url: entry.url,
					private: !!entry.private
				},
				id
			);
			continue;
		}
		const slug = cite.match(/^\[\[([^\]|#]+)/)?.[1]?.trim();
		if (!slug || hiddenSlugs.has(slug)) continue;
		const paper = papers.get(slug);
		if (paper) add({ kind: 'paper', title: paper.title, url: paper.url, private: false }, paper.id);
		else add({ kind: 'note', title: titleBySlug(slug), href: hrefOf(slug), private: false });
	}

	// public before private, then by kind, keeping citation order within a kind, except that
	// the parts of one work sit together in the work's own order (chapter 2 before chapter 3)
	const lines = [...shown.values()];
	const firstOfWork = new Map<string, number>();
	lines.forEach((s, i) => firstOfWork.set(s.title, Math.min(firstOfWork.get(s.title) ?? i, i)));
	const partOrder = (s: ShownSource) => s.part ?? '';
	return lines.sort(
		(a, b) =>
			Number(a.private) - Number(b.private) ||
			KIND_ORDER.indexOf(a.kind) - KIND_ORDER.indexOf(b.kind) ||
			firstOfWork.get(a.title)! - firstOfWork.get(b.title)! ||
			partOrder(a).localeCompare(partOrder(b), 'en', { numeric: true })
	);
}
