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

## [2026-06-26] feature | Notebook embeds (executed cells in concept pages)

- added a repo-level notebooks/ uv workspace (shared lock, per-topic members with their own deps; Jupyter in the workspace dev group); first member byte-pair-encoding/explore.ipynb runs BPE on the tiny-Shakespeare corpus, tagged cells (corpus, word-counts, merge-loop, vocab-growth, tokenize-demo), executed in place via notebooks/run.py (nbconvert --execute --inplace) so outputs are committed (datasets re-download on demand, gitignored)
- site: new notebook-embed.js Svelte preprocessor expands a fenced `notebook` directive (a notebook path plus a `cells:` tag list) into a python code plate (reusing the existing Prism/codeplate pipeline) plus a styled .nb-output block (stdout, matplotlib PNG as a data URI, HTML tables); registered in svelte.config.js; .nb-cell/.nb-output styling in app.css
- cells are addressed by tag, never index, and read from the committed executed .ipynb, so the static site builds with no Python runtime
- wiki lint: new check_notebooks (links::notebook_embeds, fence-aware) errors on a missing notebook, an unknown cell tag, or an empty cells:; added 2 link tests plus a manual negative check
- enriched byte-pair-encoding.md with a "Running it on real text" section embedding word-counts + merge-loop + vocab-growth (a pandas word-count table, the first merges on real text: th/ou/an/er/in then th+e->the, and a corpus-compression plot); preprocessor renders pandas text/html tables (strips pandas' scoped `style` block)
- docs: CLAUDE.md notebook-embed convention + workflow (replacing the old placeholder; dropped notebooks/ from the raw/ subdir list); style-guide.md "Notebook embeds" section

## [2026-06-28] feature | Interactive notebook cells (real ipywidgets, in-page via thebe-lite)

- goal: a cell can be `interactive` (a live ipywidget, e.g. a "number of merges" slider) that works both in a standalone notebook and on the site, rendered in-page with the site's own styling (not a Jupyter iframe). Spiked thebe-lite + ipywidgets/anywidget first (apps/simple demo) and confirmed live recompute works before building
- notebook: added a self-contained `merge-interactive` cell to byte-pair-encoding/explore.ipynb using anywidget (real ipywidget; runs in standalone Jupyter). Its `_esm` builds the slider DOM; **no `_css`** in the cell — all styling lives in site app.css (.note .nb-live .bpe-*), which applies automatically and follows the theme. Added ipywidgets + anywidget deps to the member
- site: `interactive` marker in the `notebook` directive (notebook-embed.js) marks the cell + mounts a `.nb-live` slot; notebook-interactive.ts (mirrors enhanceFigures) adds a "make interactive" button that lazily side-loads thebe-lite then thebe, runs `%pip install anywidget ipywidgets` + the cell via a JupyterLite/Pyodide kernel, and shows only the widget (run/restart toolbar, %pip cell, and code editor hidden). Nothing loads until opt-in
- vendoring: thebe + thebe-lite are devDeps, copied into static/thebe/ by scripts/sync-thebe.mjs at build (gitignored, like static/assets); thebe-lite cannot be served from a CDN
- embed: a "Try it live" subsection on byte-pair-encoding.md with the interactive slider; docs in CLAUDE.md + style-guide.md (when to use interactive; styling belongs in site app.css, not the cell)
- known benign warning: thebe-lite's service worker 404s (registered at site root, vendored under /thebe/); only disables kernel-filesystem persistence, which is unused. Pyodide loads from the jsdelivr CDN on activation

## [2026-06-29] fix | TOC active-heading highlight broke on note->note navigation

- pre-existing bug (surfaced while testing the interactive cells): Toc.svelte set up its scroll-spy in onMount, but the [slug] page component is reused across notes, so onMount never re-ran on client-side navigation and the scroll listener stayed bound to the previous page's detached headings — no entry highlighted after any nav
- fix: Toc.svelte now uses $effect (reads `headings`) so the listener re-initializes on every navigation; verified with Playwright (drove real browser: active heading now tracks scroll on language-modeling and word2vec after SPA nav, was "(none)" before)
- also fixed the trailing-headings case: headings near the page bottom can't scroll up to the reading line, so the last entries never activated (the 3rd-last stayed lit). The scroll-spy now distributes the remaining headings across the final viewport of scroll, so the last heading is active at the bottom and each trailing entry gets a turn (verified via Playwright)
- also kept the interactive-cell safeguard: once thebe is activated on a page, +layout.svelte forces a full document load on cross-page navigation (resets thebe's heavy runtime so re-activation works and nothing leaks)

## [2026-07-01] ingest | Theory of computation (formal languages + regular languages)

- captured src:affa8c9017 (migrated from the user's ETH Theoretische Informatik summary; German, covers ch. 2-6; copied the real UTF-8 file, not the mojibake IDE view). Synthesized sections 2-3 into English, per user scope decision (sections 2 + 3, Kolmogorov included)
- opened a new domain folder concepts/computer-science/ (alongside mathematics/ and machine-learning/); the site globs concepts/**/*.md and svelte.config.js walks recursively, so no site code change needed
- created concepts: formal-languages (alphabets/words/languages, concatenation monoid, canonical order + countability, language ops + Lemma 2.1/2.2, homomorphisms), decision-problems (problems as languages, recognize/generate/enumerate, recursive, the Satz 2.2 bridge to K), kolmogorov-complexity (K(x) def, K(x)<=|x|+d, incompressible-words counting argument, randomness, invariance Satz 2.1), finite-automata (DFA formal run + delta-hat, regular = L_EA, product construction for union/intersection/difference, NFA + subset construction Satz 3.2, 2^k state blow-up Lemma 3.6), pumping-lemma (indistinguishability Lemma 3.3, the pumping lemma + {0^n1^n} proof, and the Kolmogorov method Satz 3.1 with the {ww} example)
- authored 4 SVG figures (no pasted images were in the repo): finite-automata/parity-dfa, finite-automata/product-construction, finite-automata/subset-construction (concrete NFA->DFA for "ends in 1"), pumping-lemma/pumping-loop; plain-text/tspan labels (SVG text is not KaTeX-processed)
- cross-linked into ML: formal-languages points at language-modeling + tokenization-pipeline (vocabulary = alphabet, corpus over Sigma*)
- tags: used existing `theory` (+ `math` on the math-heavy pages); did not extend the taxonomy (domains are folders, not tags, in this vault). A `formal-languages`/`automata` topical tag could be added later if the CS track grows
- updated index.md (new "Theory of computation" concepts section)

## [2026-07-02] enrich | Sections 2-3 follow-ups (worked example, examples->callouts, links, coverage)

- finite-automata: rebuilt the product construction into a step-by-step worked example (parity even-0s / even-1s machines) in an :::example callout, with 3 new SVGs (product-inputs, product-machine encoding both accept sets, and the abstract product-construction rule); added an NFA computation-tree figure + NFA/DFA transition tables for the subset construction; added a "States as classes of words" (Kl[p]) section
- kolmogorov-complexity: added the z_n=0^{n^2} compressible-word example and a "Counting the primes" section (Satz 2.3 PNT + Satz 2.4 lower bound via incompressibility)
- convention pass (recorded in style-guide): worked examples belong in :::example callouts, never their own section (converted the finite-automata and byte-pair-encoding worked examples); link the first mention and ensure every graph edge (incl. frontmatter `sources`) also appears as a body link (added 8 missing source links across the ML pages)
- site: settable figure width via `![alt|NNN](src)` (figures.js + app.css default 430px); inline KaTeX now renders in headings, the TOC, callout titles, and figure captions (shared renderInlineMath helper; img alt sanitized so `{}`/`$` do not break Svelte)

## [2026-07-02] ingest | Turing machines (section 4)

- synthesized section 4 of src:affa8c9017 into 2 concepts
- created turing-machine (7-tuple model, tape + endmarker + head, configuration/step/computation, accept/reject/non-halting, recursively enumerable L_RE vs recursive L_R, computable functions, and encoding Kod(M)/KodTM + the i-th machine)
- created turing-machine-variants (multi-tape MTM, Lemma 4.1/4.2 one-tape and tracks simulations, Satz 4.1 equivalence, Church-Turing thesis, nondeterministic TM + computation tree, Satz 4.2 BFS simulation with the halting/cost caveats) — then merged it back into turing-machine.md as a "Robustness: many models, one power" section, matching how finite-automata keeps DFA + NFA on one page (the variants are the same model shown robust, not separate concepts); deleted the variants file
- authored 4 SVGs under assets/turing-machine/: tm-schematic, multitape, tracks (MTM->1-tape), ntm-tree (accept/reject/non-halting branches); own clean diagrams of the standard textbook figures
- cross-linked to finite-automata (generalizes the DFA; NFA/nondeterminism), decision-problems (makes "recursive" precise), kolmogorov-complexity (programs as binary strings), formal-languages (countability of KodTM)
- updated index.md (Theory of computation section)

## [2026-07-02] enrich | Theory of computation section-gap cleanup

- corrected formal-languages homomorphism wording, decision-problems example callouts, and Kolmogorov binary-length wording
- added missing lecture-parity examples/proofs: finite-automata L_k lower bound, pumping-lemma mirror-language proof, and Turing-machine examples for middle-symbol, w#w, and nondeterministic inequality
- made Turing-machine encoding helpers Valid/Gen explicit; reran wiki lint clean
