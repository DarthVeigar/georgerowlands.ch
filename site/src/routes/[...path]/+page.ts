import { error } from '@sveltejs/kit';
import { vaultPages, vaultSlugs, headingsBySlug } from '$lib/vault';
import type { EntryGenerator, PageLoad } from './$types';

export const prerender = true;

export const entries: EntryGenerator = () => vaultSlugs.map((slug) => ({ slug }));

export const load: PageLoad = async ({ params }) => {
	const loader = vaultPages.get(params.slug);
	if (!loader) error(404, `Unknown note: ${params.slug}`);
	const note = await loader();
	return {
		component: note.default,
		meta: note.metadata ?? {},
		headings: headingsBySlug.get(params.slug) ?? [],
		slug: params.slug
	};
};
