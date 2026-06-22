# Activity log

Append-only. Newest entries at the bottom. One block per operation (see `CLAUDE.md`).

## [2026-06-19] ingest | Attention Is All You Need + GPT-2

- fetched src:bdfaa68d89 + LaTeX source (wiki fetch 1706.03762); embeddable figures copied to assets/attention-2017/ (renamed: transformer-architecture, scaled-dot-product-attention, multi-head-attention)
- captured src:d9d852e289 (OpenAI report, not on arXiv; downloaded manually)
- created concepts: attention, multi-head-attention, transformer, positional-encoding, residual-connections, layer-normalization, language-modeling, byte-pair-encoding
- created thin paper pages: attention-2017, gpt2-2019
- updated index.md (concepts + papers sections)

## [2026-06-20] ingest | Scientific notation (study note)

- captured source src:36c7610d44 (migrated from georgerowlands.ch study notes)
- created concept: scientific-notation (significand/exponent, normalized form, "E" notation); converted MDX math/callout blocks to $$ display math; fixed source error (-10.5 = -1.05 * 10^1, was -1.5)
- updated index.md (new Mathematics section)

## [2026-06-20] refactor | concepts/ into domain subfolders

- moved all 9 concept pages into concepts/mathematics/ (scientific-notation) and concepts/machine-learning/ (the 8 ML pages); coarse-by-domain taxonomy, migrate-now
- fixed image paths in transformer/multi-head-attention/attention (../assets -> ../../assets for the extra nesting level); wikilinks unaffected (resolve by slug)
- added "Build intuition and show the work" rule to style-guide.md; documented the subfolder convention in CLAUDE.md
- lint clean (13 pages)
