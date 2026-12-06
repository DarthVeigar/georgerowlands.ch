import { error } from '@sveltejs/kit';
import { vaultPages, headingsBySlug, dirBySlug, pathBySlug, slugByPath } from '$lib/vault';
import { resolveSources } from '$lib/sources';
import type { EntryGenerator, PageLoad } from './$types';

export const prerender = true;

// Routes mirror the vault tree, so a note lives at its folder path
// ("concepts/mathematics/linear-algebra/least-squares"), not a bare slug. The
// slug stays the identity used by wikilinks and the graph.
export const entries: EntryGenerator = () => [...pathBySlug.values()].map((path) => ({ path }));

export const load: PageLoad = async ({ params }) => {
	const slug = slugByPath.get(params.path);
	const loader = slug ? vaultPages.get(slug) : undefined;
	if (!slug || !loader) error(404, `Unknown note: ${params.path}`);
	const note = await loader();
	return {
		component: note.default,
		meta: note.metadata ?? {},
		headings: headingsBySlug.get(slug) ?? [],
		sources: resolveSources(note.metadata?.sources),
		slug,
		dir: dirBySlug.get(slug) ?? ''
	};
};
