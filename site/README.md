# llm-wiki site

Static SvelteKit frontend (Track C) that renders the Obsidian vault in `../vault`.

```sh
bun install      # dependencies
bun run dev      # dev server
bun run build    # static build -> build/
```

Markdown is rendered with mdsvex; math with KaTeX (`remark-math` + `rehype-katex-svelte`);
`[[wikilinks]]` via the self-rolled remark plugin in `src/lib/markdown/wikilinks.js`.

`prototype/` holds the dependency-free design prototype this site is ported from.
