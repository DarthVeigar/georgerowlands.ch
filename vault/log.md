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
- site: new notebook-embed.js Svelte preprocessor expands a fenced 
otebook` directive (a notebook path plus a `cells:` tag list) into a python code plate (reusing the existing Prism/codeplate pipeline) plus a styled .nb-output block (stdout, matplotlib PNG as a data URI, HTML tables); registered in svelte.config.js; .nb-cell/.nb-output styling in app.css
- cells are addressed by tag, never index, and read from the committed executed .ipynb, so the static site builds with no Python runtime
- wiki lint: new check_notebooks (links::notebook_embeds, fence-aware) errors on a missing notebook, an unknown cell tag, or an empty cells:; added 2 link tests plus a manual negative check
- enriched byte-pair-encoding.md with a "Running it on real text" section embedding word-counts + merge-loop + vocab-growth (a pandas word-count table, the first merges on real text: th/ou/an/er/in then th+e->the, and a corpus-compression plot); preprocessor renders pandas text/html tables (strips pandas' scoped `style` block)
- docs: CLAUDE.md notebook-embed convention + workflow (replacing the old placeholder; dropped notebooks/ from the raw/ subdir list); style-guide.md "Notebook embeds" section

## [2026-06-28] feature | Interactive notebook cells (real ipywidgets, in-page via thebe-lite)

- goal: a cell can be `interactive` (a live ipywidget, e.g. a "number of merges" slider) that works both in a standalone notebook and on the site, rendered in-page with the site's own styling (not a Jupyter iframe). Spiked thebe-lite + ipywidgets/anywidget first (apps/simple demo) and confirmed live recompute works before building
- notebook: added a self-contained `merge-interactive` cell to byte-pair-encoding/explore.ipynb using anywidget (real ipywidget; runs in standalone Jupyter). Its `_esm` builds the slider DOM; **no `_css`** in the cell — all styling lives in site app.css (.note .nb-live .bpe-*), which applies automatically and follows the theme. Added ipywidgets + anywidget deps to the member
- site: `interactive` marker in the 
otebook` directive (notebook-embed.js) marks the cell + mounts a `.nb-live` slot; notebook-interactive.ts (mirrors enhanceFigures) adds a "make interactive" button that lazily side-loads thebe-lite then thebe, runs `%pip install anywidget ipywidgets` + the cell via a JupyterLite/Pyodide kernel, and shows only the widget (run/restart toolbar, %pip cell, and code editor hidden). Nothing loads until opt-in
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
## [2026-07-03] feature | Semantic callout icons

- site: replaced CSS pseudo-glyph callouts with shared inline SVG icons for both `:::` and Obsidian blockquote callouts, matching the georgerowlands.ch mapping for default/info/warning/error/example/todo/proof and covering local aliases such as success, question, quote, and abstract
- validation: wiki lint clean, svelte-check clean, production build clean; the build needed an elevated rerun because the sandbox blocked Vite/Rolldown helper process spawning

## [2026-07-03] ingest | Garden notes on attention + Transformers (personal website study notes)

- captured src:198ae4c724 and src:68f199f12a (Hugo "garden" study notes attached by the user; repaired transport mojibake on capture: "Ã©"->"é", broken arrows->"→"; the attention note's Flash Attention section was empty in the source and was skipped)
- enriched attention.md: new "Why queries, keys, and values" derivation (raw similarity XX^T -> one learned map, both symmetric -> separate Q/K/V, asymmetric), database-lookup framing, :::example tracing "bat"/"cave" disambiguation, expanded cross-attention (rectangular n×m score matrix, QA/multimodal uses), expanded causal masking (why the mask makes training honest and parallel), new "The quadratic bill" section (attention-matrix memory, 8192-token example callout, link to kv-cache)
- enriched multi-head-attention.md: per-head cost argument written out, 4d^2 parameter count independent of h, relationship-dilution motivation, non-convexity/ensemble/regularization view
- enriched positional-encoding.md: why adding P to E works (projections read out both parts), :::proof that a fixed offset is a block-diagonal rotation of PE_pos, :::note on binary encodings vs smooth sinusoids
- enriched transformer.md: "Training: teacher forcing" (conditional cross-entropy loss, parallel loss over positions), "Inference: decoding one token at a time" (links beam-search + kv-cache)
- created concept: beam-search (decoding as search over V^m sequences, greedy argmax and its myopia, top-k beam algorithm in log probs, k=1 = greedy, short-sequence bias + length penalty per attention-2017); authored assets/beam-search/beam-tree.svg (width-2 beam, kept vs pruned)
- created concept: kv-cache (why past K/V are immutable under causal masking, naive cubic generation cost, cache append + single-row attention, O(nd^2+n^2d) with cache, 4Lnd-byte memory formula, :::example 9 MB small model vs 9 GB GPT-3 scale); authored assets/kv-cache/kv-cache.svg
- updated index.md (kv-cache under Architecture and attention, beam-search under Language models)

## [2026-07-03] fix | beam-search feedback pass + math-in-lists authoring rule

- beam-search.md rewritten per user feedback: grounded in transformer/language-modeling context (defines t_i as output token, P as the next-token distribution, x as the conditioning source/prompt); numeric Je-vs-J' :::example (0.5*0.3 vs 0.4*0.9); algorithm list now Expand/Score/Prune/Finish full sentences with `<eos>` in code font; explicit final-choice rule (best completed hypothesis after normalization); new "Length penalty" section deriving why scores are negative and monotonically decreasing, 5-vs-10-token worked example at p=0.8/token, lp(m)=((5+m)/6)^alpha form with alpha=0.6 per attention-2017
- investigated the "numbered list breaks around display math" report with Playwright against the dev server: NOT a pipeline bug; an unindented $$ block between items ends the list (CommonMark). Indented display math renders correctly inside <li> with mdsvex + remark-math@3 (verified before/after in browser)
- recorded the binding rule in style-guide.md (display math in list items must be indented to the item's content column); cleaned kv-cache.md's semicolon-spliced list into full sentences

## [2026-07-03] enrich | Attention/Transformer feedback pass 2 + positional-encoding deep dive

- attention.md restructured: query/key/value and "attends to" terminology defined in the intro; the two near-duplicate QKV sections merged into one "Queries, keys, and values" (derivation -> general formula), keeping query/key/value wording throughout; bat example gained a low-attention counterexample ("the"/"at" score low, distributions are peaked); additive attention now explained (one-hidden-layer scorer, per attention-2017) instead of name-dropped; self-attention and cross-attention split into separate sections with concrete examples ("I am a student" encoding; gespielt->played translation); causal-masking section gained an :::example table stepping "The cat sat on the mat" through 5 parallel next-token training rows
- multi-head-attention.md: head-specialization intuition moved into the intro with the Alice/golf/tennis example; cost section now separates FLOPs (identical) from wall-clock (heads independent, batched matmul, can be faster)
- kv-cache.md: full cost derivations spelled out (per-step projection vs attention work, sum closed forms n(n+1)/2 and n(n+1)(2n+1)/6 turning t^2 into n^3/3, labeled underbrace totals); custom SVG rebuilt to mirror the user's reference image (tokens "Machine learning is fun", query only for the new token, K/V rows boxed "identical to the previous step: read from cache")
- positional-encoding.md rewritten: "Combining position with content" (concat vs MLP vs add, concat+linear = sum identity W[e;p]=We*e+Wp*p, subspace argument); "From binary counting to sinusoids" derivation (bit k flips every 2^k steps -> bank of square waves -> smooth sinusoids; why sin/cos pairs) with authored assets/positional-encoding/binary-to-sinusoids.svg; new "Absolute vs relative position" section (score-bias and RoPE outlook); new notebooks/positional-encoding member with executed cells pe-function, pe-worked (annotated 5-token d=8 heatmap), pe-heatmap (100x64), pe-shift (numeric check of the rotation property, error ~2e-14) embedded in the page
- garden images copied to assets/garden-attention/ + assets/garden-transformers/ and embedded across attention (5), multi-head (1), transformer (4: encoder-decoder, encoder layer, output distributions, inference gif); transformers.webp + transformerBeamSearch.jpeg copied but not embedded (duplicate the paper figure and beam-tree.svg)
- site bug fixes (both browser-verified with Playwright): KaTeX hairline strokes (the \top bar/stem) dropped at 1x on low-DPI displays -> .katex gets -webkit-text-stroke 0.02em in app.css; figures.js now sanitizes double quotes in img alt (a quoted caption generated invalid alt="..." markup and 500'd the kv-cache page)
- style-guide: new rules "No semicolons in prose" and "Bold a key term where it is defined"; semicolon sweep + first-mention bolding across the six touched pages

## [2026-07-03] fix | Asset naming convention (per-concept folders, kebab-case files)

- reorganized the imported garden figures: assets/garden-attention/ + assets/garden-transformers/ (source-named folders, camelCase files) -> per-concept folders with kebab-case names (assets/attention/{word-relationships,between-words,qkv-projections,attention-mechanism,cross-attention,masked-attention}, assets/multi-head-attention/head-patterns.webp, assets/transformer/{encoder-decoder,encoder-layer,output-distributions,inference}); updated all embeds in attention.md, multi-head-attention.md, transformer.md
- deleted the three copies that were not embedded anywhere (transformers.webp, transformerBeamSearch.jpeg, transformerPositionalEncoding.png), per the "embed only figures you reference" rule; re-copy from the website repo if needed later
- recorded the convention in CLAUDE.md: asset folder = concept slug (paper slug only for fetched papers), filenames lowercase-hyphenated like pages, rename on import

## [2026-07-03] fix | Math rendering regression + notebook embed cleanliness

- site: the -webkit-text-stroke fix for the \top hairline made ALL KaTeX render bold (user-reported regression); removed it. The remaining equation clipping (fraction denominators, block-edge superscripts) was .note .katex-display's overflow-y: hidden cropping ink; fixed with 8px vertical padding on the scroll container. Both verified in-browser: 0 clipped .katex-display blocks across all touched pages, normal glyph weight, \top complete; the original transpose complaint was this clipping all along, not (only) hairline rasterization
- positional-encoding.md: removed the RoPE/rotary sentences from "Absolute vs relative position" (user has not studied them yet); kept the absolute-vs-relative distinction and the score-bias example
- notebooks/positional-encoding: renamed sinusoidal_pe -> sinusoidal_positional_encoding with num_positions/even_dimensions/angles/encodings naming and comments explaining the even-dimension frequency construction; moved matplotlib boilerplate into an untagged plot_encoding_heatmap helper so the embedded pe-worked/pe-heatmap cells are 3 and 2 lines of data + intent
- notebooks/byte-pair-encoding: same treatment for vocab-growth (untagged plot_corpus_size helper; embedded cell keeps the merge-replay logic and the call); both notebooks re-executed in place
- style-guide (Notebook embeds): new binding guideline "Hide plotting boilerplate behind a named function" (untagged helper cell + embedded call)

## [2026-07-03] fix | Remove rotation/shift-matrix content from positional-encoding

- the RoPE removal had kept the shift-is-a-rotation :::proof and the pe-shift notebook cell (shift_matrix numeric check); user flagged these as the same not-yet-studied material. Removed both, plus the "rotation property" cross-references; kept the one-sentence design goal (PE_{pos+k} is a linear function of PE_{pos}, so relative shifts are learnable) and the absolute-vs-relative section
- deleted the pe-shift cell from notebooks/positional-encoding/explore.ipynb (now: pe-function, plot helper, pe-worked, pe-heatmap); lint clean

## [2026-07-03] ingest | Combinatorics (personal study note, start of probability track)

- captured src:dfccdae8f9 (Hugo "garden" study note attached by the user; repaired transport mojibake on capture: ü/ä/ö and the em dash; kept the source faithful otherwise, German examples and all)
- created concept: combinatorics (multiplication/addition principles; full/partial/repetition/multiset permutations; combinations + stars-and-bars; inclusion-exclusion; pigeonhole; derangements; De Morgan; urn-model summary tables) in concepts/mathematics/; converted {{< callout >}} shortcodes to :::example, synthesized to English (folded the useful German examples: lottery/Enigma into combinations, gummy-bear oracle + dice into combinations-with-repetition; dropped the Dreierwette duplicate of the medals example)
- resolved the source's todo callouts instead of carrying them: multiset-permutation intuition (label-then-divide overcount argument) + the BALO all-distinct special case; rewrote the confusing stars-and-bars "A A B | C | D | E" example into the canonical 3-stars/4-bars form; added an inclusion-exclusion note on the 2^n-1 term cost
- authored 2 SVG figures (the note had none; its todos asked for them): assets/combinatorics/inclusion-exclusion-venn.svg (3-set Venn with the +/− sign per region) and stars-and-bars.svg (the star-star-bar-star-bar-bar-bar ice-cream row)
- corrections: the source's claim that urn draws follow a "Laplace distribution" conflates the classical equally-likely (Laplace) model with the unrelated continuous Laplace distribution; rewrote to the discrete-uniform/classical-probability framing. Fixed typos (pigeonhole, trickier, than)
- enrichment: added the !n/n! -> 1/e ~= 0.3679 limit for derangements; framed the urn model as the bridge to classical probability
- tags: [math, probability] (both in taxonomy; no extension). Links [[style-guide]]; index entry under Mathematics makes it non-orphan
- updated index.md (Mathematics section)

## [2026-07-03] ingest | Factorial + binomial coefficient + absolute value (garden math notes)

- captured 3 more Hugo garden notes as src:0cead778c7, src:f1c19b0adb, src:bd8c72f154 (faithful copies, incl. source typos like "Sterlings")
- created concept: factorial (product/recurrence definition, growth table, :::proof "why 0!=1" via the recurrence + empty-product/empty-arrangement reading, Stirling's approximation with a :::note sketching the gamma-integral + Laplace's-method origin, resolving the note's "derive with calculus" todo)
- created concept: binomial-coefficient (definition from factorial, boundary values + the k<->n-k symmetry, subset/nCr reading, Vandermonde with a combinatorial gloss, binomial theorem with the pick-y-k-times argument, Pascal's triangle + Pascal's rule with a counting proof; resolved the "For Probability -> link combinatorics" todo)
- created concept: absolute-value (piecewise def, distance-from-zero framing, properties list; resolved the todo by adding :::proof of the triangle inequality (add the -|x|<=x<=|x| bounds) and reverse triangle inequality, plus a :::note on the metric/vector-norm geometric meaning and its algorithmic relevance)
- images: copied from the georgerowlands.ch repo (assets/images/maths) into per-concept kebab-case folders — assets/absolute-value/number-line.png, assets/binomial-coefficient/pascals-triangle.png + pascals-triangle-animated.gif; embedded with width hints
- cross-links: factorial <-> binomial-coefficient <-> combinatorics now form a cluster; updated combinatorics.md to link [[factorial]] (first "n factorial" mention) and [[binomial-coefficient]] (was a dead reference to the garden's separate page); each new page also links [[style-guide]]
- style: converted {{< callout >}}/{{< figure >}} to :::example/:::proof/:::note and markdown image embeds; replaced `*` with `\cdot`, fixed "Sterlings"->Stirling's in synthesis
- adjusted assets/combinatorics/inclusion-exclusion-venn.svg per user feedback: moved the A/B/C set labels to just outside each circle's far edge (were overlapping the strokes)
- tags: factorial [math], binomial-coefficient [math, probability], absolute-value [math]; updated index.md (Mathematics)

## [2026-07-03] fix | Stop leaking authoring-contract meta-text into note prose

- user flagged reader-facing sentences like "Symbols follow [[style-guide]]" as contract text that should never appear in a note. Root cause: the old style-guide/CLAUDE guidance told pages to link [[style-guide]], and the ≥2-outbound-links rule pushed using it as filler
- removed the meta-sentence from all 5 concept pages that had it: combinatorics, factorial, binomial-coefficient, absolute-value, scientific-notation. The math still follows the style guide, it is just applied silently now
- absolute-value is now a genuine leaf (no outbound wikilinks yet; still inbound-linked from index so not an orphan). Left it honest rather than adding a fake link; it will gain links when a norms/metric/vector page arrives
- contract fix so it cannot recur: style-guide.md now states it is an authoring reference, not reader content, and must not be cited or linked from note bodies (index.md is the one place that links it). CLAUDE.md's Links rule now says ≥2 links must be to genuinely related concepts, never [[style-guide]] padding or meta-prose
- lint clean

## [2026-07-03] ingest | Probability spaces + conditional probability + independence (garden notes)

- copied the real UTF-8 sources from the georgerowlands.ch repo (content/garden/maths/probabilityStatistics/) into src:ab7f426fc9 and src:8d450ba905, avoiding the pasted-view mojibake
- split the two large source notes into 3 focused concept pages (short titles, one concept each, following the theoretische-informatik split precedent): probability-spaces, conditional-probability, independence
- probability-spaces: the (Ω,F,P) triple, random experiments + frequentist/Bayesian/axiomatic, sample space, events, sigma-algebra (3 axioms + valid/invalid examples), closure consequences (∅, finite union, intersection via De Morgan), Kolmogorov axioms + countable additivity, complement rule, monotonicity (:::proof), inclusion-exclusion 2-set, subadditivity + union bound (Boole, :::proof by induction) with the consecutive-1s example, continuity (:::proof), inclusion-exclusion (links combinatorics), Laplace + Bernoulli experiments, and finite/countable/uncountable event-space discussion (Borel/Lebesgue)
- conditional-probability: definition + restrict-the-universe intuition, edge cases, non-symmetry, conditional-prob-as-a-measure (axiom checks), product + chain rules (:::proof telescoping, :::note vs calculus), multi-stage experiments + tree rules, law of total probability (:::proof), Bayes' theorem with the rare-disease base-rate example, and the birthday problem (resolved the stub todo: full complement formula + the k=23 >50% result, binom(k,2) pairs intuition)
- independence: stochastic independence (symmetric product form), independence of several events (every subset, pairwise != mutual with the two-dice A/B/C/D tables), physical-vs-stochastic (sum-7 independent vs sum-6 dependent), conditional independence + confounder (shoe-size/reading/age), probabilistic-vs-stochastic terminology
- figures: embedded 3 provided images in probability-spaces (assets/probability-spaces/event-operations, event-relations, set-operations-venn — the venn grid also covers the De Morgan todo) and the multi-stage tree in conditional-probability; authored assets/conditional-probability/conditional-restrict.svg for the "condition on B" intuition (resolving that todo)
- corrections/cleanup vs source: fixed the law-of-total-probability explanation (source wrote A_i where it meant the partition B_i); used standard event notation A,B (not calligraphic) per probability convention; dropped the empty "Simpson's paradox" section (source had no content beyond an exercise-sheet pointer, flagged to user) and the decorative AI-generated Einstein-dice image
- cross-links: probability-spaces <-> conditional-probability <-> independence cluster, all three into [[combinatorics]] (Laplace counting, inclusion-exclusion, De Morgan, birthday); the earlier combinatorics "Laplace" correction now pays off as the equally-likely bridge
- tags: [math, probability] (+theory on probability-spaces); new "### Probability" subsection in index.md
- lint clean; browser-verified figures/math render

## [2026-07-03] ingest | Simpson's paradox (added to independence)

- captured src:da315f8e56 (Will Koehrsen Medium clipping, provided by user; remote image URLs left as-is, lint skips http images)
- added a "Simpson's paradox" section to independence.md after conditional independence: definition (subgroup trend reverses on aggregation), the classic kidney-stone medical example as a table (A wins 93%/73% per group but loses 78% vs 83% overall), the weighted-average derivation via the law of total probability (P(R|T) = sum over strata), the mediant/"rates don't add like fractions" inequality, and the confounder resolution (stratify to hold the confounder fixed; personal-decision sanity check "small->A, large->A, so always A")
- authored assets/independence/confounder-dag.svg (S -> T, S -> R, T -> R causal diagram showing stone size as the confounder)
- added src:da315f8e56 to independence.md sources; links [[conditional-probability]] (law of total probability); updated index.md independence entry
- this fills the gap flagged earlier (the source note's Simpson's section was empty)

## [2026-07-03] ingest | Random variables (foundational core of the RV note)

- copied src:031f9dd750 (garden note, weight 4); this source is very large (RV core + 7 named distributions + constructing RVs), so ingested in parts
- created concept: random-variables (core) — definition + measurability (sublevel sets in F, gambling-game sigma-algebra example), indicator variables, P(X<=a) notation, almost-sure events (infinite-coin + monkey-theorem examples), discrete: PMF (sums-to-1 :::proof) + CDF (step function, 3 defining properties, right-continuity :::proof via continuity-from-above, basic identity), continuous: PDF/CDF via FTC + why single points have zero mass, conditional random variables (conditional PMF/CDF), transforming RVs (Y=g(X), sum of dice), independence of RVs + i.i.d. + grouping-preserves-independence
- embedded assets/random-variables/pmf.png and cdf.png (copied from the georgerowlands.ch repo)
- cross-links: [[probability-spaces]] (measurability/sigma-algebra, continuity-from-above, monotonicity), [[conditional-probability]] (conditional RV), [[independence]] (independence of RVs); forward refs to expectation/joint-distributions left as plain prose until those pages exist
- DEFERRED to next turns (still to ingest from this note + the other two provided files): named distributions (Bernoulli/Binomial/Geometric/Poisson/Hypergeometric, Uniform/Exponential/Normal), constructing RVs (Kolmogorov existence + inverse-transform sampling); then expectationVarianceCovariance.md and jointDistributions.md
- tags: [math, probability, theory]; updated index.md Probability section
- lint clean; browser-verified

## [2026-07-03] ingest | Named distributions (one page per distribution)

- created 8 distribution concept pages from src:031f9dd750, per user decision "one per distribution": bernoulli-distribution, binomial-distribution, geometric-distribution, poisson-distribution, hypergeometric-distribution, uniform-distribution, exponential-distribution, normal-distribution
- each page: definition + PMF/PDF, CDF, mean/variance (with short self-contained derivations where clean: Bernoulli X^2=X, uniform integrals, exponential/geometric via survival, Poisson mean by index shift), plus the distinctive property of each (binomial additivity via Vandermonde, geometric+exponential memorylessness proofs, Poisson as binomial limit + sums-to-1 via e^lambda series, normal closed-under-linear-combinations + standard normal/z-score/three-sigma)
- translated the Hypergeometric section from the source's German into English: Hyp(N,M,n), PMF binom(M,k)binom(N-M,n-k)/binom(N,n), mean nM/N, variance with the finite-population correction (N-n)/(N-1), contrast with the with-replacement binomial, lotto 6/49 example (P(4 matches) ~ 0.097%)
- correction: source's misprint example stated ~0.0378 for P(X=10) under Poi(10); recomputed to ~0.125 (the actual value/mode)
- cross-link cluster: bernoulli <- binomial <- {geometric, poisson}; poisson <-> exponential (count vs waiting time); geometric <-> exponential (discrete vs continuous memoryless); hypergeometric vs binomial (without vs with replacement); all into [[random-variables]], plus [[binomial-coefficient]]/[[combinatorics]]/[[factorial]] where used
- converted several cross-page `page#anchor` markdown links to `[[wikilink|alias]]` form (vault idiom); mean/variance derivations that live in the not-yet-written expectation page are stated with brief inline justification rather than dangling links
- STILL DEFERRED: constructing-random-variables (Kolmogorov existence + inverse-transform); expectationVarianceCovariance.md; jointDistributions.md
- new "### Distributions" subsection in index.md; tags [math, probability]
- lint clean; browser-verified

## [2026-07-03] ingest | Constructing RVs + expectation/variance/covariance set

- finished the random-variables note with constructing-random-variables (Kolmogorov existence theorem, canonical {0,1}^N coin space -> Uniform(0,1) via binary expansion, inverse-transform sampling with :::proof P(F^{-1}(U)<=x)=F(x), exponential sampling example X=-ln(1-U)/lambda)
- copied src:a18d1c4d20; split it into 5 focused pages
- expectation: definition (discrete/continuous, positive/negative parts), LOTUS (+:::proof), linearity (no independence needed, :::proof + binomial-mean application), monotonicity, tailsum formula (:::proof + the "each unit contributes to every threshold it clears" intuition, resolving the source's confusion todo; geometric mean 1/p), products under independence (:::proof, converse-fails note), moments + why the mean alone underdetermines a distribution
- variance: def + MAD-vs-squared motivation, E[X^2]-(E[X])^2 (:::proof), constant=0, transform rules Var(aX+b)=a^2Var, variance of independent sums (:::proof, cross-term = covariance), die/binomial examples
- covariance: Cov=E[XY]-E[X]E[Y], Cov(X,X)=Var, sign reading, Var(X+Y)=Var+Var+2Cov, independent=>Cov=0 but converse fails (uniform[-1,1], Y=X^2 :::example), Pearson correlation in [-1,1] (linear only)
- conditional-expectation: E[X|Y=y] and E[X|Y] as a random variable, law of total expectation/tower (:::proof) with the random-sum S~ over N~Poisson example (E[S]=p*lambda), law of total variance/Eve's law (:::proof) with Var(S)=lambda*p (random sum of Bernoullis is Poisson)
- concentration-inequalities: Markov (:::proof via indicator), Chebyshev (:::proof via Markov on (X-EX)^2, height example vs true normal ~13%), Jensen (:::proof finite support; |EX|<=E|X| links absolute-value, (EX)^2<=E[X^2] gives Var>=0), Chernoff (MGF/exponential-Markov, exponential decay for independent sums)
- corrections vs source: source's covariance section wrote Var(X+Y)=Var+Var+Cov (missing the factor 2, though its own example used 2); wrote the correct +2Cov everywhere
- cross-links: this set ties back into all the distribution pages (means/variances) and forward into each other; heavy use of [[expectation]]/[[variance]]/[[independence]]/[[conditional-probability]]
- STILL DEFERRED: jointDistributions.md (-> joint-distributions)
- new "### Summary statistics" subsection in index.md (+ constructing-random-variables under Distributions); tags [math, probability(, theory)]
- lint clean; browser-verified

## [2026-07-03] ingest | Joint distributions + Chernoff proof (completes the probability track)

- copied src:1658776363; created concept: joint-distributions (discrete joint PMF + joint CDF + two-coins vs (X,X) tables, marginals/sum rule + joint-determines-marginals-but-not-vice-versa, conditional distributions + product/chain rule, independence factorization + conditional independence for Bayesian networks/Naive Bayes, multivariate LOTUS with E[X+Y]=7, continuous joint density + marginals + the uniform-square-independent vs uniform-disk-dependent :::example with the semicircle marginal 2/pi sqrt(1-x^2))
- expanded concentration-inequalities Chernoff section per user request: added the formal bound P(X>=a) <= inf_t e^{-ta} M_X(t) with a :::proof (increasing exponential + Markov, holds for all t so minimize) and the MGF-factorizes-over-independent-sums argument for exponential tail decay (source had only an empty "What dis?" stub)
- cross-links: joint-distributions into [[random-variables]], [[conditional-probability]], [[independence]], [[expectation]], [[covariance]], [[probability-spaces]]
- this completes ingestion of the provided probability/statistics garden notes (probabilitySpaces, conditional/independence, randomVariables + all distributions + constructing, expectationVarianceCovariance, jointDistributions); remaining garden files in that folder (correlation, estimators, largeSamples, hypothesisTests, markovChains, etc.) not yet provided
- tags [math, probability]; updated index.md
- lint clean; browser-verified

## [2026-07-03] ingest | Correlation note

- copied src:06a18ab7a9 and its useful source figures into assets/correlation/
- created concept: correlation, covering Pearson correlation as standardized covariance, the [-1,1] bound via Cauchy-Schwarz, a corrected GPA/SAT worked example, correlation vs causation, nonlinear blind spots, outlier sensitivity, Spearman rank correlation, correlation matrices, and a short note that cross/autocorrelation deserve a separate time-series page
- corrected issues from the garden source while synthesizing: fixed the Pearson shortcut formula and the GPA/SAT arithmetic, replaced todo placeholders with explanations/figures, and kept the unfinished R-squared/time-series material as future scope rather than reader-facing stubs
- updated covariance.md to focus on covariance and link out to [[correlation]], and updated index.md under Summary statistics

## [2026-07-03] ingest | Multivariate Gaussian (+ joint-distributions already covered)

- user re-sent jointDistributions.md (already ingested as joint-distributions last turn) and multiVariateGaussian.md; jointDistributions needed no new page, just wove in a forward link to the multivariate Gaussian
- created concept: multivariate-gaussian (curse of dimensionality motivation 2^n-1 params; the N(mu,Sigma) density + Mahalanobis quadratic form + elliptical level sets; mean vector + covariance matrix, O(n^2) params via symmetry; Sigma symmetric PSD, PD needed for invertibility/eigenvalues>0/degenerate; precision matrix Lambda=Sigma^-1 and conditional independence Lambda_ij=0; isotropic sigma^2 I; uncorrelated=>independent for Gaussians via diagonal-Sigma factorization; Gaussian marginals (drop blocks) and conditionals (mu_{A|B}, Sigma_{A|B} formulas, mean shifts by correlation, covariance shrinks and is data-independent); affine closure Y=AX+b -> N(Amu+b, A Sigma A^T) with :::proof; conditional linear Gaussian -> linear regression + Kalman filters)
- copied src:04fb52557e and 2 figures: assets/multivariate-gaussian/covariance-shapes.png (Andrew Ng's Sigma=I vs off-diagonal contours) and marginal-conditional.png (joint/marginal/conditional overlay)
- cross-links: multivariate-gaussian <-> [[normal-distribution]] (univariate special case, added back-link), [[covariance]] (covariance matrix, added back-link noting uncorrelated=>independent reverses for Gaussians), [[joint-distributions]] (added forward link), plus [[variance]], [[expectation]], [[independence]]
- notation: vectors/matrices bold per style guide, transpose \top; eigenvalues/linear-regression/Kalman mentioned in prose (no pages yet); tags [math, probability, linear-algebra]
- removed a stray "Symbols follow [[style-guide]]" meta-sentence per the standing rule (no style-guide citations in note prose)
- updated index.md Probability section; lint clean; browser-verified

## [2026-07-03] ingest | Markov chains

- copied src:edcb231150 + 2 figures (assets/markov-chains/chain-generic.png birth-death walk, weather-graph.webp the 3-state graph)
- created concept: markov-chains (deterministic vs stochastic processes; Markov property/memorylessness with the coin-flip and multi-day-weather non-example; transition matrix p_ij, time-homogeneous, row-stochastic, random-walk-on-a-graph interpretation; distribution evolution q^(n+1)=q^(n)P via total probability -> q^(n)=q^(0)P^n; stationary distribution pi=piP as left eigenvector of eigenvalue 1)
- FILLED the source's todos with standard theory: convergence for regular chains (irreducible + aperiodic <=> some P^k>0 all-positive => unique stationary + convergence from any start, Perron-Frobenius spectral reason), detailed balance/reversibility pi_i p_ij = pi_j p_ji => stationary, PageRank (stationary dist of link random walk + teleport for regularity), MCMC (design a chain with target as stationary dist via detailed balance), learning by MLE transition counts + n-gram/bigram connection; left HMMs as a :::note pointer (separate large topic) rather than fabricating forward/Viterbi/Baum-Welch
- CORRECTION: source's transition matrix Cloudy row (0.3,0.4,0.3) contradicted its own bullet list AND the weather graph (0.4,0.4,0.2); used the graph-consistent matrix, which also gives the clean stationary pi=(0.6,0.2,0.2) (verified pi=piP by hand)
- cross-links: [[random-variables]] (stochastic process = family of RVs), [[probability-spaces]], [[conditional-probability]] (Markov property + total probability for the q update), [[geometric-distribution]] (memorylessness), [[language-modeling]] (n-grams/bigrams as Markov models, cross-domain into ML); eigenvalues/PageRank/diffusion in prose (no pages)
- tags [math, probability, linear-algebra]; updated index.md; lint clean; browser-verified

## [2026-07-03] ingest | Estimators + large samples (5 pages, user asked for clearer flow + strong MLE)

- copied src:1eb4354235 + src:bec9bf0412; split into 5 focused, heavily-linked pages with rewritten flow/intuition (user flagged low confidence in these notes)
- estimators: sample/model P_theta/parameter framework, estimator T as a random variable vs the estimate hat-theta, tea-lady two-estimator example, bias, MSE = Var + Bias^2 (:::proof), consistency, and the sample-variance n-1 story (plug-in (1/n) biased with E=(n-1)/n sigma^2 :::proof, unbiased S^2=(1/(n-1))..., :::note bias-variance tradeoff / unbiased-isn't-always-best)
- maximum-likelihood-estimation (priority, worked out carefully): likelihood function, a crisp probability-vs-likelihood :::info box, authored likelihood-curve.svg (theta^2(1-theta) peaking at 2/3 for data (1,0,1)), log-likelihood + the differentiate/solve recipe, FULL Bernoulli derivation (MLE = sample mean) and FULL normal derivation (mu-hat = sample mean, sigma^2-hat = plug-in variance, flagged biased -> estimators), properties (consistency/asymptotic normality/efficiency/Cramer-Rao), and MLE-in-ML (neg-log-likelihood = cross-entropy, links [[language-modeling]])
- convergence-of-random-variables (placed first per the source's own suggestion): almost sure -> in probability -> in distribution hierarchy with vivid intuition + which limit theorem uses which
- law-of-large-numbers: WLLN (in probability) + SLLN (a.s.), WLLN :::proof via Chebyshev, coin flips-needed example, Monte Carlo integration as I=E[g(U)] with the pi example reframed as an area/indicator expectation (addresses the source's "I'm not seeing the integral" todo); authored monte-carlo-pi.svg
- central-limit-theorem: 1/sqrt(n) fluctuation shrinkage, the standardization Z_n and WHY we rescale (the source's flagged confusion), the general CLT (converges in distribution to N(0,1)), the 95% range example, and the de Moivre-Laplace binomial approximation + continuity correction (translated from the source's German) with the 1000-dice-sixes example (~0.925 vs exact 0.9265)
- corrections/improvements: renamed the source's "momentum estimator" -> plug-in/moment estimator; cleaned the normal sigma^2 differentiation; cut the verbose 7-step list into narrative
- back-links added so it's woven in: normal-distribution -> [[central-limit-theorem]], probability-spaces + expectation -> [[law-of-large-numbers]]; forward/cross links among the 5 and into [[concentration-inequalities]] (Chebyshev), [[variance]], [[expectation]], [[bernoulli-distribution]], [[normal-distribution]], [[uniform-distribution]], [[binomial-distribution]], [[joint-distributions]], [[random-variables]]
- new "### Limit theorems and statistics" index subsection; tags [math, probability, theory]; DEFERRED: confidenceIntervals, hypothesisTests, queueingTheory, simulating, convolution, powerLaw, counterfactualInvariance
- lint clean; browser-verified

## [2026-07-08] policy | No hand-drawn SVG plots; regenerate offending figures from real computation

- new binding rule (user): data/function plots must never be hand-authored as SVG (imprecise, easily hallucinated). Recorded in style-guide.md (new "## Figures and plots" section) and CLAUDE.md (Figures workflow): SVG is for schematic diagrams only; plots must come from real computation in priority order — (1) use a source/user-provided image as-is, (2) a notebooks/ cell embedded via the directive, (3) a one-time Python/matplotlib PNG into assets/<slug>/
- audited all 24 authored SVGs: diagrams (automata/Turing/beam/pumping schematics, Venn, confounder DAG, stars-and-bars, kv-cache, pipeline, word2vec parallelogram, joint-distributions/square-vs-disk geometric regions) are fine; found 4 plot violations
- regenerated the 4 as precise matplotlib PNGs (one-time python via the notebooks uv env; script in scratchpad): maximum-likelihood-estimation/likelihood-curve (exact theta^2(1-theta), peak 2/3), law-of-large-numbers/monte-carlo-pi (3000 REAL uniform random points, shows the actual estimate ~3.115), glove-2014/weighting-function (exact min((x/xmax)^0.75,1)), positional-encoding/binary-to-sinusoids (exact square waves + np.sin sinusoids). Two were my recent hand-drawn SVGs, two pre-existing (glove, positional-encoding)
- swapped the 4 embeds .svg->.png and deleted the 4 old SVGs; sync + lint clean (63 pages); browser-verified all 4 pages load the PNGs with no broken images

## [2026-07-03] edit | Remove "Estimating a chain from data" from markov-chains

- per user: dropped the MLE/transition-counts + n-gram section (and its [[language-modeling]] link) since estimators aren't covered yet and the user wants a fuller MC-specific treatment later; kept the HMM :::note pointer. Page still links [[random-variables]]/[[probability-spaces]]/[[conditional-probability]]/[[geometric-distribution]]; lint clean
- ran a small style sweep over mathematics concept prose to remove semicolon splices in the touched probability/statistics cluster
- added assets/joint-distributions/square-vs-disk.svg and embedded it in joint-distributions.md to make the square-vs-disk dependence example visual

## [2026-07-06] refactor | Sidebar navigation and track folders

- created `vault/navigation.json` as the single source for the site sidebar and notes-page ordering; groups now follow reader progression instead of alphabetical order, with an `unlisted/` fallback for pages not yet placed in the config
- moved concept pages into reader-facing track folders: machine-learning/{natural-language-processing,embeddings,transformers}, mathematics/{foundations,probability-statistics}, and computer-science/theory-of-computation; filenames/slugs stayed unchanged, so wikilinks and routes remain stable
- updated concept image embeds from `../../assets/...` to `../../../assets/...` after the one-level folder move, and documented the new navigation and asset-path convention in CLAUDE.md
- made the left sidebar its own bounded scroll container so wheel scrolling over the nav scrolls the nav before the page body

## [2026-07-08] ingest | Recurrent networks: RNNs and LSTMs (colah)

- saved raw source src:8dd387a22b (Christopher Olah, "Understanding LSTM Networks", 2015); fixed the clipping's mojibake to clean apostrophes/quotes/ellipses while keeping the text faithful
- new track folder machine-learning/recurrent-networks/ (placed before transformers in navigation.json, matching the RNN -> attention -> transformer reader progression)
- created concept: recurrent-neural-networks (the loop + unrolling, shared-weight chain, h_t = tanh(W_h h_{t-1} + W_x x_t + b), backprop through time, short- vs long-term dependency examples, and an :::info deriving the vanishing/exploding gradient from the product of Jacobians dh_t/dh_k)
- created concept: long-short-term-memory (cell-state conveyor belt + three gates; full step-by-step with the standard equations the colah post only draws — forget f_t, input i_t + candidate c~_t, additive update c_t = f_t (.) c_{t-1} + i_t (.) c~_t, output o_t and h_t = o_t (.) tanh c_t; a "why it beats vanishing gradients" section on the constant error carousel dc_t/dc_{t-1} ~ diag(f_t); variants: peepholes, coupled gates i=1-f, GRU)
- ADDED math the source states only in prose/diagrams: the vanilla RNN recurrence, the six LSTM gate/state equations, and the gradient-product argument; used style-guide notation (bold-lowercase vectors, bold-uppercase weight matrices, \odot for elementwise) and noted the diagrams write the cell state as C_t
- downloaded 16 source diagrams as-is (schematic architecture figures, so used per the no-hand-drawn-plots rule): 5 into assets/recurrent-neural-networks/, 11 into assets/long-short-term-memory/
- cross-links: recurrent-neural-networks <-> long-short-term-memory, both -> [[attention]]/[[transformer]] (the "next step") and [[language-modeling]]; added back-links from attention.md ("recurrent layer") and transformer.md ("recurrent models") to [[recurrent-neural-networks]]
- tags [architecture, training]; new "### Recurrent networks" index section; lint clean (65 pages)

## [2026-07-08] ingest | CS230 RNN cheatsheet (mostly corroborates; filled a few gaps)

- saved raw source src:a9615966ac (Amidi & Amidi, Stanford CS230); de-mojibaked and flattened the image/equation tables to text
- MOST of the cheatsheet was already covered by deeper pages, so no new pages: word2vec/skip-gram/negative-sampling/glove, word-embeddings (one-hot, embedding matrix E, cosine similarity), language-modeling (perplexity, n-gram, conditional LM), beam-search (beam width, length normalization). Verified no contradictions.
- enriched recurrent-neural-networks.md with genuinely-new material: "Input and output shapes" (the five topologies one-to-one/one-to-many/many-to-one/many-to-many aligned+unaligned with T_x,T_y and the 5 diagrams), "Bidirectional and deep RNNs" (BRNN + DRNN with diagrams), and a gradient-clipping paragraph + figure folded into the vanishing/exploding-gradient discussion (clipping fixes exploding, not vanishing -> motivates LSTM)
- enriched long-short-term-memory.md GRU variant with its actual equations (update gate z, reset/relevance gate r, candidate h~, h_t = (1-z)(.)h_{t-1} + z(.)h~) in the page's own h/c notation, and the observation that GRU's update is the coupled-gate form on a merged state, so LSTM generalizes GRU
- downloaded 9 CS230 figures into assets/recurrent-neural-networks/ (5 topologies, bidirectional, deep, gradient-clipping); did NOT use their gru/lstm dependency diagrams (colah's already illustrate these) — briefly overwrote colah's gru.png by mistake and restored it
- added src:a9615966ac to the sources of both concept pages; expanded the RNN index entry
- DEFERRED (single-source, not central): BLEU score, t-SNE, seq2seq/encoder-decoder as its own page, the Bahdanau RNN-attention formula (dot-product [[attention]] already notes the additive precursor)
- lint clean (65 pages)

## [2026-07-08] ingest | Transfer learning (ETH Zurich, Large Language Models, part 2)

- source is a slide deck, so captured the PDF itself as the immutable visual source src:7be2edb99d (9.6 MB, 70 slides), not a text transcription (user: the slides are inherently visual); rendered figures straight from the slides with PyMuPDF (via `uv run --with pymupdf`), cropping tightly to exclude the lecturer's blue-pen annotations
- new track folder concepts/machine-learning/transfer-learning/ (ordered after transformers in navigation.json), 4 new concept pages:
- transfer-learning (hub): led with the concrete COMPUTER-VISION example per user (cars->trucks pretrain/finetune, feature reuse in early conv layers) before the NLP LM-pretraining paradigm; feature-extraction vs finetuning distinction; the encoder/decoder/encoder-decoder families table; T5 text-to-text + span-corruption/text-infilling (with figure); multilingual (mBERT/XLM-R/mT5); GLUE/SuperGLUE evaluation
- contextualized-word-embeddings: CoVe (MT-LSTM encoder reused as features, concat with GloVe) and ELMo (biLM, all-layers + learned task-specific softmax layer weights ELMo_k = gamma * sum s_j h_{k,j}); framed as the feature-based precursor bridging static [[word-embeddings]] -> [[bert]]
- bert: encoder MLM (15%, 80/10/10) + NSP, WordPiece score formula, [CLS]/[SEP]/segment+token+position input embeddings, 4 finetuning task shapes, base/large table, GLUE/SQuAD + ablation (NSP + bidirectionality both matter), BERT-as-feature-extractor layer table, and RoBERTa/ALBERT/ELECTRA variants (RTD figure)
- gpt: GPT-1 pretrain-then-finetune with Start/Delim/Extract input reformatting, GPT-2 zero-shot from scale (links [[gpt2-2019]]), GPT-3 in-context learning (zero/one/few-shot, no gradient updates, figure), decoder-vs-encoder contrast with [[bert]]
- figures: 8 slide crops (transfer-learning/{cars-to-trucks,t5-text-infilling}, contextualized-word-embeddings/{cove-improvements,elmo}, bert/{bert-input-embeddings,masked-language-modeling,electra}, gpt/in-context-learning) + 1 authored SVG multi-head-attention/head-combination.svg
- ENRICHED multi-head-attention.md per user (the head-combination step was underexplained): new "Combining the heads" section unpacking concat -> W^O (concatenation is bookkeeping, W^O learnedly blends heads so every output coordinate draws on all subspaces, more expressive than averaging), with the new head-combination.svg; kept the "representation subspaces" wording the user liked
- DEFERRED to the later paper-ingest pass: thin papers/ pages for CoVe, ELMo, BERT, RoBERTa/ALBERT/ELECTRA, GPT-1/3, T5 (user will ingest these papers next); concepts are covered now. Also deferred: parameter-efficient finetuning, prompting, RLHF, retrieval-augmented and multimodal LMs (later lectures in the course)
- updated index.md (new "Transfer learning and pretrained models" section) and navigation.json (new transfer-learning track)

## [2026-07-08] ingest | Illustrated GPT-2 (Alammar); mostly corroborates, added sampling + weight tying

- saved raw source src:d124aefb6f (Jay Alammar, 2019); de-mojibaked and condensed the image-heavy walkthrough to its prose
- MOST of the article was already covered by existing pages, so no duplication: decoder-only/masked self-attention ([[attention]] causal masking, [[multi-head-attention]], [[transformer]] decoder-only + FFN 4x), KV reuse at eval ([[kv-cache]]), token+positional input ([[positional-encoding]], [[word-embeddings]]), autoregression/next-token ([[language-modeling]]), GPT-2 scaling/zero-shot ([[gpt]], [[gpt2-2019]]), BPE ([[byte-pair-encoding]]). Verified no contradictions.
- NEW concept: sampling (sampling-based decoding, the sibling to beam-search's search-based decoding): why sample vs maximize (bland/repetitive argmax), temperature (z/T rescale, T->0 = greedy), top-k (GPT-2's top_k=40, k=1 = greedy), top-p/nucleus (adaptive cumulative-mass cutoff); figure sampling/top-k-output.png (Alammar output-scores illustration). tags [generative, transformer]
- ENRICHED language-modeling.md with a new "The output layer" section: h_i -> softmax(W_u h_i) over the vocab, and **weight tying** (W_u = E, as GPT-2 does; folds the two largest tables into one, saves params since V~50k); figure language-modeling/output-projection.png
- cross-links: beam-search intro now points to [[sampling]] as the non-search alternative; language-modeling -> [[beam-search]]/[[sampling]]; sampling -> [[beam-search]]/[[language-modeling]]/[[gpt]]/[[transformer]]
- added src:d124aefb6f to sources of sampling + language-modeling; index (Language models section) + navigation.json (NLP track, after beam-search) updated
- DEFERRED (single-source / already-covered-application): the block-evolution retelling, decoder-only for translation/summarization/music, the filing-cabinet QKV analogy (attention page already builds QKV intuition its own way)
- lint clean (70 pages)

## [2026-07-09] ingest+refactor | Illustrated Transformer figures; re-skin the transformer cluster in Alammar style

- motivation (user): the transformer-cluster figures were a stylistic mix (pastel matrices, a bright-cartoon set from garden-*, a low-res BertViz screenshot, paper screenshots, authored SVGs). Jay Alammar's Illustrated Transformer + Illustrated GPT-2 are one cohesive visual language covering the whole pipeline, and are higher quality. User chose a full re-skin.
- saved raw source src:ac3682e5b7 (Jay Alammar, 2018), condensed prose capture; src:d124aefb6f was already saved last session
- downloaded Alammar figures and swapped embeds:
  - attention.md: self-attention-it (the "it"->"The animal" viz, replaces word-relationships), qkv-vectors (replaces qkv-projections), matrix-qkv + matrix-formula softmax(QK^T/sqrt(dk))V (replace the bright-cartoon attention-mechanism), masked-scores from the GPT-2 post (replaces masked-attention). Dropped between-words (BertViz screenshot) and cross-attention.webp (bright-cartoon, no clean Alammar static equivalent) -> those sections are text-only now. Kept the paper's scaled-dot-product-attention.png.
  - multi-head-attention.md: added heads-qkv (per-head projection sets), replaced head-patterns.webp with heads-viz (multi-colour heads on "it"). KEPT the theme-aware head-combination.svg and the paper multi-head-attention.png per the plan.
  - transformer.md: encoder-decoder-stack (replaces encoder-decoder), encoder-layer-residual (replaces encoder-layer), output-softmax (replaces output-distributions), decoding.gif (replaces inference.gif). Kept the paper transformer-architecture.png.
  - residual-connections.md: added residual-layernorm figure (page previously had NONE).
  - language-modeling.md already used the Alammar GPT-2 output-projection figure (last session); gpt.md left as-is (its in-context-learning slide has no on-topic Alammar equivalent; GPT mechanics live in the transformer/attention pages).
- kept as deliberate exceptions to the re-skin: the two authored theme-aware SVGs (multi-head-attention/head-combination.svg, kv-cache/kv-cache.svg) since Alammar's are fixed white-bg raster, and the paper's canonical figures (transformer-architecture, scaled-dot-product-attention, multi-head-attention under assets/attention-2017/)
- deleted 11 orphaned old figures (word-relationships, qkv-projections, attention-mechanism, between-words, cross-attention.webp, masked-attention, head-patterns.webp, encoder-decoder, encoder-layer, output-distributions, inference.gif); added src:ac3682e5b7 to the sources of attention/multi-head-attention/transformer/residual-connections (+ src:d124aefb6f on attention for the mask figure)
- lint clean (70 pages); NOT yet browser-verified (big visual change - worth a look in the site)

## [2026-07-09] refactor | Dissolve transfer-learning folder; enrich gpt.md figures

- per user: removed the concepts/machine-learning/transfer-learning/ track and moved all four pages into transformers/ (bert, gpt, transfer-learning, contextualized-word-embeddings). Slugs unchanged so all [[wikilinks]] hold; new folder is the same depth so every ../../../assets embed and the asset folders are unaffected. navigation.json: dropped the transfer-learning section, appended the four pages to the transformers track (after kv-cache). index.md topical sections left as-is (they catalog by topic, not folder).
- visual pass over the Illustrated GPT-2 figures vs current pages (user asked): gpt.md was the weak spot, its lone figure (in-context-learning.png) is a lecture slide with the lecturer's green pen circle still on it. Added three on-style Alammar GPT-2 figures: decoder-only-stack (stack of decoder blocks, up to 1024 positions) in the intro, gpt2-sizes (the four sizes, 12-48 blocks / 768-1600 width) in the GPT-2 section, self-vs-masked-attention in the decoder-vs-encoder section. Added src:d124aefb6f to gpt.md sources.
- skipped decoder-only-translation and input+positional GPT-2 figures (duplicate language-modeling/positional-encoding content); kept the green-circled in-context-learning slide (no Alammar equivalent, GPT-3 concept). bert.md still uses 3 lecture-slide crops; a proper restyle would need ingesting "The Illustrated BERT" (noted as future work).
- lint clean (70 pages)

## [2026-07-09] ingest | Illustrated BERT + Visual Guide to BERT (Alammar); content + figure reskin

- saved two raw sources: src:e99b21bf44 and src:0dd9d4578e (both Jay Alammar), condensed-prose captures
- MOSTLY already covered: bert.md (encoder, MLM/NSP, [CLS], WordPiece, sizes, feature extraction, RoBERTa/ALBERT/ELECTRA), contextualized-word-embeddings.md (ELMo), gpt.md (OpenAI transformer = decoder LM), transformer.md. Verified no contradictions.
- NEW content (not just figures, per user):
  - transfer-learning.md: added ULM-FiT (2018) paragraph, the method that established LM-pretrain-then-finetune for NLP (discriminative LRs, slanted triangular schedule, gradual unfreezing); framed ELMo=features + ULM-FiT=finetuning discipline, both inherited by [[bert]]/[[gpt]]. Was uncovered anywhere.
  - bert.md: added DistilBERT to Variants with a brief **knowledge distillation** explanation (teacher/student, softened outputs, ~40% smaller / ~60% faster / ~97% perf; folded distillation in rather than a separate thin page). Added a feature-extraction :::example: frozen DistilBERT [CLS] sentence embedding -> logistic regression on SST-2 (~81% vs finetuned 90.7 DistilBERT / 94.9 BERT / 96.8 SOTA).
- FIGURE reskin of bert.md (addresses the earlier "bert still uses lecture-slide crops" flag): visually inspected each Alammar figure first. Replaced masked-language-modeling slide -> mlm-masked; added nsp, bert-tasks, feature-extraction (6-choices, matches the existing F1 table), and distilbert-classifier (in the example). KEPT the token+segment+position input slide (no Alammar equivalent) and the electra slide (post-dates the Illustrated BERT article). Deleted the orphaned masked-language-modeling.png. Reordered the variants list (DistilBERT before ELECTRA) so the ELECTRA figure stays adjacent to its bullet.
- sources updated on bert.md (both articles) and transfer-learning.md (illustrated-bert); index bert descriptor now lists DistilBERT. lint clean (70 pages)

## [2026-07-09] ingest | Illustrated Word2vec (+ Illustrated Transformer already done); Alammar-intuition enrichment pass

- Illustrated Transformer was already ingested (raw source + cluster figure reskin + content); no new work needed there.
- saved raw source src:82e4796082 (Jay Alammar). word2vec is already deeply covered (word-embeddings, word2vec, negative-sampling, pointwise-mutual-information + 5 papers), so this was enrichment, not new pages.
- NEW content:
  - word2vec.md: "## Beyond words" section (item embeddings / recommendations: treat a user's item sequence as a sentence; Airbnb/Alibaba/Spotify/Anghami; nearest-neighbour = "more like this"). window-size nuance (small 2-15 -> interchangeable incl. antonyms; large 15-50 -> topical relatedness) + neg-sample counts.
  - negative-sampling.md (had ZERO figures): added the reframe-as-binary-classification figure + the negative-examples dataset figure, plus a sentence on the yes/no reframing.
  - word-embeddings.md: color-coded king/man/woman figure + a "cosine works in any dimension" :::example using the Big Five personality vector intuition.
- FIGURES (Alammar word2vec, visually inspected): assets/word-embeddings/{word-vectors-colored,personality-cosine}, word2vec/embedding-context-matrix, negative-sampling/{reframe-classification,negative-sampling}.
- ENRICHMENT PASS (user: pull good wordings/intuitions from the illustrated articles into concept pages even when they're refinements, not just net-new): attention.md (self-attention as the job an RNN hidden state does, but reaching any position in one step; links [[recurrent-neural-networks]]); transformer.md (each token flows its own path, paths interact only in self-attention, so the FFN step is fully parallel); transfer-learning.md ("NLP's ImageNet moment" bridge from the vision example); bert.md ([CLS] learns a sentence-wide representation via NSP, which is why it works as a pooled sentence embedding).
- Verified already-covered intuitions and did NOT duplicate: kv-cache (recompute/reuse), positional-encoding (sine/cosine interweave + extrapolation), contextualized-word-embeddings (polysemy via a "play" example), attention (QKV = differentiable database lookup, already there, so skipped the filing-cabinet retelling), beam-search.
- sources updated (illustrated-word2vec on word-embeddings/word2vec/negative-sampling). lint clean (70 pages)

## [2026-07-09] ingest | CoVe (Learned in Translation: Contextualized Word Vectors, McCann et al. 2017)

- fetched src:fc42d8e01b + LaTeX source (wiki fetch 1708.00107); read the full split source (abstract/intro/background/translation/transfer/downstream/data/experiments)
- created thin paper page papers/cove-2017.md: MT-encoder transfer (ImageNet-CNN analogy), CoVe(w)=MT-LSTM(GloVe(w)) with the encoder frozen, concat [GloVe;CoVe], BCN (classification) + DCN (QA) downstream models, MT-Small/Medium/Large -> CoVe-S/M/L, results (SST-5 53.7 + SNLI 88.1 SOTA at the time, SQuAD 79.9 F1), and CoVe vs skip-thought
- converted figure1.pdf (the train-MT-encoder -> transfer-to-task-specific-model schematic) to assets/cove-2017/architecture.png via PyMuPDF (vector PDF rendered at 4x); other paper figs (BCN arch, the two bar charts, MT-data trend) left unconverted since the concept page already shows the GloVe-vs-CoVe chart from the lecture crop
- enriched concepts/.../contextualized-word-embeddings.md (now under transformers/ after the folder consolidation): fixed the CoVe year 2018->2017 and linked [[cove-2017]]; added the ImageNet-CNN motivation, MT-LSTM specifics (attentional En->De seq2seq, fixed GloVe input, frozen encoder, 600-dim), and the "more MT data -> more downstream benefit" finding; added [[cove-2017]] to sources
- updated index.md (Papers) and navigation.json (papers list); the 4 transfer-learning concept pages now live in concepts/machine-learning/transformers/ per the user's reorg, and nav lists them in the transformers group
- follow-up (user): swapped the lecture-screenshot result chart for the paper's own vector figures (cleaner originals) — converted cove_glove.pdf -> assets/cove-2017/cove-vs-glove.png (in the concept page) and cove_char.pdf -> cove-vs-char.png (in the paper page, backing the CoVe-vs-char complementary point); deleted the unused assets/contextualized-word-embeddings/cove-improvements.png crop

## [2026-07-09] ingest | ELMo (Deep Contextualized Word Representations, Peters et al. 2018)

- fetched src:d3859b3adb + LaTeX source (wiki fetch 1802.05365); read the full single-file source incl. appendix
- created thin paper page papers/elmo-2018.md: deep = learned task-specific weighting of ALL biLM layers (vs CoVe/TagLM top-layer), the ELMo_k = gamma * sum s_j h_{k,j} equation, character-CNN biLM (no fixed vocab, OOV-robust; L=2 biLSTM 4096u/512proj + residual), jointly-trained fwd/bwd LM with tied token+softmax, 1B Word Benchmark (ppl 39.7), freeze+concat at input (and output for SNLI/SQuAD); results table (6 tasks, all new SOTA, SQuAD +4.7 vs CoVe +1.8, SST-5 beats CoVe); analysis (layer specialization: WSD favors top layer, POS favors first; biLM beats CoVe on both intrinsic probes) and sample efficiency (SRL best in 10 epochs vs 486; 1% data ~ baseline 10%)
- converted elmo_training_set_size.pdf -> assets/elmo-2018/training-set-size.png (4x vector render) for the paper page; left weight_visualization.pdf unconverted (secondary analysis, described in prose)
- enriched contextualized-word-embeddings.md ELMo section: linked [[elmo-2018|Peters et al. 2018]], added the character-CNN input (OOV handling) and the tied token/softmax-across-directions nuance; added [[elmo-2018]] to sources
- updated index.md (Papers) and navigation.json (papers list)

## [2026-07-09] ingest | BERT (Pre-training of Deep Bidirectional Transformers, Devlin et al. 2018)

- fetched src:5692a55147 + LaTeX source (wiki fetch 1810.04805, slug bert-2018 to match arXiv-year/elmo-2018 precedent; venue NAACL 2019); read abstract/intro/bert(model)/ablation/conclusion
- created thin paper page papers/bert-2018.md (concept page [[bert]] already deep from the lecture ingest, so kept the paper page as a view over it): the two-strategy framing (feature-based ELMo vs fine-tuning GPT, both unidirectional) and BERT's deep-bidirectional MLM/Cloze fix; base/large sizes, WordPiece 30k, MLM 80/10/10 + NSP, BooksCorpus+Wikipedia document-level; headline results (GLUE 80.5 +7.7, MultiNLI 86.7, SQuAD v1.1 F1 93.2, v2.0 83.1); ablations (bidirectionality crucial esp. SQuAD, NSP helps QA/NLI, scale helps even 3.6k-example MRPC, feature-based concat-top-4 within 0.3 F1 of fine-tuning)
- converted BERT_Overall.pdf (Figure 1, the pre-training + fine-tuning framework) -> assets/bert-2018/pretrain-finetune.png (4x); left the input-embeddings/comparisons/fine-tune figures unconverted (concept page already shows input embeddings from the lecture crop)
- enriched concepts/.../bert.md lightly (page was already comprehensive after the earlier illustrated-BERT enrichment): linked [[bert-2018|Devlin et al. 2018]], added WordPiece 30k vocab size, and a "Pretraining data" note (BooksCorpus 800M + Wikipedia 2500M, document-level); added [[bert-2018]] to sources
- updated index.md (Papers) and navigation.json (papers list). NOTE existing minor number difference left as-is: concept page cites GLUE-large avg 81.9 (lecture/dev), paper page cites the abstract's official GLUE score 80.5 (different aggregation) -- both defensible, flagged here rather than forcing one

## [2026-07-09] ingest | GPT-1 (Improving Language Understanding by Generative Pre-Training, Radford et al. 2018)

- NOT on arXiv (OpenAI preprint PDF); downloaded via curl to src:eb81a65e08 (541 KB, 12 pages). No LaTeX source, so read the paper VISUALLY: rendered all 12 pages to PNG with PyMuPDF and read them, transcribing formulas and Table/Figure content by eye (poppler/pdftoppm not installed, so the Read PDF path was unavailable)
- created thin paper page papers/gpt1-2018.md: generative pre-training + discriminative fine-tuning + task-aware traversal-style input transformations (minimal arch change); pretraining objective L1, decoder eqs (h0=UWe+Wp, weight-tied softmax(hn We^T)), fine-tune head + auxiliary LM L3=L2+lambda*L1 (lambda=0.5); model spec (12 layers, 768-d, 12 heads, FFN 3072, BPE 40k merges, GELU, learned pos, BooksCorpus, ppl 18.4); input transforms per task (entailment [p $ h], similarity both orderings added, QA/MC [z;q;$;a_k]); results (SOTA 9/12, GLUE 72.8 vs 68.9, +8.9 Story Cloze / +5.7 RACE / +1.5 MultiNLI); analysis (each transferred layer helps up to 9% MNLI; no-pretraining -14.8%; LSTM -5.6; zero-shot heuristics grow with pretraining -> foreshadows GPT-2)
- figure: cropped Figure 1 (decoder stack + the 4 task input transformations) from page 4 via PyMuPDF clip -> assets/gpt1-2018/architecture.png (4.5x), caption trimmed out
- enriched concepts/.../gpt.md GPT-1 section: linked [[gpt1-2018|Radford et al. 2018]], added the auxiliary LM objective and the ablation punchline (pretraining critical, Transformer>LSTM) + the zero-shot-seed bridge to GPT-2; added [[gpt1-2018]] to sources
- updated index.md (Papers) and navigation.json (papers list); math authored in KaTeX-safe form (bold matrices W_e/W_p/W_y, \top, \mathrm{softmax}, \mathrm{block} to avoid transformer_block underscore-in-\text issues)

## [2026-07-09] enrich | Deeper concept content from the ingested papers (user: papers should deepen concepts, not just add thin paper pages)

- contextualized-word-embeddings (ELMo): added the biLM JOINT training objective as a display formula (sum of forward + backward log-likelihood with shared token/softmax params, separate LSTMs) -- was prose-only; and made layer specialization concrete (top layer wins WSD/semantics, first layer wins POS/syntax, biLM beats CoVe on both probes)
- created concept knowledge-distillation (was only name-dropped in bert.md DistilBERT): teacher/student, why soft targets carry "dark knowledge", temperature-softened softmax q_i=exp(z_i/T)/sum, the combined loss L = alpha*CE(hard) + (1-alpha)*T^2*KL(soft), and DistilBERT as the application (6-layer student, MLM+distill+cosine, ~40% smaller/~60% faster/~97% perf); authored assets/knowledge-distillation/distillation.svg (teacher soft targets vs one-hot label both supervising the student). Linked it from bert.md's DistilBERT bullet (trimmed the now-redundant general explanation)
- language-modeling: added "As a self-supervised pretraining objective" section synthesizing the ingested cluster -- causal LM ([[gpt]]), masked LM with the sum_{i in M} log p(s_i | s_\M) formula ([[bert]]), bidirectional LM ([[contextualized-word-embeddings]]/ELMo), span corruption ([[transfer-learning]]/T5); notes the generate-vs-understand split
- NOTE: weight tying was NOT added to transformer.md as originally planned -- language-modeling.md already covers it (output layer section, W_u=E, attributed to GPT-2); avoided duplication
- updated index.md (knowledge-distillation under Transfer learning and pretrained models) and navigation.json (transformers group)

## [2026-07-09] ingest | GPT-2 visual/table/formula pass

- re-ingested src:d9d852e289 against the official OpenAI CDN PDF, reading all 24 pages visually as well as text: the autoregressive/task-conditioning formulas, Figure 1 scaling plots, Tables 1-6, Figures 4-5, and appendix sample tables 7-17
- rewrote papers/gpt2-2019.md with the task-as-text framing, corrected LM factorization, WebText/byte-BPE/model-size details, zero-shot benchmark table, memorization/generalization caveats, and appendix sample takeaways
- added assets/gpt2-2019/zero-shot-scaling.png from Figure 1 and enriched concepts/machine-learning/transformers/gpt.md with prompt formats, scale results, and evaluation caveats
- lint clean (75 pages)

## [2026-07-09] ingest | Law of total expectation proof snippet

- transcribed the user-supplied screenshot into src:66bdb4f9ac
- enriched conditional-expectation.md with the continuous-density tower-property derivation and the Fubini/Tonelli warning for the order-of-integration step
- lint clean (75 pages)
## [2026-07-10] enrich | Logits, teacher-forcing exposure bias, cross-attention (user Q)

- created concept logits.md (natural-language-processing track): definition as raw pre-softmax scores; the output-layer computation z = W_u h; why the name (logit function = inverse sigmoid = log-odds, Berkson 1944, probit analogy), binary case exact and multi-class loose because softmax is shift-invariant (z_i - z_j = log-odds well defined, individual z_i only up to a constant); why operate on logits (temperature, -inf masking, log-sum-exp numerical stability / cross-entropy-with-logits). Authored assets/logits/logits-pipeline.svg (hidden state -> linear/unembedding -> logits -> softmax -> probabilities, schematic boxes/arrows only, no plotted function)
- transformer.md: added the exposure-bias caveat to the teacher-forcing section (train-on-true-prefixes vs generate-from-own mismatch, scheduled sampling, treated as known caveat at scale); linked [[logits]] from the output-layer sentence
- back-linked [[logits]] from language-modeling.md (token's logit) and sampling.md (next-token logits)
- NOTE: user also asked whether cross-attention is layer-wise; transformer.md already states the answer (top encoder output feeds every decoder layer's cross-attention, lines 24/26) so no change needed there
- updated index.md (Language models) and navigation.json (nlp group, after language-modeling)

## [2026-07-10] ingest | Ruder transfer learning overview

- captured the downloaded article as src:077c26b3cb
- rewrote transfer-learning.md's front half: replaced the cars/trucks example with a source-domain/source-task to target-domain/target-task framing, added the Pan and Yang-style domain/task definitions, shift taxonomy, ImageNet proxy-task intuition, domain adaptation, sim-to-real, and domain-confusion notes
- added assets/transfer-learning/source-target-transfer.svg as the new transfer-learning schematic and refreshed the index description
- lint clean (76 pages)

## [2026-07-10] refactor | Clarify language modeling, pretraining, and transfer

- moved the tokenizer-defined vocabulary into the opening definition; generalized the output layer across recurrent, Transformer, and other neural architectures while retaining the token-projection focus
- separated self-supervised pretraining objectives from downstream transfer, then reframed conditional language modeling as one downstream interface used by both supervised finetuning and frozen-model prompting
- lint clean (76 pages)

## [2026-07-10] enrich | Derive next-token NLL and perplexity

- derived sequence negative log-likelihood from the autoregressive product and showed that each term is exactly the cross-entropy against a one-hot next-token target
- rewrote perplexity as exponentiated average NLL and as the reciprocal geometric mean probability of the observed tokens, with a worked example
- connected evaluation perplexity to cross-entropy, entropy, and KL divergence; distinguished low perplexity from merely low model entropy and noted tokenizer-dependent comparability
- wiki lint clean (76 pages); site check and production build pass (the build retains unrelated KaTeX warnings for the cent endmarker on the Turing-machine page)

## [2026-07-10] refactor | Generalize tokenization examples

- removed the BERT, GPT-2, T5, and SentencePiece implementation examples from tokenization-pipeline.md; replaced them with generic normalization, pre-tokenization, whitespace-preservation, BPE, WordPiece, and Unigram descriptions
- clarified that pre-tokenization is optional and only creates hard merge boundaries when the subword model is applied independently within each pre-token
- replaced the confusing `Ġ` notation in conceptual BPE examples with `␠`; retained one explicit note that `Ġ` is GPT-2's internal printable mapping for the space byte, not a letter from the input
- lint clean (76 pages)

## [2026-07-10] refactor | Consolidate the BPE notebook

- replaced the hand-written Python block plus separate static and interactive notebook embeds on byte-pair-encoding.md with one interactive notebook embed
- rebuilt explore.ipynb around one embedded Shakespeare corpus and one self-contained code cell; each pair-counting, merge, training, and tokenization function is defined once and reused by the summaries, compression plot, examples, and slider
- preserved the previous demonstrations in the single stored output: corpus statistics and frequent words, initial pair counts, learned merges, example tokenizations, corpus-size curve, and interactive merge control
- updated the notebook tag examples in CLAUDE.md, style-guide.md, notebooks/README.md, and the site parser comment from the removed cell tags to bpe-implementation
- notebook execution and wiki lint clean (76 pages); site check and production build pass, including the static output and interactive hook

## [2026-07-11] refactor | Restore the hand BPE example and share live prerequisites

- restored the full by-hand tiny-corpus merge callout, the hand tokenization example, and the character-level unknown-token warning on byte-pair-encoding.md
- split explore.ipynb into corpus, implementation, example, and interactive cells; the executable example and widget now share one Shakespeare corpus, and the BPE algorithm is defined only once
- added `setup:` support to notebook embeds so a live cell can execute tagged prerequisite cells invisibly before the widget; extended Rust parsing/linting and tests for those dependencies
- expanded the widget controls to vary the merge budget, minimum pair frequency, and word to tokenize
- notebook execution, 16 Rust tests, wiki lint (76 pages), Svelte check, and production build pass

## [2026-07-11] refactor | Clean the BPE dataset and visible notebook cells

- replaced the embedded sample passage with the lead sections of five related Wikipedia articles loaded through the MediaWiki API, while keeping the hand-worked teaching corpus in the page callout
- moved Wikipedia retrieval, plotting boilerplate, and widget plumbing into helper cells; the visible corpus, example, and interactive cells now contain only the instructive inputs and calls
- use Sebastian Bleier's linked NLTK English stopword gist and show the ten most common words before and after filtering, followed by six initial merges, three tokenizations, and the corpus-size plot
- made the direct dataset load work in both Jupyter and browser Python, and execute live prerequisites with the invocation so setup failures cannot surface as an undefined widget class
- re-executed the notebook and verified the rendered payload; wiki lint (82 pages), Svelte check, and production build pass

## [2026-07-11] ingest | LoRA (low-rank adaptation)

- fetched arXiv:2106.09685 into src:e9a0d31287 and src:699a99a21c
- created concepts/machine-learning/transformers/low-rank-adaptation.md: the low-rank update $\Delta W = BA$, Gaussian/zero init and $\alpha/r$ scaling, the intrinsic-rank hypothesis, zero-latency weight merge vs adapters/prefix-tuning, which attention weights to adapt, the $\Delta W$-amplifies-$W$ analysis, and a GPT-3 parameter-count example
- hand-authored assets/low-rank-adaptation/lora-reparametrization.svg for the reparametrization schematic (the paper's other figures are pdf data plots; conversion tooling unavailable, so they were not embedded)
- created thin papers/lora-2021.md with the GPT-3 175B results table and takeaways
- cross-linked transfer-learning.md to the new parameter-efficient-adaptation paragraph; registered both new pages in index.md and navigation.json

## [2026-07-11] ingest | Adapters (parameter-efficient transfer)

- fetched arXiv:1902.00751 into src:7889e34caf and src:4d175dcb0d
- created concepts/machine-learning/transformers/adapter-tuning.md: the bottleneck adapter module ($2md+d+m$ params), near-identity initialization, insertion twice per Transformer layer, the compact/extensible framing vs feature-based transfer and finetuning, GLUE/17-task/SQuAD results, the higher-layer ablation, and the inference-latency contrast with LoRA
- hand-authored assets/adapter-tuning/adapter-architecture.svg (two-panel: layer integration + adapter internals; the paper's other figures are pdf data plots, not converted)
- created thin papers/adapters-2019.md with the GLUE results table and takeaways
- added reciprocal links: transfer-learning.md and low-rank-adaptation.md now link [[adapter-tuning]]; registered both new pages in index.md and navigation.json

## [2026-07-11] ingest | Parameter-efficient finetuning (ETH Zurich, Large Language Models)

- captured the "Parameter Efficient Finetuning" lecture slides into src:8c9686b240 (formulas transcribed from the slide images; the deck itself is not a fetchable arXiv source)
- created concepts/machine-learning/transformers/parameter-efficient-finetuning.md: the umbrella page, PEFT motivation (storage/serving, catastrophic forgetting, small-data overfitting) and a taxonomy covering top-layer finetuning, BitFit (bias-only), diff pruning ($\theta_{FT}=\theta_{LM}+\delta_{Diff}$), adapters, prefix tuning, and LoRA, with a comparison table
- created concepts/machine-learning/transformers/prefix-tuning.md: continuous prompting, the prefix piecewise $h_i$, per-layer prefix activations, the MLP reparameterization, results and limitations vs LoRA; with hand-authored assets/prefix-tuning/prefix-tuning.svg
- linked the two new pages from transfer-learning.md, adapter-tuning.md, and low-rank-adaptation.md; registered them in index.md and navigation.json

## [2026-07-11] enhance | Embedding pages: Illustrated-word2vec figures + general similarity

- word-embeddings.md: generalized "closeness" from cosine-only to a chosen similarity measure (cosine as the common default; dot product and Euclidean noted, linking word2vec/negative-sampling as the dot-product optimizers); added a king − man + woman colored-cell arithmetic heatmap beside the geometric parallelogram
- word2vec.md: replaced the CBOW/skip-gram PNG with a custom SVG (purple marks what the model predicts); added the skip-gram-with-negative-sampling training-step heatmap to the training section
- negative-sampling.md: added the SGNS training-step heatmap (input · candidates → sigmoid → target/error) after the worked example
- new figures rendered on light cards in the Illustrated-word2vec style (scripted so the arithmetic and dot-products are correct): assets/word-embeddings/word-arithmetic-heatmap.svg, assets/negative-sampling/sgns-step.svg, assets/word2vec/cbow-skipgram.svg; removed the replaced assets/word2vec-2013/cbow-skipgram.png
- wiki lint clean (82 pages); production build passes; all three figures verified rendering in a browser (light card, legible on the dark plate)

## [2026-07-11] enhance | Use the real Illustrated-word2vec figures

- fetched Jay Alammar's actual figures from the source (CC BY-NC-SA 4.0) instead of relying on scripted stand-ins; attribution stays via the existing sources: src:82e4796082
- word-embeddings.md: swapped the scripted arithmetic heatmap for the real king − man + woman ≈ queen figure (king-analogy-viz.png) and added the real gensim nearest-neighbours result (queen 0.85, then throne/prince/princess)
- word2vec.md: added the real skip-gram sample-generation figure (one center word → several pairs) and the real training-loop figure (target − prediction = error → update); kept the custom cbow-skipgram.svg (a custom SVG was requested for that one)
- negative-sampling.md: swapped the scripted heatmap for the real skip-gram-with-negative-sampling figure (skipgram samples + the negatives table)
- removed the now-unused scripted assets word-arithmetic-heatmap.svg and sgns-step.svg; wiki lint clean (82 pages); production build passes; all real figures verified rendering in-browser

## [2026-07-11] ingest | Deep Learning, NLP, and Representations

- preserved the supplied Chris Olah article byte-for-byte as src:da59f9489c
- created representation-learning.md: universality versus generalization, proxy objectives, reusable encoders, bilingual alignment, shared image-text spaces, zero-shot transfer, composition, and limitations
- created recursive-neural-networks.md: tree composition, the parent-state equation, phrase-level supervision, recursive versus recurrent computation, reconstruction, and the path to encoder-decoder models
- enriched word-embeddings.md with the corrupted-five-gram proxy-task intuition, transfer-learning.md with shared-space alignment, and recurrent-neural-networks.md with the recursive/recurrent distinction
- added latent-space.svg and tree-composition.svg as explanatory schematics, then registered both concepts in the index and navigation

## [2026-07-11] archive+enhance | Illustrated-article figures downloaded and integrated

- archived every figure from the Jay Alammar visual series into raw/articles/<slug>-images/ (CC BY-NC-SA 4.0): illustrated-word2vec (61), illustrated-transformer (37), illustrated-gpt2 (68), illustrated-bert (28), visual-guide-bert-first-time (23); fixed one spaced BERT filename that word-split into two 404s; noted each archive in its capture file
- negative-sampling.md: swapped the skipgram-negative-sampling figure for the complete real SGNS-step figure (word2vec-training-update.png: input/output/target -> dot product -> sigmoid -> error -> Embedding/Context row updates)
- language-modeling.md: added the real self-supervision sliding-window figure (sliding-window-dataset.png) to the self-supervised pretraining section; added src:82e4796082 as a source
- wiki lint clean (82 pages); both figures verified rendering in-browser. Transformer/BERT/GPT-2 figure integration still to do.

## [2026-07-11] enhance | Transformer-cluster gap figures (Illustrated Transformer)

- the transformer/attention/multi-head/bert/gpt pages were already richly illustrated from these articles; added figures only at genuine gaps
- positional-encoding.md: added the position-vector-plus-embedding figure (Je/suis/etudiant) to the "combining position with content" section; added illustrated-transformer as a source (the sinusoid heatmap is already covered by the page's notebook)
- attention.md: added the scalar self-attention walkthrough (q.k score -> divide by sqrt(d_k) -> softmax weights) to the Q/K/V section
- transformer.md: added the "inside one encoder layer" figure (self-attention sub-layer then feed-forward sub-layer) to the encoder-stacks section
- wiki lint clean (82 pages); all three figures verified rendering in-browser

## [2026-07-12] ingest | Tokenization (ETH Zurich, Large Language Models)

- captured the 34-slide deck as src:66632b8539 (immutable); tau/kappa maps, BPE codebook exercise, BPE dropout, implementations, the prompt-boundary numbers (Vieira et al. 2025)
- generalized tokenization-pipeline.md -> tokenization.md (git mv, title "Tokenization"); the old normalization/pre-tokenization content is now the "before the subword model" front end
- added to tokenization.md: intro framing (word vs char vs subword, OOV/[UNK]); a "Special tokens" section (BOS/EOS/UNK/PAD/MASK/CLS/SEP) with a dedicated "What [CLS] actually is" clarification; "One string, many tokenizations" (tau/kappa non-inverse, canonical tokenization, sum-over-tokenizations, P(Sigma*)<1) with a prompt-boundary warning callout; an "Inspecting a tokenizer" code demo (name_or_path, class, is_fast, vocab_size, special_tokens_map, backend model); and a closing advantages section
- authored assets/tokenization/tokenizer-detokenizer.svg (Sigma* -tau-> Delta* -kappa-> Sigma*, id arc); renamed assets/tokenization-pipeline -> assets/tokenization and de-narrowed pipeline.svg (dropped the "covered here" bracket)
- byte-pair-encoding.md: added "BPE dropout: sampling alternate segmentations" (Provilkov et al. 2020, subword regularization) and "Implementations in practice" (Gage 1994 / Sennrich 2016 lineage, WordPiece, GPT-1/2, SentencePiece, tiktoken, vocab 30K-256K); bumped updated date
- retargeted inbound [[tokenization-pipeline]] links -> [[tokenization]] in formal-languages, language-modeling, bert; updated index.md entry and navigation.json slug
- external papers (Vieira 2025, BPE-Dropout, SentencePiece) cited inline only, no papers/ pages added (per request)

## [2026-07-12] enhance | Modern tokenizer landscape in byte-pair-encoding

- tightened the "Implementations in practice" section to separate a vocabulary trainer (SentencePiece: Unigram default, BPE optional, codepoint + byte fallback, ▁ marker) from a runtime that ships fixed vocabularies (tiktoken: byte-level BPE, no vocabulary learning); clarified that training the tokenizer is separate from training the LM
- added a "Where it stands in modern models" subsection: vocab-size progression 50K->256K and byte-level-BPE convergence, with OpenAI (o200k_base/o200k_harmony), DeepSeek-V3/R1 (open 128K BPE), Claude (byte-level BPE, tokenizer not public), and the Llama 2->3 SentencePiece->tiktoken shift; noted tokenizer-free byte models remain non-production
- external facts cited inline (DeepSeek-V3 technical report, tiktoken); no new papers/ pages; wiki lint clean

## [2026-07-12] ingest | Raschka "BPE from scratch" article (byte grounding + real GPT-2)

- captured src:72017c9d05 (faithful condensed capture: prose/structure intact, the 600-line from-scratch class summarized, canonical GitHub link kept, mojibake origin noted); most of the article overlaps the existing notebook + concept page
- took the two genuinely additive pieces into notebooks/byte-pair-encoding/explore.ipynb: a byte-view cell (text -> bytearray -> 256-valued ids, 17 chars/17 bytes) and a gpt2-tiktoken cell (real GPT-2 collapses the same 17 bytes to [1212,318,617,2420], vocab 50257, decode round-trip True, ids 256/257 = ' t'/' a'); added tiktoken>=0.7 to the member pyproject and re-executed
- byte-pair-encoding.md: new "### From the toy tokenizer to a real one" subsection embedding cells bytes-view + gpt2-tiktoken; sharpened the modern-model vocab numbers to exact values (GPT-2 50,257; cl100k_base 100,256; o200k_base 199,997); added the raw article to sources
- wiki lint clean (84 pages); production build passes; new cell outputs verified present in the built page

## [2026-07-12] amend | Raschka BPE article raw capture -> full verbatim

- replaced the earlier condensed src:72017c9d05 with the full verbatim article as supplied (complete BPETokenizerSimple class and all examples; encoding-artifact mojibake preserved), per user preference for a faithful source capture; synthesis/citations unchanged

## [2026-07-12] enhance | Add Gage 1994 and minBPE references to byte-pair-encoding

- linked the origin citations: Gage (1994) "A New Algorithm for Data Compression" (CUJ) and Sennrich et al. (2016, arXiv:1508.07909) in the "Implementations in practice" section
- added a pointer in "One notebook implementation" to fuller educational implementations: Karpathy's minBPE and Raschka's BPE-from-scratch notebook

## [2026-07-12] enhance | Add Tiktokenizer interactive reference

- byte-pair-encoding.md: linked the interactive Tiktokenizer playground (tiktokenizer.vercel.app) in the "From the toy tokenizer to a real one" section, where readers can reproduce the GPT-2 token split without code; previously it appeared only in the raw Raschka source

## [2026-07-12] ingest | Raschka "Build an LLM from Scratch" ch. 2 notebook (figures)

- assessed ch02.ipynb (140 cells, 19 figures): topics map onto existing pages (word-embeddings, tokenization, byte-pair-encoding, language-modeling, positional-encoding), most already illustrated; embedded only the two genuine figure gaps
- captured src:8c138bbe68 (attribution, outline, figure manifest; Apache-2.0 repo, watermarked book figures reused with attribution) and archived seven original .webp in src:eb46eb627a
- word-embeddings.md: embedded the token-embedding row-lookup figure (assets/word-embeddings/token-embedding-lookup.png) after the E^T e_w prose, plus a sentence that the embedding layer is one-hot encoding followed by a matmul, implemented as a lookup
- tokenization.md: embedded the special-tokens vocabulary figure (assets/tokenization/special-tokens-vocab.png, <|unk|>/<|endoftext|> appended to a vocab) in the special-tokens section
- added src:8c138bbe68 to both pages' sources; verified each figure visually before embedding; wiki lint clean (84 pages), production build passes, both images copied into the build

## [2026-07-12] ingest | Vieira et al. 2025, "From Language Models over Tokens to Language Models over Characters"

- wiki fetch 2412.03719 -> src:b89746810f (+ figures to assets/tokens-to-characters-2025/)
- created thin papers/tokens-to-characters-2025.md: token->character conversion by marginalizing over tokenizations (covering + enum_cover exact, beam-search approximate, budget K), the formalized prompt-boundary problem, and bits/byte compression gains on 4 models (Llama-3.2-1B, Llama-3.1-8B, DeepSeek-R1-Distill-Llama-8B, phi-4); embedded the surprisal-vs-speed result figure; links into tokenization, byte-pair-encoding, language-modeling
- tokenization.md "One string, many tokenizations": noted the marginal p(y)=sum over tokenizations is computable (this paper), corrected the prompt-boundary example/numbers attribution to [[tokens-to-characters-2025]] (they originate here, not the canonical-BPE paper), and disambiguated the companion arXiv:2506.07956; added the paper to sources
- registered in index.md (Papers) and navigation.json; user chose not to add a separate page for the canonical-BPE companion

## [2026-07-13] ingest | Generating text from a language model (ETH Zurich, Large Language Models)

- captured src:14566a02bb (63-slide deck; locally normalized LMs, deterministic vs sampling paradigms, sampling adapters, controlled generation, sequence-level methods; handwritten annotations preserved)
- created concept text-generation.md as the decoding hub: LM as a distribution over the countably infinite Sigma* (links [[formal-languages]]), the locally normalized p_LN via p_SM with the EOS factor and tightness, the goal (good strings under p_LN using only p_SM), why the argmax over Sigma* is intractable, the three families (deterministic search / sampling / sequence-level), the "deterministic" paradigm framing, and sequence-level methods (self-consistency majority voting, best-of-N with a reward model)
- expanded beam-search.md: added greedy's two failure modes with authored SVGs, non-termination (one-state a:2/3 / EOS:1/3 automaton where greedy never halts but ancestral sampling halts w.p.1) and unbounded suboptimality (greedy takes the heavy first edge into a flat subtree while the argmax hangs off the lighter edge; ratio -> 0 as the fan widens); added the "even beam search degenerates" section (Holtzman et al. 2020 neural degeneration: mode is not human-like + repetition is a self-reinforcing probability attractor); added [[text-generation]] framing links and the lecture to sources
- rewrote sampling.md around the lecture: ancestral sampling and its unbiasedness (P[run = y] = p_LN(y) by construction, LLN convergence, TV distance) with a computed ancestral-tv.png; reframed temperature/top-k/top-p as sampling adapters (simplex-to-simplex maps, defined the probability simplex, authored simplex.svg); added computed temperature.png and truncation.png (fixed-k reaches into the tail / clips good tokens vs the adaptive nucleus); noted locally typical + eta sampling; added the precision-recall tradeoff section (Meister et al. 2024, forward vs reverse cross entropy)
- created controlled-generation.md: Bayesian posterior p(y|good) with the intractable infinite-sum normalizer, FUDGE prefix scorer (local reweighting avoids p(good)), constrained decoding as a 0/1-classifier truncation, the plt.* python example (authored constrained-decoding.svg), and the programming/tool-calling framing (grammar/JSON/schema = "good means parses"; Picard/Scholak 2021, Dekoninck 2023, Loula 2025 SMC correction for local greediness)
- figures produced by real computation (matplotlib) or authored as schematic SVGs per the figure rules; SVGs verified by rasterizing with the site's playwright-core
- registered text-generation and controlled-generation in index.md (Language models) and navigation.json; refreshed the beam-search/sampling index blurbs

## [2026-07-13] fix | Visually verify the text-generation slides and correct the greedy-suboptimality figure

- rendered all 63 slides from the source PDF (PyMuPDF) and visually inspected the diagram/formula/handwriting slides rather than relying on the PDF text layer; confirmed every typeset formula (LN def slide 5, argmax slide 10, adapter/simplex slide 37, temperature slide 38, top-k slide 42, nucleus slide 47, Bayes+FUDGE slide 55), all citations (Holtzman 2020, Meister 2023/2024, Hewitt 2022, Yang 2021, Scholak 2021, Dekoninck 2023, Loula 2025, Wang 2023, Gao 2023), the beam-search example numbers (slide 26), and the motivating examples (J'aime vim, 404 page, cat, plt.*) match the pages as written
- corrected greedy-suboptimal-tree.svg: the invented a:0.6-fan / b:0.4-0.9 construction did not match the slides. Redrew it to the actual slide 13/21 example (a:2/3 into a forced a|1 chain with no EOS -> non-terminating, probability 0; b:1/3 into the bushy subtree holding all the terminating strings), and rewrote the beam-search "arbitrarily suboptimal" paragraph and alt text to match (greedy's output is infinitely worse, not worse by a bounded factor)
- controlled-generation.md: aligned the valid plt.* token list to the slide (added "text", changed "savefig" to "save")
- corrected the raw source's paraphrase of the slide-13 trie to the faithful construction
- re-lint clean; production build passes

## [2026-07-14] revise | Rework text-generation.md for flow and depth (user feedback)

- clarified "locally normalized": each per-step softmax is normalized over the vocabulary, contrasted with a globally normalized model whose partition function sums over all of Sigma* (the sum we cannot compute)
- added the formal definition of tightness (sum_{y in Sigma*} p_LN(y) = 1, i.e. emits EOS in finite time w.p. 1; Du et al. 2023), with the geometric-EOS sufficient condition and the non-tight forced-token branch
- countability now shown by enumeration (length then lexicographic order), explicitly noting diagonalization does not apply (Sigma* is countable, not uncountable)
- replaced the bare "intractable because countably infinite" with real intuition: countability is not the obstacle; exponential branching (|Sigma|^n) + no decomposition (choosing y_t changes later conditionals, so the best first token need not begin the best string) + NP-hardness. Added assets/text-generation/local-vs-global.svg illustrating local-best != global-best
- merged the duplicated "three families" + "two paradigms" into one section "Turning the model into strings"; reframed sequence-level methods as a wrapper that merges sampling (candidates) with search-like selection, and stated why it is called sequence-level (decision over whole sequences, not tokens; decoder-agnostic)
- removed the forced "Where this fits" section; wove the beam-search/sampling/controlled-generation/language-modeling/formal-languages links into the natural exposition. Fixed "treat as a multinomial distribution"; removed "the next two pages"
- lint clean (87 pages); build passes (KaTeX renders; diagram copied)

## [2026-07-14] revise | Rework beam-search.md (notation, cat example, greedy-failure precision) + text-generation tweak

- text-generation.md: removed the diagonalization sentence (kept the concise enumeration argument for countability)
- beam-search.md: harmonized all notation to the text-generation convention (p_SM(y | y_<t), p_LN, Sigma, EOS, |Sigma|, y_t, y_hat; dropped the old t_i / x / V / <eos> and the P(...) capital)
- shortened the intro now that text-generation carries the framing (dropped the V^m counting derivation, kept a one-line whole-string probability and a pointer)
- introduced "One day a cat decided to climb a tree but ..." as the running example; kept the French J'ai example as the local-miss callout; used the cat repetition as the degeneration illustration (new assets/beam-search/repetition-loop.svg) in place of the "Just got back from vacation" text
- rewrote the greedy-failure section for precision: "arbitrarily bad" now defined (no constant c with p(greedy) >= c*p(argmax); ratio driven to 0), clarified that p(a)=1 is a valid but degenerate distribution making the branch non-tight, and explained the figure's "probability 0" (an infinite string is not in Sigma*, so p_LN gives it 0). Removed "myopia" and "forecloses"
- updated greedy-suboptimal-tree.svg label to spell out the probability-0 meaning
- lint clean (87 pages); build passes (KaTeX renders; figures copied)

## [2026-07-14] revise | Verified citations, cat local-vs-global figure, caption-free SVGs, cross-page flow

- verified every named citation's arXiv id against the abstract page and added links: Holtzman 1904.09751 (title corrected to "Neural Text Degeneration"), Du 2212.10502, Wang 2203.11171, Gao 2210.10760, Meister "On the Efficacy of Sampling Adapters" 2307.03749 (year corrected 2024->2023), Meister "Locally Typical Sampling" 2202.00666, Hewitt 2210.15191, Yang & Klein FUDGE 2104.05218, Scholak PICARD 2109.05093 (name corrected Picard->PICARD), Dekoninck 2311.14479, Loula 2504.13139
- redrew local-vs-global.svg as the cat example (was : 0.6 -> weak continuations 0.09; got : 0.4 -> "got stuck" 0.36 argmax) and updated the text-generation figure caption/prose to match
- made the "arbitrarily bad" bound explicit in beam-search.md (for every c > 0 there is a model with p_LN(greedy) < c * p_LN(argmax)); trimmed the forced degeneration closing to one sentence
- removed the in-figure explanatory captions from all six authored SVGs (greedy-nontermination, greedy-suboptimal-tree, simplex, local-vs-global, constrained-decoding, repetition-loop), keeping only functional labels; the markdown figure captions carry the explanation. Fixed the beam-search prose that referenced the removed "probability 0" label
- dissolved the remaining forced "Where this fits" sections in sampling.md and controlled-generation.md, weaving the controlled-generation and formal-languages links into the natural exposition
- harmonized controlled-generation's FUDGE formula to p_SM for the base next-token; fixed a garbled sentence ("may follow deletes the rest")
- notation now consistent across text-generation / beam-search / sampling / controlled-generation (p_SM, p_LN, y_<t, Sigma, EOS, |y|); lint clean (87 pages), build passes, all four pages' KaTeX renders and arXiv links resolve

## [2026-07-14] ingest | Generating Text from Language Models (ACL 2023 tutorial, Cotterell/Meister/Pimentel/Amini/Hewitt/Malagutti)

- captured src:c60e7e643b (141 slides; cross-checked slide text, a visual figure pass, and the extracted PDF text layer). Notebooks in Downloads noted for later cell embeds (not this pass, per request: content + figures first)
- restructure: folded the foundational LM theory into [[language-modeling]] (distribution over Sigma*, locally normalized sequence model, EOS, tightness w/ Du et al. 2023, the probability simplex, |Sigma|^m); trimmed [[text-generation]] to the decoding hub and added the algorithm+scoring-function taxonomy and the typical-vs-mode (high-entropy argmax) pitfall
- renamed sampling -> [[sampling-adapters]] (title "Sampling adapters"); reframed around scoring functions (ancestral = identity adapter), added why-alternative-scoring (exposure bias, softmax, mean-seeking -> unreliable tail), mirostat, locally typical, eta, and contrastive decoding; moved assets/sampling -> assets/sampling-adapters and rewired inbound [[sampling]] links across the vault
- expanded [[controlled-generation]]: control target c framing, two families (heuristic scoring functions vs heuristic algorithms), DExperts, self-debiasing, and energy-based sampling (EBM, Langevin, MuCoLa, Structured Voronoi Sampling)
- new page [[entropy]] (probability-statistics): entropy/surprisal, bits, relation to cross-entropy/KL/perplexity, high/low-entropy token decisions, context lowers entropy, task entropy spectrum, modes and typicality; entropy-bars.png (computed)
- new page [[prompting]]: in-context learning as a scoring-function change, demonstrations, prompt tuning (links prefix-tuning), chain-of-thought, why it works (context lowers entropy); prompting-lowers-entropy.svg
- new page [[instruction-tuning]]: SFT + RLHF as entropy-reducing fine-tuning, reward-model link to best-of-N, mode-collapse/KL regularization; pipeline.svg
- verified arXiv ids live for Mirostat (2007.14966) and Contrastive Decoding (2210.15097); WebFetch monthly quota was hit mid-task, so a few newer ids (Zhao 2102.09690, Lester 2104.08691, FLAN 2109.01652, DExperts 2105.03023, self-debiasing 2103.00453, MuCoLa 2205.12558) were linked from memory and Structured Voronoi Sampling is cited unlinked pending verification
- updated index.md and navigation.json (sampling -> sampling-adapters; added prompting, instruction-tuning, entropy)

## [2026-07-14] ingest | The Curious Case of Neural Text Degeneration

- fetched arXiv:1904.09751 with `wiki fetch`, preserving the PDF as src:f0749cc4db and the full LaTeX source tree as src:e65c12e75c, with paper figures copied to assets/neural-text-degeneration-2020
- created thin papers/neural-text-degeneration-2020.md with the maximization-versus-tail diagnosis, nucleus sampling contribution, main comparison table, HUSE caveat, and scoped takeaways
- promoted the paper to a source for text-generation.md, beam-search.md, and sampling-adapters.md, then embedded the paper's measured repetition-feedback plot in beam-search.md
- registered the paper in index.md and navigation.json

## [2026-07-14] merge | Text generation into language modeling

- folded the decoding goal, intractable and atypical argmax, algorithm-plus-scoring-function taxonomy, search and sampling families, and sequence-level methods into language-modeling.md
- retargeted every live text-generation wikilink to the matching language-modeling section while preserving the sequence-level-methods anchor
- moved local-vs-global.svg to assets/language-modeling and simplex.svg to assets/sampling-adapters, then removed the obsolete text-generation page and navigation entry

## [2026-07-14] revise | Formalize sequence and language models

- rebuilt the opening of language-modeling.md to define the vocabulary, sequence model, language model, global normalization, local normalization, and tightness as separate mathematical objects
- kept the model labels parameter-free as p_SM, p_LN, p_LM, and p_GN; introduced theta only where maximum likelihood explicitly maximizes corpus log-likelihood or minimizes negative log-likelihood
- expanded global and local normalization to derive positive weights with exp, distinguish global and prefix-specific partition functions, and show that exponentiate-then-normalize is softmax
- connected the output layer to MLE and the earlier definitions through the prefix -> hidden vector -> logits -> softmax -> p_SM chain
- standardized the page on y for strings and tokens and lowercase p for distributions throughout training, decoding, perplexity, entropy, and downstream-task sections
- replaced the misleading enumerable-versus-tabulated claim with a note explaining that countability only justifies sums over Sigma-star and does not make them computationally tractable
- added assets/language-modeling/next-token-simplex.svg to visualize the triangular simplex and its one-hot vertices for three possible next symbols
- clarified that a globally normalized complete-string logit can come from a neural network, wrote the global softmax explicitly, and retained the intractable all-string partition function
- reordered the core narrative to output layer -> MLE -> perplexity -> decoding, with transitions between construction, training, evaluation, and generation
- made local-vs-global.svg a fully normalized seven-suffix example and labeled the four omitted branches, resolving the misleading three-branch view
- expanded the tightness proof into a prefix-wise survival argument with an EOS exit interpretation, geometric bound, numerical example, and explanation that independence is unnecessary
- aligned the MLE notation with [[maximum-likelihood-estimation]]: calligraphic L for likelihood, lowercase ell for log-likelihood, and plain capital L for loss; removed the redundant token-loss symbol and rewrote perplexity as exponentiated average validation or test loss, with an intuitive derivation from the geometric mean
- restructured normalization around a shared softmax definition followed by global and local specializations, removed prompt-shaped asides and forward comparisons, and rewrote the output-layer and decoding transitions to read naturally from top to bottom
- replaced the numbered MLE steps with a continuous chain of likelihood, log-likelihood, local-factorization, and NLL equalities; derived perplexity directly from validation probabilities without introducing G_val; connected its finite-corpus geometric-mean interpretation to population cross-entropy; moved downstream tasks as conditional language modeling into [[prompting]] and contrasted prompting with supervised fine-tuning

## [2026-07-14] revise | Beam search

- rebuilt beam-search.md around separate prefix and complete-string log-scores consistent with p_SM and p_LN in [[language-modeling]]
- replaced the non-tight greedy counterexample with a finite tight construction whose approximation ratio tends to zero, and redrew greedy-suboptimal-tree.svg to match
- defined active and completed hypotheses, EOS scoring, fixed-width pruning, raw-score early stopping, the k=1 equivalence to greedy, and length-cap behavior
- reframed length normalization as a deliberate change of decoding objective, aligned beam-tree.svg with the worked French example, and clarified that repetition raises conditional phrase probability rather than cumulative log-probability
- restored the opening sequence-model to locally normalized complete-string distribution to tight language-model chain before defining search scores

## [2026-07-15] revise | Beam search probability flow and degeneration

- removed the prefix-score and full-score symbols in favor of the accumulated prefix probability and the explicitly factorized language-model probability
- rewrote the algorithm around the candidate set, the explicit beam update B_t = top-k(C_t), and separate normal, safe early, and length-cap stopping behavior
- replaced the repetition schematic with the paper's "I don't know" diagnostic and explained how rising next-copy conditionals create a feedback loop without increasing the probability of the entire growing prefix
- changed the beam-tree labels from cumulative log probabilities to cumulative probabilities

## [2026-07-15] revise | Visible source links on paper pages

- added a visible arXiv abstract link or canonical PDF link directly below the title on all 15 paper pages
- added the visible-link requirement to the paper-page contract so future ingests do not rely only on hidden frontmatter
## [2026-07-15] revise | Simplify repetition-loop figure

- reduced repetition-loop.svg to three states and a short feedback-loop label, removed repeated explanatory text, and shortened the figure caption
- placed the loop label on an opaque pill so the return arrow no longer crosses through the text

## [2026-07-15] revise | Beam-search notation and Holtzman degeneration figure

- beam-search: renamed the beam-hypothesis symbol from $\mathbf{h}$ to $\mathbf{y}$ throughout the algorithm and stopping rules, since $\mathbf{h}$ is the hidden state elsewhere in the vault (logits, language-modeling, long-short-term-memory) and a hypothesis is just a string
- beam-search: added Holtzman et al.'s positive-feedback-loop sentence as an attributed epigraph, noted that the paper proposed nucleus sampling, and embedded the per-method loop-rate plot (Figure 8) with the paper's repetition criterion
- neural-text-degeneration-2020: dropped the loop-rate figure (its caption described the wrong axes) and pointed at beam-search instead, keeping the paper page thin

## [2026-07-15] revise | Ancestral sampling, total variation, and the adapter simplex

- sampling-adapters: explained the "ancestral" name (topological order over a directed graphical model, whose chain case is left-to-right generation), moved the "adapters give this up" sentence directly after the unbiasedness claim, and added a proof callout deriving Pr[run = y] = p_LN(y) from the multiplication rule
- sampling-adapters: added the estimator reading (E[p-hat_n(y)] = p_LN(y) at every n) linking [[estimators]] and [[conditional-probability]], and a new subsection explaining total variation distance as the max disagreement over all events, why it is not an MSE analogue, and what it adds over the law of large numbers
- sampling-adapters: bulleted the three tail-mass forces, expanded the high-entropy/mode intuition (flat distribution, argmax is a near-tie winner broken the same way every time)
- sampling-adapters: regenerated simplex.svg on the same geometry and base point (0.45, 0.35, 0.20) as language-modeling's next-token-simplex.svg, adding computed adapter landings (T = 0.25 interior, drop-EOS on the a-b face); coordinates generated from a script, not eyeballed
- language-modeling: made "why the mode can be undesirable" concrete (mass splits across the many ways of being interesting, so the argmax selects for strings with few variants)

## [2026-07-15] revise | Decoding-page trims and a precise grammar for constrained decoding

- sampling-adapters: put inline math in the proof callout title (the ::: preprocessor runs renderInlineMath on titles), dropped "temperature composes with the truncation methods below" and the forward/reverse cross-entropy measurement clauses, and reworded the precision-recall closing away from "a point on a frontier"
- controlled-generation: defined the context-free grammar G = (V, Sigma, R, S) and the kept set C(y_<t) as the symbols keeping a valid string reachable, and gave the plt. example an actual grammar fragment to derive it from; noted the terminal-vs-subword-token wrinkle, linking [[byte-pair-encoding]]
- controlled-generation: removed the "Programming and tool calling" section; its motivation was already in the intro, PICARD and the SMC/local-greediness point moved into the constrained-decoding prose, and the Dekoninck attribute-control bullet dropped as a duplicate of the scoring-function family

## [2026-07-15] lint | Semantic pass over the NLP track: notation and flow

- unified the empty prefix on $\epsilon$: sampling-adapters drew $y_1$ from BOS while language-modeling and beam-search used $\epsilon$. Reconciled the two ideas in tokenization's [BOS] bullet (the theory conditions on $\epsilon$; BOS is how an implementation hands that to a net needing an input vector)
- freed $\epsilon$ for the empty string only: sampling-adapters' typical-set tolerance and eta-sampling floor are now $\varepsilon$, matching language-modeling's tightness proof
- unified the complete-string probability on $p_{\mathrm{LN}}$ (14 replacements in beam-search, which aliased it to $p_{\mathrm{LM}}$). $p_{\mathrm{LM}}$ now only means the abstract "distribution over Sigma*" it is defined as in language-modeling
- unified the next-symbol distribution on $p_{\mathrm{SM}}$: prompting and controlled-generation used $p_\theta$
- simplex is always $\Delta(\Sigma_{\mathrm{EOS}})$; sampling-adapters used $\Delta^{n-1}$ with $n$ undefined and colliding with its own $n$ samples
- kept tokenization's Sigma=characters / Delta=tokens (it is the one page needing both levels) but made both pages say so explicitly, per the user's call: language-modeling now states a symbol may be a character, subword, or word, and tokenization states what the rest of the track calls Sigma
- logits keeps $V$ (it is not an LM-only page) with an explicit $V = |\Sigma_{\mathrm{EOS}}|$ bridge
- fixed a real rendering bug: the `___` blanks on prompting and entropy were parsed as emphasis delimiters, so the prose between two of them rendered bold-italic. Escaped to `\_\_\_`, verified in the browser
- removed 11 prose semicolons across prompting, sampling-adapters, controlled-generation, and logits (style-guide violation the earlier semicolon pass missed)
- style-guide: added a binding "Sequences and language models" notation table so the track cannot drift again, including the one documented exception (tokenization's two alphabets)

## [2026-07-15] ingest | Prompting and zero-shot inference (ETH Zurich, Large Language Models)

- raw: added src:74516fef65 (the annotated original) and src:7c9a9defa9 (text capture, with the handwritten marginalia recorded as [margin] notes)
- assets: pulled 7 figures out of the PDF as embedded originals rather than page screenshots, which sidesteps the blue-ink annotation layer and keeps full resolution
- prompting: added the cloze framing (template + label-word mapping, the masked-LM formula, why the label-word row beats a fresh head), the dark-art section (BoolQ/WiC templates, mining/paraphrase/learned rewriting), and the in-context-learning scaling result
- prompting: the "why it works" section now carries both accounts, Dai et al. 2022 (meta-gradients / implicit finetuning) and Min et al. 2022 (random labels barely hurt, so demonstrations locate the task rather than teach it). The slides only gave the first; the second came from the user's margin note and is the stronger counterweight
- created concept chain-of-thought: zero-shot step-by-step, few-shot rationales, least-to-most, program of thought, the comparison, and a warning that a rationale is not a transcript of the computation
- correction vs source: the slides credit "Let's think step by step" to Wei et al. 2022; it is Kojima et al. 2022. Wei et al. 2022 is few-shot CoT with rationale demonstrations. The concept page uses the correct attribution and the raw capture notes the discrepancy
- the slides' "Lyu et al. (2024)" nine-dataset comparison is cited without a link: could not verify the exact paper (the closest search hit, Hebenstreit et al. 2024 in PeerJ, is six datasets and different models), so no URL was invented

## [2026-07-15] lint | Verified the prompting lecture's formulas and tables against rendered slides

- rendered slides 9, 10, 17, 23, 29, 30 as page images (PyMuPDF at 170 dpi) and checked every transcribed formula and number against them, rather than trusting the PDF text layer
- verified correct: the masked-LM prompting formula p(y|x_in) = exp(w_M(y).h_[MASK]) / sum_y' exp(w_M(y').h_[MASK]), the self-consistency argmax_a sum_i 1(a_i = a), the full Kojima step-by-step table, and the full Lyu comparison table
- fixed a factual error in chain-of-thought: it claimed the "program-based and faithful variants take the lead on some of the closed models". Program of thought is best in *no* row of that table. Faithful CoT wins on Codex, GPT-4, and Mistral-7B-instruct; plain CoT wins every other row. Rewrote the passage and explained what Faithful CoT is, which also ties back to the page's warning that a rationale is not a transcript
- the step-by-step table's cells hold two "/"-separated numbers with no legend on the slide. Confirmed from the Kojima et al. 2022 abstract that left = InstructGPT text-davinci-002 (175B), right = PaLM 540B. chain-of-thought now names the model instead of quoting a bare number; the raw capture records the convention as a [NOTE]

## [2026-07-15] revise | Make the prompting page's cloze section concrete

- replaced the vague "upstream of temperature or truncation" with what it meant: the prompt decides which distribution the model produces, and the adapters reshape whatever that turns out to be, so the two compose without interfering
- the "lower bound" claim now says what it is for: a prompt that succeeds proves the model can do the task, a prompt that fails proves nothing, so a prompted score is a floor and never a ceiling
- rebuilt the M(y) section around one concrete task (label "No reason to watch." positive or negative). Authored head-vs-prompt.svg contrasting the two routes end to end, since the source's own figure did not make the difference legible on its own; added a worked example carrying the actual arithmetic (0.40 and 0.05 renormalized to 0.89 / 0.11)
- the payoff sentence is now explicit: both routes are read-a-vector, dot against one weight vector per label, softmax. The only difference is that the head's weights are random until trained while w_great and w_terrible were built by pretraining. Also noted the cost of M: "boring" and "bad" are evidence too and get thrown away
- dropped assets/prompting/template-label-mapping.png, superseded by the SVG
- cut the hedging paragraph after the Dai/Min bullets and softened the setup from "two leading and partly opposed accounts" to "two results mark out the space"

## [2026-07-15] ingest | GPT-3 paper, and prompting rebuilt around the scale evidence

- wiki fetch 2005.14165 --slug gpt3-2020: PDF + LaTeX source into raw/papers/. The fetch copied 75 figures preserving the source's subdirs; kept only the 4 actually used and renamed them to the vault's hyphenated style, deleting the rest
- created papers/gpt3-2020.md (thin), which the contract requires once a paper lands in raw/ and which gives prompting a [[gpt3-2020]] target instead of a bare arXiv URL
- prompting: merged chain-of-thought back in as "Prompting for intermediate steps" and deleted the standalone page; its assets moved to assets/prompting/
- prompting: removed "Downstream tasks as conditional language modeling". Its one real idea (a task is p_task(y_out | y_in, task), and prompting vs SFT reach it differently) now opens the page in two sentences, where it motivates everything instead of restating it two screens later
- prompting: new "Zero-shot, one-shot, few-shot" section built on GPT-3 Figure 2.1, which defines the settings before the plots that compare them
- prompting: new "It takes scale" section. GPT-2 Figure 1 (every curve rises, every curve is still bad) as the promise, then GPT-3's aggregate plot as the payoff, then GPT-3 Figure 1.2 for the per-task version
- corrected a misreading: the old TriviaQA passage claimed the few-shot benefit is "roughly a constant offset rather than something that grows". The aggregate plot shows the opposite, the gap widening from ~0 at 0.1B to ~15 points at 175B, which is the paper's actual claim. Dropped in-context-scaling.png
- reordered for flow: what it is -> mechanics -> why it works -> the settings -> scale -> writing prompts -> intermediate steps -> soft prompts -> limits. The "Kinds of prompting" bullet list dissolved into the sections that now cover each kind

## [2026-07-15] revise | Replace the unverifiable Lyu 2024 table with the source papers' own evaluations

- could not resolve the slides' "Lyu et al. (2024)": the deck has no full reference and no hyperlinks on any of its 31 pages. Ruled out Faithful CoT (arXiv 2301.13379, last version Sep 2023, 10 benchmarks, no Mistral) and Hebenstreit et al. 2024 (PeerJ cs.1999, which compares zero-shot CoT *phrasings* across 6 models and 6 datasets, not CoT vs LtM vs PoT)
- rewrote "Which one to use" on the originals instead, every number checked against the paper's own abstract: Wei et al. 2022 (GSM8K 18 -> 57), Zhou et al. 2022 (SCAN, code-davinci-002, >=99% with 14 exemplars vs 16% for CoT), Chen et al. 2022 (~12% average over CoT across 5 math + 3 financial QA), Lyu et al. 2023 (9 of 10 benchmarks, +6.3% MWP, +21.4% relational inference)
- the section is arguably better for it: each paper's headline gives its method's *win condition*, which is more actionable than an averaged margin. Added the caveat that each result is self-reported, and the observation that the one non-self-serving claim is the shared baseline, since direct prediction loses to every method in every paper by more than the methods differ from each other
- dropped the GPT-4 79.3 -> 88.3 and LLaMA-70B 58.0 -> 82.0 figures, which existed only in the unresolvable table
- raw capture records the dead end as a [NOTE] so the citation is not chased again

## [2026-07-15] ingest | Kojima 2022 and Lyu 2023, and the prompting page's tables

- wiki fetch 2205.11916 --slug zero-shot-reasoners-2022 and 2301.13379 --slug faithful-cot-2023; thin paper pages for both, indexed and linked from prompting
- tables are page crops at 300 dpi, not markdown. Bounds came from each PDF's rule geometry (get_drawings, horizontal rules) rather than eyeballing: Kojima Tables 1 and 2 (p6) and Lyu Table 1 (p7)
- correction: Kojima's Table 1 caption says the two "/"-separated values are two answer-extraction prompts on the same model (text-davinci-002), NOT two models. The earlier [NOTE] in the raw capture claiming left = text-davinci-002 / right = PaLM 540B was wrong and is fixed. The slide had cropped the caption off, which is exactly why the ambiguity survived the text layer
- Lyu Table 1 turns out to be the head-to-head I had earlier concluded did not exist: Standard / CoT / LtM / Faithful CoT over the same ten datasets under two decoders. "Which one to use" now rests on it instead of on four self-reported abstracts, and it shows LtM collapsing on GSM8K (38.3 vs 63.3), which no abstract mentions
- removed gsm8k-solve-rate.png as requested, and also standard-vs-cot.png: Kojima's Figure 1 is a 2x2 of all four settings that supersedes it and answers the user's margin note on how CoT differs from step-by-step
- notation pass: the intro used y_in/y_out for input/output while the rest of the page used x for the conditioning context. Unified on x = what you condition on, y = what the model produces. Defined the label set Y, which was used but never introduced. Dropped $T$ for the template (introduced once, never reused). h_[MASK] and w_M(y) already matched the style guide
- flow: moved "Zero-shot, one-shot, few-shot" ahead of "Why prompting works", which had been explaining demonstrations before introducing them. Final order: what it is -> scoring function -> task as cloze -> the settings -> why it works -> scale -> writing prompts -> intermediate steps -> soft prompts -> limits

## [2026-07-15] revise | Unpack the unembedding row, answer the verbalizer question, sharpen GPT-3's claim

- w_great was named without ever being explained. Now spelled out: the masked-LM head has one unembedding row per word, scores a word by dotting its row with the context vector, and pretraining fit that row to fire exactly where the word belongs. So w_great *is* a linear classifier for "does 'great' go here?", trained on the whole corpus and sitting unused in the output layer. That is what makes the two routes the same arithmetic
- added "One word per label, or a set?" answering the user's question, which was a good one: the mapping is a **verbalizer** and multi-word verbalizers are a real line of work. Knowledgeable prompt-tuning (Hu et al. 2022, arXiv 2108.02035) expands each label into a set from a knowledge base and prunes with the model itself. Also gave the two reasons the one-word version stays the default: label words must be single tokens to fit one [MASK], and aggregation reintroduces set choice, weighting, and frequency bias
- "GPT-3 named the settings that are still used" was vacuous. Now defines each setting by K and states the actual claim: the settings are about *where task adaptation happens*. Fine-tuning spends an example on a gradient step and leaves a specialized model; in-context spends it by reading, so the same frozen model switches task on the next call. GPT-3 showed that at 175B this sometimes reaches competitiveness with finetuned SOTA using a few dozen examples and no weight change, which is why the interface rather than the architecture is what people built on

## [2026-07-15] revise | Overclaim on scale, paraphrase intuition, CoT heading, least-to-most mechanism

- "None of this works on a small model" was false and the section's own text contradicted it. What needs scale is not prompting (conditioning on text works at any size) but the ability to *learn from* the context. Reworded to match the evidence below it
- prompt automation: made the shared intuition explicit, since all three methods chase the same thing, the wording closest to how the model saw the task in pretraining. Mining goes to the model's idiom directly, paraphrasing starts from your wording and searches its neighborhood (which is why a round trip through another language works: it resamples the sentence from a distribution over ways to say the same thing), learned rewriting trains the translator
- renamed "Prompting for intermediate steps" -> "Chain of thought", the name people actually use. Updated the anchor in faithful-cot-2023 and verified /prompting#chain-of-thought resolves
- least-to-most: the page asserted the stages without saying how the subquestions appear. Checked the paper: decomposition is *itself few-shot prompted* with exemplars whose answers are lists of subproblems, and stage 2 rebuilds its prompt per subquestion from constant exemplars, the already-answered subquestions paired with the model's own answers, and the next subquestion. Wrote that up, since the accumulation is the actual difference from CoT
- flow fix found while reviewing: the cloze section is a masked-LM framing sitting between two generative sections, with the switch unsignposted. Added a bridge, since the [MASK] is incidental and a decoder-only model does the same thing by putting the blank at the end of the string, which is also what lets the answer grow from one word into a derivation

## [2026-07-15] ingest | Course-script sources (ETH Zurich, Large Language Models), and the Lyu 2024 citation finally resolved

- raw: added src:c6d6b32575/ (src:c6d6b32575, src:c6d6b32575, src:c6d6b32575 verbatim, plus a README recording provenance and the citations they resolve). These are the script counterpart to the slide deck and are more precise than it in several places
- **the mystery citation is solved by the script's bibkey**: the slides' bare "Lyu et al. (2024)" is `calibrating-consistency` = Lyu, Shridhar, Malaviya, Zhang, Elazar, Tandon, Apidianaki, Sachan & Callison-Burch, "Calibrating Large Language Models with Sample Consistency", arXiv:2402.13904 (AAAI 2025). One of the course's lecturers is a co-author, which is why the course cites it. Every earlier search failed because it is a *calibration* paper and the strategy comparison is a by-product of the real experiment
- wiki fetch 2402.13904 --slug sample-consistency-2024; thin paper page; cropped its Table 4 (rules-detected bounds, 320 dpi) into the prompting page's "Which one to use", which now pairs the Faithful CoT per-dataset table with this per-model one. That fixes the weakness I had flagged in the section, since the first table is the FCoT authors reporting on FCoT and this one is not about prompting at all
- updated the raw capture's [NOTE] from "could not be resolved" to the resolution, keeping the ruled-out candidates so the dead ends are not re-walked
- from the script, added: AutoPrompt and gradient-based trigger search (Shin et al. 2020), which also marginalizes over a set of label tokens per class and so is the multi-word verbalizer arrived at from the other direction; the cloze-vs-prefix prompt distinction with the Liu et al. 2023 survey vocabulary, which generalizes the [MASK]-is-incidental bridge I had hand-rolled; and "emergent behavior" as the standard name for in-context learning appearing with scale
- did NOT import the script's Liu et al. terminology table (f_prompt, x', [X]/[Z], z, f_fill). The page already teaches template and verbalizer with better intuition, and adding a second formal vocabulary would be notation bloat against the clean-notation goal

## [2026-07-15] revise | Editorial pass over prompting: four real defects

- **conceptual**: the opening equated prompting with in-context learning, which the page's own scale section contradicts (zero-shot prompting is prompting but not in-context learning, and ICL is the emergent part). Now separated, with the distinction doing work: prompting works at any size, in-context learning does not
- **structural**: the H3 "One word per label, or a set?" had swallowed two paragraphs that close the whole section (the LM-BFF coda and the cloze-to-prefix bridge), so a reader in a subsection about verbalizer size was handed the section's handoff to the generative view. Moved the LM-BFF coda up to sit with the head-vs-prompt comparison it belongs to, and gave the bridge its own H3, "From cloze to prefix"
- **broken referent**: "Demonstrations are what fill those lines" pointed at wording that no longer preceded it. Rewritten, and it now also names "exemplar" as the synonym, since the page used both words and only introduced one
- **evidence in the wrong subsection**: the few-shot CoT claim leaned on "the baseline table below", which lives under the *next* H3. Cut the forward reference so the subsection stands alone, and rewrote the Kojima Table 2 paragraph to price all four settings against each other, including the finetuned GPT-3 rows that the few-shot claim was implicitly clearing. Verified 78.7 / 33.8 / 93.0 / 33 / 56.9 against the table image

## [2026-07-15] ingest | Alammar seq2seq/attention article, and the Bahdanau origin story

- the user's read was right: almost nothing in the article is additive. Its RNN mechanics, word embeddings, and encoder-decoder shape are already covered by [[recurrent-neural-networks]], [[word-embeddings]], and [[attention]], and its payload is animations (mp4) that cannot be captured. Saved to src:bd743a9fc8 with the animations noted by name and the clipping's mojibake repaired
- but it surfaced a real gap. attention.md motivates attention from the *self-attention* side (a bag of embeddings cannot represent "actors good, movie bad") and never tells the historical origin, while mentioning "before the Transformer, encoder-decoder models mostly used additive attention" with no source. The vault had no Bahdanau page at all
- wiki fetch 1409.0473 --slug align-and-translate-2014; thin paper page. The fixed-length-vector bottleneck is the paper's own stated conjecture, quoted from its abstract
- the alignment matrix now sits in attention.md's cross-attention section, which already claimed "entry (i, j) says how much target position i reads from source position j" without ever showing one. Converted from the paper's own figures/EEA.pdf (vector, 200 dpi) rather than screenshotting the article's copy of it
- kept the article's one genuinely good observation, that the model is not mindlessly aligning position i to position i but learned the alignment: "European Economic Area" -> "zone economique europeenne" reverses and the weights cross over to follow, with nothing supervising it

## [2026-07-15] ingest | Formal Aspects of Language Modeling (Cotterell et al.), chapter 2: Probabilistic Foundations

- new raw layer `raw/books/` for book-length sources, with a README carrying the chapter map and an "ingested" column, since the user is working through this script chapter by chapter. `wiki fetch 2311.04329` puts things in `raw/papers/`, so the capture was moved to `src:374ad67cd7`, `src:103893715e`. No `papers/` page: this is a course script, following the precedent set by src:c6d6b32575 and the ACL 2023 tutorial
- dropped the pre-copied `assets/2311.04329/`. All of chapter 2's figures are inline TikZ, so the 13 embeddable ones belong to chapters not yet ingested; `wiki fetch` can re-copy them later
- **new page [[tightness]]**, which is the chapter's actual payload and too big to sit inside language-modeling. The measure-theoretic construction (cylinder sets -> algebra -> pre-measure -> Caratheodory -> the random variable that cuts at the first EOS), then what it buys: the prefix weight is provably the probability of *starting with* a string, p_LN(y) is provably the probability of the string, and the deficit is provably an event. Plus the exact characterization from Du et al. 2023 (arXiv 2212.10502): tight iff the per-step stopping chances form a divergent series
- **the example the authors left as a TODO.** `src:851bfe2049` carries a live `\Anej{Add example of ...}` margin note; their sketch indexes so that p(EOS | a^0) = 1, which stops immediately with probability 1 and is degenerate. Reindexed to p(EOS | a^k) = 1/(k+2) and 1/(k+2)^2. Both then have exact closed forms that telescope: pi(a^n) = 1/(n+1) summing to 1, and pi(a^n) = (n+2)/(2(n+1)) summing to 1/2, so the non-tight twin leaks *exactly half* its mass onto a^infinity while never once setting the EOS probability to zero. Arithmetic is ours, not the script's, and was verified numerically as well as by hand
- corrected a defect this fixed in [[language-modeling]]: the old tightness section presented the uniform-epsilon floor and said only that it is "sufficient, not necessary". That undersells it and leaves the wrong intuition (that what matters is whether an exit exists). What matters is whether the exits *add up*: epsilon is just the case f(t) = epsilon, whose series diverges trivially. The 45-line (1-epsilon)^m derivation is now subsumed by the general infinite-product argument on the new page and was cut rather than duplicated
- also added to [[language-modeling]]: prefix probability and the theorem that *every* language model can be locally normalized (the telescoping proof), which completes a picture the page had left half-drawn. It contrasted global vs local normalization but never said that the local form loses no expressiveness, only the guarantee. Plus "normalizable" and the energy-based synonym, with the sign convention spelled out
- added "Algebras and pre-measures" to [[probability-spaces]], covering algebra vs sigma-algebra, pre-measures, and Caratheodory's extension theorem. A real gap the page set up itself: it ended by saying to use the Borel sigma-algebra and the Lebesgue measure without ever saying where such a measure comes from
- **notation decision:** the script writes the two cylinder collections as C-bar (over Sigma_EOS) and C (over Sigma). Used `\mathcal{C}_{\mathrm{EOS}}` and `\mathcal{C}` instead, matching the vault's established Sigma / Sigma_EOS convention for "the EOS-augmented version of this object". Prompted by the overbar being unrenderable in the SVG (a combining macron dropped, and `text-decoration="overline"` mispositions under baseline shifts), but it is the better name regardless: it says *what* distinguishes them
- three hand-authored SVGs (all schematic, no plots): the tight/non-tight bigram pair as state machines, the cylinder set as a shaded subtree of the prefix tree, and the four-step construction pipeline. Verified in a real browser: 0 KaTeX errors, figures load, anchors resolve
- one thing the script glosses that the page states: for the pre-measure to be defined at all, p_SM needs a value on histories already containing EOS. The convention is that EOS is absorbing, which the script only ever shows as a self-loop in a figure caption
- flagged but not chased: `src:851bfe2049` postpones the non-sufficiency counterexample to the RNN chapter ("Add this part to RNNs and put a forward-reference here"), so chapter 5 will likely want a link back to [[tightness]]

## [2026-07-15] revise | Rebuild "Algebras and pre-measures" in probability-spaces: it was a summary, not an explanation

- the user could not follow it, and was right. The section stated the algebra axioms without ever saying that the weakened one replaces *countable* union, asserted "on [0,1], finite unions of intervals form one" with no worked instance, and compressed Caratheodory plus sigma(A) plus uniqueness into two sentences of notation. Roughly 4x longer now, and it teaches rather than reports
- dropped the "the section above quietly skips a question" opening. It framed the section as an errand rather than an idea. It now picks up the two phrases the "Uncountable" case had left as promises (*generated by* intervals, Lebesgue measure as *length*) and pays them off, so the two sections read continuously
- the algebra/sigma-algebra axioms now sit in one aligned array with the union column visibly different, which is the entire distinction. Then: every sigma-algebra is an algebra, the converse is what fails, and that failure is the point
- worked example spine, one thread all the way through, on Omega = (0,1] with the half-open interval algebra: a typical member and its complement (both explicit), the comb E = union of (1/(2n+1), 1/(2n)] that escapes the algebra (infinitely many gaps, and every member has finitely many), length as the pre-measure with numbers, then (0,1] = union of (1/(n+1), 1/n] as a countable union that *does* land back in the algebra, so the axiom's escape clause has teeth and telescopes to 1
- answered the user's direct question in the text: a pre-measure is the probability measure axioms **verbatim**, on an algebra, with countable additivity made conditional. And the reason is not taste: on an algebra the union might not be in the domain, and an axiom cannot constrain an undefined quantity
- sigma(A) now explained rather than cited: the operator reading, why a *smallest* one exists (intersect all sigma-algebras containing A, using that an intersection of sigma-algebras is one, with the power set guaranteeing the family is non-empty), and why the definition works from above (you cannot reach sigma(A) from below in finitely many rounds of complement-and-countable-union)
- Caratheodory broken into its three separate claims, with uniqueness called out as the strongest and most skimmed: committing to the length of every interval already fixes the measure of every Borel set. Added the outer measure as the intuition, the cheapest countable cover, and noted it is defined on every subset but only additive on the good ones, which is what the Vitali set already mentioned earlier on the page is about
- payoff example closing the arc: the extension measures sets the algebra could not even name. Singletons are not in A, are in sigma(A) as countable intersections, so Q ∩ (0,1] is Borel, and covering q_n by an interval of length eps/2^n forces its measure to 0. Nothing was chosen, it fell out of interval lengths plus the demand to be a measure
- the closing paragraph now maps the three stages onto the sequence case explicitly (interval -> cylinder, length -> prefix weight, comb -> "never stops"), which is the analogy [[tightness]] depends on
- used a `:::theorem` callout for the statement, not a `>` blockquote: the wording is a paraphrase, and a blockquote would read as a verbatim quotation of a source. Verified the unstyled type falls back correctly (accent colour, type name as title) as the style guide says it does
- verified in a browser at width: 0 KaTeX errors, the axiom array renders side by side, no horizontal overflow, lint clean

## [2026-07-15] ingest | Kashlak, "Probability and Measure" (STAT 571) plus its two lecture videos

- user-supplied, and a direct hit on the section revised earlier today. `src:6f36d06d5c` (Adam B. Kashlak, U. Alberta, 2022, 52pp) with a chapter map in the books README. Its lecture videos ("Cache Lack Math & Stats Lectures", L1 *What is a Measure?* 50min, L2 *Carathéodory's Extension Theorem* 94min) are recorded in `src:7681d21f68`
- **no verbatim transcripts stored**, deliberately, and the capture says why: 2.5h of someone's lecture is a large reproduction, the script carries every claim in better form, and auto-captions render all notation phonetically ("mu star", "a b bracket") so they are unquotable anyway. The capture holds provenance, a timestamped outline of both lectures, and the five framings that actually changed the pages, so the reasoning stays traceable without warehousing the text
- transcript tooling, recorded so it is not re-litigated: `youtube-transcript-api` is the natural tool and the user suggested it, but its fetch is currently broken against YouTube (lists tracks fine, then empty `timedtext` body -> ParseError). `yt-dlp --sub-format json3` returns the same structured non-overlapping segments. Worth noting I had first cleaned the VTT format with a hand-rolled dedup for YouTube's rolling captions; comparing against json3 showed it had *over*-counted by ~0.6% (leftover duplicate fragments, not lost text), but json3 needs no heuristic at all
- **the real defect this fixed:** the section asserted the algebra was "finite unions of half-open intervals" and never said why not just the intervals. Because the intervals are a **semiring**, not an algebra: closed under intersection, but a set difference of two intervals is *two* intervals. New subsection "Why 'finite unions of' intervals" with the ladder semiring -> ring -> field -> sigma-field as a table, so the example's shape is now derived rather than stipulated. Also records that field = algebra and sigma-field = sigma-algebra, since Kashlak says field throughout and the vault says algebra
- new subsection "What a set function can be", which is the taxonomy the user singled out: increasing, additive, countably additive, countably subadditive. Its payoff is the asymmetry that makes Carathéodory make sense, **subadditivity is cheap and additivity is expensive**: covers overlap, so covering always double-counts and can only overshoot, and equality is the thing you have to work for
- replaced a hand-wave I had left in the morning ("Carathéodory's contribution is to isolate the sets on which it does behave") with the actual mu*-measurability criterion, plus the reading that makes it not-opaque: B is a knife, E is anything, and B is measurable iff slicing E with it never leaves waste. The <= direction is automatic by subadditivity, so the whole content is the >=
- uniqueness now has a mechanism rather than an assertion: Dynkin's pi-lambda theorem, needing only that A is closed under finite intersection (a pi-system, which every algebra is), plus the caveat that it can genuinely fail without finiteness. Kashlak proves this where Cotterell et al. only cite it
- deliberately **not** imported: the rectangle-area opening of L1 (probability-spaces motivates from the probability side and already has its own opening), and the Vitali set derivation from §1.3.1 (the page mentions it in passing, and expanding it would be a page of its own). Both noted in the books README as the source if wanted later
- flagged for a future pass in the books README: ch2 (measurable/simple functions, integration) is the natural source for [[random-variables]] and [[expectation]], and ch3 overlaps [[concentration-inequalities]], [[convergence-of-random-variables]], [[law-of-large-numbers]], [[central-limit-theorem]], with a fuller Borel-Cantelli than the sketch in [[tightness]]
- verified: lint clean at 96 pages, 0 KaTeX errors, the ladder table renders, no horizontal overflow

## [2026-07-16] ingest | Formal Aspects of Language Modeling, chapter 3 §3.1: Representation-based Language Models

- **new page [[representation-based-models]]**, the chapter's thesis: nearly every LM is represent -> compare -> project, and architectures differ in exactly one slot (the context encoder h). The vault had the *mechanics* of this in language-modeling's "output layer" (h -> W_u h + b -> softmax) but never said what the chain means: the unembedding multiply is |Sigma_EOS| similarity measurements run in parallel, and the softmax is a *choice* of projection
- **notation: deliberately reused the vault's symbols, not the source's.** The script writes E for the symbol-representation matrix and enc(.) for the context encoder. Those are the same objects language-modeling already calls W_u and h(.), so the page uses W_u and h and says so. Introducing E/enc would have been a second vocabulary for one set of objects, which is the defect the prompting page was already fixed for once
- the gem, and the reason the page is worth having: the **variational characterization**, softmax(x) = argmax_p (p·x + tau·H(p)). The softmax is the distribution best agreeing with the scores, penalized for confidence, with temperature as the exchange rate. Both temperature limits then fall out of *one* fact rather than needing separate arguments (tau->0 switches the entropy term off leaving argmax; tau->infty lets it swamp the scores leaving uniform). Also explains why a softmax can never emit a hard zero, hence why these models cannot rule any string out
- **corrected a sign error in the source.** It says the sparsemax is recovered from the regularized-prediction family argmax_p (p·x - Omega(p)) by Omega(p) = -||p||_2^2. That is wrong and not merely cosmetic: with that sign the objective *maximizes* ||p||^2 over the simplex, which is a convex maximization attained at a vertex, so it would always return a one-hot. The correct regularizer is Omega(p) = (1/2)||p||_2^2, which turns the objective into argmin ||p - x||^2, the Euclidean projection, which is sparsemax's actual definition. The softmax case (Omega = -tau·H) is stated correctly in the source
- **the source's tightness theorem is stated more loosely than its own proof.** Theorem "Prop 5.9 in Du et al." claims tight if s·z_max <= log t, but (a) the proof carries an undefined constant k where s is meant, and (b) the proof actually establishes the condition only for all t >= N for some N, which the statement drops. Stated here as "for all large enough t", matching what is proven
- that result is the page's payoff and ties back to [[tightness]]: it makes tightness *geometric and checkable*. s = furthest any symbol's representation sits from EOS's, z_max(t) = largest context-representation norm at length t. Divide the softmax through by the EOS term so the absolute scores become gaps relative to EOS, bound the gaps by Cauchy-Schwarz, and you get an EOS floor depending only on t, which is exactly the shape tightness.md's divergent-lower-bound proposition wants. Corollary (Welleck et al. 2020): bounded encodings => tight, which is why most architectures are tight for free via their activations
- kept the Hilbert-space ladder because the source's sqrt(2) example earns it: a 1-D RNN recursion h_t = h_{t-1}/2 + 1/h_{t-1} is Newton's method on x^2-2, so over Q every iterate is rational but the limit is not. Completeness matters here specifically because contexts are arbitrarily long, so context representations are exactly the kind of infinite sequence that can converge out of the space
- figures: the three-step pipeline as a hand-authored SVG (schematic, allowed), and the temperature sweep as a **matplotlib PNG from real computation** (a plot of a function, so per the style guide never hand-drawn). Both limits verified numerically against the plot: tau=0.02 -> [1,0,0,0], tau=1000 -> [0.2503, 0.2501, 0.2499, 0.2496]
- caught only by rendering: the page 404'd... actually 500'd, with "navigation.json lists missing page". Not a content bug, a stale Vite `import.meta.glob` in a dev server started before the file existed. Restarting fixed it. Worth remembering, since lint passes happily while the site is broken
- verified: lint clean at 97 pages, 0 KaTeX errors, both figures load, all 14 internal links and all 3 deep anchors resolve, no horizontal overflow
## [2026-07-16] ingest | The user's own garden notes on backprop, gradient descent and optimizers -> a new optimization track

- three notes supplied by the user from `georgerowlands.ch/content/garden/ml/`, copied verbatim into the raw layer as `src:e513b3b742`, `src:bfa6742977`, `src:b0a467ca6a`, matching the existing `garden-*` convention. Copied from the repo rather than retyped, so the capture is exact
- **new track `concepts/machine-learning/optimization/`**, the vault's first. Six pages, slotted into navigation *before* recurrent-networks so the machinery precedes the architectures that depend on it: [[gradient-descent]], [[gradient-descent-convergence]], [[backpropagation]], [[automatic-differentiation]], [[vanishing-gradients]], [[optimizers]]
- **the split (6, not 3) was decided on evidence, not taste.** Two sub-topics had inbound demand already waiting. [[vanishing-gradients]] earns a page because recurrent-neural-networks and long-short-term-memory both already cover it for the recurrent case, residual-connections exists *to fix it*, layer-normalization mitigates it, and formal-aspects-2023 has a whole vanishing-gradient.tex; it sat inside backprop.md only because that is where the Jacobian product happens to appear. [[automatic-differentiation]] earns one as the generalization of backprop from layers to arbitrary elementary ops. Splitting GD mechanics from GD convergence theory keeps two ~500-line pages from becoming one ~900-line page
- wrote [[vanishing-gradients]] to *complement* rather than duplicate the RNN page, which already has a good recurrent-specific callout (product of Jacobians across time, shared W). The new page carries the general mechanism and the **depth** axis, and names the unifying point the sources leave implicit: vanishing gradients is one mechanism seen along two axes, and three of its four standard remedies (ReLU, normalization, residual connections) are the same idea, get a factor of one into the product. Added a link from the RNN callout, since a reader there would genuinely want it
- **figure decision reversed mid-task, correctly.** I had proposed regenerating all ~15 plots from real runs, on the assumption the originals were unavailable. The user pointed out they are in `workspace/georgerowlands.ch/assets/images/ml/`. The style guide ranks figure sources explicitly and "an existing image from a source or the user, used as-is" is **priority 1**, while a one-time matplotlib run is priority 3 — so the option I recommended was the one the guide ranks lowest. All 15 imported as-is, renamed to the vault's lowercase-hyphenated convention (optimizerNesterovDecomp.png -> optimizers/nesterov-lookahead.png etc.). computationalGraph.png keeps its "adapted from the PyTorch blog" attribution in the alt text, matching how word-embeddings credits its Raschka figure
- deliberately **kept the maths asides inline as callouts** (Lipschitz continuity, the chain rule, the multivariate chain rule, derivative/gradient/Jacobian/Hessian, EMA) rather than extracting them to `mathematics/`. The user has calculus notes still to come; creating stub maths pages now would only collide with that ingest. Flagged as the extraction candidates when those land, along with Cauchy-Schwarz and the spectral theorem, which the notes cite and the vault has no page for
- notation reconciled to the vault: the notes' $\ell$ for the loss vs the vault's $\mathcal{L}$, and the notes' cross-links to a Hugo garden (`/garden/ml/...`, `/garden/maths/...`) rewritten as wikilinks or dropped where the vault has no target yet. Kept $\boldsymbol{\delta}$, $\mathbf{J}$, $\kappa$, $L$-smooth, $\mu$-PL as-is, all standard
- verified: lint clean at **103 pages** (was 97), and in a real browser all six render with 0 KaTeX errors, all 15 figures loading, all 35 internal links plus every deep anchor resolving, and no horizontal overflow
- this also unblocks the *other* half of the pending work: [[language-modeling]] chapter 3 §3.2's practice survey (SGD, ADAM, initialization, early stopping, weight decay, label smoothing, dropout, normalization) can now **link into this track** instead of re-explaining it shallowly, which is exactly why the user asked for these first

## [2026-07-16] revise | Rebuilt the RNN page from the user's detailed review; ingested the d2l recurrent chapters as the source

- user reviewed [[recurrent-neural-networks]] closely and gave ~18 points. Pointed me at **Dive into Deep Learning** (d2l.ai) chapters `chapter_recurrent-neural-networks` and `chapter_recurrent-modern` as the source. Captured the 5 relevant files verbatim into `src:70734fcdcd` (bptt, rnn, sequence, bi-rnn, deep-rnn) with a README; the other chapter files (gru, lstm, seq2seq, beam-search, language-model, ...) are noted there as a not-yet-done follow-up that maps onto existing pages
- **wording/framing fixes**: dropped "Reading a chunk of network" and "ordered stream" (now "sequence", since that is the task); led with the *recurrent* word and why it names the thing; added the two-inputs/two-outputs intuition (x_t and h_{t-1} in, output and h_t out) with the zero initial state h_0; renamed "Input and output shapes" -> "Topologies"
- **new "Why carry a state" section** answering the missing-benefits complaint: parameters independent of length, and (the headline) run-memory constant in sequence length because the model holds only the fixed-size h_t, versus a transformer whose per-step work and KV memory grow with context. Framed the fixed-size state as the very bottleneck that causes the long-range problem
- **new BPTT section with the full derivation** (from d2l/Werbos 1990), which the user explicitly asked to make precise: the weight-tying rule (a shared weight's gradient sums over every step), the scalar recurrence ∂h_t/∂w = direct + through-the-past unrolled to the product-of-Jacobians, and the clean linear-matrix result ∂L/∂h_t = Σ_i (W_h^T)^{T-i} W_y^T ∂L/∂o, plus truncated BPTT. The (W_h^T)^power is the explicit seed of the next section
- **bidirectional and deep expanded with real formulas** (from d2l): forward/backward states with their own weights, **concatenation** to R^{2h} and a 2h-wide readout, and the point that it cannot stream so its home is encoding-with-full-context (BERT-like), not generation. Deep RNN: per-layer recurrence H_t^(l) with H_t^(0)=x_t, readout from the top layer. **Answered the user's question: deep RNN == stacked RNN** (d2l's own class is StackedRNNScratch); noted the two indices (t along the sequence, l up the stack)
- **vanishing/exploding deepened**: kept the Jacobian-product argument, added a scalar worked example (w^50 for w = 0.5/0.9/1.1/1.5, from 9e-16 to 6e8) and a **real computed plot** (`gradient-through-time.png`, matplotlib) of the operator norm of the accumulated Jacobian product over 60 steps for three spectral radii, verified numerically (vanish -> 1e-12, critical ~ 1, explode -> 1e6). Papers linked to live PDFs: Hochreiter 1991 thesis (Schmidhuber-hosted) and Bengio et al. 1994 (umontreal), both HEAD-checked 200
- **gradient clipping highlighted** as the user asked: its own callout-worthy paragraph with the rescale formula g <- g·min(1, θ/‖g‖), framed as a cheap near-universal default that is standard in Transformer training too, not an RNN-only trick
- **recursive-neural-networks removed** entirely (user had never heard of them and they did not fit): deleted the page + assets, purged refs from representation-learning, index.md, navigation. The "Recurrent is not recursive" section is gone
- **the bullet-point bug** in the screenshot: `.note ul li::before` was an inline-block marker, so in a "loose" list (any item with an embedded block image) every marker floated onto its own line above the text. Fixed in `site/src/app.css` with `position: absolute` + `li > p:first-child { margin-top: 0 }`. Verified the marker now aligns to the first text line (liTop 3937 vs firstLineTop 3941)
- **replaced the five separate topology PNGs with one clean combined SVG** (also sidesteps the loose-list layout), and removed the six now-orphaned images (5 type-*.png + the schematic gradient-clipping.png the user disliked). SVG subtitle bug caught in-browser: literal `$T_x=T_y$` since SVG cannot render KaTeX, fixed to Unicode "Tx = Ty" / "Tx ≠ Ty"
- verified in a browser: 0 KaTeX errors across all the new equations, all 9 figures load, 9 links resolve with 0 dead, no overflow, bullet markers aligned, topology figure legible. Lint clean apart from the pre-existing linear-algebra WIP errors
- **user decided the two open questions:** associative memory -> **skip for now** (stays logged as open); next -> **enrich the LSTM page from d2l**, done below

## [2026-07-16] revise | Enrich long-short-term-memory from d2l lstm.md + gru.md

- the page was already strong (colah-based: cell state, three gates, update, GRU variant), so this was surgical enrichment, not a rewrite. Pulled `src:66a0dc190a` and `src:c7b6aaf75e` into the existing d2l capture
- added d2l's **name-origin** intuition as a callout: a vanilla RNN has long-term memory in its slowly-changing weights and short-term memory in its ephemeral activations; the LSTM's cell is an intermediate store, a short-term memory made to last long. That is the "long short-term memory"
- sharpened the cell-state section with d2l's precise framing: the cell is an **internal node with a self-connected recurrent edge of fixed weight one**, contrasted with the RNN multiplying by learned $W_h$ each step. Linked to the RNN page's new gradient derivation via a deep anchor
- **turned the "why it beats vanishing gradient" claim into a real derivation** (the user's recurring "don't take it at face value" theme, now applied here too): differentiated the cell update to $\partial c_t/\partial c_{t-1} = \operatorname{diag}(f_t) + \text{small}$, chained to $\prod \operatorname{diag}(f_s)$, a product of forget gates rather than a power of $W_h$ with no $\tanh'$ squeeze. Tied it explicitly to [[residual-connections]] (same additive-identity trick across depth) and [[vanishing-gradients]] (same cure: a Jacobian factor near the identity). One-line contrast: RNN multiplies by a fixed learned $W_h$ and cannot help vanishing; LSTM multiplies by a per-step learned near-one gate and can keep the channel open when it matters
- Hochreiter & Schmidhuber 1997 now links the canonical JKU PDF; d2l sources added to frontmatter
- verified in a browser: 0 KaTeX errors, all figures load, all 8 links resolve including the two deep anchors into the RNN gradient section, no overflow. Lint clean apart from the pre-existing linear-algebra WIP
- GRU was already well covered on the page (reset gate inside the candidate, coupled update = update gate), so d2l's gru.md added nothing new to import; noted for completeness
- **still open from the d2l chapters:** seq2seq, encoder-decoder, language-model, text-sequence, and the from-scratch/concise RNN files, still captured in `src:70734fcdcd` and flagged not-yet-ingested (map onto transformer, language-modeling, tokenization)

## [2026-07-16] revise | Beam-search page: added the compute-cost spectrum from d2l (the page was already strong)

- user asked to ingest d2l's beam-search "although this should already be pretty strong" — and it was (greedy, suboptimality proofs, non-termination, the full beam algorithm with safe early stopping, length penalty, the Holtzman degeneration story). So this was a small honest addition, not a rewrite
- the one genuinely additive thing d2l has: the **three-way computational-cost spectrum**, which the page gestured at ("large beam becomes exhaustive") but never stated. Added a table: greedy $O(|Σ_{EOS}|T)$, beam $O(k|Σ_{EOS}|T)$, exhaustive $O(|Σ_{EOS}|^T)$ — beam is greedy times the width $k$, exhaustive is exponential and never used, so $k$ is the compute-vs-search dial
- also reconciled the length penalty: the page had the GNMT $((5+m)/6)^\alpha$ smoother; added d2l's plainer $1/m^\alpha$ form (α≈0.75) and framed both as tuning an exponent that interpolates raw objective (α=0) to geometric mean (α=1)
- verified in a browser: 0 KaTeX errors, the new table renders, all figures load, 9 links resolve, no overflow. Lint clean apart from the pre-existing linear-algebra WIP
- of the d2l recurrent chapters, this leaves only seq2seq/encoder-decoder (-> transformer/attention) and the language-model/text-sequence files (-> language-modeling/tokenization) uningested

## [2026-07-16] revise | Readability pass over the RNN page using d2l's sharper framings

- user asked to adopt any better wordings from the d2l notes. Two of d2l's framings were genuinely clearer than the current pages, applied surgically:
- **the n-gram -> latent-variable motivation** (d2l rnn.md), added to "Why carry a state": an n-gram conditioning on the last n-1 tokens must store ~|Σ|^n numbers, so seeing one token further back multiplies the parameter count; the RNN sidesteps the blow-up by storing not the history but a fixed-size *summary* h_t, which with a powerful enough recurrence is in principle lossless. Tied to the latent-variable view p(y_t | y_<t) ≈ p(y_t | h_{t-1}) that underlies [[language-modeling]] (new cross-link). This is a sharper baseline than the page's original "feed-forward forgets everything", and it reconciles with the later bottleneck point (lossless in principle, a bottleneck in practice)
- **"already deep through time" framing** (d2l deep-rnn.md), added to the deep-RNN section: even a single-layer RNN is deep in one direction (an input at step 1 passes through T applications before reaching the output at step T), so a deep RNN adds depth in a *second* direction, up the stack, to express richer same-step input->output relationships. Makes the word "deep" precise and reinforces the two-index (t along the sequence, l up the stack) distinction
- checked LSTM and beam-search too: their d2l counterparts had no wording clearly better than the current strong pages, so left unchanged (no churn)
- verified: 0 KaTeX errors on the new inline math, all figures load, 9 links resolve, no overflow, lint clean apart from the linear-algebra WIP

## [2026-07-16] restructure | ML folder rebuilt around a large-language-models area; probability-statistics grouped into 4 sub-tracks

- **the reframe (user's):** the wiki's `machine-learning/` had grown NLP-shaped, but the user's garden (georgerowlands.ch/garden/ml) organizes ML into areas, `bayesian/ computerVision/ llms/ rl/`, plus loose general notes. So today's whole ML folder is really just the `llms/` corner. I had first proposed `pretrained-models/` and `adaptation/` tracks; the user rejected both names and asked for a `large-language-models` folder. Confirmed two decisions via AskUserQuestion before moving anything
- **new ML layout.** `machine-learning/optimization/` stays a general track (backprop/gradient-descent/optimizers are shared, and future bayesian/CV/RL areas will use them, exactly as the garden keeps them loose at ml/ top level). Everything else went under `machine-learning/large-language-models/` in 7 tracks named from the user's own index.md headings: `language-modeling`, `embeddings`, `tokenization`, `recurrent-networks`, `transformers`, `decoding`, `transfer-learning`. The old 15-page `transformers` dumping ground (architecture + pretrained models + PEFT) split into `transformers` (attention machinery only), `transfer-learning` (bert/gpt/elmo/distillation/PEFT/adapter/prefix/lora/instruction-tuning/prompting), leaving `natural-language-processing/` empty and removed. The 3 root floaters (representation-learning, transfer-learning, instruction-tuning) got homes
- **prob-stat.** Gave `probability-statistics/` real disk sub-folders (it was 28 files flat with only a navigation grouping) and merged 5 groups to 4: `probability-foundations`(5), `distributions`(9, gained multivariate-gaussian which was misfiled under moments), `moments-dependence`(7), `asymptotics-inference`(7, absorbed the 1-page stochastic-processes = markov-chains). Also added the `linear-algebra` track (hadamard-product, linear-equations) to navigation, which existed on disk but was unlisted
- **what actually breaks on a move, and what doesn't.** Verified up front: wikilinks are slug-based (never break), and NO page references another by folder path, so links survived untouched. The only breakage vector is image embeds (relative). Pages moving deeper needed their `../` counts bumped: LLM track pages +1 (`../../../` -> `../../../../`), the 3 floaters +2 (they were only 2 deep), prob-stat pages +1. 64 pages moved, 42 asset-shifted, all delta-computed per page
- **execution gotcha:** many of the moved pages were untracked (`??`) so `git mv` failed; switched to `shutil.move` + `git add -A`, made idempotent (find-by-slug, skip if already at destination) after the first run half-completed
- CLAUDE.md updated: the layout note now documents the area level and the sub-track level, and the deeper `../../../../assets/` depth; the Images section too. This is a durable folder-layout decision so it belongs in the contract, not just here
- **verified in a browser, not just lint:** the depth-shift is exactly the kind of thing lint-plus-eyeball misses, so I drove 18 pages including all 3 two-level floaters. 65 images loaded, 0 KaTeX errors, 0 dead links. Lint clean except 6 pre-existing broken links in the user's WIP `linear-algebra` pages (dangling `[[matrix-multiplication]]` etc. to unwritten targets), which predate this work and are theirs to resolve
- the structure now has room for the rest of the garden: `bayesian/`, `computer-vision/`, `reinforcement-learning/`, `graph/`, classical-ML would come in as siblings of `large-language-models/` under `machine-learning/`

## [2026-07-16] ingest | Formal Aspects chapter 3 §3.2: Estimating a Language Model from Data. Chapter 3 complete

- **new page [[training-objectives]]**. Both halves done in one pass, which is why it waited: the practice half is now *links* into the optimization track rather than a shallow re-explanation, which is exactly what ingesting the user's garden notes first bought
- the page's thesis, and the reason it is not a duplicate of language-modeling's MLE section: **the training objective is a choice of divergence**, and the choice has consequences. language-modeling derives MLE -> NLL -> cross-entropy (the *what*); this page asks *why that objective* and reframes it. It takes the MLE derivation as given rather than repeating it
- **corrected two sign errors in the source**, both verified against the script's own prose:
  - **KL.** It writes `KL(p1||p2) = sum p1 log p2 - p1 log p1`, which equals `sum p1 log(p2/p1) = -KL(p1||p2)`: the *negative* divergence, always <= 0. That contradicts its own footnote requiring `D(p||q) >= 0` *and* its own description of KL as "the additional number of bits". Written here with the terms the right way round
  - **Confidence penalty.** It says the penalty adds `H(p_theta)` to the loss "to encourage high entropy". Adding entropy to a *minimized* loss rewards **low** entropy, i.e. more confidence, which is the opposite of a confidence penalty and contradicts the sentence's own stated intent. The term enters as `-beta*H(p_theta)` (Pereyra et al.). Both flagged in `:::warning` callouts so a reader comparing against the PDF is not left thinking the page is wrong
- the strongest thing the chapter has, made explicit: **why nobody uses reverse KL.** Not because mode-seeking is worse for generation (it is arguably better), but because forward KL takes its expectation over the data, so a Monte Carlo estimate is just the corpus average, whereas reverse KL needs to *query* p_LM for the probability of strings the model invents, and a dataset gives samples, not access. The choice is forced by what a dataset **is**. That also explains why mode-seeking methods end up in reinforcement learning, with a reward model standing in for the query
- mean-seeking is now derived rather than asserted: cross-entropy is infinite if the model misses any observed string, but strings absent from the data drop out of the sum entirely, so the pressure is one-directional, cover everything at no cost for over-covering. Tied to [[representation-based-models]], since the softmax cannot emit an exact zero, so the model *cannot* rule anything out even in principle
- misspecification framed as the normal case rather than a caveat: since p_LM is essentially never in the model family, the **information projection** reading is what a trained model always *is*, and the choice of divergence defines *which* wrong model you get when no right one exists
- stated flatly what the source hedges: **a masked language model is not a language model.** It defines no distribution over Sigma*, so nothing in [[tightness]] applies to it. Useful encoder, category error to call it a language model
- notation follows the rule settled earlier today: loss `L`, likelihood `\mathcal{L}`, log-likelihood `\ell`. The MLM pseudolikelihood is `\ell_MLM` (a log-likelihood, correctly `\ell`), and the empirical distribution is `\tilde{p}`
- verified: lint clean at **104 pages**, and in a browser training-objectives plus the four pages it touches render with 0 KaTeX errors, all 72 internal links and every deep anchor resolving, no overflow
- **chapter 3 is now complete.** Remaining from this book: ch4 (classical LMs: n-gram, finite-state, context-free) and ch5 (neural LMs: RNN/transformer expressivity, vanishing gradients, state-space models). Ch5's `vanishing-gradient.tex` now has a page waiting for it in [[vanishing-gradients]]
- still outstanding and unchanged: the user's **calculus notes**, which the maths callouts across the optimization track are staged to be extracted into (Lipschitz continuity, chain rule, Jacobian/Hessian, Taylor, Cauchy-Schwarz, spectral theorem) Its conceptual half is genuinely additive (the empirical distribution as Dirac deltas; the objective as a *choice of divergence*; cross-entropy = KL = MLE; mean-seeking vs mode-seeking and why reverse KL is intractable given only samples; consistency and the information-projection reading of misspecification). Its second half (data splits, SGD/momentum/ADAM, initialization, early stopping, weight decay, label smoothing, dropout, batch/layer norm) is a generic-ML survey that the source itself calls "a more general overview", and ingesting it would mean opening a training/optimization track in the vault off a source that treats it shallowly. Recommend doing the conceptual half and leaving the practice survey

## [2026-07-16] ingest | New n-gram-models page: the classical language model that was used everywhere but defined nowhere

- prompted by the user's question: n-grams were leaned on as a known baseline in representation-based-models ("throws away all but the last few symbols"), training-objectives ("a pile of simplices, one per context"), and the RNN page's new |Σ|^n motivation, but were **never actually defined**. A real gap with clear inbound demand, so a dedicated page rather than a buried section (one concept per page; language-modeling is already ~800 lines)
- fetched d2l ch1 `language-model.md` into the existing capture; wrote [[n-gram-models]] from it: the chain-rule factorization, the Markov assumption p(y_t|y_<t) ≈ p(y_t|last n-1), the unigram/bigram/trigram table, **learning as counting** (MLE = ratio of corpus counts, with a worked toy-corpus bigram), the sparsity wall (unseen n-grams → zero probability → one bad trigram vetoes a sentence), Laplace add-ε smoothing with the ε→uniform limit, and the three reasons it lost to neural models (storage |Σ|^n, no cross-word generalization cat/feline, long contexts always novel)
- placed it to *pay off* the existing references rather than duplicate: it states explicitly that the n-gram is the crudest [[representation-based-models]] encoder (throw away all but last n-1, look up a table) and the concrete case of training-objectives' "pile of simplices", and closes with the note that a bigram is a probabilistic finite-state automaton, which is the object [[tightness]]'s worked examples use. Cross-linked to [[markov-chains]] (the assumption), [[maximum-likelihood-estimation]] (the counts are the MLE), [[word-embeddings]] (what fixes the no-similarity problem), RNN and transformer (what replaced it)
- reader links added from the three pages that used n-grams as a baseline, so a reader hits the definition: recurrent-neural-networks, representation-based-models, training-objectives. Navigation places it right after language-modeling (the classical predecessor, before the theory pages that reference it); index.md catalog entry added
- verified: 0 KaTeX errors, the order table renders, 10 links + all deep anchors resolve, no overflow, all three inbound links confirmed pointing here. Lint clean apart from the linear-algebra WIP (now 13 errors, down from 17 as the user has been filling in that track)

## [2026-07-16] revise | Added the neural probabilistic LM (Bengio 2003) to n-gram-models, the missing "first neural language model"

- user asked whether the n-gram next-word predictor that is one of the first language models was included. It was not: the just-written n-gram page jumped from count-based n-grams straight to RNN/transformer, and the **feedforward neural net language model (NNLM, Bengio et al. 2003)** was only referenced obliquely elsewhere (word2vec gives its cost formula; word-embeddings calls it "learned word vectors as a by-product"), never explained
- added a "The first neural language model" section: it keeps the n-gram window of n-1 tokens but replaces the count table with a small net, x = concat of shared embeddings E·y, then softmax(b + Wx + U tanh(d + Hx)). Sourced from the JMLR paper (link HEAD-checked 200)
- framed it as the hinge of the whole track: two of the n-gram's three walls fall from the shared embedding E alone, generalization across words (Bengio's own "the cat is walking in the bedroom" -> "a dog was running in a room" example) and the sparsity wall (a smooth function interpolates unseen n-grams instead of assigning zero), while the third wall, the fixed window, is what the RNN later removed. Noted the embeddings that were a by-product here became the target once word2vec stripped the hidden layer, and the represent-compare-project shape survived to the transformer
- reader links: word2vec and word-embeddings' "feedforward neural net language model" mentions now deep-link to the new section (its definitional home). Verified both anchor links resolve
- verified: 0 KaTeX errors, NNLM anchor present, Bengio JMLR link present, all 23 internal links resolve, no overflow. Lint clean at 112 pages, 0 warnings (only the linear-algebra WIP errors remain, now 11)

## [2026-07-18] revise | Reordered and corrected the recurrent neural networks page

- moved loop unrolling before the cell equations so the rolled diagram first becomes a time-ordered computation graph, then the page zooms into one shared recurrent step
- separated hidden state from task output, qualified initial-state choices and constant-memory inference, and clarified the one-to-many and encoder-decoder topologies
- placed the architectural variants before training, rewrote the linear BPTT recurrence with direct indexing, and corrected the nonlinear analysis so changing activation Jacobians are not described as powers of one fixed matrix
- distinguished the finite-state representation bottleneck from the gradient optimization problem; moved TBPTT to the final practical-responses section and explained that it limits cost and long Jacobian paths but sets cross-boundary gradients to zero rather than curing vanishing gradients
- verified the RNN page has no wiki-lint findings and compiles through the site renderer. The repository still has 11 unrelated broken links and one failing deep anchor in the in-progress linear-algebra pages

## [2026-07-18] revise | Unified the RNN diagrams and replaced the gradient plot with a measured experiment

- replaced the old bright PNGs for the bidirectional and deep variants with accessible 640-pixel SVGs that reuse the topology figure's green inputs, indigo hidden states, amber outputs, slate arrows, typography, and rounded geometry
- the bidirectional SVG makes the two recurrence directions, shared inputs, per-position concatenation, and outputs explicit. The stacked SVG separates horizontal depth through time from vertical depth through three layers
- regenerated gradient-through-time.png with Python from exact BPTT recurrences through 128 seeded tanh RNN trajectories. The controlled experiment uses hidden width 32, sequence length 60, small Gaussian inputs, and random orthogonal recurrent matrices scaled to 0.7, 1.1, and 1.5, with median curves and 20th-to-80th-percentile bands
- updated the page prose and alt text to state the experimental setup. XML parsing, PNG verification, asset resolution, and the RNN page's wiki lint all pass. The site still stops at the unrelated existing linear-algebra deep-anchor error during prerender

## [2026-07-18] revise | Replaced the custom RNN gradient plot with the preferred source figure

- replaced the seeded tanh-only simulation with Michael Brenndoerfer's supplied 60-step comparison of tanh and sigmoid gradient decay at recurrent spectral radii 0.80 and 0.95
- rewrote the visible figure caption to define ρ as the spectral radius of the recurrent weight matrix, the largest absolute eigenvalue, and to explain how it relates to expansion and contraction
- added a direct credit link to the source chapter and verified the downloaded PNG and page asset reference

## [2026-07-18] revise | Added a computed gradient-clipping visualization

- generated a synthetic two-parameter loss and ran gradient descent twice from the same initialization with the same learning rate, changing only whether global-norm clipping was enabled
- the upper comparison shows the unclipped optimizer zig-zagging across the steep direction while clipping bounds the update length and produces a controlled path toward the same minimum
- the lower panel plots the clipped run's raw and applied gradient norms at every step, marks the threshold theta = 4, and makes both the removed excess and the inactive region visible
- added the figure and interpretation directly after the global-norm formula. The 2088 x 1565 PNG verifies successfully, its asset link resolves, and the RNN page has no lint findings; the repository still reports 7 unrelated broken links in the in-progress linear-algebra pages

## [2026-07-18] revise | Simplified the gradient-clipping figure

- regenerated the Matplotlib figure without the overall title, subtitle, panel headings, footer caption, callout annotations, or trajectory arrowheads
- retained only the loss surfaces, computed optimization paths, start and minimum markers, gradient-norm curves, axis labels, and compact legends needed to read the comparison
- verified the replacement 2052 x 1368 PNG successfully

## [2026-07-18] revise | Made the gradient-clipping comparison demonstrate convergence

- adjusted the synthetic loss and learning rate so the unclipped run crosses the basin repeatedly with growing oscillations, then diverges, instead of eventually recovering faster than the clipped run
- with the same initialization and learning rate, global-norm clipping at theta = 4 bounds the steep outer updates, reaches the locally stable region, and converges to within 0.264 parameter-distance of the minimum in 30 steps
- updated the surrounding explanation to state the important limitation: clipping cannot rescue a learning rate that remains unstable in the local region where clipping is inactive
- retained the simplified presentation with only axes and legends; the replacement 2052 x 1404 PNG verifies successfully

## [2026-07-18] revise | Extended both gradient-clipping runs to 30 steps

- replaced the rapidly overflowing quartic outer region with a continuous synthetic loss that has finite steep outer curvature and a flatter locally stable region
- both the unclipped and clipped optimizers now execute and display all 30 updates from the same start with the same learning rate
- added the unclipped gradient norm to the lower panel and changed that axis to a logarithmic scale: the unclipped norm grows from about 31 to 413, while the clipped applied norm never exceeds theta = 4 and decays as the trajectory converges
- updated the figure description and verified the replacement 2052 x 1404 PNG

## [2026-07-18] revise | Linked optimizer descriptions to their primary sources

- added inline source links for Polyak heavy ball, Nesterov acceleration, AdaGrad, Adam, AdamW, and Muon, using archival journal pages, JMLR, or arXiv as appropriate
- linked RMSProp to Hinton, Srivastava, and Swersky's original lecture 6 notes and stated explicitly that it originated in lecture material rather than a conventional paper
- linked Muon to both Jordan et al.'s original 2024 release and the 2025 arXiv scaling paper discussed later on the page
- corrected the velocity-form introduction: it is another notation for Polyak's heavy-ball method, not a separate optimizer originating with the 1986 backpropagation paper
- verified that the optimizers page has no lint findings; repository-wide lint still reports 5 unrelated missing fundamental-subspaces links in the in-progress linear-algebra pages

## [2026-07-18] revise | Technical and teaching review of the optimizers page

- clarified the page's organizing model: an optimizer converts gradients into updates, with momentum carrying directional history and preconditioning correcting uneven scale coordinatewise or matrixwise
- replaced the categorical saddle-point account with a more precise distinction between exact saddles and the flat, weak-curvature neighborhoods that usually slow practical training
- corrected momentum's velocity buffer from an exponential average to an unnormalized exponential sum, removed the "free tenfold acceleration" framing, and explained that momentum and learning rate jointly control stability
- qualified Nesterov's acceleration guarantees by their smooth-convex assumptions and distinguished the practical fixed-momentum look-ahead equations from the scheduled method used in the proof
- explained AdaGrad's monotone decay as both its convergence mechanism and its dense, non-stationary limitation; tightened the EMA description so boundedness is not claimed without conditions
- rewrote Adam in standard paper and library notation with raw gradients, first and second moments, bias correction, and the complete update; replaced the misleading confidence interpretation with a signed consistency-to-scale heuristic
- made AdamW notation consistent with the revised Adam equations and clarified exactly where coupled L2 regularization enters the moment estimates and adaptive preconditioner
- corrected Muon's Newton-Schulz explanation: the exact polar factor sets nonzero singular values to one, while the tuned five-step polynomial deliberately returns an approximation in a band around one; also separated empirical motivations and workload-specific scaling results from guarantees
- added a comparison table covering optimizer state, rescaling geometry, strengths, and trade-offs, and replaced the universal-default recommendation with workload- and parameter-shape-aware guidance
- the optimizers page compiles through the site renderer with no page-specific KaTeX or link errors. Full prerender still stops on the unrelated existing /matrices#Outer product anchor, and repository lint still reports the 5 unrelated fundamental-subspaces links

## [2026-07-18] revise | Removed the optimizer comparison table and clarified momentum normalization

- removed the comparison table at the user's request while retaining the prose guidance on choosing an optimizer
- made the velocity unrolling explicit for zero initial velocity and indexed all gradients from 0 through k
- showed that heavy-ball velocity coefficients sum toward eta/(1-beta), not one, and related the convention exactly to the normalized gradient EMA by v = -eta m/(1-beta)
- corrected the momentum figure description from "velocity average" to "weighted gradient history"

## [2026-07-18] revise | Deepened the vanishing-gradients explanation

- rewrote the page around realized vector-Jacobian gains, showing both the operator-norm bound and the exact product and log-sum along the gradient direction
- added a computed sigmoid and derivative comparison with repeated-gain curves, a numerical saturation example, and the important sigmoid-plus-binary-cross-entropy output exception
- corrected the recurrent derivation to use an ordered product of state-dependent activation and recurrent-weight Jacobians rather than treating backpropagation through time as a pure matrix power
- added concrete diagnostics and separated the roles of initialization, activation choice, normalization, residual paths, gated memory, clipping, truncated BPTT, adaptive optimizers, and numerical precision
- added a three-panel SVG comparing plain, residual, and gated gradient paths, plus a computed forget-gate retention plot with the half-life equation and values for gates 0.9, 0.99, and 0.999
- qualified the explanations of ReLU, residual identity paths, and LSTM gating so none is presented as an unconditional gradient guarantee
- verified both PNGs, parsed the SVG as XML, and compiled the page through the production renderer. Repository lint retains only 5 unrelated fundamental-subspaces links; full prerender retains the unrelated existing /matrices#Outer product anchor failure

## [2026-07-18] ingest | ETH Transformer-based Language Models lecture

- preserved the 69-slide source as `src:1153cfcdd0` after reading every slide as extracted text and as a rendered image
- added [[attention-scores]] to separate the pre-Transformer history and the cosine, additive, location, bilinear, dot-product, and scaled-dot-product score families from the already large [[attention]] page
- added [[attention-masks]] with the exact pre-softmax additive mask and the full visibility mapping for encoder-only, decoder-only, and encoder-decoder models
- added [[rotary-position-embedding]] with the pairwise rotation construction, the relative-offset derivation, implementation form, comparison with absolute sinusoids, and an extrapolation caveat
- added a scoped [[representational-capacity]] primer that separates capacity, optimization, and generalization, and qualifies the practical fixed-state bottleneck against ideal infinite-precision theory
- expanded [[attention]] with the hard-table to soft-lookup derivation and diagram, and expanded [[positional-encoding]] with the recurrence counter, permutation equivariance, causal-mask nuance, and the absolute-sinusoid versus RoPE distinction
- expanded [[layer-normalization]] with the exact normalization axes, BatchNorm comparison, the limits of the internal-covariate-shift explanation, and RMSNorm
- expanded [[transformer]] and [[kv-cache]] with architecture-to-mask mapping and the prefill versus decode execution model, including a new schematic

## [2026-07-18] ingest | Jia-Bin Huang RoPE video transcript

- preserved the video's English caption transcript at `src:fcd7fd64b1` and linked the original video from the relevant concept pages
- expanded [[positional-encoding]] with exact addition, concatenation, projected-concatenation, and learned-mixture alternatives, including why addition is a constrained rather than equivalent form
- made injection depth explicit: absolute position enters once at the bottom of each original Transformer stack, while RoPE or relative score biases operate inside repeated attention blocks
- expanded [[rotary-position-embedding]] with learned high- and low-frequency roles, position interpolation, frequency-aware scaling, and the distinction between a mathematically defined phase and a validated extended context

## [2026-07-18] ingest | Outlier RoPE video transcript

- preserved the video's English caption transcript at `src:e265b7f051` and linked the original walkthrough from [[rotary-position-embedding]]
- added a parameter table separating head width, rotary width, plane index, base, angular frequency, token position, phase, and wavelength
- derived why 2D is the smallest smooth nontrivial real rotation and why a fixed-axis 3D rotation reduces to one planar rotation plus one unchanged coordinate
- generalized the argument through the block-diagonal form of real skew-symmetric generators, showing that 2D planes are canonical rather than an arbitrary implementation shortcut
- clarified that image 2D RoPE and video 3D RoPE refer to input coordinate axes while their channel transforms still use 2-by-2 rotation blocks
- added a schematic comparing pairwise block rotations with the 2D-plus-1D decomposition of a fixed-axis 3D rotation

## [2026-07-18] revise | Consolidated Transformer concept ownership

- merged the score-function history and all causal, padding, and architecture-to-mask mechanics into [[attention]]
- merged the complete RoPE explanation, including the canonical 2D-block derivation, parameter map, and context scaling, into [[positional-encoding]]
- removed the standalone `attention-scores.md`, `attention-masks.md`, and `rotary-position-embedding.md` pages after preserving their content in the parent pages
- trimmed [[transformer]] to stack composition, sublayers, model families, and the recurrence comparison. Teacher forcing remains in [[training-objectives]], while prefill and decode remain in [[kv-cache]]
- moved the mask and RoPE diagrams under their new owning concept asset directories and updated the index, navigation, and cross-links
## [2026-07-18] revise | n-gram models page (review pass)
- rewrote the intro so the unbounded-context problem is stated plainly, and replaced "finite by fiat" with an explicit-assumption framing
- derived the unigram and bigram MLE from the corpus likelihood (Lagrange), replacing the bag-of-words prose so "count and divide" is shown, not asserted
- added a "Where sentences start and stop" subsection covering start/stop boundary markers, and swapped the cat/dog toy corpus for a "she/he drinks" running example
- dropped the Zipf reference for a counting+language intuition on why higher-n grams get rarer and noisier; added an explicit zero-probability example (*he drinks tea*)
- sharpened the "no generalization across similar words" claim (the similarity is in the data; a count table over atomic symbols cannot represent it)
- authored assets/n-gram-models/bengio-nplm.svg and expanded the Bengio NPLM section, tying the *he drinks* zero to the shared-embedding fix

## [2026-07-18] revise | Semantic and reading-flow review of the Transformer track

- reordered [[attention]] so the core operation leads into score functions, self-attention, cross-attention, masks, and computational cost. Moved the worked example after the self-attention definition and qualified naive quadratic-memory claims for memory-efficient kernels
- rewrote [[multi-head-attention]] with separate notation for model-width inputs and per-head queries, keys, and values. Replaced the categorical runtime claim with an exact fixed-width arithmetic and parameter comparison
- reordered [[positional-encoding]] so the RoPE relative-score derivation precedes the deeper 2D canonical-form argument. Removed a permutation-symbol collision, clarified sinusoidal notation, and qualified learned-table and extrapolation limits
- revised [[residual-connections]] and [[layer-normalization]] to distinguish the identity contribution, post-norm, pre-norm, the standardized intermediate, and the learned affine output
- tightened [[transformer]] and [[kv-cache]] by clarifying layer parameter sharing, convolutional path length, asymptotic cache savings, grouped-query cache width, and hardware-dependent latency
- reviewed all Transformer-track headings, cross-links, sources, assets, and navigation order. No short link-only sections or repeated long sentences remain
## [2026-07-18] revise | n-gram models page (review pass 2)
- promoted the unigram and bigram MLE derivations to :::proof callouts with explicit objective, Lagrangian, derivative-set-to-zero, and solve steps (align*), matching language-modeling's theta/ell notation
- reframed boundary handling as PAD padding (link to tokenization special tokens) with the "every symbol appears at all positions" 4-gram intuition; dropped the <s>/</s> markers
- swapped the she/he-drinks corpus for a robin/sparrow running example (repetition only in function words), probabilities in an align*, threaded through the zero example and the generalization point
- added a note that the unigram is just the word-frequency table, so sampling yields mostly stopwords; added a :::proof that add-epsilon smoothing stays a valid distribution
- removed the "Why it was replaced" summary section, folding storage into the simplex/warning-sign paragraph and the generalization limit into a bridge into the neural section; rewrote the Bengio intro to stand alone

## [2026-07-18] ingest | Completed the linear algebra garden

- completed the ingestion of the ten original garden articles as thirteen mature concept pages while retaining the source order, examples, terminology, and voice where mathematically sound
- added [[fundamental-subspaces]] to cover the missing latter half of the vector-spaces source, including all four subspaces, basis and membership tests, rank-nullity, affine solution sets, Gram products, and the augmented-matrix construction
- kept the deliberate splits into [[inner-product]], [[matrix-multiplication]], and [[lu-decomposition]] because each owns a reusable concept and the resulting pages satisfy the one-concept contract
- completed the unfinished matrix-family sections for Householder, block, banded, bidiagonal, tridiagonal, Toeplitz, and Hankel matrices without creating thin standalone pages, and filled the inverse-method placeholders with Gauss-Jordan, adjugate, determinant, eigenvalue, and singular-value treatments
- corrected mathematical issues in the partial ingestion, including the inverse signs, Gaussian-elimination example, rectangular-system scope, composition order, outer-product rank edge cases, rank-sum conditions, pivoting claims, and fundamental-subspace dimensions and orthogonality
- added the complete linear-algebra track to the index and reader-order navigation, repaired deep links, and promoted all thirteen pages to mature
- verified the result with a clean wiki lint over 119 pages, all 16 Rust tests, zero Svelte diagnostics, and a successful production site build

## [2026-07-18] revise | Connected linear equations to their graphs

- expanded [[linear-equations]] with a graph-reading guide for slope, rise over run, axis intercepts, point membership, coefficient changes, and equivalent scaled equations
- added a labeled graph of $2x+y=4$ that derives $y=-2x+4$ and reads its slope and intercepts visually
- added a system graph that reads the intersection $(2,2)$ from the axes and verifies that the point satisfies both equations
- validated all linear-equation SVGs as XML, ran a clean wiki lint over 119 pages, found zero Svelte diagnostics, and completed a production site build

## [2026-07-18] revise | Simplified the linear-equation figures

- added a number-line visualization showing the single solution of $3x=6$
- removed the explanatory side panels and substitution checks from the slope and system figures so the surrounding prose owns the derivations
- replaced overlapping on-line labels with compact legends and repositioned the intercept and slope annotations
- validated the SVGs, ran a clean wiki lint and Svelte check, and completed a production site build

## [2026-07-18] ingest | Finished the advanced linear algebra garden

- preserved all thirteen remaining garden articles as immutable MDX sources and imported nineteen referenced source figures under concept-owned asset directories
- added sixteen mature pages in reader order: [[broadcasting]], [[orthogonality]], [[orthogonal-projections]], [[least-squares]], [[qr-decomposition]], [[determinant]], [[complex-linear-algebra]], [[eigenvalues-and-eigenvectors]], [[eigendecomposition]], [[quadratic-forms]], [[matrix-definiteness]], [[cholesky-decomposition]], [[singular-value-decomposition]], [[matrix-norms]], [[moore-penrose-pseudoinverse]], and [[principal-component-analysis]]
- split the oversized projection and eigendecomposition sources by concept ownership so prerequisites now build from orthogonality through projection, least squares, QR, eigenvectors, diagonalization, definiteness, SVD, norms, pseudoinverses, and PCA
- completed the source stubs for quadratic forms, definiteness, and PCA, and added the missing spectral, Frobenius, nuclear, rank-one atomic, and Schatten norm treatment with spectral-nuclear duality, rank inequalities, stable rank, and the nuclear norm as a convex rank surrogate
- corrected source issues involving orthogonal zero vectors, rectangular orthonormal matrices, least-squares rank assumptions, ridge regularization, QR triangular entries and inverse order, signed determinant geometry, orthogonal-matrix eigenvalues, transpose eigenvectors, SVD dimensions and subspaces, and tall versus wide pseudoinverse cases
- connected exact rank to singular values, stable rank, and nuclear regularization on [[matrix-rank]], then added all pages to the index and reader-order navigation
- verified a clean wiki lint over 135 pages, zero Svelte diagnostics, valid KaTeX rendering for the new pages, and a successful production site build

## [2026-07-18] revise | Added visual flow to advanced linear algebra

- replaced the inherited eigendecomposition figure with a minimal SVG showing the original basis, eigenbasis coordinates, diagonal scaling, and return map
- added a computed SVD plot showing the unit circle after right-basis alignment, singular-value scaling, and the final left rotation
- added a singular-value SVG that connects one spectrum to spectral, Frobenius, and nuclear norms and to rank without duplicating the surrounding derivations
- added computed contour plots for positive-definite, positive-semidefinite, and indefinite quadratic forms, plus a computed PCA projection plot with orthogonal residuals
- kept labels inside the figures to short stage names and formulas, leaving explanation to nearby prose and captions

## [2026-07-18] revise | Integrated linear-algebra links into the exposition

- removed the `Related concepts` footers from all sixteen advanced linear-algebra pages
- retained useful connections at their first meaningful mention and removed reciprocal or tangential links that added no reading value
- made the no-link-dump convention explicit in the style guide so future pages keep links inside explanatory prose

## [2026-07-18] revise | Grouped the linear-algebra navigation

- kept the ten foundational pages from linear equations through matrix rank directly at the Linear Algebra root
- grouped the remaining pages into linear systems, orthogonality and least squares, eigenvalues and quadratic forms, and singular values and low-rank methods
- mirrored the hierarchy in the catalog and changed tree rendering so root pages appear before child groups

## [2026-07-19] revise | Deepened and organized probability and statistics

- expanded [[probability-spaces]] from the original garden note into a worked measure-theory path: algebras versus sigma-algebras, the semiring-to-sigma-field ladder, pre-measures, outer measure, Carathéodory measurability and extension, and Dynkin's pi-lambda uniqueness mechanism
- preserved the original explanation and examples, then used the formal-language-modeling measure primer and Kashlak's course notes and lectures to fill the construction gap rather than turning the page into a reference summary
- grouped the 29 probability and statistics pages into probability foundations, distributions, moments and dependence, and asymptotics and inference, with [[multivariate-gaussian]] beside the other distributions and [[markov-chains]] at the end of the asymptotic sequence
- updated every moved image path, the sidebar's reader order, and the vault contract for the additional folder depth
- verified the result with a clean wiki lint over 135 pages

## [2026-07-18] revise | recurrent-neural-networks page (review pass)
- rewrote the BPTT section in matrix notation (dropped the scalar f/g schematic): three explicit steps (delta recurrence, unroll to the Jacobian product, weight gradients), with the linear case as the matrix-power specialization
- renamed "Long-term dependencies and the gradient" to "Vanishing and exploding gradients"; removed the two sub-headers and merged into problem-then-solution flow; fixed the internal anchor link
- replaced the clouds/France examples so the short gap (three words) and long gap (dozens of words) are literally different distances
- clarified seq2seq output length (decoder stops on EOS, not fixed/padded); noted sum/average/multiply as alternatives to concatenation; added readout bias to the deep and bidirectional readouts for consistency
- reworded the inference-vs-training scaling paragraph; fixed-size/fixed-dimension wording; noted weights (not just the hidden state) count toward memory; dropped "count-based" from the n-gram link
- rebuilt bidirectional-rnn.svg: forward chain now on the bottom row, and recurrent connections drawn last so their arrowheads render on top of the boxes (previously hidden behind them)

## [2026-07-18] revise | recurrent-neural-networks BPTT detail (review pass 2)
- expanded the BPTT derivation: component-wise readout Jacobian (o wrt h = W_y), the diag(tanh')·W_h one-step Jacobian shown as a chain-rule composition, the delta recurrence with an align* multi-step unroll that builds up the Jacobian product, and the weight-gradient step
- switched the preactivation symbol from a to z per the usual ML convention
- made the norm bound explicit via spectral-norm submultiplicativity (matrix product -> product of scalars -> power over distance)
- removed the duplicate "Source: Michael Brenndoerfer" from the gradient figure alt so only the italic figure-source line remains
- clarified which pathology each remedy targets: clipping = explosion only (a vanished gradient can't be rescaled back), gated cells = vanishing (keep the per-step factor near 1), truncation = bounds the Jacobian-product length (limits explosion/compute, zeroes long-range, does not cure vanishing)

## [2026-07-18] revise | LSTM + cross-page anchors after RNN edits
- removed the Brenndoerfer figure-source line under the gradient-through-time plot (per request)
- fixed anchors broken by the RNN section renames: LSTM's two links (#why-the-gradient-vanishes-or-explodes -> #vanishing-and-exploding-gradients and #backpropagation-through-time) and vanishing-gradients.md (#practical-responses -> #vanishing-and-exploding-gradients)
- reviewed LSTM vanishing-gradient derivation: already consistent with the RNN page's Jacobian-product framing (forget-gate product / constant error carousel), no content change needed

## [2026-07-18] revise | RNN/LSTM notation unification
- RNN page: preactivation z -> a (frees z; avoids clash with GRU update gate), output o_t -> \hat{y}_t (frees o_t; avoids clash with LSTM output gate; distinct from target y_t via the hat)
- updated rnn-topologies.svg and bidirectional-rnn.svg output labels to ŷ, plus the topologies legend and both alt texts
- unified vector-concatenation bracket to a semicolon across the LSTM page (10 occurrences) to match the RNN and n-gram pages
- result: RNN and LSTM share h_t/x_t/W_h/⊙/tanh/σ and now have no symbol meaning two different things across the two pages; lint clean

## [2026-07-19] revise | vanishing & exploding gradients page overhaul
- LSTM page: added note that W[h;x] block-partitions to W_h h + W_x x, explaining why the LSTM keeps the concatenated form and the RNN keeps the separated form
- renamed the page title to "Vanishing and exploding gradients" (kept the vanishing-gradients slug so inbound links hold)
- derived the operator-norm bound from the spectral-norm definition + submultiplicativity instead of asserting it
- folded the standalone "during training" section into one compact :::note (per-layer gradient-norm logging, temporal-distance plot)
- split "Activations and initialization" into two subsections; rewrote initialization with the forward-variance recursion motivating Xavier/He
- rendered relu-derivatives.png (matplotlib) mirroring the sigmoid figure, showing q=1 flat vs the sigmoid's q=0.25 collapse; embedded in the Activations subsection
- split the single gradient-paths.svg into residual-path.svg and gated-path.svg; deleted the old combined diagram
- expanded residual (subset-expansion of the (I+J_F) product with the lone identity route), normalization (pre- vs post-norm stacked products), and gating (diag(f) product) with the unrolling made explicit

## [2026-07-19] revise | LSTM page detail + RNN/LSTM references
- added the vanilla RNN chain image (colah LSTM3-SimpleRNN) before the LSTM chain for direct comparison
- renamed "The cell state" to "The cell state and the hidden state"; added the top/bottom distinction, roles, why-two, information-highway framing, and a bold-vs-diagram (c_t vs C_t) notation bridge
- threaded the subject/gender/number running example through the input gate, cell update, and output gate (output reveals number, keeps gender in the cell)
- added a :::note that forgetting is destructive (cell state is the only memory; ties to residual/identity path)
- rewrote the BPTT section to be explicit that decay is still possible for f<1 but controllable and switch-off-able at f=1; added a worked example (0.85^100 vs 0.99^100) and the Brenndoerfer RNN-vs-LSTM theoretical-gradient-decay figure
- added Brenndoerfer guide reference links to both the RNN and LSTM pages
- downloaded assets: vanilla-rnn-chain.png (colah), lstm-theoretical-gradient-decay.png (Brenndoerfer)

## [2026-07-19] revise | LSTM cell state uppercased (C_t)
- switched the cell state c_t -> C_t (and candidate ĉ_t -> C̃_t) on the LSTM and vanishing-gradients pages and in gated-path.svg, matching the canonical LSTM diagrams
- reworked the LSTM notation bridge to state plainly that the capital is styling only: C_t is a vector (same shape as h_t), not a matrix
- documented the exception in style-guide.md (second deliberate exception, next to the tokenization one): don't "correct" C_t back to c_t

## [2026-07-19] revise | Reviewed RNN, LSTM, and gradient explanations
- fixed the RNN BPTT preactivation symbol, separated spectral radius from spectral norm, removed a clipping-symbol collision, and qualified what gating and attention do to gradient paths
- rewrote the LSTM gradient section around the exact direct-path Jacobian, distinguished it from indirect paths, corrected finite sigmoid gates from exact endpoints to limiting values, and clarified the original constant error carousel versus the later forget gate
- added LSTM state dimensions and initialization, corrected the GRU comparison and update-gate convention, linked the primary architecture and variant sources, and converted the gradient-decay plot into a worked example
- tightened the general gradient page's telescoping gain derivation, diagnostics, sigmoid notation, initialization assumptions, residual-product ordering, and gate-saturation explanation
- promoted all three pages to mature, visually reviewed the key computed plots, validated the custom SVGs, ran a clean wiki lint over 135 pages, found zero Svelte diagnostics, and completed a production site build

## [2026-07-19] revise | vanishing-gradients clarity + diagram cleanup
- removed the "output sigmoid + BCE special case" note (tangential)
- clarified the per-step gain q (plain-language meaning: factor rescaling the backward error length) and connected the scalar q in the plots to the layer gain q_l
- regenerated relu-derivatives.png to add the sigmoid derivative (left panel) and sigmoid product-magnitude curves q=0.25 and q=0.105 (right panel) alongside ReLU q=1
- rewrote the residual product expansion as an align* working out the 3-block case explicitly (cross terms = two-branch products), then the general 2^(L-k) subset sum
- redesigned residual-path.svg (clean read-down/write-up branches on a residual stream) and gated-path.svg (crisper arrows, backward path drawn on top)

## [2026-07-19] revise | Positional encoding refinement pass (2 rounds)
- reworked the motivation: swapped the Alice/Bob example for "the dog bit the man" vs "the man bit the dog" and led with the content-only score and permutation-equivariance equations
- trimmed the recurrence section (dropped the causal-decoder tangent) and the combine-position section (removed the concat-projection identity derivation, the sqrt-scaling/dropout aside, and the injection-point remark, which moved into the sinusoidal section where it belongs)
- merged "from binary counting to sinusoids" into the Sinusoidal encoding motivation; noted b=10000 is a hyperparameter fixed by attention-2017; clarified the extrapolation phrase and dropped the confusing learned-table warning callout
- RoPE: removed the parameter table and folded every symbol into prose, expanded rotary-width intuition (pass-through coords are unchanged, not zeroed), integrated the frequency discussion + block-diagonal equation into "From a head vector to rotation planes", added linear-algebra links (orthogonality, inner-product) to "Why the score becomes relative", and gave the implementation section the full-vector Hadamard/rotate-half form
- removed the "2D RoPE for images" paragraph and the "Absolute sinusoids vs RoPE" comparison section; cut the video walkthroughs to a one-line mention
- assets: new relative-schemes.svg (additive bias vs rotation, minimal), redrawn relative-rotation.svg (same q-k gap at shifted positions), removed plane-blocks.svg (now an align* block-diagonal equation), added rope-frequencies.gif; visually verified both custom SVGs via Playwright render; clean wiki lint over 135 pages

## [2026-07-20] revise | Folded representation-based-models into language-modeling
- merged the `representation-based-models` page into `language-modeling` as a new "## Representation-based models" section, then deleted the standalone page (the user found the overlap redundant; the two together now cover the lecture script's §2.3, §2.4, §3.1)
- kept the neural "output layer" section as the concrete view and made the new section the "zoom out": represent-compare-project, probability from similarity (Papa eats caviar), one-hot uselessness and learned embeddings, enc as the architecture slot, completeness (Newton's-method example as an :::example callout), the inner product as compatibility, the softmax as a choice of projection, temperature, the variational characterization (proof), sparsemax, the assembled model, and the geometric softmax-tightness condition (Du et al.) folded in after enc/W_u are defined
- removed the old forward-reference paragraph and the redundant MLE-transition paragraph from the output-layer section; weight tying + output-projection figure stay
- moved assets represent-compare-project.svg and softmax-temperature.png into assets/language-modeling/ (fixed embeds to the 4-level depth)
- rewired inbound links: n-gram-models (2x -> language-modeling#representation-based-models), training-objectives (-> language-modeling#what-the-softmax-is-actually-optimizing); removed the index catalog line and enriched the language-modeling catalog entry; dropped the page from navigation.json; noted the fold in the books index of the raw repository
- frontmatter: added `theory` tag, the two modeling/*.tex sources, bumped updated to 2026-07-20

## [2026-07-20] revise | Tightened the merged sections across the language-modeling track
- **language-modeling / representation-based section**: cut the duplicate underbrace chain equation (the output layer already gives the chain) and merged the two-paragraph intro into one lead; removed the Hilbert-space completeness digression and its Newton's-method example; tightened "Compatibility is an inner product" by dropping the cosine definition, the Cauchy-Schwarz detour and the duplicated matrix-vector display, naming the cosine similarity at the one-hot equation instead; merged "Projecting onto the simplex" with "The softmax and its temperature"; compressed "Other projections are possible" from a section with two displays into one paragraph; folded the "good representation principle" note into a sentence. Eleven subsections down to eight
- **label smoothing + confidence penalty** moved into language-modeling as a new "### Label smoothing and the confidence penalty" under MLE, placed where the one-hot target is defined since that is what label smoothing modifies. Full equations: the smoothed target, its split into (1-alpha)*NLL + alpha*KL(u||p) + const, and the confidence penalty with the sign argument (the source script had the sign backwards; the correction is now carried by the prose rather than a warning callout). Notes that this is *not* the n-gram page's Laplace smoothing, which the user had conflated (counts vs target distribution)
- **training-objectives**: deleted the whole "Training in practice" section (generic ML, assumed knowledge); its only LLM-relevant content was the two regularizers, now linked from the mean-seeking section as the training-time counterpart to truncation sampling. Trimmed "Other objectives" to "Why a masked language model is not a language model", dropping the MLM equation that duplicates language-modeling's self-supervised-pretraining list. Compressed the two assumption callouts into prose (kept the chunking/discourse point and the "pile of simplices" phrase that n-gram-models links to)
- **tightness**: removed the entire measure-theoretic construction (why measure theory + the infinite-coin-toss paradox, the four-step cylinder/pre-measure/Caratheodory/random-variable build, and "What the construction buys"), 225 lines replaced by a ~15-line "Where the deficit lives" bridge keeping only the two facts the conditions need. Rewrote the "Characterizing tightness" opening to stop referencing the removed measure space and cylinder ranks. Page 488 -> ~260 lines. Deleted the two now-unused assets (measure-construction.svg, cylinder-set.svg); tight-vs-non-tight-bigram.svg stays
- also replaced the softmax-tightness proof callout in language-modeling with a one-sentence mechanism, preserving the tightness#the-condition-you-can-actually-check link
- verified probability-spaces and random-variables keep other inbound links so the tightness cuts orphan nothing; index entries refreshed; clean lint over 134 pages

## [2026-07-20] revise | Absorbed tightness and training-objectives into language-modeling
- the user pushed back on keeping them separate, and they were right: both pages restated definitions language-modeling already carried, which was the same duplication flagged in the two previous passes. language-modeling is now the whole chapter in one page (2.3, 2.4, 2.5, 3.1, 3.2)
- **tightness absorbed** into the existing "## Tightness" section, which already had the definition, the epsilon-floor condition and the divergent-series remark. Merged in: the bigram leak example (with its figure), the "positive exit everywhere is neither necessary nor sufficient" argument, the exact Du et al. equivalence, the checkable per-length floor f(t) with the epsilon case as its special case, the quadratic-exit counterexample, and a "why tightness matters" close. Dropped the trivial Sigma={a} example that the bigram one supersedes
- **notation collision resolved**: tightness.md used pi(y) for the *prefix weight* (a product of conditionals) while language-modeling already uses pi(y) for the *prefix probability* (a sum over finite extensions). The merged section is written without reintroducing pi at all, stating the per-step exit probability in prose and doing the worked example directly through p_LN, which also frees pi for the constant in pi^2/6
- **training-objectives absorbed** into "## Maximum likelihood estimation" as three new subsections, ordered so each answers the previous: "The objective as a choice of divergence" (the two assumptions, the empirical distribution, M, and cross-entropy = KL = MLE at string level), "Cross-entropy is mean-seeking" (the one-directional pressure, reverse KL and why nobody uses it, misspecification as an information projection), and "Teacher forcing and exposure bias". The masked-LM-is-not-a-language-model point went into "## Self-supervised pretraining" where MLM is already introduced
- **notation reconciled on import**: p_theta -> p_LN(.;theta), bold theta -> plain theta, N -> |D|, KL -> D_KL, matching what language-modeling already used. Kept the "pile of simplices" phrase, which n-gram-models links to
- rewired every inbound link (n-gram-models x3, plus in-page anchors), removed both from navigation.json and index.md, folded the absorbed sources into language-modeling's frontmatter, moved tight-vs-non-tight-bigram.svg into assets/language-modeling/ and removed the now-empty assets/tightness/
- verified all 20 anchor references across the vault resolve against the page's 37 headings; clean lint over 132 pages (was 134)
- **recorded the decision in CLAUDE.md**: the page-size rule now carries an explicit exception, with the test being whether a split would force pages to duplicate notation or derivations to stand alone

## [2026-07-20] revise | Merged the output layer into the representation section; full review pass
- **generalized the output layer away**: the standalone "## The output layer" section restated the represent-compare-project chain in neural clothing (h_t, W_u h_t + b_u, softmax) one section before the general treatment restated it again with enc. The two are now one telling: the representation section opens with the full chain (enc, W_u/b_u, f), the hidden state appears inside "Representing the context" as the neural instance (h_t = enc(y_<t)), the score vector z_t = W_u enc + b_u lives in "Compatibility is an inner product", and weight tying + the output-projection figure moved into "Representing symbols" next to E vs W_u
- style-guide enc row updated (no longer names the deleted section; neural pages define h_t = enc(y_<t) then use h_t); MLE intro retargeted from "the neural model" to the representation-based model, with theta = enc parameters + W_u + b_u and the theta -> representations -> scores -> probabilities causality spelled out
- **review pass over the whole page** (build-up, flow, duplicates), eight fixes:
  - added a page lead after the H1: what a language model is and the arc of the page (the page previously opened cold with formal notation)
  - fixed a genuine notation bug: enc was declared on Sigma*_EOS (carried from the old rep page) while the page defines p_SM on Sigma*; contexts never contain EOS, domain corrected to Sigma*
  - de-neuralized three leftovers that contradicted the generalization ("A neural sequence model emits one point...", "A neural network can emit any real number...", "A neural network emits their logits...")
  - reframed the representation-section opening (a sequence model needs a distribution at every prefix; local normalization turns scores into one; neither says where scores come from) and de-duplicated the infinitely-many-prefixes argument, which was stated in both the intro and "Representing the context"
  - moved the [[logits]] link to the term's first mention (softmax normalization) from its former spot 460 lines later
  - converted three restatements into back-references: shared-theta (was stated in both the MLE intro and the cross-entropy subsection), softmax-cannot-emit-zero (mean-seeking now points at the variational characterization instead of re-asserting), and the entropy-plus-KL split (perplexity now names it as the same split used in the divergence view of training)
- verified all 20 anchor references resolve against the page's headings; clean lint over 132 pages

## [2026-07-20] revise | New lead + coverage audit against script sections 2.3, 2.4, 3.1
- replaced the table-of-contents lead with a real one: what language modeling is, why one construction has so much leverage (sample to generate, score to rank, pretrain to transfer), and the hook that a per-step-normalized model can fail to be a distribution at all
- audited language-modeling.md line-by-line against the three source sections it claims to cover, then filled the genuine gaps:
  - §2.3: linked [[formal-languages]] at the Sigma* definition (naming it the Kleene closure); added the direct language model :::example (p(a^n) = 2^-(n+1), geometric series sums to 1) making the point that no next-token machinery is required; added the **weighted language** definition L(p_LM); added the BOS-is-an-implementation-device note at the empty-prefix definition (matching the style-guide convention)
  - §2.4: added that normalizability of a scorer has no general characterization (decidable for weighted FSAs/CFGs, undecidable in general) and that sampling from a globally normalized model is intractable for the same reason as its normalizer
  - §3.1: restored the one-hot size/sparsity drawback (|Sigma_EOS|-dimensional, almost all zeros) next to the no-similarity argument
- deliberate non-gaps, checked rather than assumed: softmax shift invariance lives on [[logits]] (linked at the logit definition); Cauchy-Schwarz/cosine bounds live on [[inner-product]]; the Hilbert-space ladder, completeness example, and measure construction were cut at the user's request; the softmax cold-limit proof is superseded by reading both limits off the variational characterization; BOS as a *token* lives in [[tokenization]]
- added src:f3b866e25b to the page's sources; clean lint over 132 pages

## [2026-07-22] ingest | Illustrated BERT/ELMo figures into transfer-learning pages
- source src:e99b21bf44 was already captured (Jul 11) and cited; this pass embeds the requested Jay Alammar figures into the existing concept pages and drops ULM-FiT per user request
- copied 6 figures from src:3f1512bd38 into concept asset folders (renamed lowercase-hyphenated, fixed "contexualized" typo): assets/bert/{bert-transfer-learning,bert-classifier,bert-contextualized-embeddings}.png, assets/contextualized-word-embeddings/{elmo-robin-williams,elmo-embedding}.png, assets/gpt/openai-input-transformations.png (the other 4 requested images were already embedded: mlm-masked, nsp, bert-tasks, feature-extraction)
- bert.md: added two-step pretrain→finetune diagram to the intro; [CLS]→classifier figure in the finetuning section; frozen-feature-extraction flow figure in the feature-extractor section
- contextualized-word-embeddings.md: added the "context matters" figure to the intro and the ELMo concat+weighted-sum assembly figure at the combination equation; added src:e99b21bf44 to sources
- gpt.md: added the OpenAI input-transformations figure to the GPT-1 section; added src:e99b21bf44 to sources
- transfer-learning.md: rewrote the ULM-FiT paragraph to state the same pretrain-then-finetune-the-whole-model recipe without naming ULM-FiT (raw source left unchanged, as raw/ is immutable)
- clean lint over 132 pages

## [2026-07-22] ingest | External reference links (Karpathy RNN post, Google BERT-in-Search)
- recurrent-neural-networks.md: cited Karpathy's "The Unreasonable Effectiveness of Recurrent Neural Networks" at the topologies section (the source that popularized the one-to-one/one-to-many/many-to-many framing and the char-level LM generation demos)
- bert.md: cited Google's "Understanding searches better than ever before" in the results section as BERT's production deployment in Search
- inline attributions in prose (matching the existing external-citation style, e.g. Werbos/Hochreiter/Brenndoerfer links); not added to sources frontmatter since neither is captured under raw/. Clean lint over 132 pages

## [2026-07-22] revise | Swap custom RNN-topologies SVG for Karpathy's diagram
- recurrent-neural-networks.md: replaced the custom rnn-topologies.svg with Karpathy's original diagram (downloaded to assets/recurrent-neural-networks/rnn-topologies-karpathy.jpeg), per user preference; alt text updated to his color scheme (red input, green hidden state, blue output) and removed the now-orphaned SVG
- clean lint over 132 pages

## [2026-07-22] ingest | RNN "sequential processing without sequences" (Ba et al., DRAW)
- recurrent-neural-networks.md: added a subsection after Topologies on using the recurrent formalism over fixed-size inputs/outputs, citing Ba et al. (recurrent visual attention reading house numbers) and Gregor et al. (DRAW, sequential image generation); embedded the DRAW house-number generation gif (assets/recurrent-neural-networks/draw-house-numbers.gif, from Karpathy's post)
- clean lint over 132 pages

## [2026-07-22] revise | Restructure bert.md flow to match the Illustrated BERT
- rewrote the intro to lead with what BERT actually is and why it matters: encoder-only stack vs the original encoder-decoder Transformer, full bidirectional self-attention (no causal mask) as the source of the name, and the contrast with GPT's masked decoder (left-to-right) and shallowly-bidirectional ELMo
- added the pre-finetuning context the user asked for: feature-based transfer (word2vec/GloVe, then CoVe/ELMo frozen features into bespoke per-task models) that BERT/GPT replaced with whole-model finetuning; noted BERT can still serve as contextual embeddings like CoVe/ELMo but stronger
- reordered sections to the article's flow: Architecture (encoder stack + sizes + inputs/outputs) -> Finetuning to downstream tasks -> Pretraining objectives -> Results. Objectives now come AFTER architecture and tasks and open with the why (decoder next-token LM is well-defined via masking; a bidirectional encoder can't use it, so MLM; NSP added for two-sentence tasks)
- changed intro "left-to-right decoder" to "masked decoder" (kept the left-to-right next-token-prediction description) per user
- removed the segment-embedding material and the bert-input-embeddings.png figure (not in the Illustrated BERT; git rm'd the now-orphaned asset). Kept [CLS]/[SEP]/WordPiece. NB: segment embeddings ARE in the original Devlin et al. paper; dropped only to match the article's scope
- split the old "Two sizes and results" into a sizes table under Architecture and a standalone Results section; updated frontmatter updated:2026-07-22; clean lint over 132 pages

## [2026-07-22] revise | ELMo figure consolidation + GPT-1 downstream-task mechanics
- contextualized-word-embeddings.md: dropped the redundant elmo.png biLM diagram, keeping only elmo-embedding.png (the concat + weighted-sum assembly); moved it after the combination equation's "where" clause and expanded the caption to say the layer weights s_j and scale gamma are learned anew per downstream task while the biLM stays frozen. git rm'd the orphaned elmo.png
- gpt.md: added precise mechanics for how GPT-1 solves downstream tasks (the image/text alone was too vague). New "From representation to output" block: final-layer hidden state h at the extract token -> linear head W_y -> softmax over labels (classification/entailment); similarity sums both orderings h_AB + h_BA before the head (symmetry); multiple choice scores each candidate to a scalar h_k^T w_y and softmaxes across the K candidates. Reworded the following paragraph to avoid repeating "only a linear layer and softmax"
- clean lint over 132 pages

## [2026-07-22] revise | bert.md: output-vector figure, QA mechanics, variant headers, generalized example
- Architecture: added bert-output-vector.png (each position emits one hidden-size vector; [CLS] highlighted) — copied from src:3f1512bd38
- Finetuning section: removed the redundant four-task bullet list (the bert-tasks.png figure already enumerates the shapes) and moved that figure up as the overview; kept single-sentence classification + bert-classifier.png
- spelled out question answering precisely, since it did not fit the read-one-position pattern: learned start/end vectors s,e in R^d, per-token scores s^T T_i and e^T T_j, softmax over passage positions (P_start, P_end equations), predicted span = argmax_{j>=i} s^T T_i + e^T T_j. Contrasted with [CLS]-classification (one position) and tagging (each position once)
- Variants: gave RoBERTa / ALBERT / DistilBERT their own ### headers (room for future detail); removed ELECTRA and its figure per user (git rm'd assets/bert/electra.png)
- generalized the frozen-features example: dropped DistilBERT-specificity, the SST-2 dataset, the 768 constant, and all accuracy numbers; now a model/dataset-agnostic BERT -> [CLS] -> logistic regression illustration
- clean lint over 132 pages

## [2026-07-23] revise | Cover Week 1 & 2 exercise sheets (Cotterell LLM course), gap-fill only

- audited tutorial_01 (NLP + measure theory) and tutorial_02 (n-gram + CFG) solution sheets against existing pages; user skips: tut1 Q4, tut2 Q2/Q3; tut1 Q1.2 must name Cantor's diagonal. Most content was already covered by [[language-modeling]] and [[n-gram-models]]; only genuine gaps were filled, matching each page's own notation (lambda in the CS page, epsilon/Sigma_EOS/p_SM in the LM page)
- **[[formal-languages]]: new section "Sigma^infty is uncountable"** (tut1 Q1.1 was already there as the countable-Sigma* canonical-order bijection). Defines Sigma^infty and gives **Cantor's diagonal argument** in full as a :::proof over {0,1}^infty (list s_1,s_2,..., flip the diagonal d_n = 1 - s_{n,n}, contradiction). Closes with the reals-bijection remark and the honest cross-link: the countable->uncountable jump at "finite->infinite words" is exactly why EOS-leak mass on Sigma^infty needs measure theory ([[language-modeling]], [[probability-spaces]]). Cantor's diagonal was absent from the whole vault before this; a fuller discrete-math home is deferred to a future maths/discrete page the user plans to ingest
- **[[language-modeling]]: three targeted additions.** (1) tut1 Q2.3 EOS motivation at the whole-string product: the fixed-D density chain-rules into exactly D factors with no stop symbol, a string's length is itself random so "stop here" must be an assignable outcome = EOS; plus the length-is-not-monotone point (p(my name is Ryan) vs p(my name is) is settled by the EOS probabilities). (2) tut1 Q3.1+Q3.2 new subsection "The prefix product, and a sum that is not one": the bare product of p_SM factors telescopes to pi(y) (Q3.1), and sum_y pi(y) = E[|y|]+1 != 1 because prefix events are nested not disjoint (Q3.2) — this is exactly the user's own p.24 margin note ("sum of all prefix probabilities... not 1! avg string length"). (3) tut1 Q2.4 :::example "One distribution, three descriptions": the page's own p_LM(a^n)=2^-(n+1) written as direct LM, as fair-coin LNM, and as energy model with Z_global=2, all agreeing. Used the page's Z_global / energy hat-p names, not the sheet's Z_G / hat-p_GN, per the style guide's E-vs-W_u notation-translation rule
- **[[n-gram-models]]: added the one missing tut2 Q1.4 limitation** (generation getting stuck in a loop) as a compact :::note with the my-dog/chased-a-cat cycle; the other four limitations (params, sparsity/limited-data, fixed window, no semantics) and Q1.1 MLE counts, Q1.2 smoothing, Q1.3 O(|Sigma|^n), Q1.5 NPLM were already covered
- bumped updated: dates on the three pages to 2026-07-23; clean lint over 132 pages. Not captured under raw/: the tutorial solution PDFs are the driving prompt but were not added as sources (content attributes to formal-aspects-2023 and theoretische-informatik, already cited)

## [2026-07-23] revise | §2.3 / §2.4 LaTeX + handwritten-annotation audit (formal-aspects-2023)

- read src:f3b866e25b (§2.3) and src:2760f6c54a (§2.4) in full, and parsed the pen marginalia on printed pp.14-25, checking every script definition and every handwritten question against [[language-modeling]] and [[formal-languages]]
- **result: ~99% already covered**, and the prior-turn additions landed on the densest notes: p.20 "d is fixed but Sigma* is varying lengths" -> the fixed-D/EOS paragraph; p.22 "sum of all prefix probabilities... not 1! avg string length" -> the sum_y pi(y)=E[|y|]+1 result; p.14/15 "countably/uncountably infinite proof?" -> the canonical-order bijection and the Cantor proof. §2.4's energy/normalizability/undecidability, the every-LM-can-be-locally-normalized construction (both pi>0 and pi=0 cases), BOS-as-implementation-device, and SM-more-general-than-LM were all already on the page
- three genuine gaps filled, each tied to a specific annotation:
  - **[[formal-languages]]**: answered the p.15 "for |Sigma|=1?" note in the Sigma^infty section: a one-letter alphabet makes Sigma^infty a single element (aaa...), finite hence countable; the uncountability needs |Sigma|>=2 so each position is a real choice
  - **[[language-modeling]]**: added :::example "Reading a locally normalized model as a tree" after the whole-string product (mirrors the script's Example 2.4.1 tree figure). Answers the p.23 cluster directly: the edges out of every node sum to one (drawings just omit some), and a string's probability is the product along its root-to-EOS path (0.04*0.13*0.22=0.001144, the script's own numbers); closes with the local-vs-global reading of the same tree
  - **[[language-modeling]]**: added :::note ""Language model" is reserved for the tight object" at the tightness intro, capturing the script's non-intersective-adjective / "fake gun is not a gun" convention that the page had only implied (it underlies the standing p_LN=p_LM assumption)
- deliberately not added: the LeCun "autoregression won't give AGI" aside (p.22) is research-debate commentary, not script content; the subsequence-vs-substring distinction (§2.3) is a formal-language-theory detail unused downstream. clean lint over 132 pages

## [2026-07-23] revise | §3.1/§3.2 foundations into linear-algebra + gradient-descent (formal-aspects-2023)

- read src:1341aa5515 (§3.1) and src:914e62e397 (§3.2); most of §3.1 (represent-compare-project, softmax, temperature, variational characterization, sparsemax, one-hot, tightness) and §3.2.2 (MLE, cross-entropy, KL, mean/mode-seeking, teacher forcing, exposure bias, label smoothing, MLM) already live in [[language-modeling]]; §3.2.4 (regularization) skipped per user. Only genuinely-additive, in-scope bits ingested, to the pages the user pointed at
- **[[inner-product]]**: added "Beyond the dot product" (the abstract inner-product axioms: symmetry, linearity, positive-definiteness; conjugate symmetry over C; every inner product induces the norm/geometry already on the page; :::example the L^2 function inner product on C[a,b]). This upgrades the page from dot-product-only to genuine inner products, matching its title. Answers the p.49 "new criteria / euclidean space defines euclidean norm" notes
- **[[inner-product]]**: added "Completeness and Hilbert spaces" (Cauchy sequences, complete = no holes, Hilbert = complete inner product space; the Babylonian sqrt(2) sequence showing Q incomplete in dimension one; a worked C[0,1] example showing continuous ramps -> step function is Cauchy in L^2 with ||f_n-g||^2=1/(3n) but has no continuous limit, so C[0,1] is incomplete, completion L^2). Ties to [[language-modeling]] context representations over unbounded strings. Answers p.46 "why is hilbert real?" and p.50 sqrt(2) notes
  - **correction applied on user feedback**: dropped the wrong "invisible in finite dimensions" framing (contradicted by the dim-1 Q example); completeness is operative in finite dims too and guaranteed only for R/C-based finite-dim spaces, failing via (a) incomplete scalars [Q, dim 1] or (b) infinite dimension [C[a,b]]. Added the concrete worked C[a,b] incompleteness example the user asked for
- **[[vector-spaces]]**: one-line forward pointer from the infinite-dimensional remark to [[inner-product#completeness-and-hilbert-spaces]] (kept Hilbert on inner-product since completeness needs the norm/inner product; vector-spaces stays pure-algebra). Placement discussed with user first
- **[[gradient-descent]]**: added :::note "In practice the draws are not independent" after the unbiasedness proof: epoch shuffling samples without replacement, so batches within an epoch are a partition not i.i.d. draws and are conditionally biased estimates of the full gradient; empirically fine; curriculum learning + data-ordering effects ([Dodge et al. 2020](https://arxiv.org/abs/2002.06305)). The §3.2.3 point the user flagged (p.70 "didn't know this")
- clean lint over 132 pages

## [2026-07-23] ingest | §4.1 Finite-state Language Models (formal-aspects-2023)

- read src:10a7cebef7 (§4.1) in full and visually parsed the pen marginalia on pp.76-105; created a new canonical page rather than filling gaps, since no vault page covered weighted automata as language models ([[finite-automata]] is unweighted-only)
- **new page [[finite-state-language-models]]** ("Finite-state models", language-modeling track): full-section coverage of §4.1.1-4.1.6, not just the annotated confusions. WFSA machinery (unweighted recap -> weighted, λ/ρ weight functions, transition matrices), paths/stringsum/allsum, the (I-T)^-1 normalizer and its spectral-radius<1 convergence condition, PFSA + local normalization, accessibility/trim/substochastic, the two roads to a distribution (PFSA local vs WFSA global) + weight-pushing equivalence + energy tie-back, tightness (globally-normalized WFSA always tight; PFSA tight iff accessible⊆co-accessible, absorbing-Markov-chain argument), and n-gram-as-PFSA + strictly-local⊂subregular⊂regular
- **the annotated confusions answered inline**: :::note "Why λ and ρ are functions, not state sets" (p.80 "doesnt make sense", p.79/p.84 "difference of λ,ρ?") — sets recovered as {q:λ(q)≠0}/{q:ρ(q)≠0}, function stores "how much" vs set's one-bit "whether", λ-left/ρ-right mnemonic from the path-weight formula; sum-over-paths vs product-over-transitions made explicit (p.82 "K/∏ weird notation"); :::note on allsum finiteness = spectral condition (p.89 "key statement"); PFSA per-state outgoing+ρ=1 (p.85); :::info "The final weight is EOS" (p.85 "intuition … nice!")
- **two hand-authored SVGs** in assets/finite-state-language-models/: pfsa-lambda-rho.svg (3-state PFSA showing λ on the init arrow, ρ in the double-circle nodes, per-state weights summing to 1 — fixes the p.80 diagram confusion and doubles as PFSA-normalization + eos↔ρ illustration); subregular-hierarchy.svg (nested finite⊂strictly-local⊂subregular⊂regular)
- **"Relationships at a glance"** callout (the user's headline ask): general R1-R3 (every LM locally normalizable; normalizable GN is a tight LM; LN=LM iff tight) + finite-state F1-F5 (WFSA≡PFSA via weight pushing; WFSA-induced LM always tight; PFSA tight iff accessible⊆co-accessible; n-gram=finite-state; strictly-local⊂subregular⊂regular)
- **cross-links out** to [[language-modeling]], [[finite-automata]], [[formal-languages]], [[n-gram-models]], [[markov-chains]], [[gradient-descent]] (differentiable allsum), [[vector-spaces]] (transition matrix / geometric series)
- **edits to neighbours**: [[language-modeling]] gained a compact "The three relationships between LN, GN, and LM" callout at the tightness intro (their canonical home) linking the new page; [[n-gram-models]] note repointed to [[finite-state-language-models]]; [[finite-automata]] gained a one-line forward pointer to the weighted/probabilistic generalization
- §4.1.6 (Bengio neural n-gram, MLE counting) deliberately not duplicated — it already lives on [[n-gram-models]]; the new page gives only the finite-state framing (still a WFSA, neural-parametrized weights) and links there

## [2026-07-24] revision | move finite-state page to theory-of-computation, generalize as [[weighted-finite-automata]]

- **relocated + reframed** yesterday's `finite-state-language-models` (LM track) → `weighted-finite-automata` ("Weighted automata") under `computer-science/theory-of-computation/`, next to its unweighted sibling [[finite-automata]]. Weighted/probabilistic automata are a general CS concept, not an LLM-only one; the LM use is now the closing application section, not the framing. `git mv` on both the page and `assets/finite-state-language-models/` → `assets/weighted-finite-automata/`; image paths re-counted `../../../../` → `../../../` (depth 4 → 3)
- **reframed opening** to lead with the automaton (yes/no machine → real weights → quantitative question), with PFSA/language-model/RNN-simulation as motivation rather than the entry point; retitled `## Tightness of finite-state models` → `## Tightness` and the final section → `## Language models and n-grams`
- **dropped the "Relationships at a glance" recap** (user: too harsh, and R1-R3 duplicated the LN/GN/LM callout on [[language-modeling]]). F1-F5 already live in the body prose, so removing the recap loses nothing; a one-line pointer in the Tightness section now links across to [[language-modeling#tightness]] for the general LN/GN/LM picture instead of restating R1-R3. Softened `:::info The final weight is EOS` → "…is a stop probability" (general phrasing, EOS given as the LM reading)
- **link/label updates**: [[finite-automata]] forward pointer, [[n-gram-models]] note, and the [[language-modeling]] LN/GN/LM callout all repointed `finite-state-language-models` → `weighted-finite-automata`; `index.md` entry moved from Language modeling to Theory of computation; `navigation.json` slug moved from the language-modeling track to theory-of-computation (after finite-automata)
- no new LLM-section page and no growth of [[language-modeling]]: per the contract's page-size rule the split test is duplication not length, and the automata→LM bridge is canonical on the ToC page with the LM pages linking in
- **readability pass on the intro** (user feedback): fixed the loose "restricting the weights to probabilities" to the precise condition (each state's outgoing choices a distribution, non-negative and summing to one, so weights in [0,1]); dropped the "yardstick … on neural sequence models" phrasing; cut the roadmap paragraph ("this page builds … closes with …"); added a bulleted reminder of the unweighted automaton tuple before the WFSA and listed the two weighting changes as bullets, matching the DFA-tuple style on [[finite-automata]]
- **[[style-guide]] extended** with two writing rules the user has raised before: "No roadmap intros" and "Break up dense prose" (enumerations as bullets/`aligned`, list items take a trailing comma not a semicolon). Codified in the contract rather than left in agent memory, per the where-decisions-live rule

## [2026-07-25] ingest | §5.1 Recurrent Neural Language Models (formal-aspects-2023) + handwritten notes

- read only §5.1 (src:4ccd519d20, pp.138-157) plus the user's pen marginalia, per instruction not to read the whole document. Most of §5.1 was already covered by the mature practical pages [[recurrent-neural-networks]] (arch, unrolling, BPTT, vanishing/exploding gradients, bidirectional/deep, topologies, clipping) and [[long-short-term-memory]] (LSTM gates, GRU, peephole/coupled variants). The user's LSTM/parallelizability notes were approving ("I like these explanations of the gates", "I like this wording"), so no edits there
- **the genuinely new material is the formal language-modeling view of RNNs**, absent from the practical pages. Added one section "Recurrent language models" to [[recurrent-neural-networks]] (bumped tags +theory, source src:4ccd519d20): (a) symbol→vector (one-hot vs learned embedding lookup = column of E) and string→vector aggregation, answering the p.145-146 notes: sum/avg is order-blind, concat-last-(n-1) = neural n-gram, RNN folds the unbounded prefix into fixed h_t; (b) the sequence-model readout p_SM = softmax(E h_{t-1}) tying into [[language-modeling]]'s represent-compare-project (p.149 note); (c) Elman (= the vanilla cell) vs Jordan (feeds the output back); (d) :::note tightness of RNN LMs — Theorem 5.1.1 s‖h_t‖≤log t, bounded activation ⇒ tight (sufficient not necessary, answering p.147 "intuition?"/"weaker?"), and the ReLU non-tight example over Σ={a} with ∑p(aⁿ)<0.15 leaking to aaa··· (answering p.148 "what is a and why 0.15?"); (e) the O(T) sequential bottleneck and the p.149-150 note on linear/state-space RNNs (h_t = A h_{t-1}+B e(y_t)) that restore parallel training
- **cross-links out**: [[language-modeling]] (representation-based framework, tightness), [[n-gram-models]] + [[weighted-finite-automata]] (neural n-gram / finite-state reading), [[word2vec]]/[[glove]]/[[representation-learning]] (symbol embeddings), [[vanishing-gradients]], [[long-short-term-memory]], [[transformer]], [[attention]], [[finite-automata]]
- **deliberately deferred**: §5.1.1 "human language is not context-free" (cross-serial dependencies, Swiss German). It is a step beyond §4.2's not-finite-state and references CFG/pushdown + the pumping lemma for CFLs, none of which is ingested yet; folded only a one-clause mention (RNNs reach past finite-state memory) rather than orphan a cross-serial treatment. Revisit when §4.2 (pushdown/context-free) lands
- no new figures (the arch is already richly illustrated; the new content is formulaic and a data plot would violate the no-hand-authored-plots rule). index.md entry extended; no new page, per the page-size rule (duplication not length)

## [2026-07-26] ingest | de Moivre-Laplace derivation + plots (Gundersen 2025)

- captured src:6dd3bfcfcd (full transcription with the LaTeX restored from the rendered post) plus its two figures in src:c7c91270f7; both figures also copied to assets/central-limit-theorem/ as binomial-to-normal.png and skew-normal-sum.png (used as-is, per the never-redraw-a-supplied-plot rule)
- **[[central-limit-theorem]] is where the substance landed**, not a new page: a de Moivre-Laplace page would have had to restate the binomial PMF, the z-score, and the mean/variance the CLT page already defines, which is exactly the duplication test in the contract. The existing three-sentence section became a full section with the derivation
  - statement rewritten with de Moivre's 1738 attribution, the $q := 1-p$ shorthand, and $\simeq$ defined, followed by the three-panel binomial-to-normal figure ($n = 4, 30, 500$ at $p = 0.5$ with the matching normal overlaid)
  - new `### Deriving the limit`: Stirling into the three factorials of the binomial coefficient, the split into prefactor and probability term, `:::proof` that the prefactor becomes $1/\sqrt{2\pi npq}$ via $k/n \to p$, the exp-log trick, the substitution $k = np + z\sqrt{npq}$, and a second `:::proof` expanding both logs by the Maclaurin series of $\log(1+x)$ down to $\exp\{-z^2/2\}$. Verified every algebra step rather than transcribing: the $\pm z\sqrt{npq}$ cancellation is called out as the reason a finite limit exists at all, and the source's typo equating $\binom{n}{k}$ to the bare square root (its Eq. 6) is not reproduced
  - new `:::note` on what the result actually says, which the source leaves implicit: this is a **local** limit theorem (PMF against density, pointwise), stronger than the CDF convergence stated earlier on the page, valid in the central region only because of the $k/n \simeq p$ step, and needing the discrete mass read over a unit interval, which is where the continuity correction comes from
  - the skew-normal before/after figure added up in `## The theorem` as the visual for "the original distribution is washed out"; old continuity-correction material moved under `### Using the approximation` and renotated from $np(1-p)$ to $npq$ for consistency
- **[[binomial-distribution]]**: new short `## Large n is bell shaped` (the page never mentioned the normal), pointing at the CLT page and at [[factorial]] for the Stirling step
- **[[factorial]]**: Stirling section now names its best-known use (the binomial coefficient in de Moivre-Laplace) and the historical fact that de Moivre found an early form of the approximation first
- verified beyond `wiki lint` (clean, 133 pages): every display and inline expression on the three edited pages rendered through KaTeX programmatically (30 display, 177 inline, 0 errors), site build clean, and the page driven in Chromium to check the figures resolve at the depth-4 `../../../../` path, the `|720` width hint applies, and the two proof callouts render. Fixed two bare wikilinks that rendered as hyphenated slugs mid-sentence

## [2026-07-26] revise | Notation audit of the de Moivre-Laplace ingest

- audited the new material against the rest of the probability-statistics track and [[style-guide]] rather than against the source's own conventions. Three real mismatches, all fixed
- **the letter $X$ meant two different things on one page.** The upper sections use $X_i$ for the i.i.d. summands and $S_n$ for their sum, while the ingested section carried the source's $Y_i$ summands and $X_n$ sum, so $X$ silently flipped from summand to sum halfway down. Renamed throughout the de Moivre section to the page's own convention ($X_i$ Bernoulli trials, $S_n$ the count), which also repairs an internal slip where the prose said "evaluated at $S_n = k$" and the very next equation wrote $\mathbb{E}[X_n]$. Carried the rename into the pre-existing continuity-correction formula and the sixes-in-1000-rolls example, which were using a bare $X$ for the same object
- **[[style-guide]] said $P(\cdot)$ for probability, the vault has always written $\mathbb{P}(\cdot)$** (22 files in the track, no plain $P(\cdot)$ anywhere). Corrected the guide to match practice rather than churn 22 pages, and made the ban on $\mathbb{V}$ for variance explicit, since the source used it and it had to be translated to $\mathrm{Var}$ on import
- **$\simeq$ was new to the vault**, so per the guide's own extend-here rule it is now recorded next to $\approx$: $\approx$ for numerical closeness at finite $n$, $\simeq$ for a ratio tending to one, which is exactly the split on the page (the derivation chains $\simeq$, the usable finite-$n$ statement is $\approx$)
- deliberately left alone: the $q := 1-p$ shorthand stays local to the CLT page where the derivation needs it, with [[bernoulli-distribution]] and [[binomial-distribution]] keeping their $1-p$; `:=` versus `\coloneqq` is mixed vault-wide and the track leans `:=`, so no change. Clean lint over 133 pages, KaTeX re-validated (22 display, 219 inline, 0 errors)

## [2026-07-26] revise | Proofread pass over central-limit-theorem

- read the whole page top to bottom for build-up and flow, not just the new section. Ten changes, all wording or ordering, no math touched
- **removed a doubled claim around the binomial figure**: the sentence before it ("the most persuasive form of the CLT to look at, visible almost immediately") and the one after it ("nothing in the general theorem is this easy to see, no such feeling of inevitability") were making the same point twice, with the figure in between. The after-figure paragraph now does different work, naming what the picture cannot explain (why a Gaussian and not some other bell, where $1/\sqrt{2\pi npq}$ comes from), which is the bridge into the derivation that was missing
- same fix higher up: "nothing about the shape of the summands survives" restated "the original distribution is washed out entirely" from the line before, so it became a lead-in to the skew-normal figure instead
- **history corrected and completed**: de Moivre proved the fair-coin case in 1733 and folded it into the 1738 *Doctrine of Chances*, Laplace extended it to arbitrary $p$. The page carried de Moivre alone, so the hyphenated section title had no explanation on the page
- **the $k/n \to p$ step no longer claims more than it can**: it read "by the law of large numbers the success fraction converges to $p$", which treats a summation index as if it were random. Now phrased as the mass sitting where $k/n$ is close to $p$, so the limit is taken over the range of $k$ that matters, consistent with the local-limit caveat already in the closing note
- **the Maclaurin expansion is now readable without reconstructing it**: the prose names which bracket is the series times $-np$ and which is the series times $-z\sqrt{npq}$, and says exactly three terms survive (it previously said two, miscounting the $-z^2q$ from the second bracket)
- smaller: "take exp of log" spelled out as writing the term as the exponential of its own logarithm, "one plus a term" corrected to "$1$ plus or minus", the $e$-cancellation clause reordered to match the equation it describes, "the two pieces become the two pieces" deduplicated, "kill the factorials" softened, and the z-score sentence now links the in-page anchor `#standardizing-to-a-fixed-limit` (verified against the built heading ids) instead of saying "the previous section"
- clean lint over 133 pages, site build clean, KaTeX revalidated (20 display, 106 inline, 0 errors)

## [2026-07-26] ingest | Stirling's approximation as a plausibility argument (Gundersen 2025)

- captured src:eb6e0e7908 with its four figures. The transcription is **faithful, typos included**, per the raw-is-immutable rule, with a "Transcription notes" section at the foot recording the three slips found and corrected on the synthesized page instead: Eq 8 renders as $\sqrt{20}\approx 4.5^2$ (the squares belong on the other side), Eq 10's integral has a lower limit of $0$ where it must be $1$ to match Eq 4 and produce the $+1$ that Eq 11 uses, and "the pair sums to unity" should be "sums to $f(x_i)$"
- **new page [[stirlings-approximation]]** (mathematics/foundations, after [[factorial]]) rather than growing the factorial page. The article is entirely about this one result, it is now the vault's second source touching it, and a derivation with four figures would have made Stirling 70% of a page about the factorial. A split costs almost no duplication here, only the one-line $\log n! = \sum \log i$
  - the arc is the article's, which is its value: this is a *plausibility* argument, not a proof, and the point is that the shape can be guessed with school calculus. Log turns the product into a sum, the sum is a Riemann sum for $\int \log x$, integration by parts and exponentiating give $g(n) = e(n/e)^n$ with $(n/e)^n$ already free
  - the empirical step is kept as a step, since it is how you would find the missing factor without knowing the answer: plot $n!/g(n)$, see a square root. Read the real values off the supplied plot rather than repeating the source's list, which is comparing against $\sqrt{n}$ (4.1, 5.8, 9.2 at $n = 20, 40, 100$ versus $\sqrt{n}$ of 4.5, 6.3, 10, the gap being the 0.92 that the next section nails)
  - the trapezoid section explains *why* the correction is $\tfrac12\log n$: the Riemann sum undershoots by the triangular caps, the trapezoid rule counts interior points once and endpoints half, and our sum counts endpoints in full, so the two differ by exactly the half-weights at the ends. Gives $h(n) = e\sqrt{n}(n/e)^n$
  - closes on the constant: $h/\text{true} = e/\sqrt{2\pi} \approx 1.08$ exactly, no $n$, so $n!/h(n)$ settles onto $0.92$, which the fourth figure shows. States plainly that the argument cannot produce $\sqrt{2\pi}$, and that supplying it is precisely why the result carries Stirling's name rather than de Moivre's
  - :::note "Why π appears at all" ties the $\sqrt{2\pi}$ to the Gaussian integral and to [[normal-distribution]]'s normalizing constant, the two meeting in de Moivre-Laplace
- **[[factorial]]** loses its Stirling section (the formula and error line stay as a three-line pointer under a new `## Asymptotics`), and its gamma-function/Laplace's-method note **moved** to the new page, where it now closes the page as the rigorous counterpart to the plausibility argument
- link repointing: [[central-limit-theorem]] and [[binomial-distribution]] both cited `[[factorial]]` for Stirling and now cite [[stirlings-approximation]]; index.md gains an entry and the factorial entry drops its Stirling clause; navigation.json places the slug between factorial and binomial-coefficient
- four figures used as supplied (never-redraw rule), renamed on import to log-riemann-sum / ratio-to-first-guess / log-trapezoid-rule / ratio-to-refined-guess; depth-3 `../../../assets/` paths verified in a browser (all four load, none broken, no console errors). Clean lint over 134 pages, site build clean, KaTeX validated

## [2026-07-26] revise | Fold [[stirlings-approximation]] back into [[factorial]] (user preference)

- reverses the split made earlier today. The user prefers Stirling to live on the factorial page, so the standalone page is gone and its whole body is now `## Stirling's approximation` on [[factorial]], with the five former H2s demoted to H3s (From a product to a sum, Checking the first guess, The trapezoid correction, All that is left is a constant, The rigorous route)
- the gamma-function/Laplace's-method note is back where it started, but now as the closing `### The rigorous route` rather than the page's only word on where the formula comes from
- `git mv assets/stirlings-approximation → assets/factorial` and re-pointed all four image paths. Depth is unchanged (both pages are `mathematics/foundations`, so `../../../assets/` still applies), verified in a browser: four figures, none broken, no console errors
- link repointing back: [[central-limit-theorem]] and [[binomial-distribution]] cite `[[factorial|Stirling's approximation]]` again, the index entry is merged into one factorial line, and the slug is out of navigation.json. Grepped the vault for dangling `stirlings-approximation` references, the only hit left is the external URL inside the de Moivre raw source, which is correct
- factorial.md gains the Gundersen article in `sources`. The raw capture keeps its filename (it is named after the article, not the page). Clean lint over 133 pages, site build clean, KaTeX validated (12 display, 103 inline)

## [2026-07-26] revise | Notation and flow audit of the merged Stirling section

- the checks I ran on the de Moivre ingest had not been run on this one. Doing them turned up four notation problems, two of them created by the merge itself
- **$n$ meant two things in adjacent equations.** The generic trapezoidal rule was stated as $\int_{x_0}^{x_n} f \approx \tfrac12 f(x_0) + \cdots + \tfrac12 f(x_n)$, using $n$ for the number of sub-intervals while the whole page uses $n$ for the factorial's argument. Worse, in the case actually being applied the partition is $1, 2, \ldots, n$, so the right endpoint is $x_{n-1}$, not $x_n$. Replaced the generic statement with the rule written directly over the integer points, $\int_1^n \log x\,dx \approx \tfrac12\log 1 + \log 2 + \cdots + \log(n-1) + \tfrac12\log n$, which removes the collision and makes the comparison against $\sum \log i$ immediate
- **$x$ was both a product index and the integration variable.** The page's opening definition wrote $\prod_{x=1}^n x$ while the Stirling section integrates $\log x\,dx$ and sums over $i$. Changed the product index to $i$, which also makes $\log \prod_{i=1}^n i = \sum_{i=1}^n \log i$ visibly the same index
- **$\log$ versus $\ln$ inside one page.** The derivation uses $\log$ throughout, the gamma-function note (which predates it) used $\ln$. Unified on $\log$, matching the vault-wide split of 52 files to 6, and stated once that the logs are natural, which the derivation silently requires
- **$\approx$ versus $\simeq$ across pages.** [[central-limit-theorem]] states Stirling as $n! \simeq \ldots$ and the style-guide rule added earlier today reserves $\simeq$ for a ratio tending to one, but the headline here was $\approx$. Switched to $\simeq$ and glossed it in place ("the ratio of the two sides tends to 1, and that ratio is what the rest of this section tracks"), which doubles as setup for the two ratio plots that follow. The $\approx$ on $g$ and $h$ stays and is now meaningful: neither guess has a ratio tending to one, which is exactly what the section then measures
- flow: reconnected the section opener to the definition it refers back to ("That product definition"), and dropped a circular sentence ("The halves are where that asymmetry comes from") that restated the sentence above it
- clean lint over 133 pages, site build clean, KaTeX revalidated over both pages (32 display, 216 inline), and the page re-driven in Chromium

## [2026-07-26] ingest | Sections 5 and 6 of theoretische-informatik: computability and complexity

- finishes `src:affa8c9017`. Sections 2-4 were synthesized in earlier sessions; this covers **5 (Berechenbarkeit)** and **6 (Komplexitätstheorie)**, translated from the German and reorganized around concepts rather than the lecture's Satz/Lemma numbering (the numbers are kept inline as landmarks, since the user's exam material uses them)
- **seven new pages.** Computability: [[diagonalization]] (cardinality comparison by injection, countable vs uncountable, the $\mathbb{Q}^+$ pairing function, $|\mathrm{KodTM}| < |\mathcal{P}(\Sigma^*)|$ so *uncountably many* languages are unrecognizable, then $L_{\text{diag}} \notin \mathcal{L}_{RE}$ and its complement giving $\mathcal{L}_R \subsetneq \mathcal{L}_{RE}$), [[reductions]] ($\leq_R$ vs $\leq_{EE}$, why only the restricted form preserves recognizability, complement closure for deciders only, and the four-line shape of an undecidability proof), [[halting-problem]] (universal language + universal TM, $L_U \notin \mathcal{L}_R$ via $(L_{\text{diag}})^C$, $L_H$, $L_{\text{empty}}$ with dovetailing, $L_{EQ}$), [[rice-theorem]] ($L_{H,\lambda}$, the semantic-non-triviality conditions, the $M_{\text{crazy}}$ reduction, and why real analyzers are not refuted by it). Complexity: [[complexity-measures]], [[complexity-classes]], [[np-completeness]], plus [[asymptotic-notation]] in mathematics/foundations
- **asymptotic notation was pulled out of the complexity chapter** into `mathematics/foundations`, next to combinatorics. $O/\Omega/\Theta/o$ are a general math tool, not a complexity-theory one, and other tracks will want to cite them. It is linked from [[complexity-measures]] and [[complexity-classes]], so it is reachable without a padded back-link
- **answered the two "HOW EXACTLY DOES THIS WORK?" markers** the user left in the source. (1) Tape compression and linear speedup: pack $m$ cells into one symbol of $\Gamma^m$; in $m$ steps $A$'s head cannot leave its block plus the two neighbours, so $B$ reads three blocks (4 moves), computes $m$ steps inside its finite control, and writes back (4 moves), giving 8 steps of $B$ per $m$ of $A$ plus a $2n$ packing pass, so $m = 16$ yields the source's $\mathrm{Time}_A(n)/2 + 2n$. (2) Blum's speedup theorem: the language is built by diagonalization *to have* the property, each decider's work being absorbable into a larger finite table by its successor, so the honest conclusion is that "the complexity of a problem" need not be a single function
- **ten corrections to the source**, made silently on the synthesized pages per the raw-is-immutable rule and recorded here:
  - **Satz 5.2**, the pairing function was $f(a,b) = \frac{a+b-1}{2} + b$, missing a factor. Correct is $\frac{(a+b-1)(a+b-2)}{2} + b$, verified against the figure ($(1,1)\mapsto 1$, $(2,1)\mapsto 2$, $(1,2)\mapsto 3$)
  - **Satz 5.9 (Rice)**, the WLOG is backwards: the notes assume $\mathrm{Kod}(M_\emptyset) \in L$ and then reject malformed inputs by emitting $M_{\text{out}}$, which breaks the equivalence. The reduction closes only under $\mathrm{Kod}(M_\emptyset) \notin L$, with the other case handled by passing to $L^C$
  - **Satz 6.5**, the proof text says "we want to show $NSPACE(s) \subseteq SPACE(s)$", which would make Savitch trivial. The construction given (enumerate choice strings $z$ of length $\leq d\,s(n)$, reusing space) proves $NTIME(s) \subseteq SPACE(s)$, which is what the theorem itself states
  - **Sätze 6.3/6.4**, the hierarchy theorems are stated with $\subseteq$ and $\neq$; their content is properness, so written as $\subsetneq$
  - **Lemma 5.8 and the Rice corollary** write $L_{H,\lambda} \not\subseteq \mathcal{L}_R$ and $\mathrm{Kod}_L \not\subseteq \mathcal{L}_R$; these are $\notin$ (a language is an element of a class, not a subset)
  - **Lemma 5.8**, step 1 checks for the form $\mathrm{Kod}(M)$ and step 2 for $\mathrm{Kod}(M)\#w$. The reduction is from $L_H$, so the input form is $\mathrm{Kod}(M)\#w$ throughout
  - **Lemma 6.11**, the 3SAT split example ends `(¬y₂ ∨ x₄ ∨ x₅)`, introducing an $x_5$ that is not in the original clause. A 4-literal clause splits as $(\ell_1 \vee \ell_2 \vee y_1) \wedge (\neg y_1 \vee \ell_3 \vee \ell_4)$; the chain only needs fresh variables in the *interior*
  - **Korollar 5.1** says infinitely many languages are unrecognizable; the counting argument gives uncountably many, which is the stronger and intended claim
  - **Definition 6.2** maxes $|\alpha_i|$ over $i = 1, \ldots, l$ where the index set is the $k$ work tapes
  - the linear-speedup gloss "we compute 12 steps at once" is replaced by the block construction above
- **figures.** The 15 images the two sections embed were captured under `src:16b08eedfa` with their original Obsidian filenames, so the raw note still renders in Obsidian. Most are German-labelled Hromkovič scans, so, following the precedent set for sections 2-4, they were redrawn as clean English SVGs: rational-enumeration and diagonal-language (generated from a script, since both are tables), turing-reduction, many-one-reduction, universal-from-halting, rice-construction, class-hierarchy, np-hard-and-complete. The one source image used **as supplied** is the clique / independent set / vertex cover equivalence, which is already English, precise, and would be easy to get wrong by hand. `growth-rates.png` on [[asymptotic-notation]] is a one-time matplotlib render, never hand-drawn SVG, per the plot rule
- link repointing on [[turing-machine]]: its "the diagonal and halting arguments (a later section)" and "the universal machine behind the undecidability theorems" now link the pages that exist, and the multi-tape paragraph's `[[decision-problems|complexity theory]]` (always a mis-target) now points at [[complexity-measures]]
- index.md gains eight entries, navigation.json appends the seven theory-of-computation slugs in reader order after `kolmogorov-complexity` and `asymptotic-notation` after `combinatorics`. Clean lint over 141 pages

## [2026-07-26] revise | Consolidate the section 5/6 ingest into three pages

- user preference, twice over: asymptotic notation belongs in the computer-science track rather than mathematics, and the eight pages from this morning's ingest were split too finely. Asked which granularity and took the three-page answer
- **eight pages become three**, all in `computer-science/theory-of-computation/`:
  - **[[undecidability]]** absorbs `diagonalization`, `reductions`, `halting-problem`, and `rice-theorem`. They were restating each other's notation continuously ($L_{\text{diag}}$, $\mathrm{Kod}(M)$, the machine-versus-word matrix, the four-line shape of a reduction proof), which is exactly the CLAUDE.md test for absorbing rather than splitting. Reordered on merge so the argument runs forwards with no forward references: counting → the diagonal language → reduction as a method → the complement result that needs the complement lemma → universal language → halting → emptiness → equivalence → Rice
  - **[[computational-complexity]]** absorbs `complexity-measures`, `complexity-classes`, and `asymptotic-notation`. Asymptotics is now placed *after* the compression and speedup theorems instead of before them, which is the better order: the theorems prove that constants and small inputs are meaningless, and $O/\Omega/\Theta/o$ are then introduced as the notation that discards exactly those two things
  - **[[np-completeness]]** unchanged in content, links repointed
- `asymptotic-notation` no longer exists as a page. It is `## Asymptotic notation` inside [[computational-complexity]], so the CS track is self-contained and mathematics/foundations is back to its five pages
- assets folded to match: `assets/undecidability/` (six figures) and `assets/computational-complexity/` (two), the six now-empty per-page folders removed. Page depth is unchanged in every case, so no `../` recount was needed
- link repointing: [[turing-machine]] (three links) and [[np-completeness]] (three links) now target the merged slugs; index.md's eight theory entries become two, and the mathematics list drops its asymptotics line; navigation.json's theory-of-computation track is now ten slugs and `foundations` is back to five
- clean lint over 136 pages (was 141), site build clean, all four affected pages re-driven in Chromium: six and two figures load, no KaTeX errors, no page errors, every wikilink resolves

## [2026-07-26] lint | Notation and flow audit of the three merged theory pages

- semantic pass over [[undecidability]], [[computational-complexity]], and [[np-completeness]], the checks the merge itself had not had. Nine notation collisions, one of them a genuine contradiction, plus eight style-guide violations
- **the contradiction.** [[computational-complexity]] defines a configuration as $C = (q, x, i, \alpha_1, i_1, \ldots)$, so $x$ is the *input* and $\alpha_j$ the work tapes, but the configuration-counting proof then wrote the inner configuration as $\mathrm{In}(C) = (q, i, x, j)$ and called $x$ the *work-tape contents*. Same page, two meanings, one of them stated in a proof the reader is asked to follow. Now $\mathrm{In}(C) = (q, i, \alpha, j)$
- **the pair notation flipped mid-page.** [[undecidability]] defines $L_U$ with $\mathrm{Kod}(M)\#w$ ($w$ = the simulated machine's input) but $L_H$ with $\mathrm{Kod}(M)\#x$, and the $L_U \leq_R L_H$ proof then read "on input $w$, check that $w = \mathrm{Kod}(M)\#x$", swapping both letters relative to the definition two paragraphs above. Unified vault-wide on **$w$ = the simulated machine's input, $x$ = the string handed to the outer algorithm**, which is what $L_U$, the universal machine, and the emptiness reduction already used. `universal-from-halting.svg` relabelled to match, since the figure carried the old convention
- other collisions fixed: $k$ was both the number of configurations in a run and the number of work tapes in the very next equation (run length is now $\ell$); $i$ indexed both configurations in a run and head positions inside one ($\max_t$ over $C_t$ now); the $\Omega$ and $\Theta$ definitions used $s$ and $q$ as member functions while $s$ is the space bound and $q$ a state everywhere else (all three sets now take $r$); $\Omega$'s constant was $d$, which is the space-bound constant in three later proofs (now $c$, quantified locally as in $O$); a machine was called $C$ in the optimality definition, on a page where $C$ is a configuration (letter dropped); the class definitions used $L(B)$ for TIME and $L(A)$ for SPACE for no reason (both $M$); the branching factor was $r$, colliding with the new asymptotic member (now $b$); [[np-completeness]] used $m$ for clause *length* in one example and clause *count* in the next one (length is now $t$)
- gaps closed: $\mathrm{Gen}$ was used unglossed, $V$ appeared in the clique/independent-set equivalence without $G = (V, E)$ ever being written, the injection from $(0,1)$ into the power set needed the dyadic-expansion caveat to actually be injective, $4^{\log_2 n} \geq n+2$ needed its $n \geq 2$ side condition, the emptiness reduction never said that its input $x$ *is* $\mathrm{Kod}(M)\#w$, and the IS/VC conclusion asserted NP-completeness while only proving hardness (membership now stated)
- style: eight semicolons in prose split into sentences and three comma splices repaired (the style guide bans both); "for the reason in the next section" replaced by the actual reason; headings de-chattified ("Constants are not meaningful, and here is the proof" → "Why constant factors do not count", "The first one, and then the rest" → "Cook's theorem and the reduction chain"); "Charging for arithmetic" promoted from H3 to H2, since cost models are not a sub-topic of upper and lower bounds
- checked and left alone: $\lambda$ for the empty word is consistent across the whole track (the $\epsilon$ on [[weighted-finite-automata]] is $\epsilon$-transitions, a different object from a different source), $\Sigma_{\text{bool}}$ is uniform across seven pages, and the German Satz/Lemma/Korollar landmarks match the numbering already used by [[turing-machine]] and [[finite-automata]]
- clean lint over 136 pages, site build clean, three pages re-driven in Chromium: ten figures load, no KaTeX errors, no page errors, and the halting figure verified against the prose it now matches

## [2026-07-27] ingest | Formal aspects sections 4.2 and 5.2, pushdown models and RNN expressiveness

- **three new pages**, following the split the user asked for and the one [[finite-automata]] / [[finite-state-language-models]] already set: unweighted machine theory in the CS track, the weighted reading in the language-modeling track
  - **[[context-free-languages]]** (`computer-science/theory-of-computation/`). Why finite memory is not enough (center embedding, and the competence-versus-performance caveat that keeps the argument honest), CFGs as $(\Sigma, \mathcal{N}, S, \mathcal{P})$, derivations and $\Rightarrow^*$, derivation trees and yields, the two-inclusion induction that $L(G) = \{a^n b^n\}$ written out in both directions, ambiguity, the nominal-phrase grammar, Dyck languages, useless symbols and pruning, PDAs as 7-tuples with scanning and non-scanning transitions, the $a^n b^n$ PDA traced configuration by configuration, why determinism *is* a restriction here unlike for NFAs, CFG $\equiv$ PDA, and two stacks giving Turing completeness
  - **[[context-free-language-models]]** (`machine-learning/large-language-models/language-modeling/`). Tree weight as a product, stringsum as a sum over trees, the allsum recursion $Z(\mathcal{G}, X) = \sum_{X \to \alpha} W(X \to \alpha) \prod Z(\mathcal{G}, Y)$ and why it is a *nonlinear* system where the WFSA case was a matrix inverse, tightness via generation levels and the first-moment matrix, weight pushing with the telescoping cancellation, WCFG $\equiv$ PCFG, WPDAs and the suffix-normalization condition, and the Poisson distribution as a target no CFG can hit
  - **[[rnn-expressiveness]]** (`machine-learning/large-language-models/recurrent-networks/`). Sections 5.2.1 and 5.2.4-5.2.6, deliberately one page: splitting the finite-state equivalence off from the Turing-completeness construction would force both halves to restate the recurrence and the hidden-state notation, which is the CLAUDE.md test for absorbing. Heaviside Elman nets $\equiv$ deterministic PFSAs in both directions with Minsky's construction worked out on a concrete fragment, the $2^D$ bound, the non-determinizable PFSA counterexample, finite-image activations, then the saturated-sigmoid stack encoding, and finally LSTMs as counter machines, rationally recurrent GRUs, and the undecidability results
- **worked with the script's own numbers throughout**, per the user's standing preference. The geometric allsum done twice ($Z = 3/2$ by series and by the recursion), $g_1$ and $g_2$ for the two-non-terminal grammar composed into $G_2$ to get $C_2 = 2/3$, the first-moment matrix $\mathbf{M} = \begin{pmatrix} 1/2 & 1/2 \ 0 & 2/3\end{pmatrix}$ with eigenvalues $1/2$ and $2/3$, then the same grammar flipped to $X \to^{2/3} a X X$ so $M_{22} = 4/3 > 1$ and tightness fails, the exact leak of $1/2$ for $S \to^{2/3} S S$, the full $6 \times 6$ Minsky matrices with the $h_1$ update showing $H(0) = 0$ killing the $(q_1, a)$ coordinate, and $\mathrm{rep}(00110111) = 0.33313311$ with all three top-of-stack threshold neurons checked on every case
- **answered the marginalia.** "spectral norm? for DFA?" gets a note distinguishing the two spectral conditions that look alike and are not the same object: $|\lambda_{\max}| < 1$ on the first-moment matrix (a branching-process condition on expected offspring) versus the WFSA transition-matrix condition that makes $(\mathbf{I} - \mathbf{T})^{-1}$ converge. The other pen questions are answered inline where they sit in the derivation
- **two errors in the source's own figures**, corrected on the synthesized pages per the raw-is-immutable rule:
  - **Figure 5.4** draws $q_{00}$ with $a/\tfrac12$, $b/\tfrac12$ and no stop probability. At $\mathbf{h}_0 = (0,0)$ all three logits are $0$, so the parameters give $\tfrac13$ each. Checked that no $0 \cdot (-\infty)$ convention reproduces the drawing. `rnn-as-automaton.svg` shows the automaton the parameters actually define, and the page flags the discrepancy
  - **Figure 5.6** attaches the softmax readout to $\mathbf{h}' = [\![q', a]\!]$, where it describes $q'$'s arcs rather than $q$'s. `minsky-construction.svg` attaches the readout box to the panel where it is correct
- **two notation renames on import**, both collisions with symbols this vault already spends: the first-moment matrix $\mathbf{E}$ becomes $\mathbf{M}$ ($\mathbf{E}$ is the input embedding matrix per [[style-guide]], the same reason the script's output matrix $\mathbf{E}$ imports as $\mathbf{W}_u$), and generation levels $\gamma_l$ become sentential forms $\alpha_l$ ($\gamma$ is the PDA stack on the neighbouring page). The empty stack, written both $\emptyset$ and $\varepsilon$ in the source, is $\varepsilon$ throughout
- **twelve figures.** Eleven hand-authored SVGs (center-embedding, derivation-trees, ambiguity, nominal-phrases, pda-anbn, two-stacks-as-tape, chomsky-hierarchy; tree-weight-stringsum, generation-levels; rnn-as-automaton, minsky-construction, stack-as-fraction) and one image used **as supplied**: `weiss-counting.png`, copied verbatim from the source tree because it is a data plot, which the plot rule forbids redrawing. Every SVG was rendered in Chromium and read back, which caught four layout defects invisible in the markup: a label struck through by the crossing arrows in stack-as-fraction, a clipped self-loop label and a caption collision in rnn-as-automaton, the running totals running off the right edge in generation-levels, and collapsed inter-rule spacing in tree-weight-stringsum
- neighbour links, one each and all genuine: [[finite-automata]] forward to context-free-languages, [[weighted-finite-automata]] at the subregular-hierarchy paragraph, [[language-modeling]]'s LN/GN/LM callout extended to note that checkability is lost at Turing completeness, [[recurrent-neural-networks]] into [[rnn-expressiveness]], and [[representational-capacity]] likewise. index.md gains three entries; navigation.json places `context-free-languages` after `pumping-lemma`, `context-free-language-models` after `n-gram-models`, and `rnn-expressiveness` after `long-short-term-memory`

## [2026-07-27] revise | Move the weighted automaton page to the LM track, and audit the four weighted/unweighted pages

- **[[weighted-finite-automata]] moves back to `machine-learning/large-language-models/language-modeling/`**, next to [[context-free-language-models]], on the user's call for consistency between the two weighted pages. This reverses the 2026-07-24 relocation, whose rationale (weighted automata are a general CS concept, not an LLM-only one) still stands on the content but loses to the pairing argument. `git mv` on the page only, since `assets/weighted-finite-automata/` is not track-scoped; image paths re-counted `../../../` to `../../../../` (depth 3 to 4). Slug and title are unchanged, so no inbound link moved. index.md entry and the navigation.json slug moved from theory-of-computation to language-modeling, placed after `n-gram-models`
- **the merge was considered and rejected.** Folding [[weighted-finite-automata]] and [[context-free-language-models]] into one weighted-formal-models page would develop stringsum, allsum, the two normalizations, tightness, and weight pushing once instead of twice. Against it: the pages do not actually duplicate each other, since every shared name is instantiated on a different object (path versus derivation tree, matrix inverse versus nonlinear system, reachability versus branching process), which is the CLAUDE.md test failing rather than passing. The merged page would also be the longest in the vault at roughly 520 lines, would break the unweighted/weighted pairing that [[finite-automata]] and [[context-free-languages]] sit on, and would flatten a hierarchy the reader is meant to climb one rung at a time

### Notation

- **$\mathcal{P}$ meant two things on one page.** [[context-free-languages]] used it for a grammar's production-rule set in the CFG tuple and again, a hundred lines later, for the pushdown automaton itself; [[context-free-language-models]] inherited both, writing $\mathcal{P}(\mathbf{y})$ for a WPDA stringsum on a page whose grammar tuple contains $\mathcal{P}$. Productions keep $\mathcal{P}$ (it is the source's letter and the more frequent use) and the automaton becomes $\mathcal{A}$, which is a gain rather than a neutral rename: the WPDA stringsum $\mathcal{A}(\mathbf{y})$ and allsum $Z(\mathcal{A})$ now read exactly as they do for the WFSA on [[weighted-finite-automata]]
- **$\boldsymbol{\gamma}$ was a sentential-form fragment in the grammar section and the stack in the PDA section**, on the same page. The rule-application example now reads $X \to \boldsymbol{\alpha}\, Y\, \boldsymbol{\alpha}'$, matching the reachability definition further down and leaving $\boldsymbol{\gamma}$ to the stack alone
- **the empty string is $\epsilon$ on the context-free pages and $\lambda$ on the earlier ones in the track** ([[formal-languages]], [[finite-automata]], [[turing-machine]]). This cannot be unified without a collision, since $\lambda$ is the initial-weight function on [[weighted-finite-automata]], which the weighted context-free page is written in parallel with. Left as is and now stated explicitly where the empty string is first used, rather than left for the reader to trip over
- $\omega$ appeared unglossed in the Minsky output matrix on [[rnn-expressiveness]]. Replaced by the arc weight $w$ itself, which determinism makes unique
- checked and left alone: bold $\mathbf{M}$ is the first-moment matrix on [[context-free-language-models]] and a generic parameter matrix in the three matrix-row facts on [[rnn-expressiveness]], but the two never share a page and the second is always applied to $\mathbf{U}$ or $\mathbf{V}$; the pair-ordering function $n(q,y)$ in the Minsky construction never appears bare, so it does not compete with $n$ as a count elsewhere

### Correctness

- **a wrong "equivalently" on [[weighted-finite-automata]].** The convergence note read "the geometric series converges exactly when the spectral norm satisfies $\lVert \mathbf{T}\rVert_2 < 1$, equivalently when every eigenvalue has magnitude below $1$". Those are not equivalent: the norm bounds the radius from above and can exceed it for a non-normal matrix, so the norm condition is sufficient only. The criterion is the **spectral radius**, which is also what the same page's own tightness section says two screens later and what the "Two spectral conditions" callout on [[context-free-language-models]] compares against. Rewritten to the radius, with the norm noted as the sufficient condition it is
- same note claimed $\mathbf{I} - \mathbf{T}$ "has strictly positive eigenvalues". Its eigenvalues are $1 - \lambda_i$ and complex in general. What invertibility needs is only that $1$ is not an eigenvalue of $\mathbf{T}$, which is what it now says
- [[context-free-language-models]] promised that "a weighted grammar fitted by maximum likelihood is always tight". Tightness is a property of the probabilistic case, so the claim is about a PCFG

### Flow

- **the Dyck languages were nested inside "Grammars for natural language"** on [[context-free-languages]], which is where they least belong. Promoted to their own subsection between natural language and useless symbols
- **"What the variants add" sat between the Turing-completeness construction and its undecidability consequences** on [[rnn-expressiveness]], cutting the one thread that most needed to stay whole. Moved up to close the practical-regime section, where its own content already says it belongs ("under bounded time and precision", saturation, rational recurrence). The page now climbs monotonically: finite-state, then counters and context-sensitive, then Turing complete, then the price of that
- "Pruning matters later" on [[context-free-languages]] pointed at a section on a different page. It now names the page and gives the reason
- [[weighted-finite-automata]] opened with "an unweighted finite automaton reads a string and answers one yes/no question" and then opened its first section with the same sentence rephrased. The second is now just the recap of the tuple it introduces
- three prose semicolons on [[weighted-finite-automata]] split into sentences, the style guide's standing rule. The three pages from this morning's ingest have none
- checked and left alone: [[context-free-language-models]] puts tightness between "Two roads to a distribution" and "Local and global normalization agree", where [[weighted-finite-automata]] keeps the two roads together. The grammar order is the better one, since the equivalence it states is about *tight* PCFGs and cannot be stated before tightness exists
- clean lint over 139 pages

## [2026-07-27] revise | Split the weighted theory from the language-model reading

- **the cut is now by subject, not by weighting.** Weighted automata, weighted and probabilistic grammars, stringsums, allsums, weight pushing, and termination criteria are general theory-of-computation material, so they live with the machines they extend. What a machine means *as a model of language* is what belongs in the LM track. This replaces the earlier unweighted/weighted split, which had put general CS results in the LLM area only because they happened to be probabilistic
- **[[finite-automata]] absorbs `weighted-finite-automata`** (200 to 341 lines). New second half: the WFSA tuple and why $\lambda, \rho$ are functions rather than state sets, paths and inner weight versus full path weight, stringsum, allsum, the $(\mathbf{I}-\mathbf{T})^{-1}$ normalizer and its spectral-radius condition, PFSAs, accessible/co-accessible/trim/substochastic, weight pushing, and termination as accessible-implies-co-accessible. The page's own "From unweighted to weighted" recap of the DFA tuple was the duplication the contract's split test is about, and it disappears in the merge
- **[[context-free-languages]] absorbs `context-free-language-models`** (273 to 573 lines). New second half: WCFG and PCFG, tree weight and stringsum, the per-non-terminal allsum and its recursion, generation levels and generating functions, the first-moment matrix and the $|\lambda_{\max}|<1$ criterion, the worked terminating grammar and the flip that breaks it, the exact leak for $S \to^p SS$, weight pushing with the telescoping proof, and weighted pushdown automata with the suffix-normalization condition and undecidable termination at two stacks
- **new page [[classical-language-models]]** ("Classical models", language-modeling track, 104 lines), assembled from the language-model material extracted from both. A machine becomes a model by one of the two normalizations, and the two agree up to weight pushing; the final weight $\rho(q)$ *is* the stop probability, which is why a PFSA needs no EOS symbol and a softmax does; n-grams as PFSAs at the strictly-local floor of the subregular hierarchy; context-free and pushdown models naming the same class; maximum likelihood on trees cannot produce a leaky grammar, unlike gradient training; the Poisson distribution whose support is trivial and whose weights no grammar can match; and a closing table of what stops being checkable at each rung, which is the frame [[rnn-expressiveness]] and the coming transformer page both inherit
- **the merge forced a notation decision.** [[finite-automata]] wrote $\lambda$ for the empty word (from the German lecture notes) and the weighted half writes $\lambda$ for the initial-weight function (from the weighted-automata literature). On one page that is untenable. The empty word gives way, because $\lambda/\rho$ for initial/final weights is standard in every reference a reader would consult while $\epsilon$ versus $\lambda$ for the empty word is a coin flip that $\epsilon$ wins in modern usage and in this vault's own sources. **The whole theory-of-computation track is now $\epsilon$**: 18 occurrences on [[formal-languages]], 12 on [[undecidability]] (including $L_{H,\lambda} \to L_{H,\epsilon}$), 3 on [[finite-automata]], 2 each on [[turing-machine]] and [[decision-problems]]. Verified afterwards that the only $\lambda$ left in the track is the weight function and $\lambda_{\max}$, and that none of them sits in an unweighted section. This also retires yesterday's reconciliation note on [[context-free-languages]], which existed only to warn about the clash
- **assets follow their pages**: `assets/weighted-finite-automata/pfsa-lambda-rho.svg` to `assets/finite-automata/`, `subregular-hierarchy.svg` to the new `assets/classical-language-models/`, and both context-free figures to `assets/context-free-languages/`. Depths re-counted, `../../../` for the two theory pages and `../../../../` for the LM page
- **section anchors instead of page links** where the target is now half a page: `[[finite-automata#weighted-automata]]`, `#computing-the-allsum`, `#probabilistic-automata`, `#two-roads-to-a-distribution-and-why-they-meet`, and `[[context-free-languages#weighted-grammars]]`, `#the-allsum-of-a-grammar`, `#local-and-global-weights-agree`, `#weighted-pushdown-automata`. The two theory pages cross-link on exactly the places the constructions diverge, the matrix inverse against the nonlinear system and the reachability condition against the branching process
- inbound links repointed on [[language-modeling]] (the LN/GN/LM callout now names the classical model classes as one group), [[n-gram-models]], [[recurrent-neural-networks]] (two), [[rnn-expressiveness]] (two, both to section anchors), and `style-guide.md`, whose tuple-list example cited a page that no longer exists. index.md loses two entries and gains one, and the two theory entries were rewritten to cover their new second halves; navigation.json drops both slugs from the language-modeling track and adds `classical-language-models` after `n-gram-models`
- [[context-free-languages]] at 573 lines is now the longest page outside [[language-modeling]]. Worth watching, but the split test is duplication and a weighted grammar cannot be explained without the unweighted one sitting above it
- clean lint over 138 pages (was 139: two pages merged away, one created)

## [2026-07-27] ingest | The book's own exercises, which no chapter pass had touched

- `src:103893715e/exercises/` ships four exercises that every chapter ingest had walked past. Audited all four and folded the results in as **exposition, not as solved exercises**, per the contract's rule that substance lives in `concepts/`. A reader should not need to know which prompt surfaced a result
- **[[finite-automata]]: the per-state allsum**, `exercise:state-allsum-decomposition`. Defines $Z(\mathcal{A}, q)$, the total weight of everything the machine can still do from $q$, and proves the decomposition $Z(\mathcal{A}, q) = \rho(q) + \sum_{q \to q'} w\, Z(\mathcal{A}, q')$ by partitioning the paths on their first transition. Three things it buys, in ascending order of how much they were missing:
  - **weight pushing stops being a gesture.** The page previously said only that it "redistributes each state's contribution to the allsum along its outgoing transitions", with no equation, while the grammar page gave $\mathcal{W}_L$ in full with its telescoping proof. Now the automaton side has the same: $w_L = w\,Z(\mathcal{A},q')/Z(\mathcal{A},q)$, $\rho_L = \rho(q)/Z(\mathcal{A},q)$, $\lambda_L = \lambda(q)Z(\mathcal{A},q)/Z(\mathcal{A})$, local normalization as the recursion divided through by $Z(\mathcal{A},q)$, and the path telescoping collapsing to $Z(\mathcal{A},q_k)/Z(\mathcal{A},q_0)$ which the endpoint weights then cancel. The two sibling pages were asymmetric for no reason other than that nobody had written it
  - **the linear-versus-nonlinear claim becomes visible.** Both pages assert that the automaton normalizer is a matrix inverse where the grammar's is nonlinear. Side by side the reason is one glance: the automaton recursion carries **one** $Z$ per term because a path has one continuation, the grammar recursion carries a **product** of $Z$s because a tree has several children. Branching is what costs the closed form, and that sentence now sits on the page
  - **$(\mathbf{I}-\mathbf{T})^{-1}$ is derived rather than asserted.** In vector form the recursion is $\mathbf{z} = \mathbf{T}\mathbf{z} + \boldsymbol{\rho}$, hence $\mathbf{z} = (\mathbf{I}-\mathbf{T})^{-1}\boldsymbol{\rho}$ and $Z(\mathcal{A}) = \boldsymbol{\lambda}^\top\mathbf{z}$. The path-length series is kept as the second route, so the page now has the allsum twice, matching the geometric-grammar example on [[context-free-languages]] which already did
- **[[n-gram-models]]: the token-to-type switch**, `exercise:ngram-mle`. The page already performed the regrouping in both MLE proofs ("grouping the corpus product by word type") without naming it or saying why it is allowed. Now a `:::note` states it as an identity, one term per token on the left and one term per type on the right, and gives the reason it matters: the right-hand side has one term per *parameter*, which is what lets the Lagrangian separate by context, and it is why a trained n-gram model can be discarded and rebuilt from counts alone
- **notation fix forced by that addition.** The page used $n$ for the order *and* $n(\cdot)$ for the count function, which the new identity would have put in one formula ($\sum_{\mathbf{y}\in\Sigma^n} n(\mathbf{y})$). Counts are now $c(\cdot)$, 33 occurrences, with a parenthetical at the definition saying why. This was pre-existing and would have bitten a reader eventually
- `exercise:ngram-count-sum` needed **nothing**: $\sum_v c(u,v) = c(u)$ is already used and justified in the bigram proof ("every occurrence of $u$ is followed by exactly one token"), which is what makes $\lambda_u = c(u)$
- **[[recurrent-neural-networks]]: the cost of the encoding function**, `exercise:rnn-time-complexity`. The page said "an inherently sequential $O(T)$ chain" and stopped there. Sharpened to the numbers and, more to the point, to the right reading of them: one update is $\Theta(D^2)$, so a length-$t$ prefix costs $\Theta(t D^2)$, which is *cheaper* than a transformer's $\Theta(t^2 D)$ on the same prefix. The RNN's problem is not the size of the bill but that its $\Theta(t)$ is sequential **depth** rather than work, where the transformer's larger bill is $O(1)$ deep. Total work is not the currency the hardware charges in
- the books index of the raw repository chapter map corrected: chapter 4 marked **yes** with both sections and the later reorganization recorded, chapter 5 marked **partly** with §5.1 and §5.2 done, §5.2.2 and §5.2.3 skipped per the user, and the transformer, state-space, and variations files still unread. It had said "no" for both since 2026-07-15
- clean lint over 138 pages

## [2026-07-27] ingest | Tutorial sheets 3, 4 and 6, gap-fill only

- audited the Week 3 (recurrent), Week 4 (transformer) and Week 6 (tokenization and generation) sheets against the vault, sheet and solutions both, plus the pen marginalia on the Week 3 printout. **Notebook questions excluded per the user**: tut3 Q3 (Colab Elman RNN in pytorch) and tut4 Q2 (nanoGPT walkthrough). Coverage turned out to be high, so most of the work was deciding what *not* to write
- **new page [[induction-heads]]** ("Induction heads", transformers track), the one large gap. Attention weights written by hand rather than read off a trained model: the rank-one $\mathbf{W}_Q = \mathbf{1}\mathbf{1}^\top$, $\mathbf{W}_K = \mathbf{e}_{\mathrm{cat}}\mathbf{1}^\top$ head whose score collapses to $D\langle\mathbf{x}_i,\mathbf{1}\rangle\langle\mathbf{x}_j,\mathbf{e}_{\mathrm{cat}}\rangle$ and is maximized at *cat* by Cauchy-Schwarz; content and position read out of orthogonal subspaces; the rotation trick, where a fixed $2\times2$ rotation in $\mathbf{W}_Q$ shifts which position a head prefers, giving previous-token and next-token heads off the sinusoidal basis; then the two-layer induction circuit, layer one matching content while a $-\beta$ positional term repels the self-match, $\mathbf{W}_V$ and $\mathbf{W}_O$ copying the found position into a fresh subspace, layer two rotating *forward* out of that subspace to attend to the successor. Closes on what hand-design does and does not establish, which is the [[representational-capacity]] caveat again
- the page also states the reason one layer cannot do it: a head can match content, match position, or add the two, but cannot use the *result* of a lookup as the query for a second lookup. Composition through the residual stream is what buys the indirection
- **[[recurrent-neural-networks]], three additions and one correction**:
  - **the runtime I wrote yesterday was incomplete.** It gave $\Theta(tD^2)$ and dropped the readout. A conditional costs $O(kt + \lvert\overline{\Sigma}\rvert D)$, the recurrence $t$ times plus **one** unembedding, and a whole string is not the sum of that over $t$ because the hidden states are computed once and reused, giving $O(\lvert\mathbf{y}\rvert(k + \lvert\overline{\Sigma}\rvert D))$. This answers the user's pen question "so $O(D\lvert\overline{\Sigma}\rvert)$ or also added?" directly: added, and at a vocabulary of tens of thousands against a width of hundreds it is the **larger** half, so the $D^2$ everyone quotes is the smaller term
  - **parameter count of an Elman RNN LM**, as a table: $D^2 + DR + D + \lvert\overline{\Sigma}\rvert D$, collapsing to $D^2 + 2\lvert\overline{\Sigma}\rvert D + D$ under one-hot inputs. Answers the two other marginalia: $\mathbf{W}_u$ **is** a parameter of the language model, since without it there is a state and no distribution, and $\mathbf{h}_0$ is conventionally excluded as an initialization though nothing stops it being learned. The shape is the point, only $D^2$ is quadratic in the width while both vocabulary terms are linear in $\lvert\overline{\Sigma}\rvert$, which is why weight tying was an early target
  - **the page conflated $\mathbf{E}$ and $\mathbf{W}_u$**, writing $\mathrm{softmax}(\mathbf{E}\mathbf{h}_{t-1})$ for the readout. That is the exact import translation [[style-guide]] warns about, inherited from the source, and it disagreed with [[rnn-expressiveness]] two files away. Now $\mathbf{W}_u$, with the translation noted
- **[[word-embeddings]]: one-hot representations lose no expressive power.** However elaborate a symbol representation $\mathbf{e}'$ is, it takes at most $V$ values, so precomputing them into $\mathbf{V}' = [\mathbf{V}\mathbf{e}'(w_1) \cdots \mathbf{V}\mathbf{e}'(w_V)]$ makes a one-hot model compute exactly the same function. Worth stating because it rules out a whole class of hopeful explanation: embeddings cannot be adding capacity, since a lookup table already reaches every function of a finite vocabulary. What they add is a prior, better conditioning, and the ability to freeze
- **three smaller gaps closed**: [[transformer]] gains a note that its comparison table is per layer and omits the QKV projections, so a layer is $O(n^2d) + O(nd^2)$ and the model $O(L(n^2d + nd^2)) + O(\lvert\overline{\Sigma}\rvert d)$ against a recurrent stack's $O(Lnd^2)$, with the punchline that the transformer does strictly more work and wins anyway because the work is parallel, and that its quadratic cost is entirely in activations rather than parameters. [[tokenization]] gains the reason text needs the step and images do not (discrete, no metric, variable length). [[sampling-adapters]] gains the quantitative tail: 100 tokens at $10^{-5}$ over 1000 draws leaves $(1-10^{-3})^{1000} \approx 0.368 \approx e^{-1}$, so a **63% chance** of drawing one, which is why tail calibration matters at all
- **already covered, deliberately not rewritten**: the vanishing-gradient question (tut3) is on [[vanishing-gradients]] in a *better* form than the solution sheet, which writes $\partial\mathbf{h}_i/\partial\mathbf{h}_k = \mathbf{U}^{i-k}\prod_j \mathrm{diag}(\sigma')$. That factorization is invalid, since $\mathbf{U}$ and the diagonal Jacobians do not commute; the bound $\lVert\cdot\rVert \le \lVert\mathbf{U}\rVert^{i-k}$ survives by submultiplicativity, which is how the vault already derives it, and the page additionally makes the point that the product is not a pure power. Also already covered: transformer path length and per-layer cost ([[transformer]]), head specialization ([[multi-head-attention]]), multiple tokenizations of one word and the regularization reading ([[tokenization]], [[byte-pair-encoding]] via BPE dropout), the sampling-adapter definition and top-k/top-p/temperature ([[sampling-adapters]]), and greedy versus beam with its non-termination and no-guarantee failures ([[beam-search]])
- **not done: tutorial 2 question 2**, which the user asked for. That sheet is not in the vault and was not attached, and the 2026-07-23 entry that skipped it did not record what it contains. Needs the PDF
- index.md and navigation.json gain `induction-heads` after `multi-head-attention`; clean lint over 139 pages

## [2026-07-27] ingest | Tutorial sheet 2, the question skipped in July

- the Week 2 sheet arrived, so **tut2 Q2 (context-free language models)** could finally be audited. It was skipped on 2026-07-23 at the user's instruction, before any context-free material existed in the vault; most of it is now covered by the [[context-free-languages]] ingest, and the audit was about finding the part that is not
- **the gap was a worked *sentence*.** The page had the weighted machinery on abstract grammars ($a^nb^n$, the geometric grammar, the branching grammar for termination) and the unweighted nominal-phrase fragment for linguistic motivation, but nothing joining them. Q2.2's grammar does exactly that, so it is now an `:::example` in "Tree weights and stringsums": $S \to \mathrm{NP}\,\mathrm{VP}$, $\mathrm{Det} \to^{0.2} \text{a} \mid^{0.8} \text{the}$, $\mathrm{N} \to^{0.5} \text{dog} \mid^{0.5} \text{cat}$ and the rest, deriving *the dog chased the cat* with tree weight $1 \cdot 1 \cdot 0.8 \cdot 0.5 \cdot 1 \cdot 1 \cdot 1 \cdot 0.8 \cdot 0.5 = 0.16$
- two checks were added that the sheet does not ask for, because they are what make the example carry its weight. The only free choices are two determiners and two nouns, so the grammar puts mass on exactly $2^4 = 16$ sentences and those weights **sum to one**, a distribution over sentences with nothing left over. And no non-terminal can reach itself, so the derivation cannot grow and the grammar terminates for a reason too trivial to need the first-moment matrix. Recursion is what makes termination a question, and adding one rule such as $\mathrm{NP} \to \mathrm{NP}\,\mathrm{PP}$ would make it one
- **new figure** `pcfg-sentence-parse.svg`, the parse tree with each rule's weight on its edge and the product beneath. Hand-authored (a tree is a schematic, not a plot), rendered in Chromium and read back
- **the Dyck example gained its second failure mode.** The page showed only $\langle_2\langle_2\rangle_1\rangle_2$, where brackets pair up but the *types* cross. Q2.3's second string $\langle_2\rangle_2\rangle_1$ fails differently: no type ever clashes, but a closer arrives with nothing left to match. Order and count are separate things to get wrong, and a recognizer has to catch both
- **[[n-gram-models]]: parameters versus table entries.** The page said "on the order of $\lvert\Sigma\rvert^n$ entries", which is the right order and the wrong count. Q1.3's answer is $(\lvert\overline{\Sigma}\rvert - 1)\sum_{j=0}^{n-1}\lvert\Sigma\rvert^{\,j}$: contexts shorter than $n-1$ occur at the start of a sentence and need their own distributions, and a distribution over $\overline{\Sigma}$ has one *fewer* free parameter than it has entries, since the last is fixed by the rest summing to one. Same order, but free parameters are what has to be estimated from data, so the distinction matters when comparing model families
- **already covered, verified rather than rewritten**: Q2.1 (why finite state cannot do recursive hierarchy) is the center-embedding section; Q2.4's grammar for $\{a^nb^n\}$ is character-for-character the page's own running example; Q1.1, Q1.2, Q1.4 and Q1.5 were closed on 2026-07-23. Q3 is the Colab NPLM notebook, excluded with the other notebook questions
- with this, **every non-notebook question on sheets 1 through 4 and 6 is accounted for**, and the skip list from July is empty. Clean lint over 139 pages

## [2026-07-27] ingest | Formal aspects sections 5.3 and 5.4, transformers

- the user re-highlighted `script_01.pdf` through **§5.3 (transformer-based LMs)** and **§5.4 (representational capacity of transformers)**, so both went in. The architecture itself was already in the vault from the [[attention-2017]] paper, so this pass took only what the script adds over it: the **projection-function choice**, the **tightness theorem**, and the whole of §5.4
- **[[attention]] gains soft versus hard attention.** The page treated $\mathrm{softmax}$ as simply what the scores go through. It is a *choice* of projection onto the simplex, and driving the temperature to zero forks into **averaging** hard attention (mass split evenly over all maximizers) and **unique** hard attention (one maximizer keeps everything). The fork looks pedantic and is not: keys and values are separate projections of the same input, so positions can tie on the score while carrying different values. Averaging attention returns the mean of all of them, which lets one head *sum over a set it selected by a condition*; unique attention returns one and discards the rest, so it can look up but never aggregate. That single capability is what most positive expressivity results are built on
- **new figure** `soft-vs-hard-attention.svg`, one score vector $(2,5,1,5)$ with a deliberate tie, projected three ways: $(0.024, 0.484, 0.009, 0.484)$, $(0, \tfrac12, 0, \tfrac12)$, $(0,1,0,0)$. Softmax values computed, not guessed. The user asked for this visual by name in the margin of p.213
- **[[transformer]] gains the language-model framing and tightness.** The framing is one substitution: $\mathbf{h}_t = \mathrm{enc}_{\mathcal{T}}(\mathbf{y}_{\leq t})$ into the same softmax readout an RNN uses, so only *how* the state is built changes. Then the theorem: **every fixed-depth soft-attention transformer is tight**, unconditionally, with no parameter check. Three steps, and the weight is carried by one geometric fact
- the fact is that an attention output is a **convex combination** of its inputs, so $\lVert\sum_i s_i \mathbf{v}_i\rVert \le \max_i \lVert\mathbf{v}_i\rVert$ by convexity of the norm. Averaging is a contraction onto the convex hull, so hidden states can never leave the compact set the embeddings started in, at any length. The stop probability is then a continuous map off a compact set, so its image is compact, hence closed, hence attains an infimum $\epsilon > 0$, and $\sum_t p(\mathrm{EOS})$ diverges
- two conditions in that theorem are load-bearing and the page says why. **Length-independence** is the actual difficulty: attention over a length-$t$ prefix is a *different function* for each $t$, so the generic compactness theorem hands back a separate $\mathcal{K}_t$ per length, and a bound growing with $t$ is worthless against a failure that only appears as $t \to \infty$. **Fixed depth** matters because residual connections genuinely do add and grow the norm, but $L$ times, and $L$ is a property of the model rather than the input. This answers the user's "why?" pen mark on the residual line of p.214
- the RNN contrast is the point worth keeping: a recurrent net *iterates*, so $\mathbf{h}_t = \mathbf{h}_{t-1} + 1$ escapes every compact set and [[recurrent-neural-networks|can leak]]; a transformer *averages*, and an average never leaves the hull. Same question, opposite answer, and tightness is one of the few places the transformer is unconditionally better behaved
- **new page [[transformer-expressiveness]]**, the counterpart to [[rnn-expressiveness]] the user planned back on 2026-07-27 ("separate pages for RNN expressivity and transformer expressivity which will come next"). §5.4 in full
  - it opens on the apparent contradiction (transformers cannot recognize a two-state regular language, yet are Turing complete) and resolves it into a table of four knobs: projection function, precision, positional encodings, and **which notion of equivalence** is in play
  - the negative results on $\mathrm{First}$, $\mathrm{Parity}$ and $\mathrm{Dyck}$ get a mechanism rather than a citation. Membership in each turns on **one** symbol, but a head reports a weighted average over all $n$ positions, so the decisive symbol's share thins like $1/n$. It is not lost, it is diluted below the readout's resolution. Under unique hard attention they are unrecognizable outright; under soft attention they are recognizable and useless, with cross-entropy approaching one bit per symbol
  - **the averaging fact appears twice with opposite signs**, and the page says so explicitly: the contraction that makes tightness free is the same one that dilutes a decisive symbol. One geometric property, one welcome consequence and one unwelcome
  - **model versus homomorphism equivalence**, which is the user's margin question on p.226. $L(\mathcal{C}_1) = L(\mathcal{C}_2)$ against $h(L(\mathcal{C}_1)) = L(\mathcal{C}_2)$. Every strong transformer result, Turing completeness included, augments the alphabet with the machine's state and is therefore only *homomorphism* equivalent: the model is allowed to write scratch notes into its own output and read them back, spending output bandwidth. That is a different claim from the recurrent one, where the language is matched directly
  - **the n-gram construction worked forwards**, which is the one result at full model equivalence. The script presents it backwards from the last step, drawing a pen comment; forwards is clearer anyway. Head $h$ takes query $(t-h, 1)$ against key $(-1, j)$, so with the scoring function $-\lvert\langle\cdot,\cdot\rangle\rvert$ the score is $-\lvert j - (t-h)\rvert$, maximal exactly at $j = t-h$. Then $n-1$ heads give a multi-hot vector, one linear map plus a threshold ANDs it into the one-hot of the n-gram, and the unembedding is a lookup table of that n-gram's conditional
  - two transferable mechanisms are named there: the **constant $1$** in the representation is what lets an inner product compute a *difference of positions*, and the **key carries the address while the value carries the payload**. Both are exactly what the hand-built heads on [[induction-heads]] use, so the pages now cross-link
- **new figure** `ngram-head-lookup.svg`, the head-3 lookup at $t = 12$ with the score ramp $-8, -7, \ldots, -1, 0, -1, -2$ peaking at position 9. **The script's Fig. 5.25 is wrong here**: it gives the two leftmost scores as $2-t$ and $1-t$ where the ramp requires $4-t$ and $5-t$, and its pair even slopes the wrong way. The vault figure uses the correct values
- **the published §5.4 stops early**, which the user also spotted ("new finished?"). It ends right after the n-gram result while promising subsections on finite-state, pushdown and Turing constructions. Those exist in `src:35640ba23d` but sit inside an `\iftoggle{publish-notes}` block, so they are **absent from the compiled PDF**. Recorded as a pointer, not ingested as settled exposition. One result from there is worth flagging: the finite-state construction is *stronger* than its recurrent counterpart, simulating **any** PFSA including non-deterministic ones, where Minsky's construction reaches only the deterministic ones
- **[[style-guide]] gains a KaTeX note.** `\textsc` is undefined in KaTeX and would have shipped broken math on ten expressions; it joins `\emph` from the July 27 n-gram pass as a documented trap. Both arrive by copying math out of LaTeX sources, and `wiki lint` does not parse math, so the rule now lives in the version-controlled doc rather than being rediscovered. All 221 math expressions on the three touched pages were rendered through KaTeX to verify
- index.md and navigation.json gain `transformer-expressiveness` before `representational-capacity`; the chapter map in the books index of the raw repository records §5.3 and §5.4 as read and names the suppressed tail. Clean lint over 140 pages

## [2026-07-27] lint | LLM and theory reader-flow audit

- reviewed all 39 pages under `large-language-models/` together with the 10 theory-of-computation pages for prerequisite order, local explanations, examples, visual coverage, terminology conflicts, and claims whose assumptions were hidden. The existing page structure was preserved, with no LLM overview page added
- reordered `navigation.json` and the matching index sequences so tokenization precedes embeddings, positional encoding precedes induction heads, the assembled Transformer precedes serving and expressiveness, representational capacity precedes the detailed construction results, GPT precedes the BERT page that refers back to it, and decision problems plus Kolmogorov complexity precede the automata arguments that use them
- corrected the decision-problems page's conflation of **deciding** with **recognizing**. They coincide for always-halting finite automata and split for Turing machines, whose recognizers may run forever on non-members. The navigation now introduces the distinction before the Turing-machine page formalizes it
- tightened three theoretical boundaries: the PCFG first-moment criterion now states the subcritical and supercritical cases without pretending the critical boundary is covered, the RNN comparison says fixed-point versus idealized infinite-precision arithmetic rather than the contradictory “real arithmetic,” and Transformer tightness is explicitly conditioned on bounded input representations and fixed depth. The proof now averages projected values, not raw inputs
- added a complete one-state PFSA example showing how final weights become stop probabilities and why local normalization can still leak, plus a numerical LayerNorm example that computes the normalized vector rather than stopping at the formula
- added `two-layer-induction.svg` to [[induction-heads]], showing the two distinct lookups on $A\,B\,A$: first find the earlier $A$ and record its address, then shift the address forward and copy $B$. The SVG parsed as XML and rendered headlessly at its native 920 by 410 dimensions
- removed two misleading shortcuts: instruction tuning and RLHF now describe entropy reduction as a typical concentration trend rather than a guaranteed definition, and the complexity page marks polynomial time as a tractability convention rather than a literal wall-clock theorem. NP-completeness now says “polynomial-time algorithm” instead of the ambiguous “fast algorithm”
- replaced the unsupported literal cent-sign tape marker on [[turing-machine]] with the conventional KaTeX-supported $\triangleright$ and cleaned the surrounding prose. Final verification: `wiki lint` has no findings across 140 pages, `svelte-check` reports zero errors and zero warnings, and the production site builds cleanly with no KaTeX warnings

## [2026-07-27] lint | Diagram cleanup after rendered review

- removed the redundant instruction-tuning pipeline embed and deleted its now-unused `pipeline.svg`; the adjacent prose already explains the progression from pretraining through instruction tuning and RLHF more precisely
- re-rendered `two-layer-induction.svg` and corrected the visible collisions: made both arcs shallower, separated their captions, shortened the layer-two description so it ends before the first token box, and moved the next-token label clear of the query box

## [2026-07-27] ingest | Practical LLM script chapters 1 through 4

- captured the user-supplied 68-page ETH Zurich course script as `src:d44d17cb61`, verified the copy against the supplied file by SHA-256, and added a full eight-chapter map to the books index of the raw repository. Chapters 1 through 4 are marked ingested, while chapters 5 through 8 remain explicitly unprocessed
- audited chapter 2 against the existing transfer-learning sequence instead of creating duplicate chapter pages. [[transfer-learning]] now presents prompting, frozen feature extraction, PEFT, and full finetuning as four distinct adaptation choices, then adds BART with a corruption-and-reconstruction example. [[bert]] gains a comparison map and full explanations of XLNet's permutation factorization and two-stream attention, ELECTRA's replaced-token detection, and ALBERT's parameter-count versus compute distinction
- audited chapter 3 across the PEFT pages. Corrected [[parameter-efficient-finetuning]] from an $L_1$ account of diff pruning to its differentiable $L_0$-style sparsity objective. Added MAD-X to [[adapter-tuning]], including language/task adapter composition, the invertible coupling transform and inverse, and a rendered `mad-x-composition.svg` that places both adapters inside every repeated Transformer layer
- verified chapter 4 against [[prompting]], which already covers the script's prompt construction, automated discrete and continuous prompts, zero-shot and few-shot inference, in-context learning, chain of thought, least-to-most, and program of thought in greater depth. Expanded self-consistency from a passing mention into its majority-vote equation, a three-path example, and its correlated-error limitation
- connected the new raw source to all nine concept pages that synthesize chapters 2 through 4, and refreshed the index descriptions without changing the established navigation order. Final verification found no findings across 140 pages, zero Svelte errors or warnings, valid SVG XML, a clean rendered diagram, and a successful production build with no KaTeX failures

## [2026-07-27] lint | Transfer and BERT presentation cleanup

- renamed the numbered “Four ways to transfer” heading to the general “Ways to transfer” and replaced its comparison table with four explanatory bullets
- removed the orientation table from BERT variants so the section moves directly through the model explanations, updated the transfer anchor, and removed every prose semicolon from the two revised pages

## [2026-07-27] docs | Explain BERT segment embeddings

- expanded the BERT input representation discussion with the purpose and limits of A/B token-type embeddings
- added a packed sentence-pair trace showing exactly which special and ordinary tokens receive each segment label
- explained why segment labels provide a more direct signal than a boundary token alone and how attention can exploit that signal
- derived how MLM and NSP gradients train the two segment vectors without a separate segment objective
- replaced the remaining ELECTRA trace table in the variants section with a compact prose example

## [2026-07-28] docs | Clarify BERT embeddings and joint pretraining

- separated A/B token-type embeddings from the contextual `[CLS]` output and explained that neither is an imported pretrained word embedding
- made the shared MLM plus NSP forward pass explicit, including pair construction, token corruption, the two heads, and the summed loss

## [2026-07-28] ingest | RoBERTa training recipe

- fetched `src:76a3872d24` and the complete LaTeX source tree from arXiv 1907.11692
- created the thin [[roberta-2019]] paper page and connected it to the canonical [[bert]] explanation
- expanded the brief RoBERTa variant section with exact corpus sizes, batch and update counts, full-length packing, NSP and input-format qualifications, byte-level BPE, and a precise explanation of dynamic masking
- extracted paper Tables 1, 2, and 4 as source-faithful PNG crops under `assets/roberta-2019/`
- added the paper to the index and navigation

## [2026-07-28] docs | Simplify the ALBERT explanation and visuals

- replaced parameter-count narration with the equations $VH$ versus $VE+EH$ for embedding factorization and $LP$ versus $P$ for cross-layer sharing
- removed the Table 5 crop and explained its repeated NSP and SOP labels as training-objective rows crossed with evaluation-task columns
- reduced all three ALBERT SVGs to the essential mappings, repeated blocks, and sentence-pair transformations
- removed the printed caption from the Table 1 crop so the Markdown caption carries the explanation
- shortened the ALBERT paper-page ablations to their experimental conclusions rather than listing score rows

## [2026-07-28] docs | Rework the RoBERTa explanation for clarity

- moved corpus growth, batch size, update count, and sequence length to the start of the BERT-page RoBERTa section
- removed the custom dataset table and low-level optimizer hyperparameters, replacing the batch discussion with an explicit batch-times-steps comparison
- rewrote dynamic masking and all four NSP/input-packing formats as concrete bullet comparisons while retaining the experimental confounds that the result tables do not show

## [2026-07-28] docs | Clarify BERT masking and RoBERTa pair formats

- expanded the 80/10/10 rule into its two-stage procedure: select 15% of positions, alter their visible inputs, and always predict the original token
- distinguished multi-sentence segment pairs from one-natural-sentence pairs and clarified that both use the same A/B token-type embeddings and NSP objective
- added a positive and negative pair trace showing exactly which natural sentences enter A and B in each format

## [2026-07-28] ingest | ALBERT parameter efficiency and sentence order prediction

- fetched `src:d631c30f3f` and the complete LaTeX source tree from arXiv 1909.11942
- created the thin [[albert-2019]] paper page and connected it to the canonical [[bert]] explanation
- expanded the ALBERT variant section with its controlled training context, factorized token embeddings, cross-layer sharing trade-offs, and the exact construction of SOP examples
- created original SVG explanations for embedding factorization, shared Transformer parameters, and NSP versus SOP
- extracted paper Tables 1 and 5 as source-faithful PNG crops under `assets/albert-2019/`
- recorded that the paper does not enumerate or size the additional data used by its final system
- added the paper to the index and navigation

## [2026-07-28] docs | Clarify ALBERT comparisons and Table 5

- rewrote the ALBERT training context as an explicit comparison with original BERT, including data, tokenization, batches, updates, sequence lengths, masking, and the sentence-pair objective
- aligned the factorized-embedding and cross-layer-sharing equations with the wiki's matrix notation
- restored the cropped Table 5 and explained its row and column axes and directional transfer cells

## [2026-07-28] docs | Refine ALBERT factorization and intrinsic tasks

- explained the factorized embedding as a low-rank matrix product and a sum of outer products, while distinguishing it from LoRA and post-training approximation
- replaced the Table 5 preamble with the exact MLM-only, MLM-plus-NSP, and MLM-plus-SOP row configurations and direct definitions of all three intrinsic columns
- added explicit positive and negative examples for both NSP and SOP to the comparison SVG

## [2026-07-28] docs | Remove out-of-scope BERT variants

- removed the XLNet, ELECTRA, and DistilBERT sections and all reader-facing references from the BERT, paper, index, and navigation pages
- removed the knowledge-distillation concept, its diagram, navigation entry, index entry, and remaining concept cross-link
- recropped RoBERTa Table 4 without the XLNet comparison rows and renamed the generic frozen-BERT classifier asset

## [2026-07-28] docs | Reorganize general ML and LLM concepts

- moved transfer learning and representation learning to the machine-learning root as cross-area concepts
- moved contextualized word embeddings into the embeddings track and BERT/GPT into the transformers track
- renamed the remaining transfer-learning track to tuning-and-prompting and aligned navigation, index grouping, image paths, and structural documentation

## [2026-07-28] ingest | T5 and general transfer learning

- captured the T5 paper PDF and complete LaTeX source tree under `src:ad07e47ced`
- added the canonical [[t5]] concept and thin [[t5-2019]] paper view, using converted source Figures 1, 2, and 4 for the text-to-text interface, span corruption, and architecture comparison
- rewrote [[transfer-learning]] as a general machine-learning concept centered on source-target risk, distribution shift, OOD data, adaptation, and negative transfer
- updated navigation, the index, and references from related Transformer and language-modeling pages

## [2026-07-28] docs | Complete T5 paper audit and explanation

- audited all 67 rendered pages, including the systematic experiments, final controls, appendices, preprocessing examples, and full result table
- moved the study motivation and conclusions to the beginning of [[t5]]
- explained sequence packing, span-corrupted C4 examples, task mixing, baseline versus final training, and prefix language models versus prefix tuning
- added the exact Small through 11B architecture configurations and documented T5's changes from the original Transformer

## [2026-07-28] docs | Add explanatory T5 paper tables

- added official crops of paper Tables 3, 9, and 15 for objective construction, controlled data repetition, and the one-trillion-token baseline control
- kept architecture and final benchmark score tables out where the existing figure or model-configuration table communicates the concept more directly

## [2026-07-28] docs | Clarify T5 notation, objectives, and source images

- aligned the T5 conditional NLL, tied unembedding, normalization, and attention-score notation with the language-modeling, LayerNorm, and positional-encoding pages
- distinguished task prefixes from prompting and prefix tuning, and distinguished T5 relative position bias from RoPE
- consolidated span-corrupted example construction and objective selection, adding caption-free source tables for objective family, corruption rate, and span length
- explained that sequence packing predates T5 and differs from sentence or document concatenation in BERT, RoBERTa, and GPT-style pipelines
- removed embedded paper captions from T5, RoBERTa, ALBERT, BERT feature-extraction, and CoVe table images and removed source figure numbers from reader-facing captions

## [2026-07-28] docs | Deepen T5 objectives, baseline, and adaptation study

- separated the shared autoregressive decoder NLL from the rules that construct pretraining input-target pairs
- defined prefix continuation, the paper's modified BERT-style reconstruction, deshuffling, the independent-token survey baseline, and final random-span corruption precisely
- specified the complete survey baseline and distinguished it from Baseline-1T and the final T5-Base recipe using caption-free source result tables
- expanded fine-tuning, task-mixture sampling, multi-task pretraining, leave-one-out transfer, and supervised-only pretraining with formulas and paper Tables 10 through 12

## [2026-07-28] docs | Visualize transfer strategies and distribution shift

- added the attributed Fraunhofer IKS reinforcement-learning OOD illustration
- added concise diagrams for covariate, label, and concept shift, support mismatch, and five transfer strategies
- integrated concrete examples into what transfers, adaptation methods, negative-transfer failure modes, and deployment evaluation

## [2026-07-28] ingest | Original supervised-learning garden notes

- captured the original decision-tree, linear-regression, and support-vector-machine garden notes under `raw/articles/`
- created [[bias-variance-tradeoff]], [[linear-regression]], [[decision-trees]], [[random-forests]], [[boosting]], and [[support-vector-machines]]
- preserved the original worked explanations and derivations while aligning prose, notation, callouts, and source figures with the vault contract
- added a supervised-learning track to the index and navigation

## [2026-07-28] revise | Audit garden-note fidelity and cross-topic links

- added a binding garden-ingestion policy to the style guide that preserves the author's message, teaching sequence, examples, derivations, and detail while allowing careful language and technical corrections
- audited the complete original linear-algebra and probability-statistics source set against its canonical pages, including deliberate page splits and previously documented corrections
- restored the omitted transformation of jointly distributed random variables and its two-coin worked example in [[joint-distributions]]
- added natural cross-topic links between supervised learning, probability and statistics, and linear algebra, including the missing links from [[bias-variance-tradeoff]] to estimators, expectation, variance, random variables, and independence
## [2026-07-29] ingest | Bayesian learning garden notes

- captured seven immutable garden sources under `raw/articles/`: active learning, Bayesian deep learning, Bayesian learning, Bayesian optimization, Gaussian processes, Bayesian nonparametrics, and variational inference; SHA256 hashes match the originals
- created the Bayesian learning area with [[bayesian-inference]], [[bayesian-linear-regression]], [[kernel-methods]], [[gaussian-processes]], [[sparse-gaussian-processes]], [[bayesian-logistic-regression]], [[laplace-approximation]], [[variational-inference]], [[predictive-uncertainty]], [[bayesian-neural-networks]], [[gibbs-sampling]], [[bayesian-nonparametrics]], [[active-learning]], [[bayesian-optimization]], and [[safe-bayesian-optimization]]
- created the probability concepts [[mutual-information]] and [[kullback-leibler-divergence]], and extended [[entropy]] with differential entropy, Gaussian entropy, coordinate dependence, and direct links from the Bayesian explanations
- preserved the posterior, predictive, evidence, recursive-learning, kernel, GP-conditioning, Cholesky, Laplace, ELBO, expected-improvement, submodularity, NIW, CRP, DP, BALD, calibration, and total-variance derivations instead of replacing them with summaries; the 17 new canonical pages contain 5,745 lines against 4,369 source lines
- filled the source's empty random-Fourier-feature and Nyström sections, added variational inducing points, query-setting distinctions, noisy Bayesian-optimization incumbents, safe seeds and reachable optima, DP stick breaking, posterior diagnostics, and calibration qualifications
- corrected material boundaries: MLE is not unbiased or efficient by definition, continuous uniform priors are not inherently non-informative, GP latent variance excludes observation noise, positive-semidefinite kernels are sufficient, SoR/DTC/FITC are distinct, reverse KL is not universally uncertainty-covering, heteroscedastic predictive variance is not automatically informative, no-regret controls average rather than every round, and safe-optimization set inclusions hold only on a uniform confidence event
- corrected the Gaussian-mixture likelihood pathology, the NIW scatter update, the DP random-measure definition, ReLU's negative-side derivative, approximate interpretations of dropout/SWAG/ensembles, and the conditions behind Laplace covariance, submodular information gain, GP-UCB, and SafeOpt-style guarantees
- updated the garden-note style policy to allow source-specific editorial latitude when the author explicitly grants it, while retaining the complete-source audit requirement; audited all 136 source headings and a 106-item key-explanation checklist with no missing topic
- reused 28 supplied source figures, updated the index and navigation, and verified with clean wiki lint, Svelte checks, and a production site build

## [2026-07-29] refactor | Information theory and pointwise mutual information

- moved [[entropy]], [[mutual-information]], and [[kullback-leibler-divergence]] from moments-dependence into a new probability-statistics information-theory track
- merged the complete PMI, shifted-SGNS, smoothed-noise, PPMI/SPPMI, SVD, and count-versus-predict treatment into [[mutual-information#pointwise-mutual-information]]
- corrected the SGNS stationary-point derivation: after clearing the positive sigmoid denominator, the equation is linear in $e^s$. The old negative "root" was a denominator artifact
- updated [[word2vec]], [[negative-sampling]], [[glove]], and the implicit-factorization paper links to exact sections; removed the redundant standalone PMI page
- updated the index, navigation, structural documentation, and style-guide example reference

## [2026-07-29] refactor | SGNS ownership and surprisal connection

- kept the definition, expectation identity, corpus estimate, and NLP context for PMI on [[mutual-information#pointwise-mutual-information]]
- moved the complete SGNS optimum proof, smoothed-noise correction, PPMI/SPPMI variants, SVD comparison, and count-versus-predict explanation intact to [[word2vec#sgns-as-shifted-pmi]]
- redirected [[negative-sampling]], [[glove]], and the relevant paper notes to the exact word2vec section
- connected probabilistic surprisal to [[kolmogorov-complexity#probabilistic-surprisal-and-algorithmic-complexity]], distinguishing model-relative code length from shortest-program complexity and adding the computable-model bound and universal coding theorem

## [2026-07-29] refactor | SGNS proof moved to negative sampling

- corrected the reader-flow ownership from the preceding refactor by moving [[negative-sampling#sgns-as-shifted-pmi]] intact out of [[word2vec]]
- kept word2vec as the architecture and training overview, with an exact link from its negative-sampling refinement to the proof
- placed the proof after the noise-distribution explanation and before the NCE and hierarchical-softmax comparison
- redirected [[mutual-information#pointwise-mutual-information]], [[glove]], and the relevant paper notes to the new exact section and updated provenance and index descriptions

## [2026-07-29] enrich | Information-theory formulas made explicit

- expanded [[kullback-leibler-divergence]] with direct finite asymmetry calculations, a triangle-inequality counterexample, directional support mismatch, term-level forward-versus-reverse formulas, a numerical two-mode comparison, swapped Gaussian formulas, and the full reverse-KL-to-ELBO identity
- corrected the nonnegativity proof to integrate $q$ over the support of $p$, where its mass is at most one, instead of silently assuming that $q$ has no mass outside that support
- expanded [[entropy]] with the zero-probability convention, worked surprisal values, a KL proof of the uniform maximum, explicit discrete entropy sums, a negative differential-entropy calculation, scaling behavior, cross-entropy excess, perplexity, and typical-set size
- expanded [[mutual-information]] with conditional-entropy sums, an explicit symmetry derivation, independent and copied-bit calculations, a zero-correlation nonlinear example, a corpus PMI calculation, the posterior-change identity, conditional chain rule, Gaussian signal-to-noise values, eigenvalue interpretation, and a proof and binary example of data processing
- added a style-guide rule requiring directional, support-sensitive, and weighting-sensitive formula consequences to be shown through their terms or a small numerical substitution, and updated the information-theory index descriptions

## [2026-07-29] ingest | Reinforcement-learning garden notes

- captured seven immutable garden sources under `raw/articles/`: the reinforcement-learning overview, fundamentals, Markov decision processes, planning, tabular reinforcement learning, deep reinforcement learning, and learning from preferences; SHA256 hashes match the originals
- created a 17-page reinforcement-learning area covering the agent-environment foundations, MDPs, value and Bellman equations, dynamic programming, exploration, tabular methods, deep value and policy methods, trust-region methods, deterministic policies, maximum entropy, learned models, and model-predictive control
- placed [[preference-learning]] under large-language-model tuning and prompting, preserving the Bradley–Terry, reward-model, KL-regularized RLHF, and DPO derivations while omitting the empty GRPO header from the reader-facing page
- audited all 52 source headings and a 52-item key-explanation checklist, preserving the sources' explanations, worked examples, derivations, teaching sequence, and 33 supplied figures rather than replacing them with summaries
- corrected material boundaries in AlphaGo history, stochastic reward notation, greedy policy improvement, GLIE and step-size conditions, Monte Carlo and TD claims, semi-gradient updates, policy-gradient and actor-critic equations, TRPO and PPO guarantees, DDPG targets, model-predictive control, and sample-level versus expected KL terms
- left undeveloped A3C, SAC, MPO, and GRPO details undeveloped rather than inventing missing source material, and linked preference optimization back to its reinforcement-learning and information-theory prerequisites

## [2026-07-29] ingest | InstructGPT and assistant post-training

- fetched the official 68-page PDF and complete LaTeX source tree for Ouyang et al. (2022) before authoring the note
- audited all six content TeX files, the complete bibliography, the rendered paper, model samples, evaluation prompts, tables, ablations, and limitations rather than relying on the abstract
- created the thin [[instructgpt-2022]] paper view and expanded [[instruction-tuning]] with its explicit SFT objective, user-prompt distribution, FLAN and T0 comparison, stage composition, and scale-result boundary
- expanded [[preference-learning]] with rankings of 4 to 9 outputs, the grouped Bradley-Terry loss, exact SFT, RM, and PPO prompt counts, the 6B reward model, the PPO-ptx objective, alignment-tax ablations, held-out-labeler result, and preference-population limitations while preserving the complete DPO derivation
- placed InstructGPT after GPT-3 and before ChatGPT and GPT-4 on [[gpt]], clarifying that the paper fine-tuned GPT-3 while ChatGPT was a sibling model fine-tuned from GPT-3.5 with the same broad method and different dialogue data
- retained the official source figures and converted ten plots to readable PNGs, using the three-stage training diagram, preference progression, behavior metadata, pretraining-mix recovery, and KL-coefficient ablation in the reader-facing pages
- recorded the empirical boundaries around truthfulness, conditional toxicity improvements, unchanged measured bias, harmful-instruction compliance, and alignment to a specific mostly English-speaking contractor population
- updated navigation and the index, then verified 184 pages with clean wiki lint, zero Svelte diagnostics, and a successful production build

## [2026-07-29] revise | Smooth GPT lineage

- removed the decoder-versus-encoder comparison from [[gpt]] because it interrupted the GPT model history and belongs with the architecture pages
- replaced the date-heavy GPT-3 to ChatGPT timeline with a continuous explanation of GPT-3, InstructGPT post-training, the GPT-3.5-based ChatGPT model, and the separate GPT-4 training run
- linked the ChatGPT launch description, GPT-4 launch explanation, and GPT-4 technical report directly at the claims they support
- clarified the public evidence boundary: OpenAI does not disclose whether GPT-3.5 reused GPT-3 weights, and although GPT-4 is described as a new pretraining run, OpenAI does not disclose whether it began from fresh or inherited weights
- verified the revision with clean wiki lint, zero Svelte diagnostics, and a successful production build

## [2026-07-29] ingest | Instruction tuning and RLHF course material

- archived the exact 51-slide ETH lecture deck as `src:4d795014c6`, then visually inspected every slide, including plots, formulas, handwritten annotations, and the sequence of builds
- read and visually audited all of Chapter 7, pages 49-53, in the already archived `src:d44d17cb61`
- expanded [[instruction-tuning]] with task-template diversity, the difference between held-out examples and held-out tasks, and the original FLAN scaling boundary
- expanded [[preference-learning]] with reward-guided best-of-N selection and the score-function identity connecting a fixed sequence reward to policy-gradient updates
- kept the existing InstructGPT and DPO explanations instead of duplicating the sources, and rejected the deck's incorrect 7B InstructGPT reward-model size, incorrect Bradley-Terry odds equation, and claim that reward and policy training are simultaneous
- reused no slide crop because the existing official InstructGPT figures are clearer and the remaining diagrams add no information beyond the canonical pages
- verified 184 pages with clean wiki lint, zero Svelte diagnostics, matching source hashes, and a successful production build

## [2026-07-30] revise | Generalize the PEFT introduction

- rewrote the opening of [[parameter-efficient-finetuning]] to define the family by how few parameters it updates, without naming the mechanisms that individual methods use
- added the hardware motivation: gradients and optimizer state scale with the trainable parameter count, so a model that fits for inference may not fit for full finetuning
- softened the catastrophic-forgetting and regularization claims, which stated one family's solution rather than the problem
- added the composition of top-layer and bias tuning, and the point that any hand-chosen subset is a method in that family
- replaced the two additive/reparameterization subsections and the family comparison table with one H2 that links [[adapter-tuning]], [[prefix-tuning]], and [[low-rank-adaptation]], since each is explained on its own page
- verified 184 pages with clean wiki lint and a successful production build

## [2026-07-30] ingest | BitFit, and grounding the PEFT results

- fetched `src:56a52ea59f` plus its LaTeX source, and flattened the six figures into `assets/bitfit-2021/` with hyphenated names
- created the thin [[bitfit-2021]] page: the bias-only method, the exposing-versus-learning reading of finetuning, the GLUE ladder from full finetuning down to a frozen encoder, and the random-subset control
- corrected [[parameter-efficient-finetuning]], which had reported BitFit as 0.04% of parameters; that figure is the reduced query and intermediate-MLP subset, while all bias terms are 0.09% of BERT-base and 0.08% of BERT-large
- embedded the paper's SQuAD figure, which shows BitFit leading full finetuning only in the small-data regime
- fetched `src:e160846671` to source the previously unattributed top-layer claim: a fourth of the final layers reaches 90% of full-finetuning quality, 6 of 24 layers for BERT-large and 7 for RoBERTa-large, with CoLA an outlier
- added the contrasting adapters-paper measurement, where tuning the top layer alone costs about 9M parameters for 77.8% on MNLI against 84.4% for full finetuning
- added a section on the task head, distinguishing frozen feature extraction from finetuning and answering whether an adapter is just a head placed elsewhere
- removed the "specification-based tuning" label, which is not in general use outside the lecture's citation of Ding et al.
- added [[bitfit-2021]] to the index and to navigation, then verified 185 pages with clean wiki lint and a successful production build

## [2026-07-30] ingest | Freezing layers during finetuning

- promoted the already-captured `src:e160846671` to a full ingest, reading the LaTeX source and all five result tables
- created the thin [[freezing-layers-2019]] page: the sweep over how many final layers stay trainable, the three operating points on BERT-base, the per-layer curves, and the SST-2 case where freezing 12 to 16 layers improves quality
- converted the paper's Figure 1 subplots from pdf to png with pdftocairo and reassembled them into `assets/freezing-layers-2019/`, the base-model row for the concept page and the full base-plus-large grid for the paper page
- replaced the bare "Lee et al. (2019)" attribution in [[parameter-efficient-finetuning]] with the wikilink, the eight-task BERT-base table, and the swept curves
- recorded CoLA as the excluded outlier behind the 90% threshold, which the earlier one-line claim had hidden
- reframed the top-layer trade-off as buying training memory rather than a small per-task footprint, contrasting 9M parameters for 77.8% on MNLI against 2M adapter parameters for 83.7%
- added [[freezing-layers-2019]] to the index and to navigation, then verified 186 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | Sourcing and precision pass on PEFT

- reproduced the source tables directly instead of paraphrasing them: [[parameter-efficient-finetuning]] now carries the Lee et al. operating points with their own "frozen up to" row labels, and [[bitfit-2021]] carries the paper's full BERT-base ablation including the two random-baseline rows
- replaced "layer" with "encoder block" wherever the count referred to a whole transformer block, since the ambiguity between a block, a sublayer, and a linear map inside one made the tables unreadable
- explained the direction of the frozen-layer plot axis, which counts frozen blocks and so runs from least to most trainable capacity, with full finetuning as the dashed zero line rather than a plotted point
- stated the axes of the BitFit SQuAD figure in the text, since the source figure leaves the horizontal axis unlabelled, and corrected the crossover from roughly 5k to roughly 7k examples
- wrote out one BERT-style encoder block in full, so every bias BitFit trains is visible, using the vault's own notation from [[transformer]], [[attention]], and [[layer-normalization]] rather than the paper's
- split specification-based subsets into the two perpendicular cuts, by depth and by component, so top-layer tuning is no longer presented as the only hand-chosen option
- added the layer-normalization-only baseline from the adapters paper as the counterexample that a component-wise slice can also fail
- removed the duplicated frozen-encoder GLUE numbers from the transfer-learning section, which the tables below already carry
- generalized the top-layer opening beyond transformers, and noted the task head sits outside the stack and is trained in every configuration
- verified 186 pages with clean wiki lint, no KaTeX errors in the built page, and a successful production build

## [2026-07-30] revise | Paper tables as cropped figures

- replaced the hand-transcribed markdown tables on [[parameter-efficient-finetuning]], [[bitfit-2021]] and [[freezing-layers-2019]] with crops of the source tables, following the convention already used by [[roberta-2019]] and [[albert-2019]]
- rendered the source pages at 300 dpi with pdftocairo, found each table's bounding box by scanning for dark rows and columns, and cropped with a uniform margin
- added `assets/bitfit-2021/table-3-bias-subsets.png`, `assets/freezing-layers-2019/table-3-bert-base.png`, and `assets/freezing-layers-2019/tables-4-5-all-models.png`
- the crops restore what the transcriptions had dropped: the per-run standard deviations and the MNLI-mismatched column in the BitFit ablation, and the RoBERTa rows in the freezing sweep
- used the restored RoBERTa rows on the paper page, where a fully frozen RoBERTa-base scores 0.0 on CoLA and 20.0 on STS-B against BERT's 29.4 and 78.1, so the stronger finetuned model has the less usable frozen representation
- rewrote the surrounding prose to read the figures rather than repeat them, keeping the "frozen up to" explanation that the earlier relabelling had carried
- verified 186 pages with clean wiki lint, both image paths resolving in the built HTML, and a successful production build after clearing a stale `.svelte-kit/output`

## [2026-07-30] ingest | Diff pruning

- fetched `src:e4c9f421b6` with its LaTeX source, renamed the three figures to the vault's hyphenated style, and cropped the main GLUE table from the PDF at 300 dpi
- created the thin [[diff-pruning-2020]] page: the diff-vector reparameterization, the stretch-and-clamp relaxation of the L0 penalty, the magnitude-pruning projection, fixed-mask finetuning, and the structured group variant
- corrected [[parameter-efficient-finetuning]], which described only the gates and the L0 objective and omitted the projection onto an exact sparsity budget and the fixed-mask retraining that follows it; skipping the latter costs 3.5 GLUE points
- corrected the memory caveat, which the page stated as a limit on the largest models: the paper reports that optimizing the gates and weights does need more memory than full finetuning and runs 1.5x to 2x slower per step, but that activations dominate at BERT scale, so the concern is prospective rather than measured
- rejected the lecture slide's claim that diff pruning regularizes with an L1 norm; the paper uses a relaxed L0 and explicitly notes L1 as the alternative it did not take
- recorded the ablation that carries the paper's argument, where the same budget with magnitude pruning but no learned mask loses five points
- noted the last-layer baseline at 3.8% of parameters scoring 68.2, which corroborates the top-layer section from a second source
- added [[diff-pruning-2020]] to the index and to navigation, then verified 187 pages with clean wiki lint, no KaTeX errors, all three image paths resolving, and a successful production build

## [2026-07-30] revise | Figure for the diff pruning section

- added the target-sparsity sweep from [[diff-pruning-2020]] to [[parameter-efficient-finetuning]], which was the only method section on the page carrying no figure or table while top-layer tuning and BitFit each had two
- the plot shows the non-adaptive ablation across four budgets rather than at the single 0.5% point, making the gap widen visibly from about one point at 1.0% sparsity to nearly eight at 0.1%
- read the gaps off the plot against the paper's own table 2 for the structured curve (82.5, 84.5, 84.8, 85.1) before stating them
- verified 187 pages with clean wiki lint, the image resolving on the built page, and a successful production build

## [2026-07-30] revise | Full-finetuning baseline for diff pruning

- gave the diff pruning sparsity figure a full-finetuning anchor on both [[parameter-efficient-finetuning]] and [[diff-pruning-2020]], which it lacked while every other figure and table on the concept page carries one, as a row, a curve, or the dashed zero line
- resolved a split mismatch the missing anchor had hidden: the surrounding prose quoted 80.6 from the GLUE test server while the figure plots the validation average, where full finetuning scores 85.0, so the numbers appeared to contradict each other
- labelled both splits explicitly and added the structured curve's validation scores (82.5, 84.5, 84.8, 85.1), which put the 1.0% budget slightly above full finetuning
- verified 187 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | Diff pruning table on the concept page

- embedded the diff pruning GLUE test table on [[parameter-efficient-finetuning]], which previously carried only the sparsity sweep and a prose "80.6 against 80.6" for the comparison against full finetuning
- each method section on the page now shows a source table plus a source plot, matching top-layer tuning and BitFit
- used the table's total-parameter column, where serving every GLUE task costs 1.05x one model against 9.00x for full finetuning, which the per-task percentage alone does not convey
- linked the table's last-layer row back to [[freezing-layers-2019]], since at a larger 3.8% budget it reaches only 68.2 and independently confirms the top-layer verdict
- verified 187 pages with clean wiki lint, all six figures resolving on the built page, and a successful production build
## [2026-07-29] ingest | CLIP garden note and paper

- archived the exact garden note and all six supplied diagrams, verifying SHA256 equality with the originals
- fetched the official 48-page CLIP paper, complete LaTeX source tree, bibliography, tables, and figure files before authoring the canonical pages
- created [[clip]] under a new computer-vision area and the thin [[clip-2021]] paper view
- preserved the note's full teaching arc through cross-modal alignment, dual encoders, the similarity matrix, symmetric contrastive loss, temperature, training, zero-shot classification, and retrieval
- corrected the self-supervision label, removed the unrelated autoencoder framing, distinguished ranking alternatives from semantic negatives, qualified the InfoNCE mutual-information bound, and fixed the numerical temperature example
- clarified that both original encoders were trained from scratch, why the causal text mask was retained, how the text encoder generates normalized classifier weights, and what zero-shot does and does not mean
- added the paper's dataset construction, scale, prompt ensembling, headline results, task-dependent failures, validation co-adaptation, overlap caveat, distribution-shift boundary, and bias risks
- visually audited every supplied diagram, retained all in the raw archive, and restored the original vector-space, contrastive-pretraining, similarity-matrix, zero-shot, and retrieval visuals to the concept page with contextual captions and official attribution
## [2026-07-30] ingest | Vision-language model course material

- archived the exact 23-slide multimodal-language-model lecture deck as `src:8c8befcc53` and verified the already archived course script against the supplied original by SHA256
- read and visually audited every lecture slide and all of Chapter 5, pages 33-40, including the handwritten annotations, task taxonomy, model diagrams, objective formulas, and blank terminal page
- created [[vision-language-models]] with the image-text, language-defined vision, and video-text task families, the visual and text encoder interfaces, and the dual-encoder, merged-attention, co-attention, and decoder choices
- made multimodal MLM, autoregressive captioning, ITM, ITC, and continuous or discrete MIM explicit, including a concrete ITM classifier and the distinction between binary post-fusion matching and batchwise pre-fusion contrastive ranking
- corrected the sources' boundaries around end-to-end training, prefix language modeling versus prefix tuning, ITC as a distinct rather than refined ITM objective, and MIM as a family of regression or classification losses rather than an expected probability to minimize
- retained exact crops of the source task taxonomy, general architecture, fusion architectures, and VisualBERT example, while omitting the outdated progress plot and unstable “latest models” label
- verified 187 pages with clean wiki lint, zero Svelte diagnostics, a warning-free production build, an HTTP 200 reader route, four HTTP 200 figure assets, and zero rendered KaTeX errors
## [2026-07-30] revise | Diff pruning section on the concept page

- rebuilt the diff pruning section of [[parameter-efficient-finetuning]] with subsections, since it was one dense block where top-layer tuning and BitFit each get a staged explanation
- led with the failure of the obvious recipe, finetune fully then magnitude-prune the delta, and named it as the paper's non-adaptive baseline, so the five-point gap motivates the gate rather than arriving as a result
- explained the gate as three separate moves, make it random for a differentiable expected count, reparameterize the noise so the task loss reaches the logits, stretch and clamp for exact zeros, instead of asserting the hard-concrete formula
- added a worked callout with the paper's l=-1.5, r=1.5, where the clamp bites at s<=1/2 and s>=5/6, the log(-l/r) term vanishes, the expected L0 collapses to a sum of sigmoids, and the alpha=5, w=0 initialization means training starts as ordinary finetuning with every gate open
- read lambda as a price per open gate and stated why joint training beats after-the-fact selection, that closing a gate reroutes work onto entries still free to adapt
- gave structured diff pruning its own subsection with the two-gate product and the 28.1% against 6.3% fully-zero-group figure that shows the grouping does something
- spelled out both table columns, that total params amortizes one shared model over nine GLUE columns so 9.00x is nine full copies and 1.05x is 1 + 9 x 0.5%
- flagged that the sweep figure's "diff vector sparsity" axis is the fraction of entries kept, so 0.5% means 99.5% zero
- fixed a broken clause in the top-layer freezing paragraph
- verified 190 pages with clean wiki lint
## [2026-07-30] revise | Norm definition and cost framing in diff pruning

- defined the L0 counter where it first appears on [[parameter-efficient-finetuning]] and linked [[inner-product]] for the Lp norms, noting L0 is a pseudo-norm because absolute scalability fails, since doubling a vector leaves its nonzero count untouched
- gathered the cost picture into one place next to the storage claim: inference is unchanged because the diff is summed in once at load time, so sparsity buys storage and not speed, while training pays both more memory and 1.5x to 2x slower steps
- condensed the two table-column bullets into a paragraph now that the amortization is explained earlier
- restored the reading of the sweep figure, which had lost its axis caveat and its non-adaptive comparison, leaving the "gain comes from learning the subset" claim without support
- corrected 0.5% per task from "a hundredth" to the exact tie it is, 80.6 against 80.6 on the test average
## [2026-07-30] revise | Rewrote the gate explanations in diff pruning

- rebuilt "Gating the update" on [[parameter-efficient-finetuning]] as three named moves, each fixing a problem the previous one leaves behind, rather than an undifferentiated list before the formula
- stated the real obstacle plainly, that gradient descent turns continuous dials while a gate is a switch, and that L1 is the wrong substitute because the goal is fewer nonzeros and not smaller ones
- separated the two gradients that the relaxation has to produce, the penalty's (fixed by storing a probability instead of a decision) and the task loss's (fixed by reparameterizing), since conflating them is what makes the hard-concrete formula look arbitrary
- linked [[variational-inference]], whose reparameterized-gradient section is the same trick applied to a latent variable
- rendered assets/parameter-efficient-finetuning/hard-concrete-gate.png from a one-time matplotlib run: left panel the stretch-and-clamp map showing where exact zeros come from, right panel two million sampled gates bucketed as shut, partly open, or fully open at three logits, which shows the partly-open case is always thin
- used a validated ordinal blue ramp for the three outcomes, since shut to open is ordered rather than categorical
- rewrote "Grouping the gates" around the decision the per-entry gates cannot express, that abandoning one matrix takes 1024^2 independent logits, so the reachable outcome is uniform thinning rather than abandoned regions
- read the group gate as a logical and, gave the two things it buys (a shortcut through the optimization and a regional prior the paper tests), and noted it is softer than classical group sparsity because each entry keeps its own gate
- verified 190 pages with clean wiki lint and a successful production build
## [2026-07-30] revise | Adapter tuning rebuilt on the paper's own figures

- converted the adapters paper's figure PDFs, which wiki fetch had left unconverted, into assets/adapters-2019/ with PyMuPDF, and cropped Tables 1 and 2 from page 5 of the PDF
- replaced the hand-drawn adapter-architecture.svg with the paper's Figure 2, recombined side by side from Adapter_insertion.pdf and Adapter_arch.pdf; deleted the superseded SVG
- replaced the hand-written three-row markdown summary table on [[adapter-tuning]] with the paper's own GLUE table, matching how [[parameter-efficient-finetuning]] and [[bert]] present results
- added Table 2 and read its variable-FT column, which beats full finetuning at 74.0 but needs 52.9% of the network per task and 9.9x total, so the real claim is compactness rather than accuracy
- added the parameter/performance figure with its three methods, which substantiates two claims the page previously only asserted: top-layer finetuning at a matched budget loses 6 points on MNLI-m (77.8 against 83.7), and layer-norm-only tuning sits far below every adapter setting
- added the ablation heatmaps under a new "Which adapters matter" heading, explaining how to read a span cell, the pale diagonal against the collapsed top-right corner, and the upper-layer asymmetry; linked it to [[freezing-layers-2019]], which reaches the same conclusion from the freezing side
- added the initialization-scale figure under "How near is near-identity", showing the requirement is one-sided: flat across five orders of magnitude, collapsing past 1e-2, where the paper's chosen value sits at the edge
- trimmed the two earlier paragraphs that had asserted the init-scale and layer-norm results, so each claim is now made once and evidenced once
- left assets/adapter-tuning/mad-x-composition.svg alone, since MAD-X is Pfeiffer et al. 2020 and no source for it is archived under raw/
- verified 190 pages with clean wiki lint, a successful production build, and all six figures present in site/build
## [2026-07-30] revise | Adapter tuning TODOs and results rewrite

- answered the "why a bottleneck" TODO on [[adapter-tuning]] with a new subsection, correcting the tempting information-bottleneck reading: the residual carries the full d-dimensional activation around the module, so nothing is discarded and m constrains the *correction* rather than the signal
- read that as capacity control on the update, paired with near-identity initialization as the other mechanism keeping the adapted model near the pretrained one, one bounding where training starts and the other how far it can go
- noted the low-dimensional-update premise is empirical rather than assumed, tested by the flat trade-off curve, and shared with [[low-rank-adaptation]]; added the paper's failed richer variants, so the plain bottleneck is a finding not a starting point
- deleted the "Why it stays compact and extensible" section per its TODO, since the phi/chi/psi formalism restated the intro at the cost of three symbols; folded its one non-redundant claim, that freedom from forgetting is a guarantee by construction, into the intro
- dropped the "What the results show" header per its TODO and retitled the run by its findings: "Matching full finetuning", "Which adapters matter", "How near is near-identity"
- defined the two unexplained baselines: the no-BERT AutoML row is a sanity control, an architecture search over conventional networks on frozen public embeddings, roughly 10k models per task; variable FT is top-n-layer finetuning with n swept per task, which on BERT-base contains full finetuning at n=12 and so can only match or beat it
- rewrote the results around claims rather than number recitation, leading each figure with what it settles: storage is the axis that separates these methods and accuracy is not, adaptation is distributed but concentrates upward on its own, the init requirement is one-sided
- corrected the closing example, which put a hundred tasks at 1.9x the base model; 1.9% per task over 100 tasks is 1 + 1.9 = 2.9x
- merged a duplicated paragraph and corrected the intro's claim that adapter tuning is unlike parameter-efficient finetuning, when it is a member of that family on the add-new-parameters side of its split
- verified 190 pages with clean wiki lint and a successful production build
## [2026-07-30] revise | Adapter tuning reading order and MAD-X removal

- fixed the build-up on [[adapter-tuning]], which referenced near-identity initialization inside "Why a bottleneck" before introducing it; the skip-connection paragraph is now its own "Starting from the identity" subsection ahead of that argument
- moved the BERT-large worked example up to sit directly under the 2md+d+m formula it instantiates, rather than stranded at the end of the page
- rewrote the "Matching full finetuning" opener, which had called adapters "a few thousand parameters" when they are millions
- recorded that the 17-task suite sweeps a different and smaller bottleneck range, {2,4,8,16,32,64} on BERT-base, against {8,64,256} on BERT-large for GLUE
- defined MNLI and CoLA where the analysis figures start using them, with their sizes (393k against 8.5k examples), since the two were chosen to bracket the data range and that is what makes the paired panels informative
- removed the MAD-X section and its hand-drawn SVG, replacing it with one sentence in the intro linking arxiv.org/abs/2005.00052, and noted in the LoRA section that merged updates give up exactly this composability
- softened the module's opening line, which said the bottleneck "forces information through", since the later argument shows the residual carries the full activation past it
- verified 190 pages with clean wiki lint and a successful production build
## [2026-07-30] revise | LoRA page rebuilt on the paper's own figures and tables

- converted the LoRA paper's five figure PDFs and cropped Tables 1, 2, 4, 5, 6 and 7 from the PDF into assets/lora-2021/, since wiki fetch had left them unconverted and the page had no source evidence at all
- replaced the hand-drawn lora-reparametrization.svg with the paper's Figure 1 and deleted the SVG
- replaced the editorial markdown comparison table with prose plus the paper's latency measurements, and read the adapter overhead correctly: it tracks serialization, not parameter count, so it is 2% at batch 32 x 512 and 30% at batch 1 x 128
- added the encoder table, where the matched-budget rows are the point: at 0.8M on RoBERTa-large LoRA averages 88.6 against the Houlsby adapter's 86.4, and the adapter needs 3.0M to come within 0.2
- added the GPT-3 table, noting LoRA beats a 175,255.8M full finetune on two of three tasks at 0.0027% of its trainable count
- added the scaling figure, whose real content is a failure mode a single operating point hides: both prefix curves turn over and get worse with more capacity, because they buy capacity by spending sequence length
- added the weight-type table at fixed 18M budget, where coverage beats resolution, and the rank table, where r=1 on Wq and Wv is inside noise of r=64 in a model with d_model 12,288
- added the subspace-similarity figure and the amplification table, working the latter through in order: delta-W is not random (0.32 against 0.02), not a repeat of W's top directions (0.32 against 21.67), and amplifies what it selects by 6.91/0.32 = 21.5
- reframed the low-rank result accordingly, that r is small not because a task needs little change but because it needs a few existing directions turned up loudly
- corrected the trainable count from 2dr to r(d+k), exact for non-square matrices, and moved the worked example up under it
- noted the parallel-branch structure as the structural difference from adapters, that B=0 gives near-identity initialization for free, and that the batching limitation is the flip side of merging
- verified 190 pages with clean wiki lint, a successful production build, and all nine figures present in site/build
## [2026-07-30] revise | LoRA initialization asymmetry and section merge

- dissolved the "Practical benefits" section on [[low-rank-adaptation]], which sat at the end after the mechanistic analysis and split one topic in two: memory, checkpoint size and throughput are deployment economics, the same category as the latency argument
- merged them into the former "No inference latency" section, retitled "What it costs to run", so everything following from the design sits together before the experimental sections, and the page now ends on the amplification analysis
- moved the batching limitation there too, next to the merge it qualifies
- expanded initialization into its own subsection with the argument for the asymmetry, since the page had asserted the scheme without saying why it is not arbitrary
- derived why both factors cannot start at zero: each factor's gradient routes through the other, dL/dB = G A^T and dL/dA = B^T G, so zeroing both leaves a saddle with identically vanishing gradients
- recorded that the choice is not cosmetic, citing arxiv.org/abs/2406.08447 (Hayou et al., NeurIPS 2024), which finds random A with B=0 beats the mirror scheme because it tolerates a larger learning rate without output instability
- gave the reader/writer intuition for the asymmetry, that A random leaves a geometry-preserving sketch of the input with only the write magnitude to learn, while the reverse pushes growing signal through fixed random output directions nothing has vetted
- verified 190 pages with clean wiki lint and a successful production build
## [2026-07-30] ingest | Soft-prompt family: prefix tuning, prompt tuning, P-tuning

- fetched three papers that the page had been relying on from memory: prefix-tuning-2021 (Li and Liang), prompt-tuning-2021 (Lester et al.) and p-tuning-2021 (Liu et al.), converting their figure PDFs into assets/<slug>/ and cropping the prefix-tuning table-to-text table
- replaced the hand-drawn prefix-tuning.svg with the paper's own overview and annotated-example figures and deleted the SVG
- rebuilt [[prefix-tuning]] around the axis that actually separates the three methods, where the learned vectors are injected: prefix tuning writes activations at every layer, prompt tuning writes embeddings at the input layer only, P-tuning writes at the input layer but interleaved through the template
- added the prefix-length figure, which shows quality is non-monotone in the budget, peaking near 200 for summarization and 10 for table-to-text, unusual among PEFT methods
- added the table-to-text table and read its WebNLG seen/unseen split, where finetuning drops from 64.2 to 27.7 while prefix tuning drops from 62.9 to 45.6, since a frozen backbone keeps its generality
- added the parameter-usage figure, which makes prefix tuning's train-versus-inference gap visible as two separate curves, the cost of the MLP reparameterization
- added the power-of-scale figure with the caveat the title implies, that prompt tuning is not competitive below about 10B parameters and only matches model tuning at T5-XXL
- added the mixed-task batching figure, the one capability no weight-based method has: prompts are input, so one frozen model serves a batch of mixed tasks, which merged LoRA cannot
- covered P-tuning's prompt encoder (LSTM or MLP, discarded after training, same stabilizing role as prefix tuning's reparameterization) and anchor tokens, and flagged that its strong SuperGLUE numbers come from jointly tuning the model rather than keeping it frozen
- linked the PEFT p_tuning reference and the Google Research soft-prompts overview, including its +3.2 point domain-shift result on QQP to MRPC
- verified 190 pages with clean wiki lint, a successful production build, and all figures present in site/build
## [2026-07-30] lint | Style-guide pass over the PEFT track

- semantic lint against [[style-guide]] across [[prefix-tuning]], [[low-rank-adaptation]], [[adapter-tuning]] and [[parameter-efficient-finetuning]], after the semicolon rule was found violated
- removed four prose semicolons, splitting the sentences or using a colon; one was inside a figure's alt text, which the rule also covers
- turned the three-way soft-prompt comparison into a bulleted list with trailing commas, the form the guide prescribes for enumerations rather than a run-on sentence
- dropped a roadmap sentence, "the rest of this page takes them in that order"
- audited every bold span and stripped roughly twenty that were emphasis rather than a defining mention, which the guide bans outright; what remains is terms at their definition plus bullet lead-in labels
- moved the soft-prompt domain-shift result up into the prompt-tuning section, where the +3.2 QQP-to-MRPC number is exposition next to the mixed-task figure, so the page no longer ends on a further-reading paragraph that read as a link-dump footer
- verified no em dashes, no vague "according to the paper" citations, and sentence-case headings throughout
- verified 190 pages with clean wiki lint and a successful production build
## [2026-07-30] lint | Semantic review of the four PEFT pages

- notation: [[low-rank-adaptation]] wrote the attention projections as W_q, W_k, W_v, W_o while [[attention]] and [[parameter-efficient-finetuning]] use W_Q, W_K, W_V, W_O; translated to the vault convention and noted that the embedded tables keep the paper's lowercase, following the precedent set for BitFit's bias names
- notation: [[adapter-tuning]] used sigma for the adapter's generic nonlinearity, which the style guide reserves for the sigmoid and which the gate derivation on [[parameter-efficient-finetuning]] uses that way; switched to f and defined it inline
- notation: defined z_i on [[prefix-tuning]], which appeared in the prefix equation without ever being introduced
- captions: rewrote six that stated the figure's conclusion, leaving the following prose to repeat it. Captions now say what is plotted and the prose draws the reading, on the frozen-layers plot, the diff pruning sparsity sweep, the adapter architecture, the prefix-length sweep, the mixed-task batching diagram and the P-tuning comparison
- duplication: the adapter architecture caption had restated both preceding paragraphs, the prefix annotated-example caption restated the paragraph after it, and the LoRA weight-type paragraph made the coverage-beats-resolution point twice in consecutive sentences
- flow: on [[adapter-tuning]] the sentence setting up the depth-based control was separated from its answer by the MNLI and CoLA definitions plus a figure, so "It does not" pointed two paragraphs back; merged the setup with the definitions and made the answer name its subject
- flow: split the adapter intro and the LoRA subspace paragraph, both of which had grown past the point where they read
- rewrote the LoRA amplification reading as one hypothesis ruled out per column, rather than "three readings" delivered two then one
- rewrote the prefix-tuning closing section as a comparison along the injection-depth axis instead of a recap of each method's section
- verified 190 pages with clean wiki lint, a successful production build, no semicolons or em dashes, and bold reserved for defining mentions

## [2026-07-30] revise | Answer the open questions on the soft-prompt page

- added "What is actually stored" to [[prefix-tuning]], since the page quoted 0.1% without saying what it counted: P_theta has one row per prefix position holding every layer's key-value pair stacked, so dim is 2Ld, nothing is shared between layers, and a ten-position prefix on GPT-2 medium is about 500k numbers against 345M
- recorded that the 0.1% is the stored vectors and not the MLP that generates them, and gave the MLP's own size, 512 x 49,152 or roughly 25M, some fifty times the prefix it produces
- connected that gap explicitly to the two prefix-tuning curves in the prompt-tuning parameter plot, which are the same train-versus-infer distinction seen from the other paper
- explained how a soft prompt is actually trained, which the page had never said: P_e is p rows of model width stacked onto the embedded input, the concatenation runs through the frozen model unchanged, and gradients reach P_e alone. Framed against prompt design, where the same p slots must be rows of the embedding table, so cutting them loose turns a combinatorial search into gradient descent
- rewrote the prompt encoder around the ablation that justifies it, where EMB without an encoder is unstable and trails LSTM and MLP on WiC and CB, rather than asserting that positions should depend on one another
- dropped the anchor-token bullet, which described the earlier arXiv version; the published paper removed it, and it was cited only second-hand by Lester et al.
- moved the discrete-prompt instability result into the intro, where a single word costing twenty points motivates the whole family rather than P-tuning alone
- renamed the "Results" heading, dropped the "Where the family sits" recap whose content each section already carried, and kept the shared sequence-length cost as the close
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | Ground the prompt-tuning and P-tuning sections

- traced the gradient explicitly on [[prefix-tuning]], which had asserted that direct optimization is unstable without saying what flows where: trained directly, P_theta is a leaf parameter whose rows are each updated alone, so tens of thousands of coordinates drift independently
- stated that freezing does not skip the backward pass, since gradients must cross every layer to reach the prefix at all and freezing only withholds the update, which is the same route P_e takes in prompt tuning
- explained the reparameterized case as P_theta ceasing to be a parameter and becoming an intermediate value, with the trainable leaves being P' and the MLP weights, and the coupling coming from the MLP being shared across prefix positions
- replaced the bare "+3.2 points" claim with the paper's SQuAD-to-MRQA domain-shift table, where the pattern carries the argument: the gain scales with the size of the shift, +12.5 F1 on TextbookQA, and turns slightly negative on DROP, which is Wikipedia like SQuAD itself
- added prompt ensembling, which reuses the mixed-task batching mechanism to run N prompts in one forward pass
- replaced the P-tuning encoder assertion with its ablation table, read honestly: the encoder is insurance, not a uniform gain, since EMB is nominally best on BoolQ and collapses to 67.3 F1 against MLP's 84.2 on CB
- framed the encoder as prefix tuning's reparameterization under another name, doing the same job by the same mechanism
- sharpened the frozen-versus-finetuned caveat into what each setting actually claims, and removed a semicolon
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-30] ingest | Full read of the three soft-prompt papers

- read the prefix tuning, prompt tuning and P-tuning bodies in full rather than the targeted extracts used before, which corrected two claims and reframed one section
- **corrected:** the prefix-length turnover is overfitting, evidenced by training loss falling while test scores drop, not the invented "positions the input cannot use". The paper also notes longer prefixes barely affect inference speed, since attention over them parallelizes, so the cost is context budget rather than compute; the closing section said otherwise
- **corrected:** mixed-task batching was attributed to prompt tuning alone. Prefix tuning claims it too, for the same reason, and frames it as personalization with one prefix per user, no cross-contamination, and users addable or removable by adding or removing a prefix
- **reframed:** P-tuning is not a replacement for a written prompt. It concatenates continuous vectors *with* a retained discrete prompt, and its goal is stability rather than raw quality. Added the LAMA table where four phrasings of one question span 19.8 to 51.1 alone and collapse to 57.8 to 58.1 with P-tuning, a 31-point spread becoming 0.3, which also explains why the vectors are interleaved rather than prepended
- added the embedding-only ablation, which is essentially prompt tuning measured inside the prefix tuning paper and clearly worse (69.7 to 62.2 BLEU on E2E), together with the expressiveness chain discrete < embedding-only < prefix, and the long-range-dependency argument for writing at every layer
- used that to reconcile the two papers: both agree dropping to the input layer costs accuracy, and prompt tuning's claim is that the cost reaches zero by 10^10 parameters
- added prefix initialization with its figure, where real-word activations beat random on both mean and variance in low-data settings and task-relevant words barely beat arbitrary ones, and linked it to prompt tuning's interpretability finding that trained soft prompts have tight semantic vocabulary neighbourhoods
- added the infix ablation to the P-tuning section, since prefix tuning already tested interleaved placement and found it slightly worse, with the reason that a prefix reshapes both input and output activations while an infix reaches only the output
- added prompt tuning's span-corruption caveat, that it needs an LM-adapted checkpoint and only two of five model sizes work without one
- noted that adapters extrapolate about as well as prefixes on WebNLG, so the credit belongs to freezing rather than to prefixes, and added the 2.9 BLEU low-data margin
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | Qualify the embedding-only against prompt tuning comparison

- sharpened the claim on [[prefix-tuning]] that embedding-only is "essentially" prompt tuning: it is the same construction, free vectors at the input with a frozen model above, not merely a relative
- but qualified how much the ablation can carry, since three confounds all favour the later paper: scale (GPT-2 medium 345M against T5-XXL 11B, the very axis prompt tuning claims decides it), task family (generation against classification), and learning rate
- the learning rate is the easiest to miss and the most methodological: prompt tuning trains at a constant 0.3 while prefix tuning's runs sit at 5e-5 to 8e-5, and its appendix lists no separate setting for the ablation, so the control was likely run at rates chosen for the method it was controlling for
- reframed the chain as an ordering that held in one regime rather than a settled verdict, and rewrote the reconciliation so the two papers disagree about position on the scale curve rather than about the mechanism
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | Remove unsourced analysis from the embedding-only comparison

- removed the learning-rate argument added in the previous entry, that prefix tuning's 5e-5 against prompt tuning's 0.3 meant the ablation was probably under-tuned. Neither paper says this. It was my own inference presented as grounded analysis, which does not belong in a synthesized page
- also dropped the framing of scale and task family as "three confounds all favouring the later paper", which was a constructed argument rather than a reported one
- replaced it with the difference list prompt tuning states itself: a prefix is an activation fixed across examples at every layer while an input-layer prompt is re-contextualized per example, prefix tuning depends on the reparameterization while prompt tuning reports needing none, and the two are studied on different models with the scale sweep being the later paper's point
- corrected "it is the same construction" to the accurate claim, that embedding-only puts the vectors in the same place. How the vectors are produced differs, since prefix tuning generates them through an MLP. Whether the ablation itself kept that machinery is not stated in the paper, so the page no longer implies either way
- standing lesson: when two papers disagree, cite how they characterize each other rather than constructing the reconciliation
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | CLIP notation, temperature and structure

- answered the standing question about the learned scale on [[clip]]: alpha = exp(a) = 1/tau made one number look like three. The trainable parameter is a single scalar, and tau is defined as the reciprocal rather than learned separately, so being a ratio costs nothing. Rewrote it as lambda for the log scale, beta for the scale, tau = 1/beta, and said outright that there is only one number
- put the clamp in the equation, beta = exp(min(lambda, log 100)), rather than describing it in prose, and gave the reason log-space optimization is used: exp cannot return a negative, so positivity is free
- linked the scale to [[sampling-adapters]] and [[logits]], since this is the decoding temperature knob written multiplicatively, and noted why CLIP cannot use T for temperature (T is the text variable)
- replaced h^I and h^T, whose superscript T collided with the transpose used two equations later, with subscripted modality markers
- merged the image-to-text and text-to-image loss sections, which had been the same derivation written twice
- rewrote the InfoNCE section around what it is: at tau = 1 the loss is plain multi-class cross-entropy, and everything else is what the construction buys. Added the density-ratio argument for the bound, the log N ceiling and what CLIP's batch of 32,768 puts it at, and kept the sampling caveats
- rewrote "why matching rather than captioning" around the shared commitment being discarded, that captioning and bag-of-words both demand the exact words while the mapping from image to text is one-to-many
- answered the dataset TODO: 500k queries built from Wikipedia words, high-PMI bigrams, article names and WordNet synsets, then searched for pairs whose text contains a query, capped at 20,000 per query so no proxy class dominates
- named the eight encoders, five ResNets and three ViTs, and noted ViT-L/14@336px is what the paper means by "CLIP"
- restructured: the objective rationale now precedes the objective, results precede retrieval, and retrieval is framed as the application that follows once the text side is not restricted to class names
- folded "what zero-shot means" into the zero-shot section's opening and cut two meta sentences about the diagrams
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-30] ingest | CLIP sections skipped on the first pass

- read the CLIP paper's representation-learning, robustness and bias sections, which the previous revision had never opened. That revision worked from targeted greps for the dataset, encoders and objective only, so three substantial results were missing from [[clip]]
- added the linear-probe result, which isolates the image encoder from prompts and candidate sets: against Noisy Student EfficientNet-L2, logistic regression on CLIP features wins on 21 of 27 datasets, by up to +23.6 on rendered-text SST2, and loses by at most 3.0, on ImageNet itself. Noted that small CLIP models do not dominate and that ViTs are about 3x more compute-efficient than the ResNets
- added the robustness-gap figure, where every ImageNet-trained model lies on one curve below the diagonal and existing robustness methods move along it rather than off it, while zero-shot CLIP sits on a higher curve and closes up to 75% of the gap. Added the two results that explain it: adapting to ImageNet buys 9.2 points and costs average robustness, and few-shot CLIP is less robust than zero-shot
- replaced the one-line bias bullet with a section. The accuracy probe and the denigration probe say different things: logistic regression on CLIP features beats both baselines on most FairFace tests and gender exceeds 95% for every race category, while adding non-human and crime-related labels sends 14% of Black faces to a non-human class against under 8% elsewhere, 16.5% of male images to crime-related against 9.8% female, and 18% of under-20s to crime-related
- kept the paper's own caveat that benchmark parity is a weak proxy for fairness and that higher subgroup accuracy is the kind of number used to justify deploying face classification
- carried the class-design finding, that adding a `child` label drastically reduced under-20 misclassification, since it turns the page's earlier point about the candidate set into a consequence: a softmax over supplied candidates must return one of them, so class design sits inside the model and any developer can set it
- answered the InfoNCE question by deriving the softmax as a posterior. With one positive among N candidates and a uniform prior, [[bayesian-inference|Bayes' rule]] gives a softmax over likelihood ratios, so the loss is cross-entropy against the true posterior and the scores behave like logistic-regression logits rather than distances
- added the arXiv and OpenAI overview links below the title
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-30] ingest | Remaining CLIP sections and the paper's own limitations

- read the sections still unopened after the previous pass: zero-shot analysis, representation learning, human comparison and the limitations section
- added the zero-shot against few-shot result, which is the paper's strangest: a linear probe on CLIP features given one example per class scores *below* zero-shot CLIP and needs about four to draw level. The cause is that the two share features but not weights, since zero-shot weights come from the text encoder and a one-shot probe re-estimates them from one image
- paired it with the human comparison, where people go from 53.7% to 75.7% on Oxford Pets given a single example per breed while CLIP's probe loses ground over the same interval, and noted CLIP scores 93.5% zero-shot on that task and finds the same categories hard that people do
- added the task-shift figure, where most models track the diagonal so their transfer score is predicted by their ImageNet score, while CLIP sits above it: being good at ImageNet and being generally useful are separable
- rewrote the boundaries list as the paper's own limitations, which are sharper than the page had them. Zero-shot is competitive with a weak baseline rather than the state of the art, and closing that gap is estimated at 1000x the compute
- carried the paper's framing of MNIST, that CLIP reaches only 88% where logistic regression on raw pixels wins and nearest-neighbour search found almost nothing resembling a handwritten digit in WIT, so breadth of training data circumvents brittle generalization rather than fixing it and the bet can be lost cheaply
- added that the authors expect many further tasks near chance level, and the data-efficiency figure of 12.8 billion images over 32 epochs, 405 years at one per second
- moved the arXiv and OpenAI links into the opening sentence, since the Paper header form is for type: paper pages rather than concept pages
- verified 190 pages with clean wiki lint and a successful production build

## [2026-07-31] ingest | ViLBERT, VisualBERT and Flamingo on the VLM page

- answered the grounding question on [[vision-language-models]]: the page set up three ways to connect vision and language but named an exemplar for only two of them. Co-attention had equations and no system. Fetched and read all three papers in full, then wrote a case study for each
- flagged that VL-BERT and ViLBERT are different papers on opposite sides of the page's own taxonomy. VL-BERT is single-stream and would have duplicated VisualBERT; [[vilbert-2019|ViLBERT]] is the two-stream co-attention paper and is the one the co-attention section was already describing
- rewrote the VisualBERT section from the paper rather than the slide. Its position embedding is used only when the task supplies word-region alignments, so in the default setting the regions carry no coordinates at all, which the previous version did not say. Its sentence-image objective puts *two* captions in one segment and asks whether the second also belongs, rather than swapping in a mismatched image
- added the NLVR2 ablation, which separates two claims that normally travel together: pretraining helps, and it has to be on paired data. Text-only COCO pretraining recovers one point of the four. Early fusion is the largest single drop at 5.3
- added the entity-grounding figure, where attention heads align entity words to the right region at up to 0.51 against a 0.17 baseline, with accuracy rising through the layers, none of it supervised
- wrote ViLBERT around the Co-TRM key-value swap, and tied its masked-region target back to the page's MIM section: it predicts a distribution over the detector's classes under KL rather than regressing the feature, because language cannot determine exact features and because a squared-error loss will not balance against a cross-entropy one
- used ViLBERT's retrieval result to make the caching argument concrete. The single-stream baseline could not be evaluated on retrieval at all, while ViLBERT caches the linguistic stream up to the first Co-TRM
- wrote Flamingo as the third mechanism rather than a fourth model: frozen encoder, frozen LM, and a trained connector. Covered the Perceiver Resampler's fixed 64 tokens, the zero-initialized tanh gate that makes each inserted block an exact identity at initialization, and the per-image causal mask that lets five training images generalize to 32 shots
- carried Flamingo's ablation table because it settles the end-to-end question the last section had left open: fine-tuning the language model is worse than freezing it, by 8.0, so more end-to-end is not automatically better
- corrected the region-geometry claim. The page presented UNITER's 7-number vector as though canonical; ViLBERT uses 5 and VisualBERT uses none, so the vector is a design choice
- created thin paper pages [[visualbert-2019]], [[vilbert-2019]] and [[flamingo-2022]], converted 12 figures from the LaTeX sources with PyMuPDF, and dropped the slide screenshot the VisualBERT diagram had been using
- verified clean wiki lint and a successful production build

## [2026-07-31] ingest | Instruction dataset construction, FLAN and the Flan scaling paper

- the dataset-construction half of the lecture deck (slides 9 to 14) had been compressed into one paragraph on [[instruction-tuning]] during the 2026-07-29 ingest. The InstructGPT paper and the deck were both read in full then, but the deck attributes those slides to "Instruct GPT (Chung et al. 2022)", which is two papers conflated, so the template material had no real source in the vault and was never developed
- fetched both actual sources: `src:d4d6cd0321`, `src:7126b83c55` (Wei et al., 2109.01652) and `src:1de07eb8ba`, `src:771f758c1b` (Chung et al., 2210.11416, requested by the user), and rasterized eleven figures from their LaTeX trees with pymupdf, since poppler is not installed on this machine
- created the thin [[flan-2021]] page: 62 datasets in twelve clusters, ten hand-written templates each with up to three inverted, the `OPTIONS` suffix, held-out clusters, and the three ablations
- created the thin [[flan-scaling-2022]] page: 1,836 tasks from four mixtures, the four data formats, diminishing returns past 282 tasks, the chain-of-thought ablation, and the 79% human preference over PaLM
- rewrote the middle of [[instruction-tuning]] around the missing material: instruction tuning as multi-task finetuning with the paradigm figure, templates over existing datasets with the NLI template figure and a worked summarization example including the inverted templates, and the gap between narrow NLP tasks and fluid user needs
- added the ablation that makes the section worth having: instructions are load-bearing (no-template and dataset-name runs both collapse), but going from 1 to 4 to 10 templates per dataset was nearly negligible once a cluster had four datasets. Task diversity did the work, phrasing diversity was insurance
- corrected the FLAN scaling boundary rather than deleting it. It still reads as one configuration's result, and Chung et al. now supplies the counter-evidence: gains at every size, the largest absolute one at 8B, and every Flan-T5 from 80M to 11B improving
- added what the demonstrations cost: 40 contractors via Upwork and Scale AI, the screening test, the 19-respondent demographic survey, and the separate Sama Nairobi arrangement reported by TIME, marked explicitly as a toxicity-classifier pipeline rather than the SFT demonstrations, because the lecture annotation conflates them
- stated which of the three InstructGPT datasets is instruction tuning, since the deck's "human-written demonstrations" slide does not say, and carried the paper's Figure 8 generalization examples (a French instruction answered in French, code explained rather than turned into exam options)
- verified 195 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | Address the CLIP page TODOs

- explained in the intro what a classifier weight vector is and why a text embedding can serve as one, since the claim had been asserted without the mechanism: a linear classifier holds one weight vector per class and scores by dot product, and CLIP's encoders write into the same space, so a description is already the right shape
- joined the "not a captioner" sentence to that with a however, and said why the expectation arises, that both encoders read text and training runs on captions
- answered the image-encoder questions: attention pooling runs one multi-head QKV layer over the final spatial positions where the average-pooled vector is the query, so the image's own summary decides which positions matter, and the ViT layer norm is applied to the combined patch and position embeddings before the first block rather than inside the stack
- reordered the objective section so the loss is derived before anything comments on it. The scaling now enters where it is needed, at the point a row must become a distribution, and the remark about off-diagonals not needing to be negative comes after the loss exists
- corrected the efficiency framing, which had implied compute or latency. The plot is zero-shot ImageNet accuracy against training images processed, so it measures how fast each objective learns, and the measurement procedure is now stated
- moved the 20,000 cap into the sentence that introduces the query search rather than referring back to it, and gave the batch size, 32,768, where batches are discussed
- removed the limitations and bias sections per the TODOs, keeping the MNIST result as a qualifier inside the robustness section where it bounds that claim, and pointing at the paper's bias analysis from the dataset section
- dropped the hypernetwork framing and the word prototype, merged the zero-shot definition into the section opening, and merged prompting into it as the choice hidden by "write each class as a prompt"
- explained the linear-probe construction rather than assuming it, that the text encoder is discarded and logistic regression is fitted on frozen image features, and removed the duplicated sentence about language-described tasks
- replaced "two details qualify the result" with what the figure does and does not show, and clarified that few-shot here means extra labeled training examples rather than in-context examples
- defined what a natural distribution shift is and dropped the "most striking" framing
- restored the fact that both encoders train from scratch, which the rewrite had dropped
- verified 195 pages with clean wiki lint and a successful production build

## [2026-07-30] revise | Shorten the CLIP image-encoder section

- corrected a misread of an earlier TODO: the note preferring the short model list was asking for the image-encoder section to be cut down to that form, not a compliment to leave alone, and the previous pass expanded the section instead
- moved the RN50, RN101, RN50x4/x16/x64 and ViT-B/32, ViT-B/16, ViT-L/14 list up into the image-encoder section where it belongs, and removed it from the training section
- cut the architecture prose to one sentence covering both modifications, keeping the two answers the TODOs asked for, that attention pooling uses the average-pooled vector as its query and that the ViT layer norm applies to the patch and position embeddings before the first block
- dropped the ResNet-D stem and blur pooling details, which nothing else on the page depends on
- referred to the largest models by name in the training section rather than as "the largest ResNet" and "the largest ViT"
- verified 195 pages with clean wiki lint and a successful production build

## [2026-07-31] revise | VLM page TODOs and a methodology-first rewrite of the case studies

- addressed the 16 TODOs left on [[vision-language-models]]. Turned the task table and the merged-attention interaction bullets into prose, since neither was a real table: one was six rows of one-sentence descriptions and the other was four labels
- reordered so the page follows its own overview. The four parts are now introduced with what each is *responsible for*, then encoders, then fusion, then the decoder. Previously fusion came after the decoder and arrived with no setup, three sections after the overview that named it
- gave the notation units. A row of H^I is a detected region, a grid cell or a patch, so M is a few dozen or a few hundred; a row of H^T is the contextual subword embedding BERT emits. Said outright that these are sequences of embeddings, not images or attention maps
- said plainly that object-region features are ordinary object detection used as a tokenizer, naming R-CNN and Faster R-CNN, and why location has to be supplied explicitly: regions have no natural order, so without it a Transformer sees a set
- folded the orphaned end-to-end paragraph into the visual encoders, where it earns its place. The three encoder families differ precisely in whether gradients reach the pixels, which is one reason patches displaced detectors
- expanded the decoder section to say what "no decoder" looks like: a sigmoid for a match score, a linear layer over the 3,129 most frequent answers for VQA-as-classification, and nothing at all for retrieval. Then named the two ways a decoder gets its conditioning, which are co-attention and merged attention again
- drew a new SVG for merged attention showing the score matrix split into four quadrants, since the four interaction types are literally blocks of one matrix and the bullet list was hiding that
- motivated the objectives section around what each family withholds, and made the point it was missing: architecture permits cross-modal flow but does not force it, so the objective is what makes the visual channel load-bearing
- framed multimodal MLM as BERT's objective with one term added to the conditioning, which is also why it was adopted so fast: any BERT-initialized stack can run it on day one
- answered the ITM TODO with its two real limits, that the data contains only positives so negatives must be manufactured and random ones are trivial, and that a fused score needs one forward pass per candidate. That sets up ITC as the fix rather than as an unrelated objective
- resolved the ITC naming split. It is CLIP's objective, so the page now says so and links; changed alpha to beta to match [[clip]]; noted L_ITC and L_CLIP are one expression. Added the ITC/ITM names to the CLIP page and introduced "dual encoder" in its opening, so the two pages agree. Kept the InfoNCE subsection there, since the mutual-information derivation needs that name
- rewrote MIM's opening as MLM with the modalities swapped, then said why the symmetry breaks: a masked word has one correct token, a masked region has a real-valued vector and no vocabulary. Everything that follows is models choosing what a visual target is. Named who does what and that ViLT and METER found MIM unhelpful
- reworked the three case studies on the standing request to cut tables and de-emphasize results. Dropped all three results tables and the Flamingo benchmark figure, converted the surviving numbers to prose, and kept only ablations that say something about the mechanism
- added the connective tissue that was missing: the three now read as one line of development, each reacting to what the previous gave up. VisualBERT's grounding analysis is framed as a test of its own premise rather than as a result, ViLBERT's caching is framed against the single-stream baseline it could not run, and Flamingo's freezing result is framed against both predecessors training the whole stack from a BERT initialization
- verified clean wiki lint and a successful production build

## [2026-07-31] revise | VLM page duplications, flow and notation

- did the continuous top-to-bottom read I had skipped, having previously edited [[vision-language-models]] section by section. Five real problems, four of them introduced by the previous pass
- the conditional language model was written twice with different notation: p_LN/p_SM in the decoder section and L_caption in the objectives section, the same factorization with two names, and neither LN nor SM was ever defined. The decoder section now states the factorization once with plain p, and L_caption is defined as its expected negative log rather than re-displayed
- ViLBERT's five-number spatial vector appeared verbatim in both the visual-encoder section and its own case study, as did VisualBERT's lack of geometry. The encoder section keeps the comparison, since naming three models is what makes the point that b_m is a design choice; the case studies now refer back instead of restating
- rebalanced the visual-encoder bullets, which had grown to four paragraphs for object regions against one line each for grids and patches. Grid and patch entries now answer the same question the section opens with, what each is willing to assume a unit is, and the section closes on the arc: the three arrived in that order and assume progressively less
- the text-encoder section was a stub that did not deliver on what the overview promised. It now says why the text side has less to decide, and that whether a standalone text stack exists at all is settled by the fusion choice rather than by the text
- made the modality notation match [[clip]] on request: H^I and H^T became H_I and H_T with upright subscripts, along with h_{I,m}, h_{T,n}, d_I, d_T, W_I, W_T and M_I. The superscript T had been colliding with the transpose, which is the same problem already fixed on the CLIP page
- rewrote ViLBERT's Co-TRM in those markers, which also removes a worse collision: the paper writes the streams V and W, so V_W meant "values from the word stream" while V alone meant the visual stream. Now Q_I/K_T/V_T against Q_T/K_I/V_I, with a note that the figure uses the paper's letters
- dropped VisualBERT's third naming scheme for the same objects, f_o/f_s/f_p, in favour of the page's a_m plus a segment and position embedding, so its visual embedding reads as the general construction minus b_m
- verified clean wiki lint and a successful production build

## [2026-07-31] revise | revert unrequested case-study cuts

- restored the merged-attention model list ("VisualBERT, VL-BERT, UNITER, OSCAR, ViLT, GIT ...") to deleted. I had removed it, the user deleted it, and then a later edit of mine put it back. The edit failed on a stale old_string, I re-read the file, saw the sentence was gone, and reinstated it anyway in the replacement text
- reverted the case-study cuts made in the flow pass. The user had said they would review the three case studies themselves and mentioned in passing that they disliked the tables and the results emphasis; that was notice of what they would look for, not an instruction to act. Restored the VisualBERT NLVR2 ablation table and its analysis, the "Heads that ground without supervision" heading and its numbers, the ViLBERT architecture comparison table, the zero-shot retrieval and depth-ablation paragraphs, the Flamingo ablation table, the scaling figure and the benchmark paragraph, and the two gating numbers
- kept only the case-study edits that came from the user's own questions: the ViLBERT and VisualBERT geometry deduplications (asked to find duplications) and the notation changes including the Co-TRM rewrite in I/T markers (asked to match the CLIP page)
- one addition left in place and flagged for the user rather than removed silently: the paragraph opening the VisualBERT section that frames the three systems as successive reactions
- verified clean wiki lint and a successful production build

## [2026-08-01] ingest | Lilian Weng's generalized VLM post

- saved src:aee07abc03 and took only the conceptual points from it, per the user's constraint that no further paper case studies go on [[vision-language-models]]
- swapped the merged-attention figure. The user had asked for the image from that post rather than a custom SVG; it turns out to be the VisualBERT paper's Figure 1, which the case study already used, so the higher-quality render from the LaTeX source now sits in the merged-attention section and the case study refers back to it instead of repeating it. The hand-drawn four-quadrant SVG is left in assets/ unembedded rather than deleted
- added the section the page did not have: connecting vision and language with *no* training. Score-guided decoding keeps the LM's distribution and adds a CLIP term to the selection rule, so the image reweights candidates the LM was already considering; language-as-interface converts the image to captions or tags and prompts a text-only LM, so models exchange natural language rather than vectors. Both trail trained VLMs because a caption is a narrow channel, and both cost nothing
- named the prefix-versus-insertion fork in the decoder section. Once you decide not to retrain the language model, either the projected visual vectors become a learned visual prefix, which is [[prefix-tuning]] with the prefix computed from an image, or cross-attention layers go inside the frozen stack, which is Flamingo. The page had the second without ever naming the first
- added the blind baseline to the objectives motivation, which is the empirical form of the claim that section already made. Blacking the image out entirely still answers visual questions at a respectable rate, because a language model knows bananas are yellow and that "how many" is usually "two", so a VLM has to beat that baseline rather than merely score well
- introduced the standard benchmarks and corpora in the tasks section: VQAv2, OK-VQA, TextVQA, NLVR2, VCR, Flickr30k, RefCOCO+, and COCO, Conceptual Captions and ALIGN on the training side. The case studies had been citing these without the page ever saying what they are
- verified clean wiki lint and a successful production build

## [2026-07-31] revise | RLHF section: the policy framing, Bradley-Terry, and the ablation axes

- answered the standing question about why a language model "is" a policy. It is not an analogy: a policy is a conditional distribution over actions given a state and a language model is a conditional distribution over tokens given the context, so the identification is a relabeling. Added the mapping table plus the three properties that make it exact, that the context is a sufficient state by construction rather than by assumption, that the environment is deterministic and known so all randomness is the policy's own sampling, and that generation is a trajectory whose probability factorizes. Closed on what the framing buys, which is a way to optimize a non-differentiable score of a sampled object
- rewrote Bradley-Terry from the ratio it actually is, answering the user's TODO. Strengths $s>0$ with $\mathbb{P}=s_w/(s_w+s_l)$, then $s=\exp(r)$ to allow a real-valued reward, then dividing through by $\exp r_w$ to recover the sigmoid. Added the log-odds identity, that a reward difference is a log odds ratio, and used it to explain why only differences matter and why InstructGPT normalizes the reward bias to zero on demonstrations
- answered the second TODO, where the log comes from. Each comparison is a Bernoulli observation, the dataset likelihood is a product, and the log turns underflow and the product rule into a sum while preserving the maximizer. Negating and dividing by N gives the expectation form already on the page
- expanded the policy-gradient step into the quick-reminder derivation from the lecture: the objective, gradient ascent, why the parameters being inside the sampling distribution blocks it, the score-function identity, and the Monte Carlo update rule read as weighted maximum likelihood where the reward is the coefficient on "make this sample more likely". Noted that the reward is never differentiated, so it can be a unit test or a human
- answered where the ptx suffix comes from: the paper names the models PPO-ptx without expanding the abbreviation, and it is shorthand for the pretraining mix, so PPO and PPO-ptx are one objective at gamma = 0 and gamma > 0
- rewrote the two ablation captions, which described the conclusion without saying what the axes were. Both are 1.3B sweeps with two panels, F1 against the coefficient on a log axis with dashed GPT-3 baselines, and validation reward over the same sweep. Explained the dashed lines as the tax being paid, the gamma >= 20 recovery point and the chosen 27.8, and the reward drop as the price. For the KL sweep, that beta = 2.0 at 100x the default still leaves both datasets short while reward has already collapsed, because the KL term constrains the response distribution and not the abilities no prompt exercises
- resolved the two "is this needed?" TODOs by cutting duplication I had introduced. The InstructGPT data-flow table repeated the paper page, so the one conceptual point survives as three sentences in the reward-model section: ranking is cheaper per prompt than demonstrating, and the dataset sizes show it
- replaced "Whose preferences?" and "What improved and what did not" with one section on what the reward model represents. The hiring description now lives on [[instruction-tuning]] and the results list on [[instructgpt-2022]], so this keeps only what teaches preference learning: the weak held-out-labeler test, why a single scalar cannot represent disagreement under Bradley-Terry, and why judging visible outputs rewards what looks good
- added the DPO framing from the lecture as three moves, closed-form optimum, invert for the reward, substitute into Bradley-Terry so the normalizer cancels
- verified 195 pages with clean wiki lint and a successful production build

## [2026-08-01] ingest | Retrieval-augmented language models lecture and script chapter 6

- captured `src:c5fead394e` and reused the byte-identical script already stored at `src:d44d17cb61`
- read all 46 lecture slides visually, including the handwritten annotations, and read script chapter 6 on PDF pages 41 to 48
- created [[sparse-retrieval]] and [[dense-retrieval]] with TF-IDF, BM25, inverted indexing, DPR, contrastive negatives, vector search, index staleness, recall at k, and MRR
- created "retrieval-augmented-generation" around the lecture's early, intermediate, and late fusion taxonomy, with the latent-document objective, a three-stage failure decomposition, and stage-preserving evaluation
- created "realm", "retro", and "knn-language-models" with the models' training signals and retrieval interfaces derived in the shared vault notation
- extracted four source figures without redrawing them, added two explanatory SVG diagrams, and listed the new retrieval track in navigation and the index
- verified 201 pages with clean wiki lint and a successful production build

## [2026-08-01] ingest | Personal TF-IDF garden note

- captured the unmodified source as `src:fe139cb491` and preserved its three original TF, IDF, and combined-score figures under `assets/sparse-retrieval/`
- rebuilt [[sparse-retrieval]] around the authored sequence: why term importance matters, four TF variants, the "offside rule" examples, the four-document calculation, inverted indexing, and BM25
- corrected three technical boundaries in place: augmented TF is 1 for a maximum-frequency term rather than 0.75, denominator-only IDF smoothing can make ubiquitous terms negative, and BM25 does not make a term occurring in every document discriminative
- clarified that the final TF-IDF table is an elementwise broadcast product rather than an ordinary matrix multiplication
- verified 201 pages with clean wiki lint and a successful production build

## [2026-08-01] expand | BM25 from TF-IDF

- expanded [[sparse-retrieval]] with a constraint-led derivation of BM25 from the additive TF-IDF score, separating term-frequency saturation from the document-length pivot
- derived the monotonicity, concavity, limiting cases, and half-saturation interpretation of the local term weight, with a numerical example showing what $k_1$ and $b$ change
- added the probabilistic Robertson-Spärck Jones IDF, its negative-weight boundary, the common nonnegative variant, and the omitted query-frequency factor
- compared TF-IDF and BM25 directly and explained BM25's popularity through robust defaults, exact lexical evidence, inverted-index efficiency, update cost, and score interpretability
- verified 201 pages with clean wiki lint and a successful production build

## [2026-08-01] revise | Sparse retrieval TODOs and full-page flow

- addressed all 20 review TODOs on [[sparse-retrieval]] and then completed two further continuous reads of the full page
- defined the vocabulary coordinates, one-vector-per-document representation, document-term matrix, query support, and exact source of sparsity before introducing TF-IDF
- moved the lexical limitation into the introduction and preserved the original TF-IDF teaching sequence, offside examples, four-document calculation, and three authored figures
- made augmented TF explicitly piecewise so absent terms remain at zero, then explained its interpolation between maximum-normalized counts and binary presence
- rebuilt the inverted-index section from the forward mapping to posting lists, the accumulator equation, a two-list query example, its relation to caching, and its query-time work
- rewrote BM25 around named TF and IDF factors, deriving monotonicity, boundedness, concavity, saturation, the lowercase document-length pivot, and the count required to reach a fixed TF value
- expanded the binary independence model, relevance odds ratio, half-count smoothing, Robertson-Spärck Jones IDF, and the precise connection between its corpus-level role and the TF factor
- removed the standalone comparison and popularity summaries, integrating their useful points into the motivation, derivation, indexing discussion, and final scoring rule
- verified 201 pages with clean wiki lint and a successful production build

## [2026-08-01] restructure | Root-level information retrieval

- moved [[sparse-retrieval]] and [[dense-retrieval]] from the large-language-models retrieval subtree into the root machine-learning information-retrieval section
- removed the "retrieval-augmented-generation", "realm", "retro", and "knn-language-models" concept pages from the vault while preserving their raw sources and extracted assets
- updated navigation, the index, relative image paths, and the retained pages so no live page links to the removed concepts
- introduced bag of words as the raw-count sparse representation before TF-IDF, including its loss of word order and its length and common-term failure modes
- visually reread lecture slides 25 to 27 and added the exact cosine expansion, the short-query ranking approximation, and the efficient inverted-list interpretation
- added the lecture BM25 form in the page's notation and related it to the scaled, smoothed standard form, including why the omitted $k_1+1$ changes score scale but not ranking
- verified 197 pages with clean wiki lint and a successful production build

## [2026-08-01] revise | Sparse retrieval follow-up feedback

- removed source-facing labels from [[sparse-retrieval]] so the page presents one synthesized account rather than narrating where individual equations appeared
- ended the bag-of-words section at its two raw-count limitations and moved the TF-IDF introduction into the term-frequency section where those limitations begin to be addressed
- defined $\ell_{\mathbf{d}}$ once as the total number of term occurrences and reused it for relative TF, posting lists, document normalization, and average document length
- made terminology consistently use terms and separated the TF-IDF vector norm from the document length explicitly
- reframed the additional BM25 equation as an unscaled variant within a family that differs by numerator scaling, IDF smoothing, and query-frequency treatment
- verified 197 pages with clean wiki lint and a successful production build

## [2026-08-01] revise | Dense retrieval buildup

- rebuilt [[dense-retrieval]] from mean-pooled pretrained word embeddings through contextual encoders to retrieval-trained bi-encoders
- linked the progression to [[word-embeddings]], [[word2vec]], [[contextualized-word-embeddings]], and [[bert]], while keeping one query-document notation throughout
- retained document precomputation only as the serving consequence of independent encoding, including the need to refresh stored vectors when the document encoder changes
- preserved ANN as a corpus-scale teaser and removed the retrieval-metrics and dense-sparse complementarity sections
- verified 197 pages with clean wiki lint and a successful production build

## [2026-08-01] revise | Bi-encoders, cross-encoders, and DPR

- reorganized [[dense-retrieval]] into a general bi-encoder section, a separate cross-encoder section, and a later DPR case study
- nested the contrastive objective and negative selection under DPR, with question-passage terminology throughout the case study
- replaced the embedded DPR-only figure with the requested bi-encoder versus cross-encoder comparison and clarified which details in the diagram are implementation choices
- updated the index description and verified 197 pages with clean wiki lint and a successful production build

## [2026-08-02] revise | Dense retrieval follow-up TODOs

- resolved all six review TODOs on [[dense-retrieval]] and completed a second continuous read for notation and flow
- derived cosine scoring from the inner product and explicit unit normalization
- placed CoVe, ELMo, BERT, and Sentence Transformers in one progression from position-level contextual states to retrieval-trained sequence vectors
- wrote cross-encoder reranking as top-$m$ selection over a first-stage candidate set
- derived DPR's contrastive objective from categorical negative log-likelihood through the candidate softmax, log-sum-exp form, and score gradients
- distinguished the Faiss library from the HNSW and IVFFlat index families while keeping ANN implementation details brief
- verified 197 pages with clean wiki lint and a successful production build

## [2026-08-02] cleanup | Retired retrieval artifacts

- removed the unused figures for the deleted RAG, REALM, RETRO, and kNN language-model pages
- removed the superseded DPR-only diagram after [[dense-retrieval]] adopted the bi-encoder versus cross-encoder comparison
- retained the lecture PDF and TF-IDF garden source because [[sparse-retrieval]] and [[dense-retrieval]] still cite them

## [2026-08-03] ingest | LLM security and privacy, part 1 of 2

- archived seven lecture sources under `raw/lectures/`: the model-stealing, adversarial-examples, prompt-injection and poisoning decks, the differential-privacy and membership-inference decks, and the course's prose script covering both chapters
- created the `security-and-privacy` track with six pages: [[model-privacy]], [[model-extraction]], [[distillation]], [[memorization]], [[membership-inference]], and [[differential-privacy]]
- added the `security` tag to the taxonomy in `CLAUDE.md` and to `TAXONOMY` in `src/lint.rs`, since no existing tag covered the area and the course treats security and privacy as one subject
- corrected the stealing deck's citation of Canales-Martínez et al. from 2013 to 2023, the paper being Eurocrypt 2024
- separated three papers the deck presents as one: Carlini et al. 2021 for GPT-2 extraction, Nasr et al. 2023 for the leak rates and the divergence attack, and Rando and Tramèr et al. 2024 for the finetuning attack reaching 17%
- rewrote the production-model attack in the script's column convention, so the reply matrix is $\mathbf{Q} = \mathbf{W}_u\mathbf{H}$ and matches the existing [[logits]] page rather than the slides
- used the script's prose form $\tilde{\mathbf{W}} = \mathbf{U}\boldsymbol{\Sigma}$ over its boxed algorithm, whose step 4 returns $\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top$ and is therefore just the input matrix
- documented both duals of the logit_bias attack, the slides suppressing seen tokens and the script promoting one chosen token
- extracted 15 source figures from the decks and authored 12 SVG diagrams

## [2026-08-03] revise | Style rules on plain words, in-figure captions, and source tables

- added a plain-words rule to `[[style-guide]]` after feedback that "rung" is obscure, then replaced all 14 occurrences across [[context-free-languages]], [[finite-automata]], [[classical-language-models]], [[probability-spaces]], and the index
- added a rule that the markdown alt text is the only caption, since an SVG ending in its own summary line renders two stacked captions and the inner one cannot be restyled or read as caption text
- stripped in-figure captions from 22 SVGs and tightened each viewBox, moving the removed content into alt text where it was not already covered
- added a rule that results tables from a source are reproduced as images rather than retyped, and replaced the extraction-cost table on [[model-extraction]] accordingly
- verified 203 pages with clean `wiki lint` and a successful production build

## [2026-08-03] ingest | LLM security and privacy, part 2 of 2

- completed the `security-and-privacy` track with six integrity pages: [[adversarial-examples]], [[jailbreaks]], [[prompt-injection]], [[data-poisoning]], [[model-watermarking]], and [[llm-misuse]]
- corrected the part 1 assumption that watermarking had no deck; it is covered on pages 55 to 66 of the prompt-injection deck, so the page draws on both the deck and script section 1.4
- split jailbreaks from adversarial examples because the LLM case changes both the objective and the perturbation set, and the combined material ran to roughly 80 slides
- added [[llm-misuse]] for the deck-only misuse section, which has no counterpart in the script and did not fit the four originally planned pages
- placed the LLM inference attacks from that section alongside the aggregation argument on [[model-privacy]], since deducing a private attribute from public writing is a different failure from repeating training data
- recorded the split between gradient proposal and exact evaluation in GCG, the reason affirmative-prefix loss works, and why transfer remains unexplained
- traced the prompt-injection defences from delimiters through instruction hierarchy to dual-LLM isolation and CaMeL, noting that the SQL analogy fails because a parser enforces a boundary while a model only has a prior
- separated the 1% needed to poison a reward model from the 5% needed for the backdoor to survive PPO into the policy
- verified 209 pages with clean wiki lint and a successful production build

## [2026-08-03] lint | Consistency pass over the security-and-privacy track

- ran the semantic pass that the twelve pages had not received, since only [[model-extraction]] was reviewed against its neighbours at the time of writing
- removed 10 prose semicolons, 9 of them on [[model-extraction]], which the style guide forbids
- converted 42 British spellings to the vault's dominant American convention (behavior 61 to 22, normalize 12 to 0 elsewhere in the vault), covering behaviour, defence, neighbour, labour, favour, and judgement
- corrected the sequence cross-entropy on [[membership-inference]], which was missing its minus sign and therefore stated a log-likelihood while the surrounding prose argued about lower loss; the script has the same error and the page now says so
- confirmed notation is consistent across the track: varepsilon throughout, f for the trained model, M reserved for the randomized training algorithm in the differential-privacy sense
- added a pointer from the [[model-privacy]] framing to the four integrity pages, which the reader previously had no route to from the track's opening page
- linked [[model-watermarking]] to [[llm-misuse]], its only genuine neighbour beyond memorization
- reordered navigation and the index to the course sequence, integrity before privacy, rather than the order the pages were written
- verified 209 pages with clean wiki lint and a successful production build

## [2026-08-04] restructure | Consolidated the security-and-privacy track

- merged [[distillation]] into [[model-extraction]] as the behavioral-copy approach, so the page runs from imitation through the system prompt to exact weights in one escalation
- added the Alpaca reading in both directions, an open community gaining instruction tuning it could not afford against a vendor's model being used to build a competitor, and a section on detecting distillation from traffic patterns rather than individual requests
- added a system-prompt section resolving which attack class it belongs to: mechanically a jailbreak, in goal an extraction, and not a prompt injection because the user is the attacker rather than a victim
- merged model-privacy, memorization, membership-inference, and differential-privacy into [[privacy-in-models]], since the four interlock: membership inference is the filter step of extraction, an output filter is itself a membership oracle, and differential privacy bounds exactly what membership inference measures
- replaced hand-authored SVGs with the original published figures wherever the source contained one, covering the extraction threat model, teacher-student, Alpaca, the cipher analogy, the label-only boundary, ReLU cells, the transformer pipeline, reverse image search, GPT-2 extraction, and the membership inference game
- built an ink-removal step that locates the blue annotation paths by fill color and paints their bounding boxes white, so slide regions can be used without handwriting
- corrected three figures whose soft masks had been dropped on extraction and were rendering on black, including the lead figure on [[jailbreaks]]
- replaced a figure that was a decorative download button captioned as a dataset table on [[data-poisoning]], and added the cost-versus-control plot showing ten dollars buys the backdoor threshold
- removed every body reference to lectures, slides, and decks across the track, keeping the corrections they carried but phrasing them source-neutrally
- verified 204 pages with clean wiki lint and a successful production build

## [2026-08-04] lint | Final consistency pass over the security-and-privacy track

- resolved a symbol collision on [[data-poisoning]], where $\phi$ denoted both the backdoor trigger indicator and the reward model's parameters; the trigger is now $\tau$ and the reward model keeps the $r_\phi$ used by [[preference-learning]]
- bolded the input vectors on that page so it no longer mixed $x$ and $\mathbf{x}$ for the same object, matching the convention used across the vault
- removed a positional "the previous page" reference on [[prompt-injection]] that depended on navigation order
- refreshed stale updated dates so all seven pages read 2026-08-04
- confirmed zero em dashes, zero prose semicolons, zero British spellings, and no body references to lectures or slides across the track
- confirmed all 26 figure paths resolve, every figure carries descriptive alt text and an explicit width, and none render on a black background
- confirmed no sentence is duplicated across pages, so shared ideas are linked rather than restated
- verified 204 pages with clean wiki lint and a successful production build

## [2026-08-10] revise | Model-extraction fidelity

- clarified that behavioral extraction measures fidelity to the target model rather than accuracy against ground-truth labels
- unpacked the disagreement rate, including why a faithful copy reproducing the target's mistakes scores better than a copy that corrects them

## [2026-08-10] revise | Watermark partition and detection

- made the seeded vocabulary shuffle explicit and separated the work required during generation from the membership check required during detection
- traced detection position by position, clarified repeated-token seeds, and distinguished scored positions from total text length

## [2026-08-10] ingest | Discrete mathematics garden notes

- archived the twelve unmodified sources from `content/garden/maths/discrete` under 249 of my earlier notes and copied 45 of their figures into `assets/<page>/`, renamed to the vault's lowercase-hyphenated style
- created 17 pages in `concepts/mathematics/foundations/`, grouped in navigation as `logic-and-proofs`, `sets-and-relations`, `numbers-and-order` and `abstract-algebra`
- split the five long sources rather than transcribing them one to one: `logicTheory` became [[propositional-logic]] and [[predicate-logic]], `proofs` became [[proofs]] and [[mathematical-induction]], `setTheory` became [[sets]] and [[number-sets]], `intervals` became [[intervals]] and [[supremum-and-infimum]], and `orderRelations` became [[order-relations]] plus [[real-numbers]], which absorbed the completeness, Archimedean, square-root and Young's-inequality material that is about the reals rather than about orders
- translated `complexNumbers` from German into [[complex-numbers]], resolving its own TODO, and answered the trailing question about a definition "derived from a circle" by deriving Euler's formula from the three power series and reading $e^{i\varphi}$ as the unit circle
- wrote the sections the sources left as stubs or open questions: the laws of logic with derivations rather than a list, the generalized De Morgan laws over quantifiers, strong induction and why the number of base cases matches the order of the recurrence, the smallest-counterexample method, Cantor's diagonal argument and Cantor's theorem, arbitrary unions and intersections over indexed families, function composition, inverses, image and preimage, and the whole algebraic hierarchy from magma to module
- answered the source's question about why $\pi$ not being a polynomial root implies irrationality: transcendence is the stronger property, and every rational $p/q$ is a root of $qx - p$, so having no rational-coefficient polynomial rules out being rational. Also corrected the claim that no polynomial with *real* coefficients has $\pi$ as a root, since $x - \pi$ does
- corrected the contrapositive proof template, which assumed the negated hypothesis and derived the negated conclusion, the reverse of what contraposition does
- corrected the claim that $a \leq b$ and $c \leq d$ imply $ac \leq bd$, which is false without non-negativity ($a = c = -5$, $b = d = 1$ gives $25 \leq 1$), and restated it for non-negative numbers
- corrected the argument that the irrationals are uncountable because they are a subset of $\mathbb{R}$, which proves nothing since $\mathbb{Q}$ is also such a subset, replacing it with the union-of-two-countable-sets contradiction
- separated density from completeness in two places, since the source offered "infinitely many reals between any two" as the reason $\mathbb{R}$ is uncountable and as the content of completeness, and $\mathbb{Q}$ has that property while being countable and incomplete
- corrected Young's inequality's optimal scaling factor from $\varepsilon = |a|/|b|$ to $\varepsilon = |b|/|a|$, which is the value giving equality, confirmed by the source's own worked numbers
- fixed the greatest-common-divisor proof, whose final step concluded $d \leq \gcd(a,b)$ from $d$ being the smallest positive element of $S$ rather than from $d$ being a common divisor
- distinguished $\equiv$ from $\iff$ as a claim about two statements versus a statement built from them, where the source recorded no real difference, and stated the connection that $p \equiv q$ means $p \iff q$ is a tautology
- rewrote "logic theory is commonly referred to as boolean algebra" as the accurate claim, that $\{0,1\}$ under the connectives is the smallest Boolean algebra, and closed the loop on [[algebraic-structures]] where a Boolean algebra is defined as a complemented distributive lattice
- adopted the function-compatible composition order for relations, $S \circ R$ for "R then S", against the source's left-to-right convention, and flagged the clash in place rather than silently switching
- standardized $\mathscr{P}$ to $\mathcal{P}$ for power sets, fixed the copy-paste in the integer and real membership examples that tested every line against $\mathbb{N}$, and repaired the garbled completing-the-square and de Moivre root examples
- kept the $\sqrt{2}$ irrationality proof on [[proofs]] only, where it is the archetypal contradiction argument, since both source pages carried the same proof. [[number-sets]] states the result and links to it
- added cross-track links the sources had no way to make: diagonalization to [[undecidability]], counting descriptions to [[kolmogorov-complexity]], the free monoid to [[formal-languages]], semirings to the weighted extensions on [[finite-automata]] and [[context-free-languages]], fields to [[vector-spaces]], Hilbert spaces to [[inner-product]] and [[kernel-methods]], homomorphisms to [[linear-transformations]], complex rotation to [[positional-encoding]], and bags to [[sparse-retrieval]]
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-10] revise | Redrew the sets figures in manim

- created the sibling project `../manim-wiki`, a uv project that renders the vault's figures with manim and copies the PNGs into `assets/`
- replaced all 13 sourced images on [[sets]] with one consistent set of renders, and added a fourteenth for disjoint sets, which previously had a section and no figure
- rendered every figure on a transparent background so the site's matte and its per-figure flip control both work, which meant choosing mid-tone colours legible on `#f6f6f4` and `#0e0e10` alike
- took the site's own rule for the palette, B and W with purple only as signal: structure is grey and the accent marks whatever the figure is about, usually the shaded region
- set figure text in LaTeX rather than a system font, so the notation matches the pages, which needed TeX Live plus manim's package list
- redrew the opening three-circle diagram as an abstract A, B, C with each of the seven regions shaded by how many sets it lies in, replacing the dogs-cats-birds figure whose region labels were not all defensible
- rewrote the alt text for every changed figure and widened the operation diagrams from 200 to 420 pixels, since the originals were small stock images
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-10] revise | Animated two sets figures and moved the assets to WebP

- animated the power-set tree: one path is walked in full, answering whether each element is in the subset while a readout assembles $X$ from the empty set to $\{1,3\}$, and the remaining seven leaves then appear
- animated the Cartesian product, filling one cell per pairing as each element of $A$ is walked along $B$, so the multiplication principle happens in view rather than being asserted by the finished grid
- wrote both as ordinary manim scenes with `self.play`, since manim exports the frames itself as a transparent PNG sequence, and packed those frames into animated WebP in `render.py`, which is the only animated format carrying a real alpha channel
- moved all 14 figures from PNG to lossless WebP, which is pixel-identical with the same transparency at 32% of the size, taking the folder from 936 kB to 552 kB even with two animations added
- colored the subset panel's formula so $A$ is purple and $B$ is grey, matching the two circles, since the drawing carries no other names
- strengthened the Cartesian plane's grid and extended it past the axes, so the figure reads as a plane rather than a boxed region
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-10] revise | Figure legibility on the light matte

- tried the shaded regions at a lighter 0.38 and put them back to 0.55 after review, so the operation figures are unchanged in weight
- moved $U$ out of the complement's shaded box and above it, since a grey label on the fill was hard to read on the light matte, and did the same for the partition labels by lowering the block tints
- recut the partition with three wandering lines from an off-centre junction instead of equal wedges, so the blocks come out unequal in size and irregular in shape. Equal slices quietly suggest a partition must be tidy, when it asks only that the blocks be disjoint and cover the set
- gave the Cartesian plane's axes arrowheads at both ends, filled rather than hollow, which needed set_color instead of set_stroke
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-10] revise | Redrew the relations figures in manim

- redrew all ten figures on [[relations]] in the manim project, so the page now matches [[sets]] rather than the mixed sourced images it carried
- merged the relation matrix and the digraph into one side-by-side figure, replacing the markdown table and the separate digraph image. The old figure drew a different relation from the table, "differs by exactly two" rather than the parity relation, and needed a paragraph to explain the mismatch. Both halves now show the same relation and the paragraph is gone
- accented in each property figure exactly the cells and arrows its definition constrains, so the matrix is something to look at rather than a table to decode: the diagonal for reflexive and irreflexive, the mirrored pairs for the symmetry family, and the two-step chain with its short cut for transitive
- hung each self-loop on the far side of its node from the rest of the graph, since a loop drawn always upward collided with the arrows arriving there
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | Figures for equivalence relations

- added three figures to [[equivalence-relations]], which had none, choosing the three ideas that prose states but cannot show
- drew the block structure in the matrix-and-digraph pair from [[relations]], so an equivalence relation is visibly a special case rather than a new object: the digraph falls into separate complete clusters and the matrix is block diagonal. Added a paragraph making each property responsible for one feature of that picture, and noting that a single arrow across would drag two clusters into one
- drew the quotient as $A$ with its classes outlined, an arrow, and $A/R$ holding one point per class, since "forgetting the distinctions" is exactly a five-to-two collapse
- drew congruence modulo 3 as three positions cycled by adding one, which is what keeps the number of classes finite and why the arithmetic survives the quotient
- fixed `render.py`, which assumed the vault asset folder already existed and so silently copied nothing for a new figure module
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | Figures for order relations

- redrew the total-order chain in manim, which was the last sourced PNG on the track, and drew it vertically so the collapse to a single line reads at a glance
- added a divisibility poset on $\{1,2,3,4,6,8,12\}$ as the untidy counterpart to the power set and the chain, since those two are unrepresentatively clean: it has levels of different widths, a pair of crossing edges, and two elements at the top
- said what a crossing means, which is nothing. Only height carries order in a Hasse diagram, so a crossing is an artefact of the layout, removable here by drawing 6 on the right and not removable at all for some posets
- added a two-panel figure for maximal against greatest, one top element beside two, which is the whole distinction and the one the prose had been carrying alone
- trimmed each Hasse edge along its own direction rather than by a fixed vertical gap, so steep and shallow edges clear their labels equally
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | Figures for functions

- redrew all nine sourced figures on [[functions]] in manim, reusing the mapping diagrams from [[relations]], since a function is a relation with one extra requirement and drawing it the same way makes that requirement visible rather than merely stated
- merged the two "is this a function" images into one two-panel figure and highlighted both failures, the element with two arrows and the elements with none
- gave each of injective, surjective and bijective a holds-and-fails pair rather than a single diagram, with the accent marking exactly what breaks: the shared target, the unreached element, or both
- animated the value table becoming a graph, lighting each column in turn as its pair lands as a point and drawing the line once all five are placed, then noted what the animation cannot show, that a table lists finitely many pairs while the graph has one for every real number
- added an image and preimage figure, one function drawn twice, so the two operations differ only in which way the arrows are read. The unreached element is in the chosen output set on the right, which is what makes a preimage smaller than expected
- rebuilt the inverse graph around the page's own example, $f(x) = 2x+1$ against its inverse, rather than the unrelated exponential the sourced image used
- namespaced the intermediate renders by folder in `render.py`, since two modules may legitimately use one figure name, as relations and functions both do for composition
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Function figure alignment and the four set names

- split the image and preimage figure in two, since one panel could not carry four names. [[functions]] now shows domain, codomain and image together, and the preimage separately with the chosen set labelled $S$, which the earlier figure highlighted without ever saying what it was
- chose the underlying map so each marked set is contiguous in its oval, because a rectangle drawn around non-adjacent elements silently encloses the one between them
- kept an element in $S$ that nothing maps to, so the figure shows a preimage coming out smaller than the set it was taken from
- fixed the panel captions, which were placed under each panel and so followed a bounding box that depends on how the arrows happen to run. They now sit on one baseline
- added a `fit` step that measures a finished drawing and shrinks it only if it would leave the frame, so hand-written positions can no longer clip silently
- moved the set labels off the ellipse outlines they were sitting on, keeping the vertical position of the hull each one names
- made the highlighted table entries bold as well as accent-coloured, since colour alone was faint on the light matte, and added column separators with the plot's x axis lined up on the table's own rule
- replaced the animated bold swap, which morphed one set of glyphs into another and passed through shapes that were neither
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | Figures for complex numbers

- redrew all six sourced figures on [[complex-numbers]] in manim, the last page on the track still carrying sourced images, and added three the page never had
- gave every figure one plane at one scale, since half of them are about angles and a stretched axis would misdraw each one. The plane now takes a span per axis at a shared unit, so a figure that lives in the first quadrant crops the empty stretch of axis instead of shrinking its own content to fit it
- added the four powers of $i$ as quarter turns around the unit circle, placed where multiplication becomes a rotation-scaling rather than back where the cycle is first computed, so the figure arrives once the reader has the geometry to read it
- added the $n$-th roots as a regular pentagon, with $\tfrac{\varphi}{n}$ measured from a drawn real axis and $\tfrac{2\pi}{n}$ between successive roots. The angle was previously measured from an axis that was not on the page
- animated $e^{i\varphi}$ walking once around the unit circle with its two coordinates tracked, which is Euler's formula being read off rather than asserted
- made the addition figure earn its name by drawing the difference as the parallelogram's other diagonal, and opened the angle between the two numbers so all four labels fit inside
- split the three arrows in the conjugation figure across three colours, since the same purple for a number and both of its images said they were the same kind of thing
- extracted `shapes.py` in manim-wiki for the primitives more than one page needs, which `scenes/relations.py` had become a de-facto library for
- fixed a stale-frame bug in `render.py`: a shorter re-render overwrote frame 0 onward and left the old tail behind, so an animation kept frames from a longer previous version
- renamed the four duplicated headings, since addition, multiplication, division and powers each appeared once under arithmetic and again under the geometry
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | One arrow style and manim's own coordinate systems

- routed every arrowhead through one factory in manim-wiki's `shapes.py`, so straight arrows, curved steps, self-loops and axis tips all carry the same filled triangle at one size. Axis tips had been silently oversized all along, since `NumberLine` sizes its tip with `tip_width`/`tip_height` and ignores the `tip_length` the old code passed, and `add_tip` on a bare arc falls back to an oversized default width, which is what made the loop heads squat
- named five stroke tiers in `theme.py`, subject over arrows over outlines over guides over hairlines, and swept the two dozen ad-hoc widths in the scenes onto them, with two shared dot radii doing the same for marked points
- rebuilt the Cartesian plane on manim's `NumberPlane` and the complex plane on `ComplexPlane`, sharing one `AXIS_STYLE` with the plot axes, so a plane looks the same on every page and a complex position comes straight from the number via `n2p`. The complex figures gained the same faint unit grid the Cartesian plane already had
- rebuilt the value table as manim's `MathTable`, replacing the hand-measured grid, with the plot's x axis still lined up on the table's own rule
- redrew the power-set Hasse diagram through the shared `hasse_of`, whose edges now trim to each label's own extents, so a wide subset label and a bare digit get the same clearance. [[order-relations]] embeds the same figure, so `render.py` now copies a figure to every folder its `also` attribute names, replacing the hand-copied duplicate that had gone stale, and the leftover `total-order-hasse.png` is gone
- extracted `chain_mapping` for the two composition figures, which had drawn the same three-oval chain independently on [[relations]] and [[functions]]
- kept the digraphs and Hasse diagrams hand-rolled deliberately, since manim's `Graph` cannot draw self-loops, merge a symmetric pair into one two-headed arrow, or trim edges clear of bare labels, and said so in the docstrings
- rewrote all 51 figure captions across the six pages to state what each figure means rather than what it looks like, since the site shows the alt text as the visible caption: the intersection caption now says an element must be in both sets to survive, not that a lens-shaped overlap is shaded
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | Figures for countability

- drew six figures for [[countability]], which had one sourced PNG and nothing else, and made three of them animations, since every claim on the page is that some set can or cannot be put in a list and a list is a process rather than a picture
- animated Cantor's diagonal: the list is granted first, row by row, and only then is $y$ built one digit at a time, so the argument reads as answering a list that already exists rather than racing it
- drew Cantor's theorem as a membership table with the same boxed diagonal and the same row underneath, since it is the same argument with $\in$ where the digits were, and one shared `marked` helper draws the boxes in both
- animated the walk through the grid of fractions, striking each value already listed in lower terms, and cut the strike to the fraction's own corners after a longer one read as one more arrow crossing the grid
- animated the integers as hops alternating outward from 0, at a fixed turning angle so each arc is as tall as its jump is long, which makes the widening zigzag the walk reaching further out
- replaced the zooming figure, which was the page's last sourced image, and made its points explicitly rational, so the figure now shows what the paragraph after it claims: the microscope cannot tell $\mathbb{Q}$ from $\mathbb{R}$
- drew that zoom by taking the simplest fraction in each equal part of the window rather than every fraction below a denominator cap. The cap version left the hundredfold window bare except for a clump beside $\frac{1}{3}$, which is a fact about the cap and not about $\mathbb{Q}$
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Countability figures and the missing motivation

- added a seventh figure for the finite case, so the three pairings on the page are one drawing three times: source on top, target under it, one arrow per column, and the map named beside it. The finite one is the one that stops, which is the only difference and now the visible one
- extracted `paired_rows` in manim-wiki for that shape, and `Diagonalisation` for the other one the page uses twice. The two diagonal figures were laid out independently and came out at different scales, so the same font size rendered forty percent larger in one than the other. They now share a canvas, a column pitch, a row step and the whole animation, and [[countability]]'s power-set table animates like its digit table because it is the same class
- named the even numbers $E$ rather than writing $2\mathbb{N}$ in the figure, and gave [[countability]] the definition on first mention
- gave the integers animation the page's own piecewise $f$, since the other two pairings carry their formula and it did not
- fixed "the even numbers and the odd numbers are countable, by halving", which was true of the evens and meaningless for the odds. They now get $2k \mapsto k$ and $2k - 1 \mapsto k$
- said why the diagonal walk may skip a fraction, which the page had asserted and never justified: deleting entries from a list leaves a list, and separately the walk hands out positions by a formula, $N(\tfrac{p}{q}) = \tfrac{(p+q-2)(p+q-1)}{2} + p$, injective on lowest terms, so the skipped cells are unused positions rather than deletions
- redrew the zoom on fixed denominators, $\tfrac{k}{20}$ then $\tfrac{k}{200}$ then $\tfrac{k}{2000}$, so the points are evenly spaced and the picture states something exact: three marked points become twenty-one for a denominator ten times larger. The previous sampling was uneven enough to read as an accident of the drawing
- wrote the motivation the later sections never had. Uncountable sets now open on what makes the claim hard (it must defeat every list, not merely the ones tried), the diagonal argument on why an arbitrary list is enough and what the grid and its diagonal are, and Cantor's theorem on the fact that nothing in the first proof depended on digits
- said outright that diagonalization is a recipe that survives changing the entries and the disagreement, with the power set theorem and [[undecidability]] as the two adaptations
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Pairing direction, powers of ten, and a wording rule

- turned the evens figure around to run $E \to \mathbb{N}$, since it was the only pairing on the page starting from $\mathbb{N}$ while the other two counted a set with the naturals. All three now run counted-set down to positions, and accent means the counted set throughout, which lets the $\mathbb{N}$ row light up 2, 4 and 6 to show $E$ sitting inside the set it was just matched with
- redrew the zoom on tenths, hundredths and thousandths, which is what the prose beside it names. The old $\tfrac{k}{20}$, $\tfrac{k}{200}$ families matched nothing in the text and, drawn as an even lattice, read as an inventory of what lies between 0 and 1. The figure now magnifies the gap between two *neighbouring* marks and shows nine more appearing inside it, which claims only what is true of the family drawn
- carried the diagonal argument from $(0,1)$ to $\mathbb{R}$, which the proof had asserted in its first line and never done: a list of $\mathbb{R}$ becomes a list of $(0,1)$ by deletion, and $x \mapsto \tan(\pi(x - \tfrac{1}{2}))$ makes the two exactly equinumerous
- added a style rule against the terse negating fragment ("It is not.", "They do not always arrive.") after the user flagged it, and removed all six instances across [[language-modeling]], [[privacy-in-models]], [[preference-learning]], [[probability-spaces]] and [[countability]]
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Split foundations into discrete mathematics and number systems

- `mathematics/foundations/` had grown to 22 pages covering two unrelated subjects, and the name had stopped meaning anything more than "prerequisite". Split it in two, at the same nesting level, so no `../` in any image path changed
- `discrete-mathematics/` takes the fourteen pages a discrete course would recognize: [[propositional-logic]], [[predicate-logic]], [[proofs]], [[mathematical-induction]] and [[recurrence-relations]]; [[sets]], [[relations]], [[equivalence-relations]], [[order-relations]], [[functions]] and [[countability]]; and [[factorial]], [[binomial-coefficient]] and [[combinatorics]], which now sit under their own `counting` group in navigation rather than loose at the top
- `number-systems/` takes the other eight: [[scientific-notation]], [[absolute-value]], [[number-sets]], [[real-numbers]], [[intervals]], [[supremum-and-infimum]], [[complex-numbers]] and [[algebraic-structures]]. It is named for what it holds rather than left as whatever discrete mathematics did not take
- [[algebraic-structures]] is the one page that could have gone either way, since lattices and Boolean algebras are discrete and the magma-to-field hierarchy is not. It sits with the number systems it classifies, keeping its own `abstract-algebra` group, which is where a future group or ring page joins it
- the `foundations` label is gone from `navigation.json` and `index.md`. It was the vault's only track named for its position in the reading order rather than its subject
- page URLs changed with the folders, `/notes/mathematics/foundations/...` becoming `/notes/mathematics/discrete-mathematics/...` and `/notes/mathematics/number-systems/...`. Wikilinks resolve by slug, so no link needed touching
- verified 221 pages with clean wiki lint and a successful production build, with the figures on the moved pages resolving at the new routes

## [2026-08-11] expand | Figures for absolute value, number sets and intervals

- drew twelve figures across the three pages of [[number-systems]] still carrying sourced PNGs, and deleted all four of those images
- [[absolute-value]] gets the distance read off the line twice, from zero and between two points, since the page claims those are one measurement; the graph with a coloured branch per case of the definition; and the triangle inequality twice, once on the line as the cancellation that makes it strict and once as the vector triangle the name comes from
- added prose for the cancellation figure, which the page had never explained. It listed the inequality and proved it without ever saying why it is an inequality rather than an equation
- [[number-sets]] gets the five sets as nested rings with a representative number in each, so the ring a number lands in says which extensions were needed to reach it; the chain of extensions animated, with the expression that fails above each arrow and the answer it gains below; and the real line with rationals and irrationals interleaved
- added an algebraic-against-transcendental figure, since the page spends a paragraph on an implication running one way only and $\sqrt{2}$ sitting outside $\mathbb{Q}$ but inside the algebraic numbers is the whole content of it
- [[intervals]] gets all seven forms sharing one pair of endpoints, so the bracket is the only variable; the same bounds attained and not attained, which the prose describes and the old table could not show; the sequence walking to a limit $(0,1)$ does not contain, animated, with the bracket then closing to catch it; and the two independent ways compactness fails
- extracted `real_line` into manim-wiki's `shapes.py`, hand-rolled rather than built on manim's `NumberLine`, which draws an arrowhead at one end only. Three pages now draw a line that runs on in both directions
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | The derivative of the absolute value, and clearer figures for it

- gave [[absolute-value]] the section it was missing. The page defined a function, proved two inequalities about it and never differentiated it, which leaves out the one property a reader coming from optimization actually needs
- the derivative is the sign function away from the origin and undefined at it, with the failure proved from the two one-sided limits of $\tfrac{|h|}{h}$, which are $1$ and $-1$ and never approach each other
- drew the derivative as a step with a hollow ring at each end of the jump, and hid that panel's vertical axis, since the jump sits exactly on $x = 0$ and an axis there runs straight through both rings. The panels are aligned instead, which locates the origin without drawing over it
- drew the corner as a fan of candidate tangents, which is the subdifferential $[-1,1]$, and said what it is for: $0$ lies inside it, so the origin is a minimum with no derivative vanishing there, which is why $L_1$ penalties drive weights to exactly zero and why [[linear-regression|Lasso]] has no closed form
- rebuilt the graph figure as the fold it actually is. It was two coloured branches asserting the piecewise definition, and it is now $y = x$ with its lower half reflected up, animated, so the mirror is visible and one colour does the work two were doing
- linked [[inner-product]] from the triangle-inequality note, which had described the vector form and its proof without pointing at the page that gives them
- dropped the shaded rings from both nested-set figures. At the opacity that keeps accent readable on two mattes the fill just reads as grey, so the irrationals are named $\mathbb{R} \setminus \mathbb{Q}$ in the ring instead
- moved `endpoint` from the intervals module into `shapes.py`, since the derivative step needs the same hollow ring
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Two marks on the number-set rings

- accented the polynomial $x^2 - 2$ on the algebraic figure. It was the one mark left in ink, on the grounds that a polynomial is not a number, but it is there to say why $\sqrt{2}$ sits in that ring and so belongs with the number rather than set apart from it
- named the irrational ring in words rather than as $\mathbb{R} \setminus \mathbb{Q}$, which also matches the sibling figure, where the two rings are labelled "algebraic" and "transcendental"
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | Figures for the real numbers and for the supremum

- drew seven figures for the last two pages of [[number-systems]] carrying sourced images, and deleted all three of those
- [[real-numbers]] gets completeness as the same two sets drawn twice, once in $\mathbb{R}$ and once in $\mathbb{Q}$, differing by exactly one mark. That is the entire difference between the two number systems, and the figure spends nothing else saying it
- animated the Archimedean property as the walk it describes, a short step laid end to end until it passes the point named in advance
- drew the sign-reversal rule as two arrows that cross, which is the content of "multiplying by a negative reverses the inequality" and the part of the order axioms the page flags as the one to watch
- plotted Young's inequality against $\varepsilon$ for the page's own $a = 3$ and $b = 4$, so the trade the parameter buys is visible: the bound touches $2|ab|$ at $\tfrac{4}{3}$ and lifts away either side, and the example's three values are marked on it
- [[supremum-and-infimum]] gets the two sets of bounds drawn as rays, closed at exactly the end the set is open at, which is the sentence the page had been carrying alone
- animated the epsilon characterization, stopping the shave well short of zero: taken all the way, the measured gap closes to nothing, its two arrowheads meet in a blob and every label piles onto one point, which shows less than the wider gap does
- drew set addition on three aligned lines with the two sums written under the endpoints they come from
- reused the intervals figure for attained and unattained bounds here through `also`, rather than drawing a near-copy that could drift, since the paragraph on this page already describes exactly that figure
- moved `stretch` and the endpoint kinds into `shapes.py`, which three pages now draw
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] expand | Figures for vectors and linear equations

- redrew all fifteen sourced figures on [[vectors]] and [[linear-equations]], the first two pages of the linear algebra track, and deleted the eleven PNGs and four SVGs they replace
- put every vector figure on one plane through one `vec` helper, and carried the same $\mathbf{x}$ and $\mathbf{y}$ across addition, subtraction and both readings of a difference, so the operations can be read against each other rather than each drawing being read from scratch
- animated associativity as two routes through the same three movements arriving at the same point, which is the one claim on that page that is about a process
- built the four combination types by `shift` rather than `move_to`, after the first render put the panels on top of each other: each panel holds a different shape, so re-centring by bounding box lines up their extents instead of their origins
- shortened the two vectors in that figure until the line through their tips had room to run past both before leaving the panel, since that overshoot is the only thing separating the affine panel from the convex one
- retied the three-solution-cases figure to the page's own three systems, $x + y = 2$ against $x - y = 0$, $x + y = 3$ and $2x + 2y = 4$, and wrote each pair under its panel, so the figure and the example beside it are the same lines
- started every line in that figure at the axis and stopped it short of the tip, since the first version ran two of them straight through an arrowhead
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | All six routes, and which way a difference points

- redrew the associativity figure to show every route rather than two of them. Its faint scaffold is the eight running totals joined by the single steps between them, so all six orders are on the page at once and each animated route is one way of walking it from the origin to the opposite corner. The page already said the count is $n!$ and the figure now agrees with it
- answered the question the subtraction figure had been dodging, which is which of the two heads the arrow points at. It is now two panels differing in nothing but the arrow's direction, and [[vectors]] states the rule outright: the difference points at whichever vector is written first, because $\mathbf{y} + (\mathbf{x} - \mathbf{y}) = \mathbf{x}$ leaves it nowhere else to end
- tied that rule back to $\overrightarrow{AB} = B - A$ from the top of the same page, ends minus starts, which the page had defined and never once connected to subtraction
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Six routes in six colours

- put the colours back on the associativity figure. The scaffold version drew all six routes but in one grey, so the many-routes reading was there and the many-colours one was not, which is what the sourced figure had been carrying
- laid the six routes slightly apart across the line they all follow, since they share edges and each new colour drawn on top would otherwise bury the last, leaving one visible route out of six
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Back to the grey scaffold for associativity

- reverted the six-colour associativity figure to the scaffold version on the user's preference. The scaffold shows every route at once in one grey and traces each of the six in accent over it, where the colour version competed with itself: six SERIES hues at full strength in one small figure read as six unrelated things rather than one destination reached six ways
- the earlier entries for both versions stand as written, since this log is a record of what was done rather than of what survived

## [2026-08-11] expand | Figures for the inner product

- redrew all eight sourced figures on [[inner-product]] and added three, so the page's central operation is finally drawn rather than only computed
- added the dot product as a projection, which the page had never pictured. $\lVert \mathbf{x} \rVert \cos\theta$ is the shadow $\mathbf{x}$ casts on the line through $\mathbf{y}$, and the product is that shadow times $\lVert \mathbf{y} \rVert$, which is the sentence every later section rearranges
- added the sign of the dot product across three panels, acute, right and obtuse, since the orthogonality test $\mathbf{x} \cdot \mathbf{y} = 0$ reads as an accident of the formula until the crossover is visible
- added the cross product, the one section on the page that had no figure at all, as the parallelogram its inputs close with the product leaving the plane at right angles
- drew both three-dimensional figures through a fixed cabinet projection rather than manim's 3D scenes, so they keep the same strokes and arrowheads as every other figure on the track. The Euclidean norm now shows Pythagoras used twice, the base diagonal and then the space diagonal
- dropped the right-angle square from the three-dimensional figures where it marked a right angle of space: in projection that angle is not a right angle on the page, so the square would be a lie
- reused the triangle-inequality figure from [[absolute-value]] through `also`, and moved both pages onto $\mathbf{x}$ and $\mathbf{y}$, which vectors and inner-product already used, so one drawing serves both without a letter clash
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-11] revise | Four more figures for the inner product, and a bigger Pythagoras

- split the Euclidean norm in two so each half gets the room it needs, and gave the three-dimensional one proper axes with arrowheads and labels at readable size. The prose between them now says what the second figure is for: a third component costs nothing new, only Pythagoras a second time
- moved the three norm names into a row under the plane. Every interior placement collided with one outline or another at that size, and the colours already say which name belongs to which shape
- said outright that the angle runs from $0^\circ$ to $180^\circ$ and no further, which the page had used without stating. The dot product is symmetric, so it carries no sense of turning from one vector to the other and a reflection casts the same shadow, which the new figure draws
- animated Cauchy-Schwarz, since the inequality is a claim about every angle at once and a still can only show one. The bar reaches its ceiling exactly when the two vectors lie along one line
- answered the two things about the cross product's length that are easy to assume wrongly: a cross product of unit vectors is not a unit vector, since its length is $\sin\theta$ and equals one only for perpendicular inputs, and the unit normal takes the usual division. The figure now marks $\hat{\mathbf{n}}$ shorter than the product it comes from
- added the right-hand rule as two panels differing only in the order of the sweep, which is anticommutativity and is also why a hand has to be named at all: orthogonality fixes the line the product lies on, and only a convention picks which end of it
- verified 221 pages with clean wiki lint and a successful production build

## [2026-08-28] ingest | Calculus garden notes up to Riemann integrals

- captured thirteen immutable garden sources under 249 of my earlier notes from `content/garden/maths/calculus`, SHA256 verified against the originals: sequences, sumOperator, convergentSequences, series, convergentSeries, realFunctions, continuousFunctions, sequencesOfFunctions, convergentFunctions, limitRules, differentiableFunctions, convexOptimization, riemannIntegrals
- **cut point (user):** everything after Riemann Integrals in the navbar is held out, so `numericalIntegration` (w14), `power` (w15), `taylor` (w16), `fourier` (w17) and `functionAnalysis` (w18) are not ingested. `convexOptimization` ties with `riemannIntegrals` at weight 13 and sorts before it, so it falls inside the cut; the user chose to place it in the calculus track rather than beside [[gradient-descent-convergence]]
- `productOperator` (w3) was captured and then dropped: the file is frontmatter only, with no content to preserve
- created a 34-page `concepts/mathematics/calculus/` track in five navigation groups, sequences-and-series, limits-and-continuity, differentiation, convexity-and-optimization, integration, placed after linear algebra and before probability so its prerequisites resolve backwards and probability's integrals resolve forwards
- audited all 124 source headings. 120 are covered; the four omissions are empty placeholders, recorded in the register below: `Fibonacci Sequence`, `Cauchy-Cantor Theorem`, `Normal Convergence` and `Double Integrals`
- split the long sources rather than transcribing them one to one: `convergentSequences` became seven pages, `convergentSeries` five, `riemannIntegrals` five, `differentiableFunctions` five, `continuousFunctions` three, `convexOptimization` two. `limitRules` merged into [[limits-of-functions]] and [[lhopitals-rule]], the latter absorbing the second treatment of L'Hopital from `differentiableFunctions`
- gave uniform continuity its own page rather than leaving it inside the Riemann integral, since it is a continuity concept the integral only uses. [[riemann-integral]] links to it at the point where the proof needs it
- removed the accidental duplicate in `sequencesOfFunctions`, which contains a rough first draft and then a refined rewrite of the same three sections, along with the assistant-reply artefact separating them. The refined version was ingested

**Technical corrections.** Each preserves the intended lesson; the ones that change a claim's boundary are stated in the exposition rather than silently substituted.

- the converse counterexample for $a_{n+1}-a_n \to 0$ was $b_n = (-1)^{n-1}-(-1)^n$, which equals $-2(-1)^n$ and does not converge to zero at all. Replaced with $a_n = \sqrt n$, whose steps vanish while the sequence diverges, so the lesson (the converse fails) is kept with a witness that works
- limes superior and inferior: the source states $b_n$ decreasing and $c_n$ increasing, and its own worked example and later proof state the opposite. Corrected to $b_n$ increasing and $c_n$ decreasing, which is what nested tails give and what the example's numbers show
- absolute convergence was written as $\sum a_n$ converges $\implies \sum |a_n|$ converges, the reverse of the true implication and of the page's own prose. Corrected
- convergent series: "the order in which we sum the terms does not matter as the addition of real numbers is associative and commutative" is false for conditionally convergent series, and contradicts the source's own Riemann rearrangement section. Restated as holding only under absolute convergence
- the infinite-sums warning presented $\sum \frac1{n(n+1)} = \sum \frac1n - \sum \frac1{n+1}$ as legitimate and the analogous $0 = \sum 1 - \sum 1$ as not. Both are $\infty - \infty$; the telescoping argument is valid because the cancellation happens inside the finite partial sums, which the page now says
- the power integral $\int_1^\infty x^{-c}dx$ had the convergence cases swapped, calling $c>1$ divergent and $c<1$ convergent to $\frac1{c-1}$. It converges exactly for $c>1$
- $\sqrt x$ on $(0,1]$ was offered as continuous but not uniformly continuous. It is uniformly continuous, extending continuously to $[0,1]$. Replaced with $1/x$ on $(0,1]$, with the failure worked out
- "if $f'(x_0)=0$ then it must be a local extremum" is false ($x^3$ at $0$). Restated as Fermat's theorem, the necessary condition, with the insufficiency spelled out
- the first-derivative discussion labelled $f(x) > f(x_0)$ after $x_0$ as "strictly decreasing" in two places, with the parentheticals swapped against their inequalities
- the drone problem's disk constraint was $x^2+y^2 \le r$ for a disk of radius $r$. Corrected to $r^2$ throughout, including the boundary solve
- Lagrangian duality justified the dual function's concavity with "the pointwise minimum of any collection of convex functions is convex, and the pointwise maximum of concave functions is concave". Both are false; the true pair is maximum-of-convex and minimum-of-concave, and the page now states the direction it actually uses
- the Cauchy product counterexample bounded $c_n \le (-1)^n$, the wrong direction. The bound needed is $|c_n| \ge 1$, which is what makes the terms fail to vanish, and the source's conclusion is otherwise right. It also says "In fact, it does converge" immediately before proving divergence
- the Dirichlet function's rational case concluded $\lim h(a_n) = 1 \neq 0 = h(x_0)$, with the values the wrong way round for a rational $x_0$
- one-sided limits: "if the left limit and the right limit are equal, then the function is continuous at $x_0$" is false, as the same page's removable discontinuities show. Agreement gives the limit, and continuity needs it to equal $f(x_0)$
- Bernoulli's inequality was stated for all $x \in \mathbb{R}$, and the induction step needs $x \geq -1$ so that $1+x$ is non-negative when the hypothesis is multiplied through. The prose already said this and the formal statement did not
- the geometric sequence summary called $n^bq^n$ constant at $q=1$ and divergent to $-\infty$ for $q<-1$. At $q=1$ it is $n^b$, and for $q<-1$ it alternates with growing magnitude, so it tends to neither infinity. All four cases restated by the sign and size of $q$ against the sign of $b$
- Heron's method was said to work only for $A>1$; it works for any $A>0$ from any positive start. Its existence argument, given as "bounded by 1", is bounded below by $\sqrt A$ via AM-GM, and $a_4 \approx 2.2381$, not $2.234$
- the power rule induction split $x^k$ instead of $x^{k+1}$ and carried $(k-1)x^{k-2}$ through, arriving at the right answer from a broken chain
- odd powers were called strictly increasing because $f' = nx^{n-1}$ is "negative for $x<0$"; for odd $n$ the exponent $n-1$ is even, so $f' \ge 0$ everywhere and vanishes only at the origin
- the $\sqrt{n^2+3n}-n$ example bounded its denominator by evaluating $n\sqrt{1+3/n}+1$ at $n=1$ as $2$, which is $3$, and against the wrong grouping. The bound holds because $\sqrt{1+3/n} \ge 1$ makes the bracket at least $2$
- the vector sequence $(1/n,\ 1+1/n,\ (1+1/n)^2)$ was given the limit $(0,1,e)$ in symbols and $(0,1,1)$ in prose. The exponent is a fixed $2$, so it is $(0,1,1)$
- bounded vector sequences required a bound $R \in \mathbb{R}^d$; the bound on a norm is a scalar
- ratio and root test proofs defined their auxiliary suprema over $|a_{n+k}/a_n|$ and $\sqrt[n]{|a_{n+k}|}$ rather than over the tail of the ratios and roots themselves, and the ratio proof's iterated bound mixed three index conventions
- the root-test example computed the odd case with the even case's exponent and concluded "approaches 0" before writing $\frac12$. Both parities give $\frac12$
- $\sum_{n=0}^\infty \frac{\sin(nx)}{n^2}$ divides by zero at $n=0$; the M-test example starts at $n=1$, as the source's own next line does
- the Riemann rearrangement section says the alternating harmonic series "converges to zero"; its terms do, its sum is $\ln 2$
- Riemann integration used $\delta_i$ for both the width of a subinterval and the sample point inside it. Widths are now $\Delta x_i$ and samples $\xi_i$
- the monotonic-integrability proof labelled its left side lower-minus-upper while computing upper-minus-lower, and telescoped $f(x_{i+1})-f(x_i)$ where the partition gives $f(x_i)-f(x_{i-1})$
- Riemann's criterion proof named the integral $A$ and then $I$, and attributed the upper-sum approximation to the definition of the supremum rather than the infimum
- $\int (2x^3+1)^7x^2dx$ verified its answer by differentiating to $\frac16(2x^3+1)^7x^2$, a sixth of the integrand; the constants cancel exactly
- the Cauchy-Schwarz statement for vectors omitted the absolute value on the left
- the extreme value theorem's examples called $f(x)=x$ on $[0,1)$ unbounded. It is bounded by $1$ and simply never attains it, which is the distinction the theorem turns on
- the logarithm laws listed the product rule, the power-as-exponential and the power rule twice each, with two of the duplicated proofs garbled ($e^{\ln a}\cdot\ln x$, and $(x^a)^b = e^{{a\ln x}^b}$). Deduplicated and repaired
- the two harmonic-series figures were both attached to the harmonic series, one captioned as showing it bounded. `seriesHarmonicBounded.jpg` draws $\frac12+\frac14+\frac18+\dots$ filling a unit square, which is the geometric series summing to one, and is now used there. `seriesHarmonic.png` draws the rectangles over $y=1/x$, which is the divergence argument, and stays with the harmonic series
- assorted repairs that do not change any claim: `\R` for `\mathbb{R}` throughout `convergentFunctions` and `continuousFunctions` (undefined in KaTeX, so it would have broken the build), `\lim_sup`, `sqrt[n]{n}`, a missing opening bracket in `S_upper(g,P)`, a geometric sum indexed on $i$ while summing $k$, unclosed math delimiters, and the German fragments in `convergentSeries`, `convergentFunctions` and `riemannIntegrals`

**Deliberate conventions.**

- [[convex-optimization]] and [[lagrangian-duality]] use $\mathcal{L}$ for the Lagrangian, which the style guide reserves for the likelihood. Neither page discusses likelihoods and $\mathcal{L}$ is universal for the Lagrangian, so both state the convention in the text. Recorded in `style-guide` alongside the other deliberate exceptions
- external video links in `riemannIntegrals` and `convergentSequences` were dropped from the reader-facing pages, since the vault keeps provenance in `sources` frontmatter

**Todo register.** The user asked that the sources' todos be maintained rather than filled or dropped, to be worked through together later along with the held-out pages. Nothing below was written into the reader-facing pages.

*Figures requested by the source (22).* Seven "Image" markers across the Riemann sums development (constant-function area, step functions, the three sample rules, upper and lower sums, refinement, the lower and upper integrals) and one for the mean value theorem for integrals; three in the derivative's opening (a linear function with slope and intercept beside a curve with a tangent, a family of secants at different $x_1$, the tangent as the limit of secants); images and examples for extreme values and critical points (twice), for Rolle's theorem, for the monotonicity consequence of the mean value theorem, for convex and concave functions, and an illustration of $f''>0$ against $f''<0$; plots of the harmonic sequence and of the squeeze theorem applied to $\frac{\sin n}{n}$.

*Sections the source leaves empty or one line.* `Fibonacci Sequence` under recursive limits; `Cauchy-Cantor Theorem`, noted only as "weird stuff with intervals that can then be used to show that real numbers are uncountable"; `Normal Convergence`, noted only as "is this the third type?"; `Double Integrals`, a German sentence and a video link; `Van der Waerden Function`, named as everywhere continuous and nowhere differentiable; `Area Between Two Curves`, marked "a good example that strengthens intuition"; `Integration using Partial Fractions`, whose proper-versus-improper distinction and method outline are ingested but which has no worked decomposition and points at three videos; `Direct Comparison Test for Integrals` and `Integral Test`, each a sentence, both written up here from the surrounding material.

*Proofs the source defers.* That the two limit definitions agree; the quotient limit law, closed with "details as in standard analysis texts"; Cauchy implies convergent, and why Cauchy sequences are bounded, a question the source asks and does not answer; Bolzano-Weierstrass, closed with "(complicated)"; the equivalence of componentwise and vector convergence, "seems weird and complicated"; convexity iff $f'$ monotonic, "there must be some proof"; the higher-order derivative test, "can this be shown?"; the mean value theorem, "uses rolles theorem"; L'Hopital's rule, "no idea but will use the extended mean value theorem"; integrability of products and quotients, "no clue" twice; Heine-Cantor, "no clue"; Cauchy-Schwarz for integrals, "already kind of given?"; the mean value theorem for integrals, "she doesn't show this"; and its weighted form, "this is all a bit confusing as I dont get the intuition".

*Questions the source raises.* Accumulation points at $x_0 = \infty$, and functions undefined at $x_0$; the geometric meaning of uniform continuity; the interpretation of the extended mean value theorem; an intuitive $dx$/$dy$ notation for the chain rule; whether the alternating series estimation theorem extends to all-negative terms; whether the exponential series converges to $e^z$ and not merely to something finite; whether $n$-times differentiability really survives quotients; the origin of the words secant and tangent; and three worked exercises left unstarted, the limes superior and inferior of $2^n(1+(-1)^n)+1$ and of $a_{n+1}/a_n$, the split of $\sum \frac{3^n+n^2+n}{3^{n+1}n(n+1)}$ into telescoping and geometric parts, and the squeeze argument for $\frac{\sin x}{x}$ at $0$, marked "don't get how this example works".

- reused 12 source figures across `assets/{sequences,series,convergent-sequences,limit-laws,monotone-convergence,recursive-sequences,limit-superior-and-inferior,convergent-series,limits-of-functions,continuous-functions,continuity-theorems,convex-optimization}/`, renamed to the vault's lowercase-hyphenated style, and rewrote every alt text to state the figure's point
- verified 255 pages with clean wiki lint and a successful production build

## [2026-08-29] expand | What the ellipsis hides, and what the three forms of a sequence reach

- replaced "pinned down" on [[sequences]] with "defined", and the same figurative use on [[limit-superior-and-inferior]] with "mark out", per the plain-words rule
- added an ellipsis warning to [[sequences#enumeration]]: $\dots$ is an instruction to the reader, not a symbol, and no finite prefix determines a continuation. Used Moser's circle problem as the counterexample, since $1,2,4,8,16$ continues $31$ rather than $32$ when read as the regions cut from a disc by the chords joining $n$ points, so both readings are consistent with everything written down
- added **what the three forms reach** to [[sequences]], answering two questions the three forms invite and that the source left unasked
- **not every sequence satisfies a recurrence.** The sequence $1,2,1,3,1,4,\dots$ has $a_1 = a_3 = 1$ with $a_2 \neq a_4$, so a first-order rule would need $g(1)$ to be two different things. Noted that raising the order only postpones this, and that an injective sequence admits a rule trivially by defining $g(a_n) := a_{n+1}$, which is why the real question is whether a rule can be written down rather than whether one exists
- **almost no sequence can be written down.** Descriptions are finite strings over a finite alphabet, so countably many; the binary sequences are already uncountable by [[countability#cantors-diagonal-argument|Cantor's diagonal argument]]. So almost every sequence has no closed form, no recurrence and no algorithm. The argument names no example and cannot, since naming one would describe it, which is the gap [[kolmogorov-complexity]] measures
- **from recurrence to closed form.** Made the question well posed first: a recurrence already determines every term, so the answer is trivially yes unless the permitted vocabulary is fixed. Linear homogeneous recurrences with constant coefficients always succeed, via the characteristic equation on [[recurrence-relations#closed-forms]], with Binet's formula as the instance. Beyond that, Petkovsek's algorithm decides the hypergeometric case and returns a proof of impossibility, so "no closed form" is provable once the class is named rather than an admission of defeat
- **rewrote equality on [[sequences]] in terms of index sets.** The old definition compared $(a_1,\dots,a_n)$ with $(b_1,\dots,b_n)$, which assumes equal length instead of requiring it. Equality is now function equality, $I = J$ and $a_i = b_i$ on $I$, so length agreement is part of the definition, sequences of different lengths fail before any value is compared, and the infinite case is covered without "length" having to be a number
- added **what the ellipsis stands for** to [[summation]]. Addition is binary, so $a_1 + a_2 + \dots + a_n$ defines nothing on its own; the definition is the recursion $\sum_{i=1}^{0} a_i = 0$ and $\sum_{i=1}^{n+1} a_i = \sum_{i=1}^{n} a_i + a_{n+1}$
- that recursion demotes two conventions to consequences. The empty sum is $0$ because it is the base case, and the single-element sum follows from it rather than being assumed. Removed the **special cases** section, which had presented both as conventions
- noted that the recursion brackets from the left and the ellipsis hides that, with associativity the reason hiding it is harmless rather than ambiguous
- moved the observation that the empty sum makes splitting work at the edges into **properties**, where the splitting rule actually appears, and made it concrete: $m = l-1$ leaves an empty sum on the left rather than needing $l \leq m < u$ as a side condition
- said outright that the recursion reaches every finite $n$ and no infinite bound, which is why $\sum_{n=1}^{\infty}$ is a different object rather than a longer sum of the same kind
- verified 255 pages with clean wiki lint and a successful production build

## [2026-08-29] revise | Sequence equality is up to re-indexing, not identical index sets

- the equality definition added earlier today required $I = J$ on the index sets. That is right for function equality and too strong for sequences: the list $1,2,3$ indexed from $1$ and the same list indexed from $0$ are different functions and the same list, which the page's own remark about mathematics counting from $1$ and computer science from $0$ already implies. User caught it
- the condition is an order-preserving match, a strictly increasing bijection $\sigma: I \to J$ with $a_i = b_{\sigma(i)}$. A shift of the starting index is $\sigma(i) = i-1$
- the increasing requirement is what a bare bijection would miss, since $(1,2,3)$ and $(3,2,1)$ have index sets of the same size and a bijection matching their values
- said when same size is sufficient, which is the reading the user proposed and is correct here. Every finite totally ordered set of size $n$ is order-isomorphic to $\{1,\dots,n\}$, and every infinite subset of $\mathbb{N}$ is order-isomorphic to $\mathbb{N}$ by listing it in increasing order. So for index sets drawn from $\mathbb{N}$, which is every sequence on the page, same size and order-isomorphic coincide
- said where it stops being sufficient, so the condition is not stated more weakly than it holds: $\mathbb{Z}$ has the cardinality of $\mathbb{N}$ and no increasing bijection to it, since one has a first element and the other does not, so a bi-infinite list is not a re-indexing of an ordinary one
- kept the function-equality statement as the strict reading and the position-by-position test as the working one, with the re-indexing discussion explaining when the two agree
- verified 255 pages with clean wiki lint and a successful production build

## [2026-09-08] ingest | Computer vision, the diffusion and autoencoder tracks from georgerowlands.ch

- captured `src:99d4a91e45`, `src:1bdf5336f0`, `src:a57317c40c` from the Hugo garden, byte-identical to `content/garden/ml/computerVision/{diffusion,autoencoders,gan}.md` by SHA256, and left untouched afterwards
- created 11 pages under `concepts/machine-learning/computer-vision/`, joining the existing [[vision-language-models]] and [[clip]]:
- **autoencoder track.** [[autoencoders]] (the bottleneck, reconstruction error, the infomax principle), [[linear-autoencoders]] (affine versus linear maps, the rank constraint, orthogonal projections, and the PCA theorem in full), [[variational-autoencoders]] (both ELBO derivations, the reparameterization trick, posterior collapse, beta-VAE)
- **adversarial track.** [[generative-adversarial-networks]] (the game written as one likelihood, the optimal discriminator, the Jensen-Shannon result, mode collapse) and [[wasserstein-gan]] (the disjoint-support failure, earth-mover distance, Kantorovich-Rubinstein duality, clipping versus gradient penalty)
- **diffusion track.** [[diffusion-models]] (DDPM end to end), [[stochastic-differential-equations]] (Ito SDEs, Euler-Maruyama, Langevin, Fokker-Planck), [[score-matching]] (Hyvarinen, NCSM, annealed Langevin, Anderson's reversal, the VP-SDE equivalence), [[denoising-diffusion-implicit-models]], [[conditional-diffusion]], [[latent-diffusion]]
- kept [[diffusion-models]] as one long page rather than splitting the forward process, the reverse process and the ELBO apart. Each part uses the others' notation continuously, the $\bar{\alpha}_t$ closed form is derived once and then used in all three, and a split would have forced the same unrolling to be re-derived on two pages. This is the deliberate exception in `CLAUDE.md`, the same test [[language-modeling]] failed
- kept the author's curated **Sources used** table on [[diffusion-models]]. It records which write-up each section leans on, which is provenance the vault has no other place for

### Corrections to the sources

- **the sampling noise term.** The DDPM sampling step was written $x_{t-1} = \mu_\theta(x_t,t) + \beta_t z_t$. The standard deviation is $\sqrt{\beta_t}$, not $\beta_t$, so the sampler as written injects the wrong amount of noise at every step. Corrected to $\sqrt{\beta_t}\,z_t$ and the reason stated on the page, since a reader implementing from the formula would get a silently broken sampler
- **the multi-level score-matching weight.** The combined NCSM objective used $\lambda(\sigma_k) = \frac{1}{\sigma_k^2}$. Under the page's own noise convention the score scales as $1/\sigma_k$, so the balancing weight is $\frac{1}{\sigma_k}$; the source's own justification, that $\lambda$ should make each term comparable in magnitude, is what gives it away. Corrected and explained inline
- **the divergence in the Fokker-Planck derivation.** $\nabla_X \cdot J(X,t)$ was expanded as $\sum_i \frac{\partial v_i(X)}{\partial x_i}$, summing the components of a velocity field that had not been defined, where the divergence is of the probability current $J$ itself. Corrected to $\sum_i \frac{\partial J_i(X,t)}{\partial x_i}$
- fixed the notation clash the vault's own conventions create: bold uppercase means a matrix here, so the SDE page writes the random process as plain $X_t$ and says so on the page rather than bolding it into a matrix

### Held back, and why

- five sections the source marks **skip for now** and leaves empty: Diffusion Transformers, LoRa, ControlNet, DreamBooth, and Super Resolution Diffusion Models. Empty placeholders, so nothing was lost by leaving them out
- the U-Net notes trailing [[latent-diffusion]] are sketch-level in the source; the backbone section carries what is there and no more

### Todo register

Carried forward rather than filled or dropped, per the standing instruction to go through them together.

*[[diffusion-models]].* Two "Actually show the calculations" markers, both on the reverse conditional: the closed form for the variance $\tilde{\beta}_t = \frac{1-\bar{\alpha}_{t-1}}{1-\bar{\alpha}_t}\beta_t$, and the mean that follows it. The results are stated and used; the completion of the square that produces them is not written out.

*[[autoencoders]] / [[variational-autoencoders]].* "Im not sure yet if this can be moved into the above section somewhere or if the VAE part should be a seperate page etc." Answered in one direction by splitting the VAE material onto its own page; whether the remaining part belongs where it sits is still open.

*[[generative-adversarial-networks]].* Five markers. Why the discriminator wants the objective high and the generator low, wanted as an intuitive example. Whether the two sections should be restructured as "the optimal discriminator" and "the optimal generator" (the first half of this is done, the generator section is still framed as what the generator ends up minimizing). A summary restating both players' losses side by side in their rewritten KL and JS forms. That mode covering generates data in regions with no support. Evaluation: that log likelihood does not track sample quality, and Inception Score, FID, and cross-testing as the alternatives. Plus "deconvolutions?" against DCGAN and a one-line StyleGAN note, both unexpanded.

- reused 35 source figures into `assets/{diffusion-models,stochastic-differential-equations,score-matching,denoising-diffusion-implicit-models,latent-diffusion,autoencoders,linear-autoencoders,variational-autoencoders,generative-adversarial-networks,wasserstein-gan}/`, renamed to lowercase-hyphenated, with every alt text rewritten to state the figure's point
- verified fidelity on the two pages flagged as heavily worked: every source display equation on the diffusion and autoencoder pages has a match on the ingested pages, checked by fingerprint after normalizing the notation conversions. The residue is merged restatements, not lost steps; restored one dropped substitution in the projection-eigenvalue proof once the check surfaced it

## [2026-09-10] ingest | Computer science, the algorithms and git notes from georgerowlands.ch

- captured `src:f1309d818c`, `src:98c2fc66e4`, byte-identical to `content/garden/cs/algd/analysisOfAlgorithms.md` and `content/garden/cs/git.md` by SHA256, and left untouched afterwards
- created a `computer-science/algorithms/` track with [[analysis-of-algorithms]] (why benchmarking answers the wrong question, which operations get counted, the growth hierarchy), [[solving-recurrences]] (telescoping, induction verification, the master theorem), and [[karatsuba-multiplication]] (the schoolbook $n^2$, then the 1960 divide-and-conquer result)
- created a `computer-science/tooling/` track holding [[git]]. It sits in its own track rather than at the domain root because the site renders a folder's own pages **above** its subfolders, which would have put a command reference above the two substantive tracks in the sidebar

### The asymptotic-notation material was already here

The source devotes three sections to $O$, $\Omega$ and $\Theta$. [[computational-complexity]] already carries all of it, and carries it more rigorously: the symbols are defined as sets with explicit quantifiers, little-o is included, and the linear-speedup and space-compression theorems *prove* that constant factors cannot matter rather than asserting it. Re-deriving that on a new page would have produced two competing definitions of the same three symbols.

So the source's sections were split by what each actually contributes:

- the framing (benchmarking is hardware-dependent, time versus space, which operations to count, the Sandy Bridge cycle counts and the SIMD caveat) went to [[analysis-of-algorithms]], which is the practitioner's view the theory page deliberately does not give
- the named growth hierarchy went to [[analysis-of-algorithms]] as a table, with the formal definitions linked rather than repeated
- the exponential-base question, why $3^n \in O(2^n)$ but $n^3 \notin O(n^2)$, went to [[analysis-of-algorithms]]. It is the one piece of the source's asymptotic material the theory page does not already answer
- the Big O worked example went to [[analysis-of-algorithms]] as a warning about thresholds, since correcting it is the whole of its remaining value
- telescoping, the master theorem, standard multiplication and Karatsuba went to the two new pages, and are new to the vault
- Big Omega and Big Theta were dropped as superseded, being weaker statements of definitions already on [[computational-complexity]]

### Corrections to the sources

- **the Big O example does not satisfy its own inequality.** The source claims $5n^2 + 3n + 7 \leq 6n^2$ for all $n \geq 1$. That reduces to $3n + 7 \leq n^2$, which is false at $n = 1$, $2$, $3$ and $4$, and first holds at $n = 5$. Its second pair, $c = 7$ with $n_0 = 1$, fails likewise and first holds at $n = 3$. Both thresholds corrected on the page, and the point the example was making (that $c$ and $n_0$ trade against each other) is kept and stated explicitly, since the correction strengthens rather than replaces it. The source's other example, $n^3 - n \leq 2n^3$, is correct from $n = 1$ because its lower-order term is subtracted
- **Big Omega is not the best case.** The source introduces $\Omega$ with "Big Omega is used to describe the best-case scenario of an algorithm". These are two independent axes: $O$, $\Omega$ and $\Theta$ bound a function from above, below, or both, while best, worst and average case pick *which input* of size $n$ the function measures. A worst-case running time has a lower bound as readily as a best-case one does, and lower bounds on worst-case time are exactly what complexity theory spends its effort on. The section was dropped as superseded, so the claim does not reach a page; [[computational-complexity]] already keeps the two axes apart
- **the general telescoping expansion has the wrong left-hand side.** Written as $T(n-k) = T(n-k) + k(2n) - 2\sum_{i=1}^{k-1} i$, which would force the added terms to be zero. It should be $T(n)$ on the left, as the substitution $k = n$ two lines later already assumes
- **the Karatsuba worked example describes a different calculation than it performs.** The prose sets up $23 \cdot 56$ with $n = 1$ and $a=2$, $b=3$, $c=5$, $d=6$; the derivation below it computes $62 \cdot 37$ with $a=6$, $b=2$, $c=3$, $d=7$. The arithmetic is right and the intro is stale, so the intro was corrected to match ($n = 2$, since the numbers have two digits)
- **telescoping does not solve Fibonacci.** The source's note reads "Doesnt work for all cases, like fibonacci. Solve using telescoping." The first half is right, the second is not: telescoping handles the subtract-and-conquer shape $T(n) = T(n-1) + f(n)$, and Fibonacci recurses twice on two different sizes. The page now says why the master theorem fails on it and points to the characteristic equation on [[recurrence-relations]]
- **`git add .` is described with its pre-2.0 behaviour.** The source says it stages new files and modifications but not deletions. Git 2.0 redefined `git add <path>` as `git add -A <path>`, so it has staged deletions for years, and the only remaining difference from `-A` is the path restriction
- **`git commit -a` is not `git add -A` followed by a commit.** The `-a` flag stages modifications and deletions of tracked files only, making it equivalent to `git add -u`. Untracked new files are silently left out. Both corrections are on the page in one warning callout, since the two together are how a file goes missing from a commit

### Written here, not in the source

Flagged because these are mine and have not been reviewed by the author.

- **the three master theorem cases.** The source builds the whole setup, the required form $T(n) = aT(n/b) + f(n)$ and the critical exponent $c_{\text{crit}} = \log_b a$, then says "the master theorem then determines the time complexity based on the following three cases:" and stops. The section promised three cases and gave none, so shipping it as written would have left a broken page. The three cases, the regularity condition on case 3, and three worked applications (binary search, merge sort, Karatsuba) are written here
- **why there are exactly three cases**, argued from the recursion tree: level $i$ holds $a^i$ subproblems of size $n/b^i$, so the leaf work grows as $n^{c_{\text{crit}}}$ against a root cost of $f(n)$, and the three cases are the three ways that comparison resolves
- **the `git switch` and `git restore` note.** `git checkout` does two unrelated jobs and one of them silently discards uncommitted work; Git 2.23 split them
- **the honest Karatsuba recurrence.** The source counts only multiplications, giving $T(2^k) = 3T(2^{k-1})$. Including the $\Theta(n)$ of additions and shifts gives $T(n) = 3T(n/2) + \Theta(n)$, which lands in master-theorem case 1 and returns the same $\Theta(n^{\log_2 3})$, so the additions are genuinely free

### Held back, and why

- **Average Case Analysis**, two sentences in the source ("Using probability to find the average case time complexity of an algorithm. Seems annoying." and the claim that quicksort averages $O(n \log n)$). No argument, no derivation, and quicksort has no page here yet
- **Amortized Analysis** and its **Accounting Method** subsection, both headings with no body at all

### Todo register

- *[[solving-recurrences]].* The three master theorem cases and their examples are written by me, not by the author, and are the first thing to check when we go through these together.
- *Average case analysis.* Wants the quicksort argument that the source names and does not give, which in turn wants a quicksort page.
- *Amortized analysis.* Empty in the source. The accounting method, the potential method, and the dynamic-array doubling example are the standard content.

### Figures

- **the five figures the source references do not exist.** `algdGrowthFunctions.png`, `algdBigO.png`, `algdMultiplication.png`, `algdKaratsuba.png` and `algdAsymptoticNotations.png` are referenced from `analysisOfAlgorithms.md` but are absent from the garden's `assets/`, `static/` and `public/` trees, so they are broken on the live site too
- authored three replacements rather than dropping the illustrations. `karatsuba-multiplication/long-multiplication.svg` and `karatsuba-multiplication/karatsuba-split.svg` are schematics, so they are hand-authored SVG. `computational-complexity/asymptotic-bounds.png` plots real functions, so it is rendered by a one-time matplotlib script with every $n_0$ solved for rather than placed by eye, per the no-hand-drawn-plots rule
- `solving-recurrences/master-theorem-cases.svg` is new, showing the recursion tree beside the three work-per-level profiles
- the growth-function comparison the source wanted already exists as `computational-complexity/growth-rates.png`, so [[analysis-of-algorithms]] links to that page rather than duplicating the plot
- reused the 8 git figures into `assets/git/`, renamed to lowercase-hyphenated, with every alt text rewritten to state the figure's point
- also embedded `asymptotic-bounds.png` into [[computational-complexity]], which had definitions of $O$, $\Omega$ and $\Theta$ but no picture of them
- verified 270 pages with clean wiki lint and a successful production build

## [2026-09-10] revise | The missing algorithm figures, recovered from the Nextra archive

- the five `algd*` figures reported missing earlier today are present in `georgerowlands.ch-main`, the older Next.js/Nextra version of the garden, under `public/cs/`. The Hugo copy in the workspace is a partial migration of that archive and did not carry them across, which is why they resolve to nothing on the live site
- imported `algdMultiplication.png` as `assets/karatsuba-multiplication/four-digit-products.png` and embedded it in [[karatsuba-multiplication]]. It is the author's own hand-worked $62 \cdot 37$, with $a$ and $b$ written above $62$, $c$ and $d$ above $37$, and each partial-product row labelled $b \cdot d$, $a \cdot d$, $b \cdot c$, $a \cdot c$. It is placed where the four products of the naive split are counted, since that is exactly what it shows
- it also settles this morning's correction independently: the figure's own labelling is $a=6$, $b=2$, $c=3$, $d=7$ on $62 \cdot 37$, which is what the derivation computes and not what the stale prose intro claimed
- **did not import the other four.** Each was checked rather than assumed:
- `algdKaratsuba.png` diagrams the $(a+b)(c+d)$ variant of the trick, while the page's text and derivation use the author's $(a-b)(d-c)$ variant. Embedding it beside a formula it does not match would mislead; the `:::info` callout on the page already records that both groupings work
- `algdBigO.png` and `algdAsymptoticNotations.png` are schematic sketches with label errors: the bound is written `0(g(n))` with a zero rather than $O$, one panel reads $\Omega(g(n))^n$ with a stray exponent, and the threshold is marked $n^1$ rather than $n_0$. The computed `asymptotic-bounds.png` added earlier today covers the same ground with every threshold solved for
- `algdGrowthFunctions.png` is a schematic growth-rate sketch. `computational-complexity/growth-rates.png` already plots the same hierarchy from real computation on a log scale, with wall-clock reference lines
- verified 270 pages with clean wiki lint and a successful production build

## [2026-09-10] ingest | Graphs, the foundational half of the graphsNetworks track

Source is `georgerowlands.ch-main`, the older Next.js/Nextra version of the garden, which holds 183 computer-science files the Hugo rewrite never carried across. Captured all 19 `cs/algd/graphsNetworks/*.mdx` as 19 of my earlier notes, byte-identical by SHA256, and ingested the first six. On the user's instruction the language and tooling clusters (c, cpp, csharp, javaScript, patterns, java, kotlin, python, make, aws) are left in the archive for now.

- created a `computer-science/graphs/` track with [[graphs]], [[walks-paths-cycles]], [[connected-components]], [[storing-graphs]], [[breadth-first-search]], [[depth-first-search]] and [[topological-ordering]]
- split `graphs.mdx` three ways rather than shipping one 23 KB page. Core definitions and graph types stayed on [[graphs]]; the movement vocabulary and the tree/forest material went to [[walks-paths-cycles]]; components went to [[connected-components]]. The source's own subgraph section is a note to itself reading "define what is a subgraph. then also use this below to define connected components, paths and cycles etc.", with the actual definition buried later under Connected Components, so moving it to the front follows the author's stated intent rather than overriding it

### Corrections to the sources

- **adjacency is not an equivalence relation.** The opening paragraph of `graphs.mdx` says the relation of two vertices being adjacent "is an equivalence relation, so it is reflexive, symmetric and transitive". It is symmetric and neither of the others. Reflexivity would require a self-loop at every vertex, which the very next sentence excludes; transitivity fails in the page's own example, where Bob is adjacent to Alice and Alice to Urs while Bob and Urs are strangers, which is the entire point of a friendship graph. The relation that is an equivalence relation is reachability, and its classes are the connected components, which the source itself states correctly further down. Corrected in a `:::warning` on [[graphs]] and used as the foundation of [[connected-components]], since the component partition depends on getting it right
- **the example graph's vertex set omits a vertex it later relies on.** $V$ is given as five names while the rendered graph has six nodes, and the text then calls the sixth, John, the isolated vertex. The stated order of $5$ is likewise the count without him. Corrected to six on both counts, and the edge set rewritten with names instead of the numeric ids it silently switched to
- **the cycle definition cannot be satisfied.** Given as a closed walk with $4 \leq k$ and $v_i \neq v_j$ for all $i \neq j$, which contradicts the $v_1 = v_k$ that makes it closed. The distinctness has to stop before the last vertex, $v_i \neq v_j$ for $1 \leq i < j \leq k-1$
- **what is even about a closed walk.** The source says the start and end vertex "are incident to an even number of edges". Incidence is a property of the graph, and a closed walk can pass through a vertex of degree three. The even quantity is the number of traversals the walk makes at each vertex, since it leaves as often as it arrives. The degree version of the statement belongs to Euler circuits
- **acyclic defined via paths is vacuous.** "A graph is acyclic if for every vertex $v$ there is no path from $v$ to $v$" holds for every graph whatsoever, because the page defines a path to have distinct vertices, so no path returns anywhere. Defined via cycles instead
- **the adjacency matrix indexing contradicts the page's own figure and code.** `storingGraphs.mdx` states the edge from $x$ to $y$ lives at `G[y][x]`, but its weighted-matrix figure reads row-as-source, and the BFS and DFS listings both index `graph[node][i]` with the row as the source. Standardized on `G[x][y]`, row as source, which is what two of the three already did
- **`$G \eq G^T$`** is not a LaTeX command and would have failed the KaTeX build. It is `\neq`
- **the DFS cycle test rejects valid DAGs.** The topological-ordering listing treats any already-visited neighbour as a cycle. On $1 \to 2$, $1 \to 3$, $2 \to 3$ the DFS finishes $3$ through $2$ and then meets it again from $1$, clearing the result although the graph is a DAG. A cycle is a **back** edge specifically, an edge into a vertex whose call is still open, which needs three states rather than a boolean. Rewritten with a three-state array and explained in a `:::warning`. The same listing also ran a single DFS from one start, so it could not order a DAG in several pieces; it now loops over all vertices
- **Kahn's algorithm is described with sinks and implemented with sources.** The prose says to find the sinks and remove edges leading into them, while the code queues in-degree-zero vertices, which are sources, and the figure caption says sources too. Described with sources to match, with the sink variant recorded in an `:::info` as the mirror image that yields the ordering reversed
- **`queue.enqueue` and `queue.dequeue`** are not methods on Java's `Queue`; the listing needs `add` and `poll`
- **the pre/post timestamp counter is passed by value.** `dfs(..., int time, ...)` increments the callee's copy, which is discarded on return, so the numbers repeat and the intervals overlap. The counter must be shared state. Corrected to a field and flagged, since the code looks right and silently is not
- **the forward-edge explanation is the wrong way round.** For a forward edge $(u,v)$ with $v$ a descendant of $u$, the shortcut runs from $u$ to $v$, not "from $v$ to $u$" as written
- **the iterative DFS does not reproduce recursive DFS order.** Marking each neighbour visited as it is pushed, which is correct for BFS, commits to a vertex while it is still buried under later pushes. Recursive DFS decides at the moment it descends, which corresponds to marking on pop. Rewritten to mark on pop and skip duplicate stack entries, with the reasoning in a `:::warning`
- **in-order is a binary tree notion**, not merely a tree one: it needs a distinguished left and right subtree. The source says it "only works if the graph is a tree"
- two markdown slips fixed: an unclosed `**Source:` bold marker, and a constructor named `GraphI` inside a class named `UndirectedUnweightedGraph`

### Written here, not in the source

- **the interval characterization of edge types.** The source says edges can be classified "by analysing the intervals of each node that is spanned by the pre and post times" and then does not say how. The author's own scanned working, embedded on the page, derives it. Written out as a table on [[depth-first-search]], together with the nesting lemma that makes it work: two intervals are either disjoint or one contains the other, never partially overlapping, because a call cannot return while a call opened inside it is still running
- **that undirected graphs have only tree and back edges**, since a would-be forward edge is a back edge viewed from the other end and a cross edge cannot arise
- **a per-operation cost table** for the three representations on [[storing-graphs]], and the observation that the sketched `addEdgeTo` guards duplicates with a linear `contains`, making graph construction $O(m \cdot \deg)$ rather than $O(m)$
- **why BFS gives shortest paths** on unweighted graphs, and exactly where that stops once weights differ
- **condensation** on [[connected-components]]: contracting each strong component yields a DAG, which is the usual reason to compute them
- **the handshaking lemma's directed form** $\sum_v \deg_{\text{in}}(v) = \sum_v \deg_{\text{out}}(v) = |E|$, and the completion of the odd-degree argument, which the source states as an equation without the parity step that finishes it

### Todo register

Carried forward rather than filled.

- *[[depth-first-search]].* Tarjan's bridge-finding algorithm, marked "Add Tarjan's bridge finding algorithm and the idea behind it" in the source. Also the strongly-connected-components algorithms, which the source leaves at one sentence. Both are named and their cost given; neither is worked through, and a `:::note` on the page says so.
- *[[storing-graphs]].* The edge-list implementation, marked "Implement this". And the adjacency-list listing, marked "Is this really correct and they way I want it?" - it is not, and the `:::warning` on the page says why, but the corrected version is a rewrite to do together rather than a patch.

### Figures

- reused 16 of the 17 figures these six sources reference, into `assets/{graphs,walks-paths-cycles,connected-components,storing-graphs,breadth-first-search,depth-first-search,topological-ordering}/`, renamed to lowercase-hyphenated, with alt text rewritten from the author's captions to state each figure's point
- **two more broken image references found**, both filename typos in the source: `grapshWalkTypes.png` for `graphsWalkTypes.png`, and `graphsDFSOderings.png` for `graphsDFSOrdering.png`. Both resolve to nothing on the live site
- did not embed `graphsWalkTypes.png`. It is a screenshot of a third-party lecture slide, chrome and page number included, whose content is a six-row table of walk types against repeated vertices, repeated edges, and open or closed. Reproduced as a real markdown table on [[walks-paths-cycles]] instead, which is searchable, theme-aware and legible
- the 33 interactive `<Graph>` components in this track carry their node and edge data inline as JavaScript objects and render through a vis-network widget the vault has no equivalent of. None of the six pages ingested here depended on one for an argument, so their content was written into the prose instead. The later pages in this track use them more heavily and will need those graphs rendered from their own data
- verified 277 pages with clean wiki lint and a successful production build

## [2026-09-10] revise | Storing graphs folded into the graphs page, and the widgets drawn with manim

- **[[storing-graphs]] is gone as a page**, its content now the **storing a graph** section of [[graphs]], on the user's instruction that it is worth knowing early and not big enough to stand alone. The three representations, the indexing convention, the sentinel choices, the per-operation cost table and the sparsity argument all survive; the two long Java class listings do not. Both were the ones the author had already flagged, one calling `super` with no superclass and an undefined `isDirected`, the other marked "Implement this", so nothing working was lost. Recorded here as a documented scope decision rather than an omission. The two figures moved to `assets/graphs/`, and the three inbound links now point at the section anchor
- **the interactive `<Graph>` widgets are now manim figures.** The source notes render graphs through a vis-network component with the node and edge data written inline in the MDX, which the vault has no equivalent of. They are now drawn in `manim-wiki`, whose figures already ship as transparent WebP sized for this site and whose palette survives both the light and dark mattes
- added `graph_of` to `manim-wiki/shapes.py`, beside the existing `digraph_of`. The two draw different things: `digraph_of` renders a **relation**, so every pair is an arrow and a symmetric pair merges into a two-headed one, while a graph page needs undirected edges as plain segments with no head at all, edge weights, lit vertices for marking a component or a tree, and names beside a dot rather than crammed inside a circle
- labels on named vertices sit on the side of the dot facing away from the drawing's centre, which is the one direction no edge can leave along. Placing them all below, as a first attempt did, ran three of the six labels straight through an edge
- five figures replace the five widgets: `friendship-graph` and `directed-likes` share one vertex layout so the undirected and directed readings of the same six people can be compared, with John accented as the isolated vertex; `weighted-cities`; `complete-graph`; and `acyclic-graph` on [[walks-paths-cycles]], laid out in levels so that every arc pointing downwards is what makes acyclicity visible
- the `<Image>` figures are unaffected and still come from the archive, since only the widgets needed replacing

## [2026-09-10] ingest | Shortest paths and minimum spanning trees

- created [[shortest-path]] and [[minimum-spanning-trees]] from `shortestPath.mdx` and `mst.mdx`, and reused their 17 figures into `assets/{shortest-path,minimum-spanning-trees}/`

### Corrections to the sources

- **the triangle inequality is misstated.** The source says it "states that the shortest path between two vertices is the direct path between the two vertices", which is usually false and is not what the displayed inequality says. $d(u,v) \leq d(u,w) + d(w,v)$ says that detouring through $w$ can never beat the best route, which is a claim about two options rather than about the direct edge
- **the optimal-substructure equation does not hold as written.** Given as $d(u,v) = d(u,v_i) + d(v_i,v_j) + d(v_j,v)$ for unquantified $v_i, v_j$, which is false unless both lie on a shortest path in that order. Replaced with the statement that every stretch of a shortest path is itself shortest, plus the relaxation equation the algorithms actually solve, $d(u,v) = \min_{(x,v) \in E}(d(u,x) + w(x,v))$
- **the Dijkstra listing does not compile and could not work.** `PriorityQueue<Pair>> pq` carries a stray angle bracket, and `pq.decreaseKey(...)` is called twice although `java.util.PriorityQueue` has no such method, there being no way to reach into its heap. Rewritten as the lazy variant, which pushes a fresh entry and discards stale ones on extraction, with a `:::warning` explaining why that is the usual Java workaround rather than a shortcut
- **Bellman-Ford overflows on unreachable vertices.** Adding an edge weight to the `Integer.MAX_VALUE` sentinel wraps to a large negative number and invents shortest paths to vertices that cannot be reached at all. Guarded, and the reason stated
- **the cycle property needs the heaviest edge to be unique.** Stated without that condition it is false: in a triangle whose three edges all weigh the same, every edge is a heaviest edge of the cycle and every spanning tree uses two of them. The exchange proof breaks exactly where it needs a *strictly* lighter replacement. Corrected, proved properly through the cut the removed edge leaves behind, and the tie case given as a `:::warning`
- **the cut property likewise.** "The minimum weight edge crossing the cut is part of the minimum spanning tree" holds for *every* MST only when that edge is unique; otherwise it is in *some* MST. Both readings now stated
- **the cycle-property proof was circular.** Given as "because $e$ can be replaced by any other edge in the cycle, the total weight would decrease", which assumes the replacement is lighter and that any replacement reconnects the tree. Replaced with the exchange argument
- **Kruskal's naive complexity is understated.** Given as $O(nm)$, but testing connectivity with a traversal costs $O(n+m)$ per edge across $m$ edges. With union-find the sort dominates at $O(m \log m) = O(m \log n)$
- removed a stray `graphsBellmanFordFirstRelax.png` left as literal text above the image it names, and the scratch outline at the top of `shortestPath.mdx` whose "the above example" referred to a graph on a different page. The diameter it defines is kept, with the reference repointed at the friendship graph on [[graphs]] where Michael to Karen really is the longest shortest path

### Written here, not in the source

- **Boruvka needs a tie-breaking rule.** With equal weights two components can each pick an edge in a way that closes a cycle, so the result is not a tree. Any consistent rule fixes it, such as breaking ties on the input edge order; having none is what breaks the algorithm. The source does not mention this
- **what separates Prim from Dijkstra**, since the two are structurally almost identical: Dijkstra keys a vertex by $d[v] + w(v,u)$ because it builds cheapest routes, Prim by $w(v,u)$ alone because it builds a cheapest tree and does not care how far the vertex is from the start
- **the `parent` array in Prim**, which is the bookkeeping the source's own note says is missing. The keys alone give the tree's weight; recovering the edges needs to remember which edge set each key
- **why Kruskal's skip rule is the cycle property**, since at the moment an edge is rejected every other edge on the cycle it would close has already been taken and is therefore no heavier
- **the exchange proof of the cut property**, which the source states and does not prove
- **why negative weights are harmless here** but fatal for shortest paths: a spanning tree has a fixed edge count and cannot go round a cycle to accumulate savings

### Todo register

- *[[shortest-path]].* A\*, listed in the source's outline and never written. The depth-first and DAG variants of unweighted shortest paths, which the source asks whether it is worth working through. How a Fibonacci heap achieves its bound, which the source says outright it does not know.
- *[[minimum-spanning-trees]].* The uniqueness proof, sketched in the source as "show that there are two edges that must have the same weight because of the cycle property". Boruvka's implementation, left open with the note that every implementation found uses union-find, which is correct and waits on a union-find page.

- verified 278 pages with clean wiki lint and a successful production build

## [2026-09-10] ingest | The rest of the graphsNetworks track

Completes the 19-file track begun earlier today. The remaining 12 sources became 15 pages, bringing `computer-science/graphs/` to 23.

- **weighted and structural**: [[all-pairs-shortest-paths]], [[eulerian-graphs]], [[hamiltonian-graphs]], [[traveling-salesman]], [[matchings]], [[graph-coloring]]
- **generalizations**: [[multirelational-graphs]], [[bipartite-graphs]]
- **network analysis**: [[connectivity]], [[centrality]], [[communities]], [[diffusion]], [[link-prediction]], [[network-reduction]], [[network-statistics]]
- `eulerHamilton.mdx` was split three ways at 32 KB, since Euler's degree criterion, the NP-complete Hamiltonian question and the TSP approximation results share almost no machinery. `multirelational.mdx` split in two, so that bipartite graphs and their projections stand where [[matchings]] and [[graph-coloring]] can point at them

### Corrections to the sources

- **$O(n^2!)$ is not $O(n!)$.** The Eulerian brute-force estimate claims the two are the same "as the factorial grows much faster than the polynomial". Permuting $n^2/2$ edges is vastly worse than permuting $n$ vertices, not equal to it
- **the Eulerian walk condition was restated as the tour condition.** After correctly giving zero-or-two odd-degree vertices for a walk, the source concludes "in general a pre-condition for a graph to have a Eulerian walk is that all vertices must have an even degree", which is the condition for a tour and excludes the interesting case
- **Floyd-Warshall's loop bound is off by one.** Running $k$ to $n-1$ and reading the answer off layer $n-1$ leaves one vertex permanently barred from being an intermediate, and the three-index array needs its last dimension sized $n+1$. The $O(n^2)$ two-index form is used instead, with the trap recorded
- **`Integer.MAX_VALUE` overflows in Floyd-Warshall**, as it did in Bellman-Ford: two absent edges sum to a large negative number that beats every real route. `Integer.MAX_VALUE / 2` leaves headroom
- **the triangle count divides by six, not three.** $\mathrm{tr}(A^3)/3$ counts the starting vertex but forgets that each triangle can be walked in two directions. On $K_3$ the source's formula reports two triangles where there is one, which is how it was caught
- **`\Bigunion` is not a LaTeX command** and would have failed the KaTeX build. The inclusion-exclusion statement around it also subtracted a set union from a number and carried a sign error; collapsed into the single alternating sum $\frac12\sum_S (-1)^{|S|}|W_S|$, which is what the source's own pseudocode already computes
- **the grid-graph parity argument only mentions one coordinate.** Adjacency flips the parity of $x+y$, not of $x$; as written the claim is false. Also restricted to $m,n \geq 2$, since a single row has no Hamiltonian cycle whatever its length
- **the hypercube induction skips a step.** Building a Hamiltonian cycle of $Q_{K+1}$ from one of $Q_K$ requires first deleting an edge to get a Hamiltonian **path**, then joining two copies of it. Taking the cycle directly, as the source does, does not close
- **Dirac's proof was circular in its ordering**, asserting $k < n$ from the absence of a Hamiltonian cycle and then concluding from $k = n$. Reordered into longest path, rotation, then connectivity forcing $k = n$
- **`$C_{max} = \argmax_v C(v)$`** gives the vertex, not the value. It is $\max_v C(v)$
- **eigenvector centrality "in an undirected graph most commonly the in-degree"** — undirected graphs have no in-degree; the sentence is about directed ones
- **$N[c] = \{a,b,d\}$** in the communities source, two lines after correctly defining $N[\cdot]$ as the closed neighbourhood. The closed neighbourhood of $c$ contains $c$
- **the average of local clustering coefficients is not the global clustering coefficient.** It is the Watts-Strogatz average clustering; the global coefficient is transitivity, $3 \times \text{triangles} / \text{paths of length two}$, and the two can disagree badly
- **link prediction uses open neighbourhoods.** The source writes $N[u]$ throughout while defining it as the set of neighbours. For an adjacent pair, $N[u] \cap N[v]$ contains $u$ and $v$ themselves, inflating every score by two and rewarding a pair for the edge being predicted
- **Soundarajan-Hopcroft's community indicator is a function of the summed-over neighbour**, not of the pair. As written, $f(w)$ returning 1 "if $u$ and $v$ are in the same community" makes the sum a constant multiple of the common-neighbour count
- **Menger's edge form asks for the maximum, not the minimum**, number of edge-disjoint paths
- **$K_n$ is $(n-1)$-connected**, not "$(k-1)$-connected" with $k$ undefined at that point
- **a bridge is a block that is not 2-connected**, so "blocks are always 2-connected" is not quite right; a block is a maximal 2-connected subgraph **or** a single bridge
- **the p-value is not the probability of a false positive.** It is $P(\text{data this extreme} \mid H_0)$, and turning it around needs a prior the test never supplies. Relatedly, $p > \alpha$ licenses "do not reject", never "accept $H_0$", which the source says in one place and contradicts in another
- **the monadic permutation test counts the wrong tail.** It counts shuffles with $r \leq r_{\text{observed}}$, which for a strong positive result is nearly all of them; the p-value counts $r \geq r_{\text{observed}}$. The source's own general description has it right
- **`0.0.4`** for $400/10000$
- **the timestamp counter is passed by value again**, this time in Tarjan's bridge-finding, with the same consequence as on [[depth-first-search]]. Also `boolean[] visited = new int[n]` and two unclosed methods in the same listing
- **Dijkstra, Kruskal and the Java listings generally**: three more listings would not compile, `List<List<Integer> graph` missing an angle bracket twice, and `graph.get(z)` indexing a vertex Johnson's algorithm never actually appended
- editorial: two bare YouTube URLs left inline, a stray `graphsBellmanFordFirstRelax.png` as literal text, an unclosed `**edge separator*`, an unclosed `- **Source:` marker, `Mengar` for Menger, and a broken markdown image `![balancedTriads](/cs/balancedTriads.png)` beside the correct one

### Written here, not in the source

- **that the source's closeness centrality is harmonic centrality.** The source notices its formula differs from Wikipedia's and networkx's and leaves the discrepancy unresolved. Summing reciprocals rather than inverting the sum is a named measure with a reason: it survives disconnection, where standard closeness collapses to zero for any vertex that cannot reach everything
- **why Prim and Dijkstra differ**, recorded earlier, and here **why the bridge and articulation-point conditions differ by an equality**: a back edge landing exactly on $v$ saves the edge but not the vertex, because the vertex is the thing being removed
- **the submodularity guarantee** for greedy spread maximization, $1 - 1/e$, which the source's greedy algorithm has but does not mention
- **Boruvka's tie-breaking requirement**, recorded earlier
- **the condensation of strong components**, the four-colour theorem's relation to the $6$-colourable degeneracy bound, and Whitney's $\kappa \leq \lambda \leq \delta$ chain stated as a chain
- **the Gray code reading** of the hypercube Hamiltonian cycle

### Todo register

Carried forward rather than filled, each marked on the page it belongs to.

- *[[shortest-path]]*: A\*, the DFS and DAG variants, how a Fibonacci heap achieves its bound.
- *[[minimum-spanning-trees]]*: the uniqueness proof, Boruvka's implementation.
- *[[all-pairs-shortest-paths]]*: why $h(v) \leq h(u) + w(u,v)$ holds, counting squares.
- *[[hamiltonian-graphs]]*: bitmask space savings, the Petersen graph.
- *[[centrality]]*: Katz centrality, PageRank, Brandes' algorithm, whether the star is maximally centralized for every measure.
- *[[communities]]*: clique-finding algorithms, redrawing the LPA figures, more than two clusters, LPA as semi-supervised labelling.
- *[[graph-coloring]]*: the relation of girth to chromatic number, Wigderson's algorithm and its name, Brooks' fourth case.
- *[[matchings]]*: whether a maximal matching is an edge dominating set, the $k$-regular construction for non-powers of two, graphs as unions of perfect matchings, the $(k,\ell)$-regular result.
- *[[link-prediction]]*: why Adamic-Adar takes a logarithm, worked visual examples.
- *[[diffusion]]*: why spread maximization is NP-hard.
- *[[network-reduction]]*: sampling, an inter/intra-edge example.

### Figures

- reused 38 supplied figures across the twelve sources, into per-page asset folders, renamed lowercase-hyphenated with alt text rewritten from the authors' captions
- **drew 14 more in `manim-wiki`**, replacing the interactive vis-network widgets: the multigraph and multirelational city pairs, the signed graph, the two-mode and event bipartite graphs with the projection, the department network with its local, global and ego views, the star and ring of Freeman centralization, the clustering-coefficient extremes, and the bridge-and-cut-vertices pair beside internally disjoint paths
- `graph_of` in `manim-wiki/shapes.py` grew three capabilities for these: parallel edges curved apart by a per-edge bend, per-edge colours so one drawing can carry two relations, and per-vertex colours so a network can be shaded by department
- **not every widget became a figure.** Several were near-duplicates differing only in edge labels, and the three bipartite projections are better served by one drawing plus a table comparing the simple, weighted and Newman weights on the same pairs, which is what [[bipartite-graphs]] does
- verified 293 pages with clean wiki lint and a successful production build

## [2026-09-10] ingest | The algorithms and data structures siblings

The remaining `cs/algd/` clusters from the Nextra archive: searching and sorting, trees, the root-level data structures, and dynamic programming. On the user's instruction `cs/theoretical/` was skipped, being a thinner duplicate of the vault's existing theory-of-computation track. Captured 58 sources as 58 of my earlier notes, byte-identical by SHA256, and ingested 34 of them into 21 pages.

- extended `computer-science/algorithms/` with [[searching]], [[elementary-sorts]], [[merge-sort]], [[quicksort]], [[counting-sort]], [[memoization-and-tabulation]], [[knapsack]], [[subset-sum]], [[sequence-alignment]], [[maximum-segment-sum]], [[jump-game]] and [[coins-in-a-line]]
- created `computer-science/data-structures/` with [[abstract-data-types]], [[linked-lists]], [[trees]], [[binary-search-trees]], [[avl-trees]], [[b-trees]], [[heaps]], [[hash-tables]] and [[union-find]]

### Structural decisions

- **`heapSort.mdx` folded into [[heaps]]** rather than given its own page. At 1.2 KB it is entirely about applying a heap, and separating it would have forced the sink operation to be described twice
- **`traversal.mdx` folded into [[trees]]**, for the same reason: the three orders are one paragraph each and belong beside the binary tree they traverse
- **`bubbleSort`, `selectionSort` and `insertionSort` merged into [[elementary-sorts]]**. The source builds each from the previous one's loop invariant, and that thread is the reason to read them at all; three pages would have severed it
- **`longestCommonSubsequence` and `editDistance` merged into [[sequence-alignment]]**. Same table, same traversal, different base cases, and the source itself introduces each in terms of the other
- **`linkedLists.mdx` opens with a note that the material should be split into abstract data types, data structures and implementations.** That split is done: the contracts and their cost tables are on [[abstract-data-types]], the structure on [[linked-lists]]
- **a slug collision forced a rename.** `dynamic-programming` was already taken by the mature reinforcement-learning page on planning in an MDP, so the algorithmic-paradigm page is [[memoization-and-tabulation]], named for its actual subject. The two are cross-linked, since RL planning is the same paradigm applied to the Bellman equations

### Corrections to the sources

Java that does not compile or does not work:

- **`compareTo` used as a boolean** in the binary search tree, `if (key.compareTo(node.key))`. It returns an int, and the near-miss `< 0` form silently searches the wrong subtree
- **binary search tree removal reassigns its parameter.** Writing `node = null` or `node = node.right` rebinds a local reference; the parent's field still points at the removed node, so the tree is never modified. Rewritten to return the new subtree root
- **`Integer[]` memo passed to an `int[]` parameter** in the memoized Fibonacci. The `null` test requires the boxed array, so the signature is what has to change
- **`canSumMemo` indexes the memo before the sign check**, throwing on the first negative remainder. Its `boolean[]` memo also cannot distinguish uncomputed from computed-false, so failures are never memoized and the claimed $O(nm)$ is not achieved
- **the jump game's window starts at `dp[j-2]`**, which reads `dp[-1]` on the first round. The source's own comment says it needs initializing to $-1$ and the code does not
- **`merge` declares `int[] A` and uses `arr`** throughout its body
- **`edgeMax = new int[n]`** in Kadane's algorithm, with no type
- **an en-dash inside Java**, `(m – 2)`, in the double-hashing step size
- **`Integer.MAX_VALUE` as infinity** overflows in the knapsack minimum-weight table, as it did in Floyd-Warshall and Bellman-Ford. Knapsack's third parameter is also named `value` while being used as the weight limit

Statements that are wrong rather than mistyped:

- **B-tree complexities are given as $O(\log(n) \cdot N)$**, which reads as $O(N\log n)$ and grows linearly in the data. The intended quantity is $\log_n N$, the height, which **shrinks** as the order grows. The difference between a base and a factor is the whole argument for using a B-tree
- **the source's "complete" tree is what is normally called perfect**, and its own [[heaps]] page then uses complete in the standard sense, allowing a partly filled last level. The heap depends on the looser reading: requiring perfection would restrict a heap to sizes $2^k - 1$. Split three ways into full, complete and perfect, with the clash recorded
- **"there are $|V|-|E|$ connected components in a graph"** holds only for a **forest**. A general graph can pack any number of edges into one component, and the count can go negative
- **"the number of levels is the height"** is off by one; a tree of height $h$ has $h+1$ levels
- **union is not $O(1)$** in union-find: it calls `find` twice first, so it costs exactly what a find costs. Only the linking is constant
- **path compression alone does not make find constant.** It gives amortized $O(\log n)$; the near-constant $O(\alpha(n))$ needs union by rank as well, and even then is not a constant
- **the collision product is the probability of *no* collision**, not of one. It falls as keys are added, which is the wrong direction for a collision probability, and the source's next line takes its complement
- **counting sort is called stable and in-place**; the scatter writes into a separate output array of size $n$. The naive version is not in-place either, needing $O(k)$, and worse, it discards the original items and rebuilds them from their values, which destroys any data the key ignores
- **the bubble sort closed form is given as $n^2 - n$**; it is $\frac{n(n-1)}{2}$, and the stated base case $T(1) = 1$ should be $0$ for a comparison count
- **"can we do better than $O(n)$ comparisons? The answer is yes"**, immediately before a proof that you cannot. The question being answered is whether linear search is optimal
- **$k \leq 0$ for $n = 2^k$** twice in the binary search induction, where $k \geq 0$ is meant
- **the AVL node bound $\mathrm{Fib}(h+1)-1$ is loose.** The exact minimum is $\mathrm{Fib}(h+3)-1$, giving $h \leq 1.44\log_2 n$. The weaker bound still proves the height logarithmic, so the source's argument stands; the constant is sharpened
- **the maximum segment sum prose says an all-negative array scores zero** while every implementation returns the largest single element. Whether the empty segment counts has to be chosen explicitly
- **O, Omega and Theta used as best, worst and tight markers** throughout the sorting tables, which is the same conflation corrected earlier on [[analysis-of-algorithms]]: those symbols bound a function, while best and worst case choose which input it measures
- editorial: "4 possible cases" after listing three in edit distance, a missing `\\` breaking an align block in maximum segment sum, `ggt` for `gcd`, and several bare YouTube URLs left inline

### Written here, not in the source

- **why the bridge and articulation-point conditions differ by an equality** was recorded earlier; here, **why binary insertion sort still cannot beat $O(n^2)$**: the movement, not the comparing, is the bottleneck
- **Hirschberg's algorithm** as the way to recover an alignment in linear space, since the source notes the two-row trick without saying what it costs you
- **why `mid = low + (high - low) / 2`** rather than `(low + high) / 2`, and the JDK bug that made it famous
- **why merging with `<=` rather than `<`** is what makes merge sort stable
- **why Floyd's construction is linear**, sketched from the level sum, since the source states the bound and links a video
- **the birthday-problem reading** of hash collisions, and that they become likelier than not at about $\sqrt{m}$ keys
- **the cache argument** for arrays over linked lists and for quicksort over heap sort, which the source raises only for heaps
- **that the subset sum page is really the unbounded variant**, since it permits repeats, which is coin change rather than classic subset sum

### Held back

- **six empty stubs**: `bloomFilters`, `greedyAlgorithms`, `primalityTesting`, `randomizedAlgorithms`, `radixSort` and `longestIncreasingSubsequence`, none longer than a line
- **`recursion.mdx`**, which is an SRTBOT outline from MIT plus four open questions and no prose. Worth returning to: the framework is a good one and belongs beside [[memoization-and-tabulation]]
- **`np.mdx`**, superseded. [[np-completeness]] and [[computational-complexity]] already cover verification, polynomial reduction, Cook's theorem and the reduction chain more carefully, and `np.mdx` marks most of its own claims with question marks. One correction is worth recording even though the page is not ingested: it describes a **non-deterministic algorithm as one with randomness in it**, which is a randomized algorithm. NP's non-determinism is guessing a certificate and verifying it, and that distinction is the definition of the class

### Todo register

- *[[searching]]*: interpolation search, exponential search and whether it is jump search.
- *[[merge-sort]]*: bottom-up and natural merge sort.
- *[[quicksort]]*: the expected $O(n\log n)$ proof, which the source says outright it does not know, and median of medians.
- *[[counting-sort]]*: whether counting sort is bucket sort.
- *[[trees]]*: Monte Carlo tree search.
- *[[avl-trees]]*: the $k$-th smallest search on an order statistic tree.
- *[[heaps]]*: a concrete demonstration of priority-queue instability, and the derivation of Floyd's linear bound.
- *[[abstract-data-types]]*: every implementation, and what a bag of words is in NLP.
- *[[union-find]]*: cycle detection.
- *[[memoization-and-tabulation]]*: the exercise showing Fibonacci's growth constant.
- *[[knapsack]]*: the reduction chain to SAT.
- *[[subset-sum]]*: `allSum`, and the tabulation versions of `howSum`, `bestSum` and `countSum`.
- *[[sequence-alignment]]*: the $O((n+r)\log n)$ LCS algorithm and the fixed-alphabet space bound.
- *[[jump-game]]*: the reachability version.
- *[[coins-in-a-line]]*: the dynamic program itself, which the source sets up and does not give.

- reused 82 supplied figures into per-page asset folders, renamed lowercase-hyphenated with alt text rewritten from the authors' captions
- verified 314 pages with clean wiki lint and a successful production build

## [2026-09-11] ingest | Streaming algorithms and near-duplicate detection

Two files from the archive's `ml/` folder, captured as `src:80c3c9be36`, `src:5cebff1261`, byte-identical by SHA256. Both were split, as the user expected.

- **`miningDataStreams.mdx` split four ways.** It is six unrelated algorithms sharing only a setting, not one topic: [[data-streams]] takes the stream model and the sampling material, [[sliding-window-counting]] takes DGIM, [[bloom-filters]] takes the filtering section, and [[counting-distinct-elements]] takes Flajolet-Martin together with the moments
- **`findingSimilarItems.mdx` kept whole** as [[minhash-and-lsh]]. Shingling, min-hashing and LSH are three stages of one argument, approximate the similarity cheaply and then avoid comparing most pairs, and splitting would have left three pages each explaining the other two
- the Bloom filter section resolves `algd/bloomFilters.mdx`, the 15-byte stub held back on 2026-09-10. Its actual content was in this file all along
- [[minhash-and-lsh]] went to `machine-learning/information-retrieval/` rather than the algorithms track, since it sits directly beside [[dense-retrieval]]'s approximate nearest-neighbour material and is the tool used for training-corpus deduplication. The four streaming pages are algorithms and went to `computer-science/algorithms/`

### Superseded, not ingested

- **`tfidf.mdx`**, checked at the user's request. The archive file is 117 lines whose final heading, `## BM25`, is the last line with nothing under it. [[sparse-retrieval]] is 29 KB and covers the same ground plus four term-frequency variants, cosine scoring, the short-query approximation, the inverted index, and roughly 270 lines on BM25 including saturating term frequency, document-length normalization, the variants and the BM25 IDF, with five worked examples. Its figures are already named `tfidf-term-frequency.png` and `tfidf-scores.png`, so even the archive's images were carried across in an earlier ingest. Nothing was left to salvage

### Corrections to the sources

- **a Bloom filter has no false negatives.** The source says the filter "aims to minimize the false negative rate" and marks both of its open questions as asking for the probability of a false negative. That probability is zero by construction, and the source's own next sentence says so. The quantity the extra hash functions reduce is the **false positive** rate, and the distinction is the only reason the structure is usable: a Bloom filter is deployed as a pre-filter whose negatives are trusted outright and whose positives are passed to an exact check
- **the Bloom filter's bit array is initialized to 1** in the source, having been correctly initialized to 0 two paragraphs earlier in the single-hash version
- **$s^{32}-1$ for the value range of four bytes**, in the shingle-hashing note, where $2^{32}$ is meant. The same key-slip appears in the stream page as **"$s^k$ distinct elements"** where $2^k$ is meant
- **averaging the exponents in Flajolet-Martin is biased.** The source computes the mean of the positions and exponentiates. The estimator is exponential in the averaged quantity, so the mean chases outliers; the standard remedy is median of means, which is what HyperLogLog refines
- **"just as we saw below"** pointing at the distinct-elements section that precedes it
- **DGIM's drop rule** is written as a block disappearing when "their end time is larger than $N$", where what is meant is older than $N$ positions behind the current time. The source's own todo flags the same confusion
- editorial: "whihc", "Instea", "beggining", "Confussed", and one worked example left as the literal text `......TODODODODODODODO`

Verified rather than corrected, since both looked worth checking: the reservoir sampling induction, whose step $(1 - \tfrac{s}{t+1}) + \tfrac{s}{t+1}\cdot\tfrac{s-1}{s} = \tfrac{t}{t+1}$ and conclusion $\tfrac{s}{t}\cdot\tfrac{t}{t+1} = \tfrac{s}{t+1}$ are both right; the naive-sampling flaw, whose estimate $\tfrac{d}{10s+20d}$ really is the true $\tfrac{d}{s+2d}$ divided by ten; the DGIM error bound $\tfrac{2^{r-1}}{2^r-1}$; and both surprise-number examples, $910$ and $8110$.

### Written here, not in the source

- **the min-hash collision property**, $\Pr[h_{\min}(A) = h_{\min}(B)] = \mathrm{sim}(A,B)$, with its one-line proof. The source marks min-hashing with "can explain a lot of things for min hashing I think, as seems very popular" and never states the property. Without it the section describes a procedure with no reason to work, which is the same call made for the master theorem's three cases on [[solving-recurrences]]
- **the Bloom filter false positive rate** $(1 - e^{-km/n})^k$ and the optimal $k = \tfrac{n}{m}\ln 2$, since the source poses sizing as an open question and the structure cannot be deployed without it. Both of the source's own questions are still worth working through together
- **that a Bloom filter cannot support deletion**, and why a counting Bloom filter is needed for it
- **the LSH S-curve** $1 - (1-s^r)^b$ and its threshold $(1/b)^{1/r}$, which the source leaves as "the s curve"
- **the trailing-zeros presentation** of Flajolet-Martin, noted as equivalent to the source's exponential-hash framing
- **the general lesson from the sampling flaw**: sample the entity the query groups by, not the records. The source demonstrates the trap on one example without drawing it out

### Todo register

- *[[data-streams]]*: the bucket-sampling probabilities the source wants worked out, and finding frequent items in a sliding window.
- *[[sliding-window-counting]]*: a worked worst case exhibiting the 50% error, and the source's confusion about the end timestamp.
- *[[counting-distinct-elements]]*: the AMS method, which the source replaces with "confused by the algorithm".
- *[[minhash-and-lsh]]*: six markers, including a shingling example showing two documents a bag of words cannot separate, worked bit-vector and min-hashing examples with code, and whether Jaccard similarity and shingling deserve pages of their own.

- reused 8 supplied figures into `assets/{data-streams,sliding-window-counting,minhash-and-lsh}/`, renamed lowercase-hyphenated with alt text stating each figure's point. The Bloom filter and distinct-counting sections carry no figures in the source
- verified 319 pages with clean wiki lint and a successful production build

## [2026-09-11] ingest | Integer and floating-point representation

`computerArchitecture/workingWithNumbers.mdx` from the archive, captured as `src:b529c5c618` alongside the other eight files of that folder, all nine byte-identical by SHA256. It opens a new track, `computer-science/computer-architecture/`.

- **split in two.** [[integer-representation]] takes unsigned, sign magnitude, one's complement, two's complement and sign extension; [[floating-point]] takes binary fractions, fixed point and all of IEEE 754. The two halves share only the observation that a finite set of patterns has to stand in for an infinite set of values, and the floating-point half is three times the length of the other
- this is the file that was argued for first out of the remaining architecture material because it is what `float16`, `bfloat16`, the FP8 minifloats, quantization and mixed-precision training are all built on. The format table is extended with bfloat16 and the two minifloats for that reason, which is also the one place the source already reached forward into machine learning

### Corrections to the sources

- **quad precision is 128 bits**, not the "total of 32 bits" the source gives, which is what $1 + 15 + 112$ comes to and what the name says
- **double precision has a far wider range than single**, against the source's "doesn't offer much of a wider range then the single precision". Eleven exponent bits against eight move the largest finite value from about $3.4 \times 10^{38}$ to about $1.8 \times 10^{308}$. The claim matters because overflowing in `float32` and not in `float64` is the common case it denies
- **the guard/round/sticky cases use the opposite convention to the definitions above them.** The source defines the guard bit as the LSB of the result, matching its figure, and then lists cases ($0xx$ rounds down, $100$ is the tie, $101/110/111$ round up) that are correct only when the guard bit is the *first bit removed*, which is the other convention in circulation and the one its phrase "the bit before the guard bit" belongs to. Under its own definition $GRS = 011$ discards more than half and must round up while $101$ discards less than half and must round down. Restated in the figure's convention, with the rule $R \wedge (G \vee S)$
- **rounding up $1.1111\,1111_2$ gives $10.0000\,0000_2$**, not the $11.0000\,0000$ written in the renormalization warning. The conclusion drawn from it is right
- **truncation runs from float to integer**, not "from integer to floating point" as the source has it on round-toward-zero. Integer to float rounds to nearest
- **$p$ excludes the sign bit** in the $p.q$ fixed-point format, against the source's "(including the sign) bit". Its own formula puts the sign at index $p$ and its own figure labels the sign separately from a 17-bit integer part; $17.14$ only reaches 32 bits on the excluding reading
- **$\frac{x}{2^k}$**, not $\frac{x}{s^k}$, for the exactly representable binary fractions. Same key-slip as the two found in the data-streams file on 2026-09-11
- the source marks its round-to-even example "This part is not correct". It **is** correct: the four ties give $0 + 2 + 2 + 4 = 8$ against a true total of $8$, and always-rounding-up gives $10$. What needed qualifying was the implication, since ties-to-even does not preserve a sum in general, it removes the systematic upward bias, so that is what the note says instead of deleting the example
- editorial: the C snippet's smart quotes, which would not compile, and `$2^32$` for $2^{32}$. The printed output $2.00000000000000088818$ was reproduced before being kept

### Written here, not in the source

- **byte ordering**, whose heading in the source is empty. Little- and big-endian, and the boundaries where the choice becomes visible. Filled in rather than dropped so the page does not end on a dangling heading
- **two's complement as arithmetic modulo $2^n$** with the cut between $0111\ldots$ and $1000\ldots$, which is the reading that explains both why one adder serves signed and unsigned addition and why overflow wraps to the most negative value
- **why the exponent is biased**: so that positive floats compare correctly as unsigned integers. The source gives the ordering requirement but not the consequence
- **precision is relative**, each exponent step doubling the gap between neighbours, and the overflow/underflow/denormal reading of the range figure, which the source includes without saying what it shows
- **what the sticky bit is for**, that it records only whether anything was dropped below the round bit
- the bfloat16 and E4M3/E5M2 paragraphs beyond the source's one-line mentions: that bfloat16 is a truncation of `float32` so conversion is free, and that E4M3 is used for weights and activations where E5M2 is used for gradients

### Held back

- **`computerSystems.mdx`**. Four of its five sections are notes to self rather than prose: "blbabla silicon and moores law", "blabla amhdals law", "blabla high level, compiler assembler instruciton sets", and a todo listing CPU/Memory/IO. Only "Types of Computer Systems" is written, and a page on PC/server/supercomputer/embedded is not what this vault is for. The one thread worth having, the power wall forcing the shift to multicore and hence to Amdahl's law, arrives properly with the concurrency cluster
- **`memoryHierarchy.mdx`**, a 150-byte todo, skipped by agreement on 2026-09-10

### Todo register

- *[[floating-point]]*: the source opens `#### Addition/Subtraction` and `#### Multiplication` and leaves both empty. Exponent alignment and the catastrophic cancellation it can cause are the content, left open rather than invented
- neither page carries a source marker beyond those two empty headings

### Missing figures

`cs/archFramePointer.png`, referenced from `riscV/procedureCalls.mdx`, does not exist. The archive holds `cs/archFramePointer.jpeg` instead, so this one is a wrong extension rather than a lost file, unlike the five `algd*` figures and the two graph figures found earlier.

- reused 10 supplied figures into `assets/{integer-representation,floating-point}/`, renamed lowercase-hyphenated with alt text stating each figure's point
- verified 321 pages with clean wiki lint and a successful production build

## [2026-09-11] ingest | RISC-V

The six `computerArchitecture/riscV/` files, captured with the rest of that folder on 2026-09-11. Five pages in the `computer-architecture` track opened by the previous entry.

- **five pages, not six.** [[risc-v]] takes the overview, `pseudoInstructions.mdx` folded into it as a `## Pseudo-instructions` section. That file is 345 bytes, one paragraph and one screenshot, and a page of its own would have been a table with no argument around it. Same call as storing-graphs into [[graphs]] on 2026-09-10
- the other four are [[risc-v-arithmetic-and-logic]], [[risc-v-data-transfer]], [[risc-v-control-flow]] and [[risc-v-procedure-calls]], one per source file, since each carries its own worked examples and its own instruction table
- **three screenshots transcribed into markdown tables** rather than reused as images: the extension list, the register file, and the pseudo-instruction list. All three are pictures of text, so as images they were unsearchable, unselectable, and fixed to one theme. The two genuine schematics, `archLoadUpperImmediate` and `archFramePointer`, are reused as images
- `cs/archFramePointer.png` as referenced does not exist; the archive holds `archFramePointer.jpeg`. Copied from the `.jpeg`, so the figure is not lost after all

### Corrections to the sources

- **the two right shifts are swapped.** The source says "the arithmetic version fills the left with zeros where as the logical version fills it with the sign bit". It is the other way round, and the names say which: the arithmetic shift preserves arithmetic meaning, which is what needs the sign bit
- **`lwu` is not an `RV32` instruction.** The data-transfer table lists a load-word-unsigned beside `lhu` and `lbu`. A word already fills a 32-bit register, so there is nothing to zero-extend into; `lwu` exists only in `RV64I`. Dropped from the table
- **`sw x9, 46(x22)`** for `A[9]`, where the offset is $9 \times 4 = 36$. $46$ is not even word-aligned
- **constant folding happens at compile time**, not "at runtime" as the source says of the mask `(1 << 8) - 7`. The whole point of the optimization is that the running program never does the arithmetic
- **`RV32IG` is redundant and is not `RV32IMAFD`.** `G` already contains `I`, and `G` expands to `IMAFDZicsr_Zifencei`, so it also carries the control and status registers and the instruction-fetch fence. The source's own screenshot says so two paragraphs above
- **RISC-V dates from 2010, not 1981.** Berkeley's RISC project began in 1981 and produced RISC-I and RISC-II; RISC-V is the fifth generation of that line and where the numeral comes from
- **"the value that only consists of positive bits"**, for the all-ones mask that XOR uses to build a NOT. Bits are set or clear, not positive or negative
- **fewer and larger basic blocks**, not "as many big basic blocks as it can". The source's own example then reduces the block count, so the sentence contradicts the demonstration that follows it
- the pseudo-instruction screenshot glosses `ble{u}` as "branch if $\geq$", which describes the `bge` it expands to rather than the alias itself. Relabelled as less-than-or-equal
- **"we store the caller address in `x1`"**: it is the *return* address, the caller's next instruction, which is what `jal` writes there
- editorial: "registry" for register throughout, "makes us of", a `srli` cell missing its closing parenthesis, en-dashes for minus in the C listings, and a `printf` with smart quotes

Verified rather than corrected: the `swap` and `A[9]` listings, the `logical` and `arith` compiler outputs including $y \cdot 48 \to (3y) \ll 4$ and the mask folding to $249$, both `fact_while` shapes, and the whole recursive `fact` listing, whose base case does correctly pop the frame it pushed.

### Written here, not in the source

- **why the `lui`/`addi` pair is not simply additive.** `addi` sign-extends its 12-bit immediate, so a target constant whose low 12 bits have bit 11 set lands $4096$ low unless the upper immediate is incremented to compensate. This is the reason `%hi` and `%lo` come as a pair and the reason the source's own `la` pseudo-instruction carries a `+ D[11]`, which it reproduces without comment. The source's example happens to be safe because `0x500` has bit 11 clear
- **why the caller-saved/callee-saved split exists at all**, rather than one rule: saving everything is wasteful when most values are dead, saving nothing forces the caller to assume the worst, and two classes let the compiler pay only for what crosses a call
- **the branch offset's shift by one**, which buys a bit of reach because instructions are at least halfword-aligned
- **that conditionals compile to the inverted test**, since the branch is what skips the then-block
- **the 16-byte stack alignment** the calling convention requires, which both of the source's frames (`-12` and `-8`) violate for readability
- **that saved `old_fp` links the frames**, which is what a debugger walks to print a stack trace
- **that `RV32` uses only the low 5 bits of `rs2`** as a shift amount
- **load-store architecture** named as such, and one addressing mode noted as the same regularity argument the arithmetic page makes
- that `ble` in the basic-blocks listing is itself a pseudo-instruction, two paragraphs after the source says no such instruction exists, and that `mul` needs the `M` extension

### Held back

- the extension screenshot's **version and status columns**. They were a snapshot of a moving target and several are already stale; names, descriptions and instruction counts are transcribed

### Todo register

- neither the sources nor these pages carry open markers. `computerArchitecture` is now fully ingested apart from the two files held back in the previous entry

- reused 2 supplied schematics into `assets/{risc-v-arithmetic-and-logic,risc-v-procedure-calls}/`; 3 further screenshots became tables
- markdown tables cannot carry a `|` inside a code span: `\|` survives into the output as a literal backslash, and `&#124;` is what renders. Used in the logical-operation and pseudo-instruction tables
- verified 326 pages with clean wiki lint and a successful production build

## [2026-09-11] ingest | Link analysis and learning on graphs

Four files from the archive's `ml/` folder, captured as `src:7cc55d1338`, `src:3e3b3e152e`, `src:adf2e3f20a`, `src:4fec85112d`, byte-identical by SHA256. These are the roughest sources ingested so far: none is prose, all four are lecture notes in fragments, and three of them contain sentences like "makes no sense", "whyyy wtf" and "The above is very weird. I don't understand it."

- **`pageRank.mdx` and `linkAnalysis.mdx` merged** into [[pagerank]]. They are the same lecture taken twice: the same flow formulation, the same column-stochastic matrix, the same dead ends and spider traps and teleports. `linkAnalysis` goes further, adding the block-stripe update, topic-specific PageRank, web spam and HITS; `pageRank` adds the personalized/recommender framing and the closing matrix-factorization line. Two pages would each have had to explain the other
- the merged page absorbs HITS and TrustRank as sections rather than becoming three pages. HITS is four sentences in the source and TrustRank two paragraphs, and both are defined *against* PageRank, so they read as its limitations answered
- **[[pagerank]] went to `computer-science/graphs/`** beside [[centrality]], which had marked PageRank as an open todo since 2026-09-10. That todo is now closed and the note on [[centrality]] rewritten to point at the new page, keeping Katz open
- **`gnn.mdx` split in two.** Its first half is classical label propagation, which predates neural networks entirely and became [[collective-classification]]; its second half is deep graph encoders and became [[graph-neural-networks]]. The file itself calls the first half "intermediate topic before moving to GNNs"
- **[[node-embeddings]] absorbs the matrix-factorization section** that sits at the end of `pageRank.mdx`, which is about embeddings and not about ranking
- opens a `machine-learning/graph-learning/` track for the three learning pages

### Corrections to the sources

- **the relational classifier averages the node with itself.** The source writes $P(y_v = c)$ on both sides of its update, inside the sum as well as outside. The summand must be $P(y_u = c)$, the neighbour's probability, or nothing propagates
- **the GCN self term is inside the sum.** The source writes $\sum_{u \in N(v)}\{h_u^{(k)}/|N(v)| + B_k h_v^{(k)}\}$, which adds the node's own contribution once per neighbour and so scales it by the degree. It belongs outside the sum, added once
- **$B_k$ is not a bias matrix**, as the source calls it, but a second weight matrix applied to the node's own previous embedding. A bias has no input attached
- **$N_R(u)$ is not a ball.** The source reads it as "the set of nodes that are within 10 hops", which for a length-10 walk is most of the graph and is exactly the enumeration the walks exist to avoid. It is the multiset of nodes the sampled walks actually stepped on
- **$\beta$ is the damping factor**, the probability of following a link. The source calls it "a teleporting factor" and then, in the same sentence, defines it as the probability of following a link
- **the label-label potential is not a probability.** The source calls $\phi_{uv}(y_u, y_v)$ "the probability of node $u$ having label $y_u$ and node $v$ having label $y_v$". It is a non-negative compatibility score that need not normalize; the joint is proportional to the product of potentials and priors, and it is that normalizer being expensive that makes message passing worth doing
- editorial throughout: "$/\psi(Y_i)$", "infetly", "absorob", "quieries", "spasity", "unfirom", and a trailing "q" on the file's last word

### Written here, not in the source

- **why the eigenvalue is 1**, which the source asks twice, once as "Perron-Frobenius????" and once as "largest eigenvalue which is 1 here, why?". A column-stochastic matrix has $\mathbf{1}^\top\mathbf{M} = \mathbf{1}^\top$ and cannot amplify the $\ell_1$ norm; Perron-Frobenius makes the eigenvalue simple and the eigenvector positive on an irreducible graph. Without this PageRank has no reason to be well posed
- **that the Google matrix is never formed.** The source presents $\mathbf{G}$ as the thing to solve and does not note that it is dense. The teleport term is rank one, so the iteration is $\beta\mathbf{M}\mathbf{r} + \frac{1-\beta}{n}\mathbf{1}$ with $\mathbf{M}$ kept sparse
- **why a restarting random walk is a good proximity measure**, against the source's "Random Walk with Restart. makes no sense". Co-visitation frequency folds in path count, path length, hub degree and link direction at once, where shortest path uses one route and undiscounted path counting lets long chains dominate
- **where the efficiency of random-walk embeddings actually comes from**, which the source asks and abandons: not the parameter count, which is unchanged, but that the $|V|^2$ similarity matrix is never formed and that the softmax normalizer is replaced by [[negative-sampling]]
- **why the dot product rather than cosine similarity**, also asked and unanswered: magnitude carries information the softmax uses, and cosine is the retrieval-time choice
- **skip-gram rather than CBOW**, asked directly
- **why the GCN self term exists**, asked as "Residual connection, self-transformation?". Self-transformation, and without it nothing of a node survives $K$ layers
- **where GraphSAGE fits**, asked twice. Not the classical message passing, but a generalization of the GCN layer: a choice of aggregator, concatenation instead of addition, neighbour sampling, and the inductive framing
- **synchronous versus asynchronous label updates**, which the source raises as "Not better to do them all at the same time???"
- **homophily and influence point in opposite causal directions**, which matters for anything beyond prediction. The source lists both as reasons the graph helps without separating them
- **permutation invariance as the design constraint** that rules out feeding adjacency rows to a dense layer, stated as the reason rather than as one drawback among three
- the anonymous-walk count for length 3 was verified by enumeration: $1212$, $1213$, $1231$, $1232$, $1234$

### Todo register

- *[[pagerank]]*: network flow as an alternative proximity measure, which the source raises as "dont know netowork flow lol"
- *[[node-embeddings]]*: the `## LINE` heading, empty in the source; and the $\varepsilon$/$\delta$ sample-complexity bound for how many anonymous walks to draw
- *[[collective-classification]]*: the belief propagation message update equation and its derivation, the part the source marks "I don't understand it"

- no figures in any of the four sources
- verified 330 pages with clean wiki lint and a successful production build

## [2026-09-11] ingest | Concurrency

Ten of the fourteen `cs/concurrentParallel/` files, captured as 10 of my earlier notes, all hash-verified. Eight pages in a new `computer-science/concurrency/` track. This is the cluster the user singled out as the one that clearly belonged here.

- **one page per source** for [[concurrent-programming]], [[threads]], [[locking]], [[java-memory-model]], [[lock-free-programming]] and [[safe-object-sharing]]
- **[[coordination-primitives]] merges three files**, `conditionVariables`, `synchronizers` and `interrupts`, as agreed. They are one subject read three ways: how a thread waits for a condition, the library objects that package that waiting, and how to stop waiting. Splitting them would have left each explaining the other two, and the interrupt page's lost-wakeup problem is only statable in terms of the condition-variable page's `notify`
- **[[actor-model]] keeps its Akka examples** although the Scala files were skipped. The Scala concurrency and STM pages are about Scala; this one is about the actor model and uses Akka to make it concrete, which is the only concretization the source has
- the material is Java-centric and stays that way. The three ideas that are not, interleaving and its combinatorics, happens-before, and compare-and-swap, are stated independently of the language before the API is shown

### Corrections to the sources

- **the three-lock blocking queue deadlocks.** `conditionVariables` offers it as one of two ways to build one. `wait()` releases only the monitor of the object it is called on, so a consumer that calls `notEmpty.wait()` inside a `synchronized` method keeps the `this` monitor and every producer blocks at the method entry. It is dead from the first empty `dequeue`. The failure is structural, since a monitor has one lock and one wait set, and it is the reason `Condition` exists, which the source's *second* implementation then uses without connecting the two
- **the lock-free queue's `pop` returns the dummy node's item**, which is `null` by construction, and tests `oldHead == null` for emptiness when the head is never null. The dequeue must return the item of the node *after* the head, which then becomes the new dummy. Its `put` is also missing two closing braces
- **`Thread.stop()` is an instance method**, not "the static function" the source calls it. Being callable on another thread is the whole point
- **the `AtomicStampedReference` deposit example does not compile**, having a stray semicolon inside the `if` condition and no body, so the retry loop never terminates
- **the `Lock` usage pattern declares the lock inside the method**, and inside a `synchronized` method at that. A lock constructed per invocation guards nothing
- **the synchronizers page pastes the `KeyValueStore` example twice**, once under read-write locks where it belongs and again under countdown latches where it is unrelated. The second copy is dropped as accidental repetition
- **an unmatched Akka message does not produce a `MatchError`.** Akka checks `isDefinedAt` before applying `receive` precisely so it does not throw; the message goes to `unhandled` and is published to the EventStream, which the source also says
- **Moore's original interval was revised.** The source's "about every year" is the 1965 figure; 1975 revised it to two years
- **`unsafe.compareAndSwap`** should be `compareAndSwapInt`
- editorial: "demon threads", "ReeentrantLock", "CoundDownLatch", "happend", "most lightly" for most likely, "when the timeout is excited", "guaranty", "double-edged" missing its sword, and a trailing stray `p` and an unclosed brace in the Akka listings

Verified rather than corrected: the interleaving count $\frac{(nm)!}{(m!)^n}$, which gives $20$ for two threads of three instructions and $369600$ for four; the six interleavings of the reordering example and the three $(a,b)$ pairs they permit; the `AtomicReference<Integer>` caching trap, which really can print $2$; and both `NumberRange` implementations.

### Written here, not in the source

- **why the two-`AtomicInteger` range is broken**, which the source calls "a bit tricky" without saying. From $(0,10)$, a concurrent `setLower(5)` and `setUpper(4)` both pass their checks against the old state and both succeed, leaving $(5,4)$
- **lock-free is not wait-free.** The source uses "lock-free" loosely; the guarantee is that *some* thread progresses, not every thread
- **why `notify()` is unsafe outside its two preconditions**, and what goes wrong when it is used anyway: a woken thread that cannot proceed while the one that could stays asleep, with no visible bug
- **what the bound on a blocking queue is for**: backpressure, so a fast producer is throttled rather than exhausting memory
- **why a `CyclicBarrier` is not a `CountDownLatch`**: it resets, and the waiting threads are the ones that trip it
- **why an unfair lock usually outperforms a fair one**, which the source presents as a neutral flag
- **the `ThreadLocal` leak on pooled threads**, and why `remove()` exists
- **why `java.util.Random` being thread-safe is the problem** rather than the reassurance it sounds like
- **the third deadlock party.** The source's global-ordering figure shows three threads in an x-y-z cycle, not two, which is worth pointing out since no two of them are in direct conflict
- **why the condition check must be a `while` loop**, spurious wakeups included, and priority inversion's medium-priority twist; and the actor model's two ordering guarantees restated as its version of happens-before
- **an interruption caught and not restored is swallowed**, since throwing clears the flag, which the source's own worked example shows without drawing the conclusion

### Held back

- **`executorFramework.mdx`** (12 KB), thread pools and the Java executor API. Not in the agreed scope, and it is API documentation more than concept. Its figure `concurrentExecutorFramework.png` is left in the archive with it
- **`scalaConcurrency.mdx`** and **`scalaSTM.mdx`**, skipped by agreement: they are about Scala, not about concurrency
- **`csharp/concurrency.mdx`**, same reason

### Todo register

- none of the ten sources carries an open marker. The Akka finite-state-machine section uses a `plantuml` fence, which is preserved verbatim and does not render here

- reused 37 supplied figures into seven asset folders. Two were renamed against their filenames: the source's `CountDownLatch1` is the starting-gun scenario and `CountDownLatch2` is the wait-for-completion one, which is the reverse of the order the prose introduces them, so they are stored under `countdown-latch-gate` and `countdown-latch-wait` respectively
- verified 338 pages with clean wiki lint and a successful production build

## [2026-09-11] ingest | Consistent hashing

The distributed-hash-table half of `cs/distributedSystems/distributedAlgorithms.mdx`, captured whole as `src:6948a178ab` and hash-verified. One page, the last item of the queue agreed on 2026-09-11.

- **[[consistent-hashing]] went to `computer-science/data-structures/`** beside [[hash-tables]], not to a distributed-systems track. It is the same abstraction with machines as buckets, and it is read here for sharded caches and replica placement rather than for peer-to-peer lookup. [[hash-tables]] now closes with a pointer to it
- **Chord kept on the same page** rather than split out. It is defined entirely as a refinement of the ring, its finger table only makes sense against the two extremes the source sets up first, and separating them would have left a page on routing with no ring to route over
- the source's first three sections, the distributed Euclidean, echo and election algorithms, are **not ingested**, by agreement

### Corrections to the sources

- **the second and third Java listings do not compile.** Both `createReceive()` chains end mid-builder with no `.matchAny`, no `.build()` and no closing brace. Terminators added
- **`between(hash, from, to)` is used three times and never defined.** It is the circular interval test, and the wrapped case where `from > to` is the entire reason it cannot be two comparisons. Written out in a note
- **the Chord lookup example does not belong to the network it is introduced with.** The text says "16 node Chord network (m = 4)", so IDs $0 \ldots 15$, and the walk then visits node $43$, which needs $m \geq 6$. The figure it refers to is not in the archive
- **"Key is between 2 and 10"** contradicts the same sentence's own parenthetical $1 < 5 \leq 10$. The step before it ends at node $1$, so $1$ is the consistent value
- **`$2^160$` and `$2^32$`** render as $2^1 60$ and $2^3 2$. Set as a table with the exponents braced
- editorial: "$\frac{n}{m}$keys" with no space, "Meaning the The i-th entry", "distrbibute", "initate"

### Written here, not in the source

- **why modular hashing fails**, which the source assumes. $h(k) \bmod m$ makes every key's destination a function of $m$, so a single node joining moves almost the whole dataset. Without that, the $\frac{n}{m}$ bound reads as an arbitrary target rather than as the thing being bought
- **`hashCode()` returns a signed int**, so about half of all keys hash below the $0 \ldots 2^{32}-1$ ID space the ring is defined over. The source's own first listing calls `msg.key().hashCode()` straight into `ceiling`
- **why Chord is logarithmic**: each hop at least halves the remaining distance, which is binary search performed by message passing, and the downward loop in `closest_preceding_node` is what takes the largest safe jump
- **what the three join invariants are each for.** The source lists them with "=> ensures correctness" and "=> keeps query operation fast" and does not draw the conclusion: correctness rests on one pointer per node, and everything expensive to maintain is an optimization that may lag without breaking anything
- **virtual nodes**, absent from the source and universal in practice. A uniform hash does not produce a uniform partition for small $m$, so each physical node is hashed to many points; this also makes heterogeneous capacity expressible
- **where this is used outside peer-to-peer**: sharded caches, session affinity, replica placement

### Todo register

- the source carries no open markers in this section

- no figures in the source, and the Chord lookup section refers to one that was never in the archive
- verified 339 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | Hypothesis testing and confidence intervals

`maths/probabilityStatistics/{hypothesisTests,confidenceIntervals}.mdx` from the archive, captured as `src:131df51ea1`, `src:8750add608` and hash-verified. The two largest un-ingested files in the garden, 59 KB and 33 KB, and the largest genuine hole in the vault: every evaluation claim in the machine-learning tracks leans on this material and there was nothing to link to.

- **six pages, not two.** `hypothesisTests` split three ways into [[hypothesis-testing]] (hypotheses, decisions, errors, level and power, the p-value, randomized tests), [[likelihood-ratio-test]] (the ratio statistic, Neyman-Pearson, the generalized version) and [[z-and-t-tests]] (one- and two-sample tests for a normal mean). The split is by argument, not by length: the first page motivates a test, the second says which test is optimal and why, the third applies it
- **the distribution material moved out of `confidenceIntervals`.** That file spends a third of its length defining the Gamma function, the chi-squared and Gamma distributions and the t-distribution before using them. Those became [[chi-squared-and-gamma-distributions]] and [[t-distribution]] in `distributions/`, beside the nine that were already there, leaving [[confidence-intervals]] to be about intervals
- both `asymptotics-inference` pages sit beside [[estimators]] and [[maximum-likelihood-estimation]], which the sources link to and which had been ingested earlier from the same garden

### Corrections to the sources

- **the source's Wilson-interval quadratic has no real roots.** Its discriminant is $(2S_n + \Phi^2)^2 - 4nS_n^2(1 + \frac{\Phi^2}{n})$, which expands to $(2S_n+\Phi^2)^2 - 4S_n^2(n+\Phi^2)$, a factor of $n$ too large in the subtracted term; at $s=6$, $n=10$ it evaluates to $-1742$. The correct term is $4(n+\Phi^2)\frac{S_n^2}{n}$, giving $51.64$ and the roots $[0.3127, 0.8317]$, which is exactly the interval the source itself quotes. Only the printed formula is wrong, and the interval is named here as the Wilson score interval, which the source does not
- **the paired t-statistic is reported as $8.3674$ and is $3.84$.** $S_Z/\sqrt{n} = \sqrt{13.0667/6} = 1.4757$ and $5.6667/1.4757 = 3.84$. Its formula is also garbled as $\frac{\bar{Z}}{S_Z - 0/\sqrt{n}}$, with the null value inside the denominator
- **the unpaired t-statistic is reported as $2.85$ and is $3.15$.** Every preceding quantity is right; $3/0.9524 = 3.15$
- **a sign error in the lower critical value.** The source gives $c_{(<)} = n\mu_0 - \sqrt{n\sigma^2}\,\Phi^{-1}(\alpha)$, which since $\Phi^{-1}(\alpha) < 0$ puts the threshold *above* the null mean and makes the level $1-\alpha$. The minus sign goes with $1-\alpha$, not with $\alpha$
- **$\beta$ denotes two complementary things.** It is defined as $\mathbb{P}_\theta(T \notin K)$ for the type 2 error and, a paragraph later, as $\mathbb{P}_\theta(T \in K)$ for the power. The power reading is adopted, since the worked example uses it, and the clash is flagged because the opposite convention is at least as common
- **the randomized test's decision rule contradicts its own formula.** The source says "if $T > c$, reject with probability $\gamma$", which gives level $0.893 \times 0.0547 = 0.0489$. Collecting the terms of its own equation shows the randomization applies to the boundary value alone, giving exactly $0.05$
- **the two-sided critical region is missing a minus sign**, written as $(-\infty, c) \cup (c, \infty)$, which covers the line. Its own p-value section later writes the two-tailed family correctly
- **the sample variance switches convention mid-page** between $\frac1n$ and $\frac{1}{n-1}$, with the same symbol $S^2$, and the t-test's computational form prints $\frac1n$ while its own number uses $\frac{1}{n-1}$
- **the CLT is stated without its $\sigma$**, and invoked where it is not needed: for a normal sample the standardized mean is exactly normal for every $n$
- **within-pair independence is assumed for paired data**, which is the assumption pairing exists to avoid. It gives $\mathrm{Var}[Z_i] = 2\sigma^2$; in general the covariance term subtracts, and that reduction is the whole benefit of the design
- **"the sample mean follows a t-distribution"**: the standardized sample mean does
- structural: the `\P`, `\L`, `\E` and `\V` macros the site defines but the vault does not; four empty markdown links; two derivations opening with $\mathbb{P}(c \leq \mu \leq c)$; a quantile definition truncated mid-expression at `\chi^2_{n-1, 1-\alpha/`; an unclosed `align*`; escaped underscores and brackets left over from MDX

Verified rather than corrected: the whole binomial power table for $n=10$, exactly; the likelihood ratio values $0.077$, $0.418$, $2.277$; both ostrich z-statistics and both t-statistics; the pooled variance $4.03125$; the sample variance $2798.21$; $\gamma \approx 0.893$ and that it yields level exactly $0.05$; the mean and variance intervals $[1090.81, 1221.69]$ and $[1223.45, 11590.23]$; and all six proportion intervals at $n=10$ and $n=100$.

### Written here, not in the source

- **why the alternative is one-sided**, which the source leaves as an open question. Excluding $\theta < \tfrac12$ puts all of $\alpha$ in one tail and buys power against the claim actually being made, at the cost of being blind in the other direction, which is why the direction must be fixed before seeing the data
- **what it means that the p-value ignores the alternative**, also left open. It measures incompatibility with $H_0$ only, is equally consistent with a real effect and a trivial one on a large sample, and cannot rank alternatives, which is why power, effect size and intervals are reported next to it
- **why the p-value is uniform under the null**, which is applying a variable's own CDF to itself, and why that is what makes "reject when $p < \alpha$" have the intended error rate
- **what the randomized-test condition actually says.** Collecting terms turns it into "always reject above $c+1$, reject at $c+1$ with probability $\gamma$", and $\gamma$ into the fraction of the way from the conservative level to the next one. The source records that it "seems very random and specific" and that it is unclear how it generalizes
- **the duality between intervals and tests**: the interval is the set of null values a two-sided test would not reject, which is why running two separate tests is not a substitute for one interval, as the source's ostrich conclusion does
- **why one degree of freedom is lost**, both probabilistically (the residuals sum to zero) and geometrically (projection onto the subspace orthogonal to the all-ones vector)
- **why $\bar{X}_n$ and $S^2$ must be independent** for the exact t-distribution, and that this is special to the normal
- **the three proportion intervals named and tabulated together** at both sample sizes, so that Wilson, conservative and Wald can be compared. The source computes all three and does not name any of them
- **Welch's t-test**, absent from the source and the software default, for when the two groups' variances differ
- **where the $\chi^2_2 = \mathrm{Exp}(1/2)$ coincidence stops**, since the source's phrasing suggests a general containment that does not hold
- the high-dimensional concentration of $\lVert \mathbf{Z} \rVert$ tied to weight initialization

### Todo register

- neither source carries an unresolved marker after this. The two open questions the source poses, about the one-sided alternative and about the p-value ignoring $H_A$, are answered on the pages rather than left in the register

- no figures in either source
- verified 345 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | The remaining maths gaps

The ten smaller files left in `maths/` after the hypothesis-testing entry, captured as 10 of my earlier notes and hash-verified. Eight pages, two existing pages extended, three files held back.

- **[[taylor-series]] and [[fourier-series]] close an open todo.** [[series]] carried the line "Taylor and Fourier series are both special power-series-style expansions ... and neither has a page here yet". Both now exist and that sentence is rewritten as two links
- **the power-series half of `taylor.mdx` went to [[power-series]], not to the Taylor page.** Its "Differentiation of Power Series" section is about power series in general: term-by-term differentiation, the same radius of convergence, uniform convergence on closed subintervals, and the proof that $c_k = f^{(k)}(x_0)/k!$. That belonged on the existing page, which had none of it, and it is what makes a power series its own Taylor series
- **[[rational-functions]] takes the one new sixth of `functionAnalysis.mdx`.** That file is a broad German survey of school calculus and almost all of it is already here: real functions, derivatives, monotonicity, curvature, extrema, inflection points, exponentials and logarithms, the fundamental theorem of algebra. Only polynomials-and-rational-functions, poles and their order, removable gaps, and behaviour at infinity had no page
- **[[queueing-theory]], [[trigonometry]], [[exponentials-and-logarithms]], [[numerical-integration]] and [[pseudorandom-number-generation]]** take the rest. Four of these sources are in German and are translated
- **three sources carried formula images.** The two M|M|s|c results and the two-state transition diagram, and the trapezoid-area formula, are transcribed into LaTeX rather than reused, on the same reasoning as the RISC-V screenshots on 2026-09-11: pictures of text are unsearchable and single-theme. Three genuine diagrams are kept

### Corrections to the sources

- **the Euler identity for sine is wrong.** `fourier.mdx` gives $\sin(nx) = \frac{1}{2}i(e^{inx} + e^{-inx})$, which is $i\cos(nx)$. It is $\frac{1}{2i}(e^{inx} - e^{-inx})$: the difference, not the sum, and $\frac{1}{2i}$, not $\frac{i}{2}$
- **the trapezoid rule's outer values are mislabelled.** $\Sigma_1$ is given as "the two outer values $(y_1, y_n)$"; they are $y_0$ and $y_n$, and $y_1$ is the first interior value carrying full weight. The source's own expanded sum $y_0 + 2y_1 + \cdots$ groups it correctly
- **$(ab)^c = a^b \cdot b^c$** in `expLog.mdx`, where both exponents are $c$
- **the LCG rescaling uses $b-1$ for the interval width $b-a$**, and reuses $a$ and $b$ for the interval endpoints when they already name the multiplier and increment. Renamed to $\alpha, \beta$ on the page to keep the two pairs apart
- **the limit of a rational function at infinity** is written with $\lim_{n\to\infty}$ for a function of $x$, gives the middle case as $\frac{a_n}{b_n}$ where the numerator's leading coefficient is $a_m$, and writes the divergent case as "$\frac{a_n}{b_n}\cdot\infty$" where the sign depends on the coefficients and on the parity of $m-n$
- **$c_{-n} = \frac{1}{2} = (a_n + i b_n)$** in the Fourier conversion table, with a stray equals sign
- **the square-wave figure is not the square wave.** `fourier.mdx` defines $f = \pm 1$ on the two halves of the period and supplies a figure of a rectangular pulse train, amplitude $A$ over width $\tau$ and zero in between. Different function, different coefficients; the figure is not reused
- editorial: "geeinigt" for "geeignet", "die wird approximieren", and the German sources' `\omega_0` left outside its math delimiters

Verified rather than corrected: the polynomial division $x^3-7x^2-10x+16 = (x-1)(x+2)(x-8)$, step by step; the LCG example's period of $3$ and that it fails two of Knuth's three conditions; the $\frac{e}{6!} < \frac{1}{240}$ bound; the M|M|1|0 stationary distribution, solved from the transition matrix the source's figure gives; and all of the M|M|s|c and Erlang-C formulas against their standard forms.

### Written here, not in the source

- **the square wave's coefficients, worked out.** The source sets up the split integral and stops. Evaluating gives $b_n = \frac{4}{n\pi}$ for odd $n$ and $0$ for even, so $\hat f = \frac{4}{\pi}(\sin x + \frac{\sin 3x}{3} + \cdots)$, and the $1/n$ decay is named as the signature of a jump discontinuity, along with the Gibbs overshoot
- **why the Fourier coefficient formulas are what they are**: the trigonometric family is orthogonal over a period, so each coefficient is a projection, the same argument as least squares with functions in place of vectors
- **why radians rather than degrees**, which the source presents as two equivalent conventions. $\frac{d}{dx}\sin x = \cos x$ is false in degrees, which is why every numerical library takes radians
- **why Pythagoras becomes $\sin^2 + \cos^2 = 1$** once the triangle is read as a point on the unit circle, and why that is what extends the definitions past $90°$ and makes them periodic
- **what the logarithm rules are for in this vault**: turning the product over observations in a likelihood into a sum, which is where log-likelihood and cross-entropy come from
- **the Lagrange remainder as the next term with the derivative moved**, which is what makes it usable, and that $n=0$ is the mean value theorem
- **Simpson's rule as fitting a parabola through three nodes**, $h^4$ against the trapezoid rule's $h^2$, where the source leaves two video links
- **Newton's iteration $x_{k+1} = x_k - f(x_k)/f'(x_k)$**, which the source motivates and then does not state
- **why $\mathbb{E}[W_Q]$ blows up hyperbolically** as load approaches capacity, since $\mu s - \lambda \to 0$, and what that means for provisioning. This is the one result from queueing theory worth carrying around
- **that maximal period is necessary and not sufficient** for an LCG, with the hyperplane structure of its outputs, and why the cryptographic warning generalizes to a weaker caution for simulation
- **where Taylor expansions are used downstream**: Newton's method as minimizing the second-order polynomial, gradient descent as the first-order one

### Held back

- **`probabilityStatistics/algorithms.mdx`** (9 KB). It is a **pure outline**, a bullet list of section titles and reminders with no written content: "Some sort of motivation why do it?", "Example of the die and coin flip", "Chernoff bound only works for binomial distributions and seems complicated". Every substantive item it lists is already a page here: probability spaces, the union bound, inclusion-exclusion, conditional probability, Bayes, independence, random variables, expectation, variance, and Markov, Chebyshev, Chernoff and Jensen on [[concentration-inequalities]]. Two items on its list have no page: **Wald's identity** and the **coupon collector** problem, and the outline has no content for either
- **`calculus/power.mdx`** (497 bytes), three sentences defining a power series, superseded entirely by [[power-series]]
- **`calculus/productOperator.mdx`** (18 bytes) and the empty headings throughout `trigonometry.mdx`, `numericalIntegration.mdx` and `functionAnalysis.mdx`
- **the inversion-method half of `simulating.mdx`**, superseded by [[constructing-random-variables]], which proves it in the more general form with the generalized inverse rather than requiring $F$ strictly increasing

### Todo register

- *[[trigonometry]]*: eight empty headings in the source, the laws of sines and cosines and one per function
- *[[numerical-integration]]*: Simpson's rule, two video links in the source
- *[[rational-functions]]*: Newton's method, stated in a note and worth a page of its own
- *unassigned*: Wald's identity and the coupon collector problem, listed in the held-back outline and covered nowhere here

- reused 4 supplied figures into `assets/{numerical-integration,trigonometry}/`; 4 further images were transcribed or dropped as mismatched or German-labelled
- verified 353 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | C systems programming

The eight files of `cs/c/systemProgramming/`, captured as 8 of my earlier notes and hash-verified, into a new `computer-science/systems-programming/` track. The cluster the user picked out as the one worth having from the language notes, and it earns the place: sockets, pipes, signals, pthreads and POSIX file I/O are the machinery under data loaders, distributed training and anything that talks to a device.

- **seven pages from eight sources.** `ipcWithPipes` and `posixIPC` merged into [[interprocess-communication]], because they are one subject: the source's own opening paragraph classifies pipes, FIFOs, semaphores and shared memory against each other, and its semaphore file is three pages long and defined entirely against the pipe material
- the other six are one-to-one: [[system-programming]], [[posix-file-io]], [[processes-and-signals]], [[sockets]], [[pthreads]], [[measuring-time]]
- the track sits beside [[concurrency|concurrent-programming]], which it deliberately leans on: [[pthreads]] defers to [[locking]] for why a mutex is needed and to [[coordination-primitives]] for condition variables, rather than re-deriving either in C

### Corrections to the sources

Eight of these are bugs in code the source presents as working.

- **the shared-memory example shares nothing**, and the source knows, marking it "TODOOOOOO an example that actually works". Three defects: `ftruncate(data, sizeof(int))` passes the integer $10$ where the descriptor belongs; the child assigns to the **local** variable rather than through the mapping, so `fork` gives it a private copy and the parent never sees it, which is precisely the mistake shared memory exists to prevent; and the mode grants read only while the object is opened `O_RDWR` and mapped `PROT_WRITE`. Rewritten and working, with the missing `munmap` and `close` added
- **the condition-variable example never wakes anybody.** It increments an `unsigned` count and *then* tests `count == 0`, which is false except on wraparound, so the broadcast is dead code and the waiter sleeps forever. The test belongs before the increment. It is the manual page's example with two statements transposed
- **`client_len` is used uninitialized** in both socket servers, declared `int` and passed straight into `recvfrom` and `accept`. That argument is value-result and must be set to the buffer size first; it should also be `socklen_t`
- **three listings print a buffer that was never terminated.** `read` and `recvfrom` return a byte count and do not null-terminate; passing the buffer to `%s` is undefined behaviour that appears to work when the stack happens to be zero
- **no socket listing unlinks its socket file**, so a second run fails with `EADDRINUSE`, which the source states in prose two paragraphs earlier
- **`wait(&status)` printed raw.** The status word packs exit-or-signal, the code and the signal number together; it needs `WEXITSTATUS`. It prints correctly for `EXIT_SUCCESS` by coincidence and would print $256$ for an exit code of $1$
- **Unix domain sockets do not use TCP or UDP.** The source says they "support both stream-oriented sockets with the TCP protocol and datagram sockets with the UDP protocol" and labels its examples accordingly. No protocol is involved; the kernel copies bytes locally, and `SOCK_DGRAM` over a Unix socket is reliable and ordered where UDP is neither
- **`ITIMER_PROF` counts user plus system CPU time**, not "system CPU time". The distinction is what makes it useful next to `ITIMER_VIRTUAL`
- **an orphan's parent PID becomes 1, not its own PID.** The source says "if a process dies it gets adopted by init so has the PID=1"; it is the process whose *parent* died that is adopted, and it is `getppid` that changes
- **Pthreads does not set `errno`.** It returns the error number. The source's "return 0 on success and add the errno on failure" garbles the one thing about the API that differs from the rest of libc
- **`fsync` is not `O_SYNC`.** Same durability, different timing: `O_SYNC` makes every write synchronous, `fsync` flushes on demand, and the gap between them is the whole design space of log durability
- `STDERR` for `STDERR_FILENO`; `%y` twice where `%Y` is meant; `ADDRINUSE` for `EADDRINUSE`; `pthrad_mutex_t`; a missing closing parenthesis in the `open` prototype; a missing semicolon after `struct tm`; "To find out urs you can type:" with no command; and the usual run of typos, "comminucation", "kategorie", "pseduoterminals", "indefinetly", "reffered"

### Written here, not in the source

- **zombie processes**, whose heading in the source is empty. What the stub is, why `wait` reaps it, why an unreaping parent eventually cannot fork, and why killing the parent clears them
- **why the three-level descriptor indirection matters**: the offset lives in the shared middle table, which is why two `open` calls have independent offsets while a `dup2`'d or inherited descriptor shares one, and that is what makes shell redirection work
- **why a pipe needs every write end closed** before `read` sees EOF, stated as the reason the closes are mandatory rather than tidy, and the `SIGPIPE`/`EPIPE` behaviour in the other direction
- **the pipe's bound as backpressure**, the same mechanism as a bounded blocking queue on [[coordination-primitives]]
- **why the parent must close both ends** in the `|` reimplementation, which the listing does and does not explain
- **signal handlers must be async-signal-safe**, why the flag idiom exists, and that the source's own timer example violates it with `printf`
- **`kill` with `sig = 0`** as the standard existence test for a PID
- **why `fork` and `exec` are separate calls**: the window between them is where a child rearranges its descriptors, and that window is what redirection and pipes are built from
- **the lifetime rules for pthread arguments and return values**, in both directions, and why the return value must be heap-allocated
- **a joinable thread nobody joins is a zombie**, tying `pthread_detach` to the process-level idea
- **`getaddrinfo` returns a list and the client must walk it**, which is what makes a program work on a dual-stack host
- **why user and system CPU time are reported separately**, as a diagnostic: computing, syscalling, or waiting
- **the datagram client never binds**, so the server cannot reply, which is the difference between the two example pairs and is not remarked on
- **`mktime` normalizes**, so day $32$ becomes the first of the next month
- **`ctime` and `asctime` return a static buffer** and are not thread-safe

### Todo register

- *[[interprocess-communication]]*: the source leaves "flock and fcntl system calls???" against file locks and has nothing on either
- *[[sockets]]*: the source opens by pointing at its own distributed-systems networking page for a deeper treatment. That file is outside the agreed scope, so the reference has nowhere to go

- reused 11 supplied figures into `assets/{system-programming,posix-file-io,processes-and-signals,sockets}/`
- verified 360 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | Design patterns

The thirteen files of `cs/patterns/`, captured as 13 of my earlier notes and hash-verified, into a new `computer-science/software-design/` track. The third of the three clusters chosen on 2026-09-11.

- **five pages from twelve sources**, grouped the way every patterns catalogue is: [[oop-design-principles]], [[creational-patterns]] (factory method, abstract factory, singleton, prototype), [[structural-patterns]] (composite, decorator), [[behavioural-patterns]] (strategy, state, observer, command, template method), and [[iterator]] on its own
- the grouping is deliberate. Most of these files are 1.5 to 3 KB and a page each would have been twelve cards; grouped, each page is an argument, and the `#anchor` links mean `[[behavioural-patterns#strategy]]` still resolves for lookup
- **[[iterator]] is separate** because at 7 KB it is not a card: it carries `ListIterator`, the removal contract, the modification counter and a full linked-list implementation, and it is the one pattern here that is also a language feature
- the pages lean on [[oop-design-principles]] throughout rather than repeating the reasoning, and on [[locking]], [[java-memory-model]], [[trees]], [[linked-lists]] and [[abstract-data-types]] where the sources link to their own equivalents

### Corrections to the sources

- **the abstract factory section calls itself the factory method pattern**, apparently copied from the section above it
- **the eager singleton does not compile**, written as `public static Singleton getInstance(){}` with a `return instance;` stranded after the closing brace
- **the `NewsChannel` observer calls a method that does not exist**, `this.setNews(...)`, on a class with only a private field
- **the command example breaks string literals across lines**, which Java does not allow, and the `Order` interface omits the `undo()` its own structure diagram declares and its own opening paragraph sells
- **the state machine listing has types welded to identifiers** throughout, `intdestination`, `booleanfirstClass`, `enteredMoney>= price`, which are copy-and-paste artefacts from a slide deck
- **the enum singleton is missing two closing braces**
- **the garbage collection advice is backwards.** The source notes that a singleton's static instance is never reclaimed and recommends a `WeakReference` or `SoftReference`. Never being reclaimed is the point: a config object that vanished under memory pressure and returned as a fresh instance would break the pattern's only guarantee and silently lose any state on it. Weak and soft references belong to caches, which have a different contract
- **`java.util.Observable` and `java.util.Observer` are deprecated**, since Java 9, not merely "often not recommended". The reasons are worth having: `Observable` is a class and so burns the single inheritance slot, it is untyped, and its ordering and thread-safety are unspecified
- **the ISP aside about strategy is not a contradiction.** The source adds "(which slightly contradicts the strategy pattern)" to interface segregation. A strategy interface is typically one or two methods, which is maximally segregated; the real tension is that it must be wide enough for algorithms not yet written, and that is a tension internal to the strategy pattern
- **one sentence contradicts itself**: "an iterator always holds the value of the next element, apart from at the beginning of an iteration, where it holds a reference to the first element". At the beginning those are the same element
- editorial: "frist", "Singelton" throughout, "interchangable", "easly", "similiar", "necessarly", "the the", "being to tight", "multliple", "cut of", "and implementation" for "an implementation"

### Written here, not in the source

- **why a static factory method forfeits the pattern**: it cannot be overridden, so subclasses cannot vary the behaviour, which is what the factory method exists for. The source states both facts and does not connect them
- **why state and strategy share a diagram and differ anyway.** A strategy is chosen from outside and the variants do not know each other; a state changes itself and the variants form a machine. The source notes the diagrams are similar twice and never says what distinguishes them
- **the holder idiom explained rather than just shown.** `LazyHolder` is not loaded until first referenced, and class initialization is already thread-safe by specification, so it is lazy and lock-free at once
- **why the decorator needs both relationships to `Component`**, is-a so it can stand in, has-a so it can delegate, which is what permits arbitrary nesting; and that `new BufferedReader(new InputStreamReader(...))` is the pattern in the standard library
- **the combinatorial argument for decorator**: a subclass per combination grows as the product of the options
- **that `Object.clone` skips constructors** and that `final` fields therefore cannot be given different values in a copy, which is the real reason copy constructors exist
- **that the fail-fast counter is not a concurrency guarantee**, being read and written unsynchronized; its real job is catching removal inside a for-each loop
- **the three details that carry the iterator implementation**: the two trailing pointers a singly linked list forces, why `mayRemove` makes two consecutive removes illegal, and why `remove` must refresh its own copy of the counter
- **what undo would actually cost** in the command pattern, since the source promises it and does not build it
- **the "safe" versus "transparent" composite trade-off named against the principles** it violates in each direction
- **template method against strategy**: inheritance versus composition, steps within one algorithm versus the algorithm whole, and the Hollywood principle

### Held back

- **`daoRepository.mdx`**, a 25-byte file containing only its title
- the `!theme purplerain from https://raw.githubusercontent.com/...` directives in two plantuml blocks, which fetch a stylesheet from the author's own site
- a marker in `iterator.mdx` asking for an animation of an iterator moving through a linked list

### Todo register

- *[[iterator]]*: the `## Spliterator` heading, empty in the source. A note says what it is for
- *[[behavioural-patterns]]*: undo for the command pattern, promised by the structure diagram and absent from the example

- reused 10 supplied figures into `assets/{oop-design-principles,creational-patterns,iterator}/`. The five SOLID images are demotivational-poster memes rather than diagrams and are kept for the same reason the one-CPU-digging meme was kept on [[concurrent-programming]] on 2026-09-11: the caption *is* the argument
- verified 365 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | The C language

The nine files of `cs/c/`, captured as 17 of my earlier notes and hash-verified. Seven pages, and the first of the language clusters the user asked for in full on 2026-09-12.

- **opens `computer-science/programming-languages/` as an area**, with `c` as its first track, so the remaining language clusters have somewhere to go that is not the concept tracks
- **seven pages from nine sources**, regrouped rather than mapped one to one. `controlFlow.mdx` is 1.6 KB opening "these work just as in many other languages so will not go into further detail" and became a section of [[c-language]]; the dynamic-memory half of `variablesDataTypes.mdx` moved to [[c-pointers-and-memory]] where it belongs; `arrays.mdx` and `strings.mdx` merged into [[c-arrays-and-strings]], since a C string *is* an array and the second file's whole subject is what happens when the terminator is missing
- the pages lean on the [[systems-programming|systems-programming]] track next door: [[c-file-io]] is explicitly the buffered layer over [[posix-file-io]], and [[c-language]] notes that POSIX is specified in C

### Corrections to the sources

Ten of these are in code the source presents as working.

- **`foo` returns a pointer to a dead local, and `main` then frees the stack.** The double-pointer example writes `int a = 5; *ptr = &a;` in a function, so the caller's pointer ends up at a stack address that ceases to exist on return, and `free` is then called on it. `ptr` is also undefined; the parameter is `p`. And the `malloc` in `main` leaks, since the pointer is overwritten. Rewritten to allocate inside the function, which is the pattern double pointers actually exist for
- **the prose says stack where it means heap.** Introducing dynamic memory: "we can create the object on the stack and then just return the address of the object". That is the bug above, stated as the technique
- **`free` is called on a string literal**, `free(word)` where `word = "foo"`
- **`fgetc`'s result is stored in a `char`.** The best-known bug in C file handling: `fgetc` returns `int` so it can distinguish all 256 byte values from `EOF`, and narrowing it makes the loop either never terminate or stop on a legitimate `0xFF`. The loop also prints the `EOF` value before exiting
- **`scanf("%s", str)` into a `char[100]`** with no width, which is an unbounded write and the classic remote exploit. `%99s`
- **local arrays are not zero-initialized.** The source states they are, and its own printed output shows `-410826608` for an uninitialized one two lines later. Only static storage and partially-initialized arrays are zeroed
- **the `qsort` comparator subtracts**, `*(int*)a - *(int*)b`, which overflows for extreme values and makes the sort produce garbage. `(x > y) - (x < y)` gives the same answer and cannot overflow
- **the pass-by-reference `swap` prints the pointers**, `printf(..., a, b)` with `%d` where `*a, *b` was meant, and explains the failure of the previous version as "due to functions in **java** being pass by value"
- **the `MAX` macro is missing its outer parentheses**, so `2 * MAX(x, y)` reparses into something that is not a multiplication. The source parenthesizes the arguments and not the body, which is half the discipline
- **the `const` pointer example comments out the wrong line** and misreports its own output: it marks `*pointer = &otherVal;` as the line `const` rejects, where the rejected line is `pointer = &otherVal;`, and annotates the result as `4` after setting it to `5`
- **the scope example is missing four semicolons** and says identifiers in a block "must be **ambiguous**", where it means unambiguous
- **`wchar_t` is not 16 bits and ASCII is not 256 values.** The source says a `char` holds 256 values "which corresponds to entries in the ascii table", which defines 128, and that `wchar_t` holds 65536 "which corresponds to unicode values", which has exceeded a million since 1996. Its wide-character listing also omits `<wchar.h>` and prints wide data through narrow `printf` with `%c` and `%S`
- **`short short` is not valid C**, offered alongside `long long` as a curiosity
- **double to float is not lossless.** "double to float is implicit as no data is lost": 52 mantissa bits into 23. The rule is about what the language makes you acknowledge, not about loss
- **`const int PI = 3.14;`** truncates to 3, and `const` is not "better for performance" than `#define`, which is substituted before compilation
- **`sizeof` returns `size_t`**, printed throughout with `%ld` rather than `%zu`
- structural: `#include "stdio.h"` with quotes for a standard header on a page that later explains the difference; `helloWorld.exe` run at a `foo@bar:~$` prompt; `struct DateTime` missing its semicolon; `strcpy` used without `<string.h>`; `case constant-expression-t2`

Verified rather than corrected: the enum arithmetic, `earth + 1 = 3` and `sunday = 11`; the `%c` with `65` printing `A`; the `MAX(++a, b)` double-increment reaching 7, which is well-defined because `?:` sequences; `strcmp` returning $-18$ as `'E' - 'W'`; the `strtol`/`strtod` remainders; and the `hellohello` output, which really is what a missing terminator produces given that stack layout.

### Written here, not in the source

- **why the last string prints `hellohello`**, which the source shows and does not explain: `char f[5] = "hello"` has no room for a terminator, so the string functions run into the neighbouring array. Flagged as undefined behaviour rather than as a result
- **the three storage durations named and contrasted**, which is the frame the source's scattered remarks about stack, static and heap were reaching for
- **how to read a pointer declaration**, right to left from the name, which settles the three `const` placements
- **why `calloc` takes two arguments**: it checks the multiplication for overflow, where `malloc(n * size)` wraps silently
- **why casting `malloc` is unnecessary in C** and can hide a missing `<stdlib.h>`, and why the habit comes from C++
- **`%n` as the mechanism behind format string attacks**
- **the bitwise-below-comparison precedence trap**, `a & b == c`, which is the row of the table worth memorizing
- **the two unrelated meanings of `static`**, file-local visibility on a global and persistence-between-calls on a local
- **`arr[i]` means `*(arr + i)`**, and therefore why `i[arr]` compiles
- **why `argv[argc]` is `NULL`** and the sentinel convention it shares with the string example
- **the one legitimate use of `goto`** in C, unwinding to a single cleanup label, since C has no destructors or `finally`
- **the `strto*` family over `ato*`**, because only the former can distinguish a parse failure from a legitimate zero
- **only the sign of `strcmp` and only the truthiness of `isalpha` are specified**; the $-18$ and the $2$ the source prints are glibc details, and testing for them is a portability bug
- **`isalpha((unsigned char)c)`**, since a negative plain `char` is undefined input
- **why standard error is unbuffered and standard output is not**, and why redirecting a program's output changes the order of its lines
- **what `remove` actually removes**: a name, not the data, which is why a program can delete a file it still has open
- **designated initializers and compound literals explained** rather than listed, and why the first makes adding a member safe
- **why C APIs take `struct thing *`**: structs are passed by value and copying a large one is real work
- **`fopen` with `w` truncates at open time**, before anything is written

### Todo register

- *[[c-arrays-and-strings]]*: four empty headings in the source, Searching, Copying, Concatenating and Tokenizing. A note names the functions each would cover and flags `strcpy` and `strcat` as the unbounded ones

- reused 1 supplied figure into `assets/c-pointers-and-memory/`. The format-specifier and operator-precedence images are tables of text and were transcribed into markdown instead, as with the RISC-V screenshots on 2026-09-11
- markdown tables again needed `&#124;` rather than `\|` for a literal pipe inside a code span, this time for the bitwise and logical OR rows of the precedence table
- verified 372 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | C++

The fifteen files of `cs/cpp/`, captured as 15 of my earlier notes and hash-verified. Eleven pages in `programming-languages/cpp/`, the largest language cluster in the garden at 82 KB and the one with the most genuine content.

- **eleven pages from fifteen sources**, grouped by subject rather than by file. `enums`, `unions` and `structures` join `variablesDataTypes` in [[cpp-types-and-variables]], since all four are about how data is laid out; `containers` and `strings` merge into [[cpp-containers-and-strings]]
- the rest are one to one: [[cpp-classes]], [[cpp-inheritance]], [[cpp-overloading]], [[cpp-pointers-and-memory]], [[cpp-copy-and-move]], [[cpp-templates]], [[cpp-standard-library]], [[cpp-stream-io]], [[cpp-functional]]
- the pages lean on the C track next door wherever C++ is doing the same thing differently, which is often: `new`/`delete` against `malloc`/`free`, streams against `FILE*`, `std::array` against the decaying C array

### Corrections to the sources

- **`Point p1();` does not create an object**, and the source writes it three times, annotating it once "default constructor, very bad nothing is initialized" and once "x and y are 0". It declares a **function**. This is the most vexing parse, and it is the reason `Point p1{};` exists
- **a C++ struct is a class.** The source says "structs can only hold public attributes and no functions", which is C. The only difference in C++ is the default access of members and bases
- **writing a struct containing a `std::string` to a binary file cannot work.** The source does exactly that with `ofs.write((char*)array, size*sizeof(S))` and comments it "tricky". A `std::string` holds a **pointer** to its characters, so the file receives an address; reading it back gives a pointer into nothing and the program crashes in the destructor. Rewritten with a fixed-size `char` array, with `is_trivially_copyable` named as the actual requirement
- **`while (!inData.eof())`** reads one time too many and prints the `EOF` value as a character, for the same reason `while (!feof(f))` does in C
- **`type_info::before` is not an inheritance test.** The source prints it under the label "Is Person a parent of Student". It reports an implementation-defined collation order over type names, exists so `type_info` can be a key in an ordered container, and says nothing about inheritance. `std::is_base_of` is the compile-time answer and a successful `dynamic_cast` the runtime one
- **all three of the operator-overloading outputs are wrong.** The `Box` example prints $180$, $1440$ and $4860$ where the code gives $210$, $1560$ and $5400$; the quoted figures correspond to a box whose breadth equals its length
- **assignment operators should not be virtual.** The source recommends `virtual Vehicle& operator=(const Vehicle&)` alongside the virtual destructor. A virtual assignment lets a `Car` be assigned from a `Boat` and has no good answer when the dynamic types differ; the destructor half of the advice is right and important
- **the `Person` copy/move example has three bugs**: both assignment operators return `void`, which forbids chaining; the move assignment overwrites `age` without deleting what the target owned, leaking on every move-assign to a live object; and the copy assignment dereferences a moved-from source. Its move constructor also copies the two `string` members instead of moving them
- **`auto` deduction is not a runtime operation.** The source says an `auto` return type "will be evaluated by return type expression at runtime"
- **name lookup does not scan the base class.** The source explains hiding as "the compiler looks first in the child... only after it has checked all functions in the child will it scan the parent". Lookup stops at the first scope containing the name at all, so the base is never consulted
- **`dynamic_cast<Student*>(pers2)` is marked "does not work"** where `pers2` points at an actual `Student` and `Person` is polymorphic. It succeeds
- **`std::function` does not have functors and lambdas as instances.** The source says "functors and lambdas are both instances of functional from the `<functional>` header". A lambda's type is a unique class the compiler invents; `std::function` is a separate wrapper, and it exists precisely because those types have nothing in common
- **`bind` with literal arguments binds them.** `bind(&Binding::meth, &binding, 1.0, 2)` yields a nullary callable that cannot be assigned to `function<float(float,int)>`; the placeholders `_1`, `_2` are what leave arguments open
- **`enable_if` used as a return type** needs `enable_if_t` or `typename ...::type`; as written it names the struct
- **only `unique_ptr` is pointer-sized.** The source says smart pointers "have the same size as the encapsulated pointer". A `shared_ptr` holds two pointers and its copies are atomic operations
- **`new`/`delete` are not `malloc`/`free`**, which are library functions rather than "system calls", and which do not run constructors or destructors
- smaller ones: `cout << com1 == 3.0` does not parse, for the same precedence reason as `a & b == c`; `d.pop_back(25)` takes an argument that does not exist; `m.insert("HDD", 50)` passes two arguments where one pair belongs; `optional::value_or` called on the contained object rather than the optional; `chrono::nanoseconds(d)` where `duration_cast` is needed; `oct` documented as `setbase(10)`; `multiset` described as allowing "multiple keys with equivalent values"; "iterators in C++ all they are are pointers"; `void main()` twice; `#include <cstdint.h>`; `short short`; and the type-and-identifier welding that runs through the slide-derived listings, `classT`, `typenameT`, `voidlogging`, `Clock::time_pointstart`

Verified rather than corrected: the union's `1088946176`, which really is the bit pattern of the float $7.25$; the `MAX(++a, b)` double-increment reaching $7$, which is well defined because `?:` sequences; both closure examples in the lambda section, including that a `mutable` lambda's counter advances independently of the captured variable; the literal-operator distances $646.956$ and $99.9364$; the struct padding arithmetic, $16$ against $24$ bytes for the same four members; and the wide-literal output, which really does print addresses.

### Written here, not in the source

- **`reinterpret_cast` explained**, where the source records "???? very confussing". It reinterprets bytes rather than converting values, its legitimate uses are narrow, and the ordering to remember is `static_cast` first, `dynamic_cast` when the answer must be checked, `const_cast` only for other people's missing `const`
- **structured bindings named**, where the source heads a section "Binding of values" and adds "??? not sure it is called this jsut splitting no?"
- **why `remove` does not remove**, and the erase-remove idiom, which the source lists as working "just like replace"
- **object slicing named**, and why polymorphism therefore requires a pointer or reference
- **why the index operator must return a reference**: returning by value makes `a[1] = x` assign into a discarded temporary, which is what the supplied figure shows and the prose does not say
- **why overloading `&&` or `||` is dangerous**: an overload is a function call, so short-circuiting is gone and `p && p->f()` dereferences null
- **why a virtual base is initialized by the most-derived class**, which is what makes the diamond constructor's ignored arguments make sense
- **what `std::move` actually is**, a cast that moves nothing, and why a named rvalue reference is an lvalue
- **the rule of five stated**, and that the modern answer is to hold a `unique_ptr` so none of the five needs writing
- **copy elision**, and why `return std::move(t)` defeats it
- **why `endl` is not `'\n'`**, and what the manipulator mechanism actually is: a function, and an `operator<<` overload that calls it
- **why `if (stream)` is `!fail()` and not `good()`**, with the state table written out from the semantics
- **why `reserve` matters** and that it changes capacity rather than size
- **why `map::operator[]` inserts**, so `if (m["key"] == 0)` quietly grows the map
- **why wide string literals print as addresses**: no `operator<<` overload matches, so the pointer converts to `const void*`
- **what the compiler generates for a lambda**, and that this explains both the size of the object and why a by-value capture is `const`
- **the `const` member function's effect on `const` objects**, which is why a forgotten `const` on a getter makes the class unusable through a `const&`
- **prefer `make_unique` and `make_shared`**, with the reasons: no exposed raw pointer, one allocation instead of two, exception safety

### Todo register

- *[[cpp-types-and-variables]]*: the source's `## Namespaces` section and its `### Scope operator and using` subsection are both empty headings
- *[[cpp-overloading]]*: an empty `### Assignment operator` heading, which [[cpp-copy-and-move]] covers from the other direction

- reused 5 supplied diagrams into `assets/cpp-*`. The access-specifier matrix and the stream-state truth table are images of tables and were transcribed instead
- two build failures worth recording: a wikilink whose label contained `<<` breaks the MDX parser, and a heading of the form `` ## `<chrono>` `` generates an anchor the prerenderer then cannot find. Both avoided by keeping angle brackets out of link labels and headings
- verified 383 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | C#

The thirteen files of `cs/cSharp/`, captured as 13 of my earlier notes and hash-verified. Nine pages in `programming-languages/csharp/`, 58 KB of source, and the cluster that overlaps most with what the vault already had: the concurrency page is largely the same material as the Java-centred [[concurrent-programming]] track, seen through a different runtime.

- **nine pages from thirteen sources.** `parallelism` and `concurrency` merge into [[csharp-concurrency]], since the second is the `async`/`await` half of the first; `resourceManagement` and `fileIO` merge into [[csharp-resource-management]], because `using` is the thing that connects them; `reflection` and `interoperability` merge into [[csharp-reflection-and-interop]], both being about reaching outside the type system
- the rest are one to one: [[csharp-language]], [[csharp-classes]], [[csharp-collections-and-generics]], [[csharp-delegates-and-events]], [[csharp-lambdas-and-linq]], [[csharp-advanced]]
- the pages point sideways rather than repeat: `lock` to [[locking]], the obsolete `Thread.Abort` to [[coordination-primitives]], operator overloading to [[cpp-overloading]] where the rules differ, `ReadLines` to [[c-file-io]] where the loop condition is the same shape, and the GC's tracing against `shared_ptr`'s counting to [[cpp-pointers-and-memory]]

### Corrections to the sources

- **`readonly` and `const` are not access modifiers.** The source lists them alongside `public` and `internal`. They constrain mutation, not visibility, and they combine freely with any of the five real modifiers
- **the namespace is `System.Collections.Generic`**, singular, written `Generics` throughout
- **`unsafe` code is not unmanaged code.** The source equates them. `unsafe` is a C# block in which raw pointers are allowed; the code inside it is still compiled to CIL, still JIT-compiled and still garbage-collected. Unmanaged code is native code the CLR does not run at all, reached through P/Invoke
- **`bool GreaterThan10(int x) => return x > 10;`** does not compile. An expression-bodied member takes an expression, and the `return` is exactly what the arrow replaces
- **the LINQ query keywords are lowercase.** The source writes `FROM c IN customers WHERE ... SELECT`, which reads as SQL and compiles as nothing
- **`data.Intersect(dataTwo)` is the intersection**, annotated "the union / intersection". `Union` is the separate operator two lines below, and it differs from `Concat` by deduplicating
- **the aggregation example computes the minimum twice**, `var maxAge = persons.Min(p => p.Age)`, where `Max` was meant
- **`Parallel.For` over 100 elements does not give each of two cores 500.** The source's data-parallelism example says "processing 100 elements, two cores work on 500 each"; the figures come from a $1000$-element example
- **the dispose pattern's `Dispose(bool)` calls `base.Dispose(disposing)`** in a class that is `sealed` and derives from `object`, which has no such method. That call belongs only in a derived class's override, and a `sealed` class has no reason to have a virtual `Dispose(bool)` at all. The same listing assigns `handle = h` without declaring the field
- **`Console.WriteLine(sentence)` prints the type name.** The `Sentence` example is printed without a `ToString()` override, so the output shown cannot be produced
- **the generic `Sort<T>` has `for (var i = 0; i < a.Length 1; i++)`**, missing the `-`, plus a stray brace pair
- **`Write(s)` where `Write(ch)` was meant**, printing the whole string on every iteration of a loop over its characters
- **the reflection listings do not compile**: `.Single(t => t.GetInterface("IMyInterface" != null );` puts the closing parenthesis inside the string comparison, so `!=` is applied to a `string` and a `null` and the call is left open; `public string Message { get {` is never closed; `MethodInfo mi` is declared twice in one scope; and the `[Obsolete]` example is annotated as reading a `CommentAttribute` off `typeof(Comment)`, which is a different attribute on a different type
- **the P/Invoke example is broken twice over**: `[DllImport("user32.dll)"]` transposes the quote and the parenthesis, and the call `MessageBox(0, "Calling native code", "", 1,` ends on a comma. Also missing semicolons after `o.F()` and after the `using Word = Microsoft.Office.Interop.Word` alias

Verified rather than corrected: the closure example really does print ten `10`s, and the `foreach` variant really does not, because the `foreach` variable has been per-iteration since C# 5 while the `for` variable has not; the three `Task.Delay` calls really do finish in three seconds rather than six, because an `async` method starts running before it is awaited; and the boxing walkthrough, including that the copy is what makes the mutation invisible.

### Written here, not in the source

- **why the thread pool exists**, in numbers: a thread costs roughly a million cycles and a megabyte of stack, which is what makes the pool's constraints — background threads, fixed count, short work, do not touch the priority — follow rather than be a list to memorize
- **what the `disposing` flag is for**, which the source's listing has and does not explain: on the `Dispose()` path other managed objects are still alive and should be disposed in turn, on the finalizer path they may already be gone, and only the unmanaged handle may be touched
- **why `GC.SuppressFinalize` is in the pattern**, and that an object with a finalizer survives an extra collection
- **the consequences of a compacting collector**: allocation is a pointer bump, and object addresses move, which is the same fact that makes pinning necessary in the P/Invoke section at the other end of the page
- **extension methods are dispatch sugar**, with what follows from that: no virtual dispatch, no private access, and an instance method of the same name always wins — which is what makes them safe to add to types you do not own, and is the mechanism the whole of LINQ rests on
- **`yield` is a compiler-generated state machine**, and that this is where LINQ's deferred execution comes from
- **`await` inside the loop serializes and `await` after it parallelizes**, stated as the distinction rather than left implicit in three similar listings
- **`async void`**, why the event handler in the source is the one place it is correct, and why it is wrong everywhere else
- **the four-way obligation** between `==`, `!=`, `Equals(object)` and `GetHashCode`, and why `IEquatable<T>` matters for a struct in a generic collection
- **`implicit` against `explicit` conversion operators chosen by lossiness**
- **`First` against `FirstOrDefault`**, and that `Single` is the right one when "exactly one" is the invariant
- **why `Distinct`'s comparer must implement `GetHashCode` consistently**, or duplicates survive silently
- **`ThenBy` rather than a second `OrderBy`**, which discards the first ordering
- **leave reflection at the boundary**: cross once, get an interface, stay on the typed side

- reused 4 supplied diagrams into `assets/csharp-*`: the type system, the collection hierarchy, the thread state machine and the reflection API
- verified 392 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | JavaScript

The nine files of `cs/javaScript/`, captured as 9 of my earlier notes and hash-verified. Three pages in `programming-languages/javascript/`. Two of the nine sources carry almost all of the content — `arraysIterables` at 16 KB and `asyncPromises` at 9 KB — and four are a heading with a todo callout under it.

- **[[javascript-arrays-and-collections]]** and **[[javascript-async]]** are those two files
- **[[javascript-language]]** merges the four small ones: `basics`, `objectsClassesPrototypes`, `modules` and `bindingThis`, which are one subject seen from four angles, namely what a binding is and what `this` is bound to
- omitted as empty placeholders: `dom`, `metaProgramming` and `tools`, which are a heading and a callout each, and the three files under `typeScript/`, which are a heading each and nothing else. Their todos are recorded below

### Corrections to the sources

- **`shift()` and `unshift()` do not return the array.** The source prints `cars.shift()` as `["Volvo", "BMW"]` and `cars.unshift("Saab", "Mini")` as the four-element array. `shift` returns the **removed element** and `unshift` the **new length**; the arrays shown are what the array becomes, which is a different thing and needs a second `console.log`
- **`SameValueZero` treats `+0` and `-0` as equal.** The source says "negative zero and zero are not the same". That is `Object.is`; the "Zero" in SameValueZero is precisely this. Its only difference from `===` is that `NaN` equals itself
- **the sparse-array indexes are 5 to 19, not 4 to 19**, since `new Array(1,2,3,4,5)` fills $0$ through $4$. More importantly they are **empty slots**, not slots holding `undefined`: reading one gives `undefined`, but `5 in numbers` is `false` and `forEach`, `map` and `filter` skip them
- **`values()` and `keys()` also return iterators**, not only `entries()`. The source says the three "are all basically the same except for entries which returns an iterator"
- **"settled" is not a state reached when the chain runs out of `then` blocks.** The source describes the outer promise entering a fourth state, **Settled**, "only once there are no more `then()` blocks left", handled by `finally()`. Settled is simply the name for fulfilled-or-rejected, and `finally` attaches to the promise in front of it like any other handler and runs when **that** promise settles
- **asynchronous code does not run "multiple tasks simultaneously".** JavaScript has one thread; what overlaps is the waiting. The host does the work and queues the callback, and the event loop runs it when the stack is empty — which is also why the source's own zero-delay observation is true
- **`for ([key, value] of myMap.entries())`** has no declaration keyword, so it assigns to implicit globals and throws in strict mode or a module. `const` added
- **`console.log("Promise Data: " + data)`** concatenates an object into a string and prints `[object Object]`. Changed to a second argument
- smaller ones: the first `.then` handler in the promise-chain rewrite has a stray indentation level that makes the nesting look accidental rather than forced; `sort()` sorts by UTF-16 code unit rather than "alphabetically", which is a real difference as soon as a capital letter appears; and the unclosed `$O(n)` in the set section is a live LaTeX delimiter in the source

Verified rather than corrected: every output in the array sections, including the three `splice` results, the two `reduce` iteration counts of $4$ and $3$, `sumEvenIndexes` being $4$ from $1 + 3$, and the string sort putting $100$ before $20$ before $3$; and the promise chain's five lines of output, where `Catch 2` correctly does **not** fire.

### Written here, not in the source

Four of the nine sources are a todo, and two of them are answered here because the surrounding pages needed the answer anyway.

- **how prototypes work**, which `objectsClassesPrototypes` asks for in the words "clearly explain how prototypes work because atm i dont know": the hidden link, lookup walking it until `null`, that **writes never travel up it**, and that it is live rather than copied
- **`this` and `bind`**, which is the whole of `bindingThis`: the four call forms in precedence order, why detaching a method breaks it, what `bind` returns, and that an arrow function has no `this` of its own — so it is the right choice for a callback and the wrong one for a method on an object literal
- **the class-field arrow against the prototype method**, which is the difference the source's own `Person` example depends on without saying so: one function per instance with `this` fixed, against one shared function whose `this` is decided by the call
- **hoisting and the temporal dead zone**, which is the other half of why `let` replaced `var`
- **tasks against microtasks**, with the four-line example whose output is `script start`, `script end`, `promise`, `timeout`. The source has the zero-delay observation and not the mechanism
- **the promise chaining rules** stated as five lines — return a value, return a promise, throw, pass a rejection along, and a `catch` that returns normally fulfils — which is what makes `Catch 2` not firing predictable instead of surprising
- **`Promise.all`, `allSettled`, `race` and `any`** as a table, and that `all` is what the file example actually wanted
- **what `async`/`await` buys over a chain**, which the source marks `TODODODODODODODODO explain the difference`: intermediate values stay in scope, the language's own control flow works, the stack trace survives, and the two interoperate completely
- **`await` in the loop against after it**, the same serialize-against-parallelize mistake as in [[csharp-concurrency]]
- **the mutating against non-mutating table**, since "does this return a new array or change mine" is the question behind most of the catalogue
- **`Array.isArray` over `instanceof`**, which fails across realms
- **`Map` against a plain object**: any key type, insertion order, $O(1)$ size, no prototype to collide with
- **why the weak collections are not iterable** — it would make garbage collection observable
- **`reduce` on an empty array** being the case that throws without an initial value, which is the reason to supply one

### Todo register

Carried over from the sources, all of them the author's own:

- *`dom`*: "how does the dom work, how is it built up, how to interact with it"
- *`metaProgramming`*: "Symbols, generators and iterators"
- *`tools`*: "webpack, eslint and babel, polyfills, browser support"
- *`basics`*: "the basic types and history of ECMAScript"
- *[[javascript-arrays-and-collections]]*: the source's `## Spread Operator`, `### Rest Parameter` and `## Destructuring` are empty headings
- *TypeScript*: three files, each a title and nothing else

- reused 1 supplied diagram into `assets/javascript-async/sync-vs-async.png`
- verified 395 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | SQL

`cs/databases/sql.mdx`, captured as `src:fd248f0d0b` and hash-verified. One file, 38 KB, the largest single source in the garden, and a genuinely good one: it is a worked PostgreSQL session, every statement runnable against the tables it builds as it goes. Four pages in a new `computer-science/databases/` track.

- **[[sql-tables-and-constraints]]**: everything that shapes the data — DDL against DML, types, `NOT NULL` and `DEFAULT`, keys, `ALTER TABLE`
- **[[sql-queries]]**: `SELECT` through `GROUP BY`, with `NULL` and three-valued logic in the middle of it
- **[[sql-joins]]**: the five join types, `NATURAL` and `USING`, self-joins, window functions
- **[[sql-subqueries-and-views]]**: subqueries, CTEs, views against snapshots, bulk loading
- the split is by what a reader is looking for rather than by the source's own order, which interleaves the university-schema example with the standalone `employee` and `sales` ones. The schema is now set up once, in [[sql-queries]], and the other pages refer back to it

### Corrections to the sources

- **all four join row counts are stale.** The source populates `lecture` with three rows early on, and then re-populates it with six before the JOIN section, without revising the counts. Inner is $5$ rather than $2$, left and right are $6$ rather than $3$, and full is $7$ rather than $4$. Recomputed against the final data and written out with which rows make up each total
- **`INSERT INTO professor VALUES ('Artem', 'AP', 'CS')` fails on a `SERIAL` key.** The source uses the positional form for all five inserts in that example and then says "As you can see, pers_nr was automatically generated". A bare `VALUES` must supply every column, so `'Artem'` is offered as the integer `pers_nr` and rejected. The column list is what lets the generated column be skipped
- **`COUNT(1)` and `COUNT(*)` differ in nothing.** The source says they "are semantically equivalent, the only difference is that `COUNT(*)` also counts the NULL values", which contradicts itself in one sentence. Both count rows; it is `COUNT(column)` that skips nulls, as the source's own `employee` example shows three lines earlier
- **`INSERT INTO attends ... WHERE title = 'Databases'`** violates the primary key, since Peter and Mary already attend it. The comment reads "we can make sure that everyone attends Databases", which is `ON CONFLICT DO NOTHING`
- **`LIMIT 2 OFFSET 2` does not retrieve the 3rd to 5th rows**, which would be `LIMIT 3 OFFSET 2`. The source's own following note, that only one row comes back from three students, is consistent with the code and not with the description
- **the self-join returns every pair twice.** `ON p1.room = p2.room AND p1.prof_nr <> p2.prof_nr` yields both $(A,B)$ and $(B,A)$; `<` keeps one. On this data the result is empty either way, since no two professors share a room — worth saying, because an empty result otherwise looks like a broken query
- **`GROUP BY p.name`** in the subquery-alternative query groups two professors who share a name, which is the mistake the source itself warns against elsewhere — "each non-aggregated column from select should appear in GROUP BY". Changed to `GROUP BY p.prof_nr, p.name`
- smaller ones: a missing semicolon on the `student_cp` query, and `CAST (room AS VARCHAR(3))` with a space before the parenthesis, which parses but is not how anyone writes it

Verified rather than corrected: the `UNION` and `UNION ALL` counts of $5$ and $6$; the three `DISTINCT` counts, including that adding `name` brings the third row back; all three `NULL`-in-aggregation results; the three-valued truth tables, which are complete and correct as printed; that Algebra really does vanish from `WHERE cp >= 4 OR cp < 4`; the `NATURAL LEFT JOIN` failing because `name` and `tax_code` exist in both tables; and the order-of-execution list, which is the most useful eight lines in the file.

### Written here, not in the source

- **the order of evaluation promoted to the top of [[sql-queries]]**, where the source leaves it as a comment inside one code block near the end. It explains why `WHERE` cannot see an aggregate, why `HAVING` can, why `ORDER BY` can use a `SELECT` alias and `WHERE` cannot, and why a `WHERE` on the right side of a left join silently makes it inner — four things the source states separately
- **`ON` against `WHERE`**, stated as the rule rather than demonstrated: `ON` restricts what counts as a match, `WHERE` discards finished rows, and they are interchangeable only for an inner join
- **`COUNT(e.employee_id)` against `COUNT(*)` in an outer join**, which the source's own corrected query depends on without remarking that it does
- **the three-valued logic as tables** rather than as a list of eighteen lines, with the pattern named: `False` absorbs an `AND`, `True` absorbs an `OR`
- **`IS DISTINCT FROM`**, the comparison that treats two nulls as equal
- **`NOT IN` against `NOT EXISTS`**, where a single `NULL` in the subquery makes the whole query return nothing
- **why a semi-join needs no `DISTINCT`**, which is the actual difference between the `IN` and the join form the source presents as equivalent
- **`SUM` over an empty group is `NULL`, not zero**
- **pagination needs a total order**, or a row appears on two pages or on none
- **`MATERIALIZED VIEW`** as the third point between a view and a `CREATE TABLE AS`, and that views are also how column- and row-level access is granted
- **`GENERATED ALWAYS AS IDENTITY`** as the standard replacement for `SERIAL`
- **`CHAR(n)` is blank-padded** and `VARCHAR(n)` is not
- **`\copy` against `COPY`**: client-side with local paths, against server-side needing superuser rights
- **`RECURSIVE` CTEs**, named as the way to walk the `requires` table transitively
- **`RANK` against `DENSE_RANK` against `ROW_NUMBER`**, and why the source's added `s.name ASC` tiebreaker matters
- **why `NUMERIC` and not `FLOAT` for money**, pointing at [[floating-point]]

### Todo register

- *`cs/databases/`* has three further files that are a heading and nothing else: `dataModeling`, `engines` and `nosql`. Not captured

- verified 399 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | AWS Cloud Practitioner

`cs/aws/practitioner.mdx`, captured as `src:b174fc6692` and hash-verified. One file, 21 KB, notes taken while working through the Cloud Practitioner syllabus. Four pages in a new `computer-science/cloud-computing/` track.

This source is different in kind from the rest of the garden. The IAM section is written in prose; everything after it is a bullet dump, unpunctuated and in places unspellchecked — "if u configure shit security ur fault", "Aws console is where you actually do stuff". It also **stops mid-sentence**, part-way through the S3 security section, with most of the syllabus — RDS, Lambda, CloudFront, VPC, Route 53 — never reached.

- **[[aws-fundamentals]]**: what a cloud is, the service models, global infrastructure, shared responsibility, IAM, billing
- **[[aws-ec2-and-storage]]**: EC2 and the four different things AWS calls a disk
- **[[aws-load-balancing-and-scaling]]**: ELB, ASG, and the four words for growth that are not synonyms
- **[[aws-s3]]**: buckets, objects, and the access model, ending where the source does

The teaching order is the source's throughout. The notes' shorthand is expanded into sentences, which is most of the work here — the content is sound, and it is the form that made it unusable.

### Corrections to the sources

- **"EBS = managed load balancer"** — that is the **ELB**. EBS is the Elastic Block Store, which the same file covers two sections earlier. The section heading also reads "ELS and ASG", and its first line "ELS is an elastic load balancer", so three of the four mentions are wrong in two different ways
- **inline policies are not customer managed policies.** The source says they "are basically customer managed policies that are embedded directly into a single identity". The distinction between the two categories is precisely that a managed policy is a **standalone object with its own ARN** and an inline policy is not — it cannot be reused or versioned and dies with its identity. Written as a table, which also answers the source's own question at the top of the section, "Directly vs inline? Is it the same?"
- **EFS is not "a network USB stick like the AD".** The source uses the same phrase for EBS and for EFS, which loses the only distinction that matters between them: EBS is one volume, one instance, one availability zone; EFS is a file system many instances mount at once across zones
- **`AdminstratorcAccess`** for `AdministratorAccess`
- **the Classic Load Balancer is previous-generation, not "retired 2023"** — it still runs, AWS simply does not want new deployments on it
- smaller ones: "EC2 user data ... only runs once when instance is launched (restart?)" is answered below rather than left open, and "10 per hour" for a savings plan is a dollar commitment, not an instance count

### Written here, not in the source

The source carries six explicit questions to itself and three notes reading "show a table" or "show an example". Answering them is most of what was added.

- **what an edge location is** — "A bit unclear of meaning of edge locations?" They hold no general compute: they are CloudFront's caches and the entry points for Route 53 and Global Accelerator, which is where the latency saving comes from
- **block storage against object storage** — asked twice, "Block storage vs object storage?" and "what is block storage?". Numbered fixed-size blocks with the file system left to the client, against whole objects by key over HTTP with no file system at all
- **why it is called user data** — "Why is it called user data?" It is one half of the instance metadata service at `169.254.169.254`: **instance** metadata is what AWS supplies, **user** data is what you supply, named from the service's point of view
- **whether user data runs again on restart** — "(restart?)". It does not; `cloud-init` records that it has run
- **directly against inline policies**, above
- **the IaaS/PaaS/SaaS responsibility table** — "Show different levels the 3 + on premise of what has to be managed"
- **the dedicated host against dedicated instance table** — "there is a table for between dedicated host vs dedicated instance"
- **the shared responsibility model as a table**, and that the line **moves with the service**: you patch EC2, AWS patches RDS, and Lambda has no OS in the picture
- **IAM's evaluation rule**: deny by default, any `Allow` grants, an explicit `Deny` anywhere wins. Without it the policy examples are just syntax
- **why a role has no credentials**, and that they arrive through the metadata service and rotate — which is what makes "never put credentials on an instance" actionable rather than a slogan
- **security groups are stateful and allow-only**, with network ACLs as the stateless, deny-capable counterpart. The source has the timeout-against-connection-refused diagnostic, which is the good part, and not the property it follows from
- **why an elastic IP is billed when idle** — the scarce resource is the IPv4 address
- **spot instances get two minutes' notice**, which is what decides whether a workload can use them
- **capacity reservations are not a discount**, they are an availability guarantee
- **ALB against NLB stated as the decision**: the ALB reads HTTP so it can route on path and host; the NLB does not, which is why it is faster and why it can offer a static IP
- **scalability, elasticity, agility and high availability separated**, since the source lists them together. Scalability is the ability, elasticity is doing it unasked, agility is about provisioning time and not capacity at all, and high availability is a different goal reached with the same two tools
- **the five scaling policies split by trigger** — a measurement, a clock, or a forecast — and why reactive scaling always lags by the alarm period plus the boot time
- **there are no directories in S3**, and that a key's slashes are just characters
- **what `Principal` adds** to a bucket policy, and that `bucket` and `bucket/*` are different resources
- **Block Public Access overrides a permissive bucket policy**, and why it exists

### Todo register

Carried over from the source:

- "There are sample questions somewhere"
- "Can list services by region (link todo)"
- "show example of ec2 instances"
- the syllabus past S3: RDS, Lambda, CloudFront, VPC, Route 53, and S3's own storage classes and lifecycle policies

- verified 403 pages with clean wiki lint and a successful production build

## [2026-09-12] ingest | Python, Java, Spring, Kotlin and make

The six remaining files with content in `cs/` — `python/fluent`, `python/uv`, `java/records`, `java/spring/dependencyInjectionBeans`, `kotlin/fromJava` and `make/makefiles` — captured as 5 of my earlier notes and hash-verified. Six pages, 22 KB of source, and the end of the garden ingest.

- **[[python-data-model]]**, **[[java-records]]**, **[[spring-dependency-injection]]** and **[[kotlin-from-java]]** go into `programming-languages/`, in three new single-page tracks plus Java's two
- **[[makefiles]]** and **[[uv]]** go into `tooling/` beside [[git]], since neither is a language
- four of the six **stop part-way**: `fluent` ends at the heading `## Chapter 3: Dictionaries and Sets` with nothing under it, `fromJava` after `val` and `var` without reaching null safety, `makefiles` at the timestamp rule without reaching variables or phony targets, and `practitioner`-style note-dumping runs through the second half of the Spring file. Each page says where its source stops rather than pretending to be complete
- held back: `python/modulesAndPackages.mdx`, a 20-byte heading

### Corrections to the sources

- **`@Bean` is not the parent annotation of `@Component`.** The source says "The parent annotation is `@Bean`, however most of the time you will be using different ones such as `@Entity`, `@Component`, `@Controller`, `@Service` which all inherit from it". Two separate mechanisms are being run together: `@Component` on a **class** marks it for the component scan and `@Controller`, `@Service` and `@Repository` are meta-annotated with it; `@Bean` on a **method** in an `@Configuration` class registers what the method returns, which is how a type you cannot annotate is declared. And `@Entity` is JPA, not Spring — an entity is not a bean at all
- **`globalSession` is not a current bean scope.** It was a Portlet-era scope and is gone; the web scopes are request, session, application and websocket
- **the generated `toString` of a record** prints `Rectangle[length=12.0, width=10.0]`, not the source's `"rectangle[length=12, width=10]"` — the class name as declared, and a `double` with its decimal point
- **a Kotlin `Array<String>` is not "a wrapper for a normal Java array".** It compiles to a `String[]`; the extra functionality is extension functions resolved statically, with no allocation and no indirection
- **`uv list` is not a command.** `uv tree` shows the dependency tree, `uv pip list` the flat list. Also `ùv lock --upgrade package $package-name`, which has a stray accent for a backtick and splits the flag: it is `--upgrade-package`
- **`collections.deque` is a doubly linked list of blocks**, not of elements — CPython links fixed-size arrays of $64$ pointers, which is what keeps the ends fast
- smaller ones: "Kotlin code can be compiler into Java bytecode", and "The series of instructions for a Makefile or written in a file called Makefile"

Verified rather than corrected: the `FrenchDeck` card ordering, where multiplying the rank index by the suit count is what makes rank dominate and suit break the tie; that `__getitem__` alone makes the class iterable, sliceable and usable with `random.choice`; the record restriction list, including that a record cannot extend a class because it already extends `java.lang.Record` as an enum extends `java.lang.Enum`; that `@Autowired` really is optional on a single constructor since Spring 4.3; that the component scan starts at the main class's package and only descends; and the `make` output, including the backtick-and-quote in `make: `main' is up to date.`

### Written here, not in the source

- **why `var b` does not compile** — the source asks "how much memory???" and the answer has nothing to do with memory: a declaration with no initializer gives the compiler nothing to infer the type from, which is why `var c: Int` on the next line is fine, and why Java's `var` fails identically
- **what `final` means in Kotlin**, which the source's callout records as "I know very confusing": it applies to classes and members and it is the **default**, the reverse of Java, so it is only ever written on an override to stop the chain
- **`val` makes the reference read-only, not the object**, linked to the same distinction in JavaScript and C#
- **why constructor injection is the practice**, stated as four concrete consequences — a `final` field, failure at startup rather than at first use, testability with `new`, and an uncomfortable constructor being honest feedback — where the source says only that it is "best practice and the other being heavily debated"
- **`@Qualifier` and `@Primary` written out** — "Show example of in constructor"
- **the prototype-injected-into-a-singleton trap**, which is the one scope mistake worth knowing
- **profiles as one artifact deployed twice**, which is the answer to the source's "why would an api be language dependent?"
- **what a stereotype annotation actually carries** — `@Repository` translating persistence exceptions, `@Controller` enabling request mapping — since the source's note reads "Not always functional could also just be for readability/documentation. thia ahould prob be mentioned somewhere above"
- **compact constructors may reassign their parameters** and may not assign `this.x`, which is what makes normalization possible and the distinction from a canonical constructor real
- **a record's immutability is shallow**
- **why not to call dunder methods directly**, connected to the source's own `ob_size` observation: the built-in has the faster path, which is the reason the rule exists
- **what `__getitem__` alone buys**, enumerated, since it is the whole point of the `FrenchDeck` example
- **the difference between `pyproject.toml` and `uv.lock`**, and that both belong in version control
- **`uvx` against `uv tool install`**, occasional against constant use
- **why the timestamp rule is also `make`'s failure mode** — too few declared dependencies gives a stale binary, too many only cost time
- **the tab-not-spaces rule flagged as the most common failure**

- reused 1 supplied diagram into `assets/spring-dependency-injection/inversion-of-control.png`
- verified 409 pages with clean wiki lint and a successful production build

This closes the language and tooling ingest. The one cluster left in the garden is `cs/distributedSystems/` — eight files, 48 KB, on networking, REST, messaging, WebSockets and distributed algorithms — which was deliberately not selected when the clusters were chosen, and is the obvious thing to pick up next.

## [2026-09-27] ingest | Computerphile cryptography videos and the user's handwritten notes

Ten Computerphile videos (Miles, Pound, Scott, Muller) and seven pages of handwritten notes taken while watching nine of them, recorded in `src:19d2a47f59`: provenance, a timestamped outline of each video in my own words, and a transcription of the notes. No verbatim transcripts are stored, for the same reason as the Kashlak capture. `youtube-transcript-api` works again as of today, so the 2026-07-15 note that it is broken is out of date.

A new `cryptography/` track under computer science, four pages. The first plan was nine small pages; the user asked for fewer, larger ones, with the general material bundled into an overview, SHA inside the hash page, signatures, authenticated key exchange and RSA inside Diffie-Hellman, and Dual EC as the case against trusting unexplained curve parameters.

- **[[cryptography]]**: the three guarantees, symmetric encryption and the Caesar cipher, the key distribution problem, public-key cryptography and what each direction of a key pair proves, four things the simple picture leaves out, and a TLS cipher suite read as a map of the track
- **[[cryptographic-hash-functions]]**: the requirements against the three formal properties, the birthday bound, the avalanche effect, MD5 to SHA-3, and SHA-1 from the inside with Merkle-Damgard, padding and the compression function
- **[[diffie-hellman]]**: paint mixing, the mathematics on a clock modulo p with a worked exchange, the discrete logarithm problem, the man in the middle, RSA with the 91-hour-clock example and its proof, RSA against Diffie-Hellman, digital signatures, certificates, authenticated key exchange, and forward secrecy
- **[[elliptic-curve-cryptography]]**: chord-and-tangent addition, the point at infinity, scalar multiplication, curves over a finite field, ECDH, key sizes, keeping only x, P-256's unexplained seed against Curve25519, and Dual EC DRBG with its backdoor and history
- skipped at the user's request: the SHA-2 length extension attack and HMAC. Deferred: the Neso Academy notes on modular arithmetic, for a mathematics pass

### Corrections to the sources

- **the clock runs from 0 to p - 1**, as the Diffie-Hellman maths video's own description corrects
- **RSA's public exponent must share no factor with (p-1)(q-1)**, not be "a prime that does not divide 72". A prime that does not divide it is one way to meet the condition, not the condition itself
- **the RSA proof has to cover messages divisible by p or q**, where Fermat's little theorem does not apply directly. It holds anyway because both sides are 0 modulo that prime, and combining the two primes needs one more line
- **the Dual EC attack leaves about 2^15 candidate points, not about ten.** Roughly half of all x-values lie on the curve (51 of 97 on the notebook's toy curve). Still trivial to search, and the right one is picked out by checking the next output block
- **"not too fast" is a requirement for password hashing, not for hashes in general.** Speed only changes the constant in front of a generic 2^n or 2^(n/2) attack. It matters for passwords because their inputs are not random. The MD5 password lookups the video describes are precomputed tables, not collisions
- **modular addition does not make SHA-1 one-way.** The rounds are invertible (they form the block cipher SHACAL-1). The feed-forward, adding the input state back on, is what stops the step being run backwards

### Written here, not in the sources

- the three formal hash properties and the birthday bound, which is where SHA-1's 2^80 comes from
- why a line meets the curve exactly once more (a cubic with two known roots, whose third follows from the sum of roots), which gives the addition formula
- what [a]G means, the point at infinity, and double-and-add
- why dropping y loses at most one bit
- why multiple solutions to a discrete logarithm do not help the attacker (worked on p = 23)
- a side-by-side comparison of RSA and Diffie-Hellman, answering the question the notes end on
- the SHA-1 compression function written out in full, with a from-scratch implementation in `notebooks/cryptography/explore.ipynb` that matches `hashlib`, plus toy ECDH on y^2 = x^3 + 3x + 2 mod 97, a curve of prime order 103
- the history of Dual EC checked against its sources: SP 800-90 in 2006, the Gjøsteen and Schoenmakers-Sidorenko bias papers, Shumow and Ferguson at the CRYPTO 2007 rump session, FIPS 140-2 validation requiring the published points, NIST's 2013 advice and 2014 withdrawal, and the Reuters report on RSA Security

### Figures

- fourteen figures in `manim-wiki`, in four new scene modules, plus a shared `box`/`flow` pair in `shapes.py` for data-flow diagrams. The avalanche grid, the clock hops, both elliptic curves and the mod-97 scatter are computed rather than placed. The paint mixing, the clock and point addition are animated
- a site bug found while verifying: a `\x80` or `\x00` escape in an embedded notebook cell renders as a raw byte. The cell was rewritten with `bytes([0x80])` and `bytes(1)` to avoid it. The escape handling itself is not fixed

- verified 413 pages with clean wiki lint and a successful production build, and all four pages in Chromium at 1280 and 390 px: no KaTeX errors, no broken images, no console errors

## [2026-12-07] revise | The contract and style guide split into AGENTS.md and skills

- moved `vault/CLAUDE.md` and `vault/style-guide.md` into a root `AGENTS.md`, which every agent reads (Claude Code through a one-line `CLAUDE.md` that imports it), and five skills under `.agents/skills/`: `writing` (with `notation.md`), `ingest`, `figures`, `notebooks` and `review`. `.claude/skills` links to the same folder for Claude Code
- copied every block verbatim and changed only the cross-references, so all 443 sentences of the two files are either present word for word or accounted for (headings, the old page's own frontmatter, and references that now point at the skills)
- removed the style guide's vault page with it, so its `Reference` entry in `index.md` and the one `[[style-guide]]` link in a note body were removed, and the site, READMEs and code comments now link the new files

## [2026-12-07] revise | Hid six off-topic notes and connected the last isolated ones

- added a `hidden: true` frontmatter field: a hidden page stays in the vault, `index.md` and `navigation.json` but gets no page, sidebar entry, graph node or search entry, and its text is kept out of the site's bundle. `wiki lint` warns when a published page links to a hidden one
- hid [[aws-fundamentals]], [[aws-ec2-and-storage]], [[aws-load-balancing-and-scaling]], [[aws-s3]], [[uv]] and [[python-data-model]]
- connected the six notes the graph had left isolated, each with one link at a real mention: [[gibbs-sampling]] to [[markov-chains]], [[bayesian-nonparametrics]] to [[gibbs-sampling]], [[cpp-functional]] to [[cpp-overloading]], [[spring-dependency-injection]] to [[oop-design-principles]] (one added sentence on dependency inversion), [[csharp-language]] to [[csharp-collections-and-generics]], and [[git]] to [[walks-paths-cycles]] (one added sentence on merge commits making history a DAG)
- all 371 published concept notes now form a single connected graph


## [2026-12-09] revise | Variational autoencoders: a marimo notebook with live cells

- new marimo notebook `notebooks/variational-autoencoders/explore.py`, with its exported `explore.ipynb` and the decoder weights the browser needs in `public/vae-web.npz`: a VAE on a toy moving-blob dataset with a 2-D latent, then MNIST, a conditional VAE, and a β sweep on the blobs
- `variational-autoencoders`: embedded twelve executed cells (model, loss, training, the toy and MNIST latent spaces, samples, the CVAE, the β sweep) and three live cells that run in the reader's browser: an MNIST latent explorer, CVAE style sliders, and a β slider with latent traversals. Added the Bernoulli likelihood behind the BCE term, posterior collapse, latent traversal and the measured β results
- site: `interactive` cells of a marimo notebook become marimo islands, which start Python on page load and take on the site's look in both themes; notebook figures now show at the width they record. `wiki lint` checks marimo notebooks through their export
- `notebooks` skill: a section on marimo notebooks and live cells

## [2026-12-10] revise | Variational autoencoders: loss curves instead of training code, a clearer latent figure, a digit slider

- `variational-autoencoders`: the training cells are no longer embedded. The toy VAE and the MNIST VAE each get a plot of their two loss terms per epoch, reconstruction and KL side by side, on the training data and on a held-out validation set (2,000 more blobs; the MNIST test set), with prose on what the curves show
- the toy latent figure now encodes blobs placed on a regular grid of positions and draws that grid in the latent space, next to codes on a grid, decoded; the prose describes it
- a new live cell generates a chosen digit $c$ at every style code on a grid, the mirror of the CVAE style sliders
- notebook: the result cells use new `encode`, `decode`, `reconstruct` and `sample` methods of the `VAE` class, so no `torch.no_grad()` or cache blocks are embedded; `train_vae` evaluates the validation set with its own random numbers, so every model trains exactly as before and the other figures and numbers are unchanged
- site: every code block has a copy button, and an embedded marimo cell's code bar has icons that open the notebook in molab and its Jupyter version in Colab
- `notebooks` skill: embed results, not scaffolding
- the β section (on the toy blobs) now shows its live result as a latent traversal, one row per latent dimension like the CVAE style figure, instead of line plots; the trade-off figure's labels no longer overlap, and no figure or sentence gives a unit ("nats") any more
- notebook: the web assets drop the β arrays only the old line plots used, so the browser downloads less
- the β explorer shows the latent space instead of a traversal, in the same figure as the toy VAE's: the grid of blob positions as each model encodes it, in its two most informative dimensions, next to a grid of codes decoded. The grid is folded at $\beta = 0.1$, diagonal at $0.5$ and $1$, straight at $\beta = 2$ and $4$, diagonal again at $8$ and a point at $16$; the prose describes it. Both latent panels of that figure now share the decoded grid's limits
- every embedded result cell, static or live, is now one call (`show_blob_latent(blob_vae)`, `mo.vstack([beta_choice, show_beta_latent(beta_choice.value)])`). The work behind each figure moved to notebook cells the page does not embed, and the training loop's bookkeeping into a helper, so the code on the page is the model, the loss, the training loop and the dataset. The live cells list the new helper cell among their setup cells
- `notebooks` skill: show code only where it is the subject of the page; a result cell is one call
- one latent figure for every model (`show_latent`): where the encoder puts some inputs, as points coloured by label (MNIST) or as the grid of positions they were made at (the toy, and the β explorer), next to a 9 × 9 grid of codes over $[-3, 3]^2$, decoded
- the live cells are one call each too, with no marimo layout in them (`show_beta_latent(beta_choice)`): the function takes the sliders and shows them above its figure. `run.py` turns a slider passed to a function into its starting value in the Jupyter version

## [2026-12-12] revise | Manim figures move into this repository
- the manim project that draws the vault's figures now lives in `manim/` (its history kept), and `render.py` writes straight into `vault/assets/` instead of an older copy of the vault
- `manim` skill: the house rules for drawing a figure (palette, stroke tiers, the shared arrow and axis factories, LaTeX text, `Figure` and `Animated`, rendering and looking at the result), on top of a Manim Community API reference copied from adithya-s-k/manim_skill (MIT)
- `figures` skill: manim is the default for anything drawn ourselves, the graph of a function included (plotted from the function, so it counts as real computation); data plots still come from notebooks or matplotlib, and a hand-written SVG needs a reason
- re-rendering all 140 figures reproduced 139 byte for byte; `assets/graphs/weighted-cities.webp` was stale and now matches its source, with the edge weights placed by the shared graph code

## [2026-12-12] ingest | Generative models (ETH Zurich, Computer Vision)
- captured `src:f8de44d159` and `src:e0f71f0222`, two lectures on generative models (ETH Zurich, Computer Vision)
- new track `machine-learning/unsupervised-learning/` and page `gaussian-mixture-models`: ancestral sampling, responsibilities with a worked three-component example, why the log-sum blocks closed-form maximum likelihood, EM derived as a tight ELBO (monotone log-likelihood, local optima, the collapsing-covariance singularity), and a GMM versus VAE comparison; figure `assets/gaussian-mixture-models/em-iterations.png` from a one-time EM run on synthetic data
- diffusion-models: noise as convolution of the data distribution (diffused marginals as a Gaussian mixture, new manim figure `diffused-marginals.webp`), why the reverse conditional needs the data distribution, the name $L_{\mathrm{VLB}}$, and the reverse posterior's mean and variance derived by completing the square, with every step of the $\boldsymbol{\epsilon}$ form of its mean
- generative-adversarial-networks: the value-function form $V(D,G)$ and its $2\,\mathrm{JS} - \log 4$, why the generator is held fixed for the inner maximum, concavity of the discriminator objective, alternating update order, and human mesh recovery as an example of a discriminator used as a learned prior
- variational-autoencoders: a pointer to the Jensen derivation of the ELBO in variational-inference instead of a fourth copy, and learned conditional priors with HuMoR's motion model as the example
- autoencoders: LEMO's latent smoothness loss as an example of an autoencoder used as a motion prior
- index and navigation updated

## [2026-12-15] lint | Long inline sets wrap on narrow screens
- graphs, order-relations, sets: `\allowbreak` after the commas of four long inline sets (the two edge sets, the relation $R$, the rainbow colors), so on a phone they wrap instead of running past the page; unchanged where they fit on one line

## [2026-12-30] lint | Wording and figures of the first graph pages
- reworded in the voice of the original garden notes, with their sentences put back, the motivation before each definition, and callouts for definitions and theorems: `graphs`, `walks-paths-cycles`, `connected-components`, `breadth-first-search`, `depth-first-search`. `graphs` now also cites `src:b82962e1a8`
- the remaining images from other places on these pages are redrawn in manim: `density`, `adjacency-matrix`, `adjacency-matrix-weighted`, `tree-vs-cycle`, `graph-tree-forest`, `connected-components`, `weakly-connected`, `strongly-connected`, `traversal-comparison`, `dfs-tree` and `orderings`. The handwritten sheet on edge types is now two figures, `pre-and-post-numbers` and `edge-types`
- new manim figures: `handshakes`, `regular-graphs`, `edge-list-and-adjacency-lists`, `graph-of-a-function`, `subgraphs`, `walk-types`, `condensation`, `giant-component`, `queue-run`, `shortest-paths-by-levels` and `push-or-pop`
- corrected in walks-paths-cycles: in a directed graph two vertices can already form a cycle
- corrected in connected-components: Tarjan's algorithm is based on a depth first search, but not on its finishing order
- depth-first-search: the counter for the pre and post numbers starts at $1$, so that the code gives the numbers in the figure
- added: proofs that breadth first search finds shortest paths and that back edges mean cycles, the number of edges in trees and forests, and the order in which the iterative depth first search visits neighbours
- depth-first-search links to `connectivity` for bridges and articulation points. Only the algorithms for strongly connected components are still open

## [2026-12-30] lint | Labels on callouts, and the names of theorems
- the site shows "Definition:", "Theorem:", "Proof:" or "Example:" in front of the titles of these callouts. The label is left out if the title already says it, and notes and warnings have none
- checked all theorem callouts that carry the name of a result or a person
- named results that were in another kind of callout are now theorems: the Steinitz exchange lemma in `vector-spaces`, the PCA theorem in `linear-autoencoders`, and Vandermonde's identity in `binomial-coefficient`, with its argument as a proof

## [2026-12-30] lint | The graphs page in more depth
- `graphs`: applied the review notes on the page. Vertices are now called $a$, $b$, $c$ and edges $e$, because $u$ and $v$ look too similar. A single vertex in a sum or a degree is still $v$
- moved: graphs versus networks now follows the first example. The examples are in callouts
- added: the three conditions of an equivalence relation for adjacency and for connectivity, the arithmetic of even and odd numbers behind the odd degrees, which regular graphs exist, the names source and sink, the handshaking lemma for directed graphs as a theorem, why no graph has more edges than the complete graph, sparse and dense graphs, and a section on grid graphs, the moves of a knight and hypercubes
- storing a graph: the matrix is now $\mathbf{A}$ with the elements $A_{ij}$, with its diagonal, symmetry and row sums, sentinel values, one bit per entry, and how much memory a sparse network wastes. The edge list shows what it costs to find a degree
- corrected: the distances between the cities are distances as the crow flies, so the edges are flights and not roads
- new manim figures in `assets/graphs/`: `average-degree`, `more-regular-graphs`, `ancestor-tree`, `source-and-sink`, `image-as-graph`, `knight-moves`, `hypercubes` and `sparse-matrices`. `regular-graphs` also shows $k = 4$, `weighted-cities` has six cities, and `adjacency-matrix-weighted` has numbers instead of letters for its vertices

## [2026-12-30] lint | More on regular graphs, reachability and hypercubes
- `graphs`: applied a second round of review notes on the page
- added: what the Petersen graph is and what a planar graph is, why not every regular graph has a symmetric drawing (Frucht graph), when a $k$-regular graph exists as a theorem with the arithmetic behind it, why a path between two vertices is no equivalence relation in a directed graph and how the strongly and weakly connected components fix this, Google as the origin of PageRank, why complete graphs have no self-loops, a mention of A*, the tesseract, and paths in a hypercube by flipping bits
- new manim figures in `assets/graphs/`: `petersen-graph`, `moving-vertices`, `likes-components`, `tesseract` and `flipping-bits`

## [2026-12-30] lint | Walks, paths and cycles in more depth
- `walks-paths-cycles`: reviewed with the notes on the `graphs` page in mind. The section on subgraphs now comes after the walks, so that the introduction leads directly into them
- added: examples in callouts (a walk through a village, the likes as a directed graph, cooking pasta as a DAG), definitions of subgraph, trail, circuit, tree and forest, and theorems with proofs that every walk contains a path, that a tree has $n - 1$ edges and that it has at least two leaves
- corrected: in the table of the six types a walk and a trail can be open or closed, and a cycle does repeat its start
- new manim figures in `assets/walks-paths-cycles/`: `first-walk`, `walk-to-path`, `directed-walks`, `cooking-pasta` and `growing-a-tree`

## [2026-12-30] lint | Formal proofs for walks and trees
- `walks-paths-cycles`: applied the review notes on the page. The houses are now in a town with streets between them, because a path and a neighbourhood already have their own meaning in a graph
- the four proofs keep their intuition and then give the same argument formally with tuples, sets and indices
- new manim figures in `assets/walks-paths-cycles/`: `detours` and `two-paths`
- `writing` skill: a proof has an intuitive and a formal part, and $\ell$ is not used as an index

## [2026-12-30] lint | Connected components and the two searches in more depth
- `connected-components`, `breadth-first-search`, `depth-first-search`: reviewed like the two pages before them. Two vertices are now called $a$ and $b$, also in the figure `edge-types`, and the proofs have a formal part
- connected-components: added why the components are the equivalence classes as a theorem, the least number of components for a given number of edges, definitions of weakly connected components and of the condensation, a proof that the condensation has no cycles, and one-way streets as an example. The call in the code has its arguments in the same order as on the `depth-first-search` page
- breadth-first-search: added the BFS tree, why no edge skips a level, how to notice a cycle, and a maze as an example
- depth-first-search: added the white-path theorem, a proof that an undirected graph only has tree and back edges, Kosaraju's algorithm with a proof and code, and the same maze as an example. This closes the open point about strongly connected components
- new manim figures: `joining-paths`, `adding-edges` and `one-way-streets` in `assets/connected-components/`, `maze-distances` in `assets/breadth-first-search/`, `maze-depth-first` and `kosaraju` in `assets/depth-first-search/`

## [2026-12-30] lint | Giant components derived, and one place for connectivity as an equivalence relation
- `connected-components`: applied the review notes on the page. The random graph is now a definition and the giant component a theorem, with the expected size of a component and a proof for an average degree below 1, the equation $S = 1 - e^{-cS}$ for an average degree above 1, and why there is only one giant component
- `connected-components`, `graphs`: why a path between two vertices gives an equivalence relation, and how this changes in a directed graph, is now only explained on `connected-components`. The `graphs` page keeps adjacency and links to the rest
- new manim figure `giant-component-equation` in `assets/connected-components/`, and `likes-components` moved there from `assets/graphs/`

## [2026-12-30] lint | Review notes on connected components and the two searches
- `connected-components`: the degree of a vertex in a random graph is now a sum of Bernoulli variables with its expected value, and the page says why this is also the average degree of a single graph. The rest of the section uses the same wording
- `breadth-first-search`: why no edge skips a level now has an example, a theorem and a proof, and a figure shows what happens if a vertex is only marked when it is taken out of the queue
- `depth-first-search`: the walk through the maze follows the right-hand rule. The section on cycles names the method, explains the three colours and links to Tarjan's algorithm
- the maze on both pages has a few walls in other places, so that the right-hand rule meets a dead end. The shortest way still has 20 steps
- new manim figures in `assets/breadth-first-search/`: `add-or-take-out` and `skipping-a-level`, and `maze-distances` and `maze-depth-first` are redrawn

## [2026-12-30] lint | One way to draw a path with left-out vertices
- a path whose vertices in between are not shown is now a wavy line in every figure, and a straight line or arrow is a single edge. The waves are irregular, because such a path could go anywhere
- redrawn: `detours` and `two-paths` on `walks-paths-cycles`, `joining-paths` on `connected-components` and `internally-disjoint-paths` on `connectivity`
- new manim figures instead of older images: `pre-and-low-values` on `connectivity`, which now shows one child of each kind, `triangle-inequality` on `shortest-path`, which now shows distances in a graph instead of the sides of a triangle, and `pumping-loop` on `pumping-lemma`
- `manim` skill: the rule for wavy lines

## [2026-12-30] lint | Diffusion in more depth, with its own figures
- `diffusion`: applied the review notes on the page. Added: how the name relates to diffusion in physics and to diffusion models, the similarity to cellular automata such as the Game of Life, a reason for each assumption of the cascade model, and formal definitions of the three models and of spread maximization
- added theorems with proofs: spread maximization is NP-hard (from vertex cover), the expected spread is submodular (by drawing all random numbers in advance), and the voter model reaches consensus with probability 1, with the probability of each opinion. The first one answers the open question from `src:7c2af65529`, so the note about it is gone
- corrected: the guarantee of the greedy algorithm is by Nemhauser, Wolsey and Fisher, and Kempe, Kleinberg and Tardos showed that it applies to the spread. In the linear threshold model an active vertex doesn't only get one chance
- new manim figures in `assets/diffusion/` instead of older images: `rogers-curve`, `independent-cascade` and `linear-threshold`. The old image of the threshold model activated vertices 7 and 1 in the same step, but 1 only has two of five active neighbours at that point, so it now follows one step later
- more new figures: `vertex-cover-network`, `live-edges`, `voter-step`, `voter-grid` and `voter-runs`

## [2026-12-31] ingest | Cellular automata
- captured `src:7e26b088b6` and `src:3041ec3e03`
- new page `cellular-automata` in the theory of computation: the motivation, the formal definition, the elementary cellular automata with rules 90, 30 and 110, Conway's Game of Life with an example, typical patterns and Python code, why there is no algorithm that predicts it, and the step from grids to networks
- new manim figures in `assets/cellular-automata/`: `row-update`, `rule-90-and-30` and `life-update`, and the animations `life-patterns` and `glider-gun`
- `diffusion`: the comparison with cellular automata now links to the new page

## [2026-12-31] lint | Diffusion without the submodularity proof
- `diffusion`: the theorem and proof that the expected spread is submodular are gone again, because they were too much for this page. The greedy algorithm keeps its guarantee in one sentence, and the remark on greedy in the linear threshold model is shorter
- the figure `live-edges` is no longer used on the page and stays in `assets/diffusion/`

## [2026-12-31] lint | Matrix notation for cellular automata
- `cellular-automata`: the grid is now a matrix with entries $X^{(t)}_{ij}$ and the rule looks at the $3 \times 3$ block around a cell, instead of a general grid $\mathbb{Z}^d$ with a list of neighbours. A row of cells is a vector, the living neighbours are counted with a sum over the block, and the example also shows the step as matrices
- `notation`: a grid of values is written as a matrix

## [2026-12-31] lint | Neighbourhoods of cellular automata
- `cellular-automata`: the neighbourhood can be chosen freely, with the Moore and the von Neumann neighbourhood, their radius and the general form of the rule. The history of the Game of Life is shorter
- new manim figure `neighbourhoods` in `assets/cellular-automata/`

## [2026-12-31] lint | Consensus and Nash equilibria
- `diffusion`: a short paragraph on how consensus in the voter model relates to a Nash equilibrium
