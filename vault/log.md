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

## [2026-06-24] ingest | word2vec (Efficient Estimation of Word Representations in Vector Space)

- fetched src:a44d7e22d2 + LaTeX source (wiki fetch 1301.3781); no system PDF converter (pdftocairo/imagemagick/etc.) available, so rendered paper Figure 1 to assets/word2vec-2013/cbow-skipgram.png with PyMuPDF, and authored assets/word2vec-2013/analogy-parallelogram.svg (the king/queen parallelogram)
- created concepts: word-embeddings (one-hot vs dense, distributional hypothesis, cosine similarity, linear analogies with a worked decomposition), word2vec (CBOW/skip-gram, log-linear no-hidden-layer, hierarchical softmax + Huffman tree, complexity)
- created thin paper page: word2vec-2013
- cross-linked word-embeddings from byte-pair-encoding and transformer (token embeddings)
- taxonomy: added `embeddings` tag to start the embeddings/representations track; edited both vault/CLAUDE.md and src/lint.rs TAXONOMY, and documented the two-place extension procedure in CLAUDE.md
- updated index.md (new "Word representations" concepts section + word2vec-2013 under Papers)

## [2026-06-24] ingest | word2vec follow-ups (negative sampling: 1310.4546 + 1402.3722)

- fetched src:b21848e7b9 + src (wiki fetch 1310.4546) and src:36e55674ee + src (wiki fetch 1402.3722)
- figures: paper figs are EPS/PS (MuPDF cannot render those without Ghostscript), so rendered the country/capital PCA plot by cropping page 4 of the compiled phrases PDF to assets/word2vec-phrases-2013/countries-pca.png
- created concept: negative-sampling (data-vs-noise objective, full derivation from Goldberg & Levy, U(w)^3/4 noise dist, k, relation to NCE/hierarchical softmax)
- updated word2vec (negative sampling + frequent-word subsampling + dynamic window) and word-embeddings (countries PCA figure + additive compositionality)
- created thin paper pages: word2vec-phrases-2013, word2vec-explained-2014
- updated index.md (negative-sampling concept + both papers)

## [2026-06-24] ingest | GloVe (Global Vectors for Word Representation)

- captured src:c67dd6181d manually (EMNLP 2014, not on arXiv; downloaded from nlp.stanford.edu/pubs/glove.pdf, so no LaTeX src tree)
- verified every page against rendered page images via PyMuPDF (all 12 pages; eqs 1-22 on pages 2-5, results Tables 2-4 on pages 5-8, figures/conclusion 6-9, refs 10-11), since correctness was the priority; authored assets/glove-2014/weighting-function.svg by computing f(x)=(x/xmax)^0.75 capped at 1 in Python (exact curve)
- correction from full-page check: GloVe is best on NER for all metrics EXCEPT the CoNLL test split (HPCA edges it), so softened glove.md from "led on NER" to "best or near-best"

## [2026-06-24] ingest | PMI / SGNS as implicit matrix factorization (Levy & Goldberg 2014)

- prompted by an external study note: gap analysis found the PMI/implicit-factorization result was only name-dropped in negative-sampling; everything else in the note already covered
- captured src:71876d3258 manually (NeurIPS 2014, not on arXiv; from proceedings.neurips.cc); verified the derivation eqs 1-12 (pages 2-4) against rendered page images before transcribing
- created concept: pointwise-mutual-information (PMI def, SGNS optimum s* = PMI - log k via the per-pair objective derivative, shifted-PMI factorization, count-vs-predict unification, PPMI/SPPMI/SVD variants + weighted-vs-unweighted)
- created thin paper page: implicit-mf-2014
- cross-linked the PMI page from negative-sampling and glove (replaced their passing Levy-Goldberg mentions with real links)
- updated index.md (PMI concept + paper)

## [2026-06-24] enrich | Byte-pair encoding (worked example, code, byte-level, pre-tokenization)

- ingested src:dd6552b2e3 (Hugging Face LLM-course chapter 6.5 clipping) as an immutable source; added raw/articles/ as a new raw subdir for web clippings
- verified the worked example by running a self-contained BPE implementation: merges (u,g):20, (u,n):16, (h,ug):15; tokenize bug->[b,ug], hugs->[hug,s]; byte facts café=[99,97,102,195,169], space byte 0x20 -> Ġ = chr(288)
- grounded the GPT-2 specifics against src:d9d852e289 (byte-level, 256 base vocab, "prevent BPE from merging across character categories ... exception for spaces", dog./dog!/dog?, 50,257 = 256 + 50,000 + 1, no UNK token)
- rewrote byte-pair-encoding.md: pre-tokenization/word-boundaries (a token never spans two words), worked example + merge table, tokenization, minimal verified code, character-vs-byte level (ASCII coincides, é example), punctuation/whitespace handling general + GPT-2

## [2026-06-24] ingest | Tokenization pipeline (normalization + pre-tokenization)

- ingested src:c339df2c87 (HF LLM-course chapter 6.4)
- created concept: tokenization-pipeline (normalization incl. lower-casing/accents/NFC-NFKC; pre-tokenization and how it caps subword boundaries; BERT vs GPT-2 vs T5 differences on "Hello, how are  you?"; SentencePiece + reversible tokenization; brief BPE/WordPiece/Unigram comparison); authored assets/tokenization-pipeline/pipeline.svg
- refactored byte-pair-encoding.md: slimmed its pre-tokenization section to delegate the general front end to [[tokenization-pipeline]], keeping the BPE-specific point (a token never spans two words) and the GPT-2 Ġ caveat
- updated index.md (tokenization-pipeline under Language models, before byte-pair-encoding)
- created concept: glove (co-occurrence ratios + ice/steam table, log-bilinear derivation eq1-7, weighted least-squares objective, weighting function, count-vs-predict relationship to word2vec/negative-sampling, O(|C|^0.8) complexity, W+W~)
- created thin paper page: glove-2014
- cross-linked glove from word-embeddings and negative-sampling
- updated index.md (glove concept + glove-2014 paper)
