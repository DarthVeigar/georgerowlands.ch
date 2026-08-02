---
title: Dense retrieval
type: concept
created: 2026-08-01
updated: 2026-08-02
tags: [embeddings, training, transformer]
status: draft
sources: ["src:c5fead394e", "src:d44d17cb61"]
---

# Dense retrieval

**Dense retrieval** represents queries and documents with fixed-dimensional learned vectors. Unlike [[sparse-retrieval]], their coordinates do not correspond to terms in a fixed vocabulary. The model instead learns a space in which texts with similar meanings lie close together, even when they share few terms.

Let $\mathbf{x}=(x_1,\ldots,x_{\ell_{\mathbf{x}}})$ be a query and $\mathbf{d}=(d_1,\ldots,d_{\ell_{\mathbf{d}}})$ a document. Both are sequences of terms. Dense retrieval maps each sequence to a vector in $\mathbb{R}^h$, where the embedding dimension $h$ is much smaller than the vocabulary size and most coordinates are nonzero.

## Bi-encoders

A **bi-encoder** represents the query and document independently. A query encoder $f_q$ and document encoder $f_d$ produce

$$
\mathbf{h}_{\mathbf{x}}
=
f_q(\mathbf{x})
\in\mathbb{R}^h,
\qquad
\mathbf{h}_{\mathbf{d}}
=
f_d(\mathbf{d})
\in\mathbb{R}^h.
$$

The encoders may share parameters, but they need not. Retrieval compares the two vectors with a cheap score, usually an inner product:

$$
s_{\mathrm{bi}}(\mathbf{x},\mathbf{d})
=
\mathbf{h}_{\mathbf{x}}^\top
\mathbf{h}_{\mathbf{d}}.
$$

Let $\alpha$ be the angle between two nonzero encoder outputs. Their inner product separates into vector lengths and direction:

$$
\mathbf{h}_{\mathbf{x}}^\top\mathbf{h}_{\mathbf{d}}
=
\lVert\mathbf{h}_{\mathbf{x}}\rVert_2
\lVert\mathbf{h}_{\mathbf{d}}\rVert_2
\cos\alpha.
$$

Normalizing each output gives

$$
\widehat{\mathbf{h}}_{\mathbf{x}}
=
\frac{\mathbf{h}_{\mathbf{x}}}
{\lVert\mathbf{h}_{\mathbf{x}}\rVert_2},
\qquad
\widehat{\mathbf{h}}_{\mathbf{d}}
=
\frac{\mathbf{h}_{\mathbf{d}}}
{\lVert\mathbf{h}_{\mathbf{d}}\rVert_2},
$$

and therefore

$$
\widehat{\mathbf{h}}_{\mathbf{x}}^\top
\widehat{\mathbf{h}}_{\mathbf{d}}
=
\frac{
\mathbf{h}_{\mathbf{x}}^\top\mathbf{h}_{\mathbf{d}}
}{
\lVert\mathbf{h}_{\mathbf{x}}\rVert_2
\lVert\mathbf{h}_{\mathbf{d}}\rVert_2
}
=
\cos\alpha.
$$

Cosine scoring thus compares direction alone. An unnormalized inner product also rewards large vector norms, so cosine search and maximum inner-product search need not produce the same ranking.

Since $\mathbf{h}_{\mathbf{d}}$ does not depend on the query, every document can be encoded once and stored. At query time, the system computes one query vector and searches the stored document vectors for the top-$k$ matches. If $f_d$ changes, those stored vectors must be recomputed. Precomputation is therefore the serving consequence of independent encoding, not a separate modeling advantage.

### Averaging pretrained word embeddings

The simplest semantic bi-encoder can be built without retrieval training. A pretrained [[word-embeddings|word embedding]] assigns every vocabulary term $t$ a vector

$$
\mathbf{e}(t)\in\mathbb{R}^h.
$$

For example, [[word2vec]] places terms that occur in similar contexts near one another. Aggregating these vectors such as by averaging gives one representation for a complete query or document:

$$
\begin{aligned}
\overline{\mathbf{e}}(\mathbf{x})
&=
\frac{1}{\ell_{\mathbf{x}}}
\sum_{i=1}^{\ell_{\mathbf{x}}}
\mathbf{e}(x_i),
\\
\overline{\mathbf{e}}(\mathbf{d})
&=
\frac{1}{\ell_{\mathbf{d}}}
\sum_{i=1}^{\ell_{\mathbf{d}}}
\mathbf{e}(d_i).
\end{aligned}
$$

The cosine score is then

$$
s_{\mathrm{mean}}(\mathbf{x},\mathbf{d})
=
\frac{
\overline{\mathbf{e}}(\mathbf{x})^\top
\overline{\mathbf{e}}(\mathbf{d})
}{
\lVert\overline{\mathbf{e}}(\mathbf{x})\rVert_2
\lVert\overline{\mathbf{e}}(\mathbf{d})\rVert_2
}.
$$

This already permits semantic matching. A query term can contribute to the score through a nearby document term rather than through an identical vocabulary coordinate. The construction is also cheap, but it loses information at each step. A static embedding gives every sense of a term the same vector. Averaging then discards order and lets many weakly relevant terms dilute one decisive term. Most importantly, word2vec learns which terms occur in similar contexts, not which documents answer a query.

### Contextual text encoders

Early [[contextualized-word-embeddings|contextual encoders]] include [[cove-2017|CoVe]], pretrained through machine translation, and [[elmo-2018|ELMo]], pretrained through bidirectional language modeling. Both produce an occurrence-specific state at each input position and were originally used as frozen features rather than as retrieval models.

In general, a contextual encoder $g_{\theta}$ replaces the one-vector-per-term assumption by mapping a sequence to one state per input position:

$$
g_{\theta}(\mathbf{d})
=
(\mathbf{u}_1,\ldots,\mathbf{u}_{\ell_{\mathbf{d}}}),
\qquad
\mathbf{u}_i\in\mathbb{R}^h.
$$

Each $\mathbf{u}_i$ depends on the whole document, so the same term can receive different representations in different contexts. A pooling function then compresses the sequence into one document vector:

$$
\mathbf{h}_{\mathbf{d}}
=
\mathrm{pool}\bigl(g_{\theta}(\mathbf{d})\bigr).
$$

With [[bert|BERT]], pooling might select the final [CLS] state or average the contextual states. The same construction produces $\mathbf{h}_{\mathbf{x}}$ for the query. This is more expressive than averaging static word vectors because the encoder sees word order and context before pooling.

A pretrained language encoder does not automatically define a good retrieval space. BERT's pretraining objectives teach contextual language representations, but they do not directly require relevant query-document pairs to have higher scores than irrelevant pairs.

**Sentence Transformers** close this gap by combining a contextual Transformer, a pooling rule, and similarity or contrastive training. Pretrained Sentence Transformer checkpoints therefore expose one retrieval-oriented vector for a whole query or document. They are contextual encoders wrapped and trained as bi-encoders, not a separate representation family.

## Cross-encoders

A **cross-encoder** jointly encodes the query and one candidate document. A Transformer receives both texts in one sequence and produces a pair-dependent representation:

$$
\mathbf{h}_{\mathbf{x},\mathbf{d}}
=
\mathrm{pool}
\left(
g_{\phi}
\left(
[\mathrm{CLS},\mathbf{x},\mathrm{SEP},\mathbf{d},\mathrm{SEP}]
\right)
\right).
$$

A learned vector $\mathbf{w}\in\mathbb{R}^h$ and bias $b\in\mathbb{R}$ then give the relevance score

$$
s_{\mathrm{cross}}(\mathbf{x},\mathbf{d})
=
\mathbf{w}^{\top}\mathbf{h}_{\mathbf{x},\mathbf{d}}+b.
$$

Every query position can interact with every document position before the score is formed. This lets the model test fine-grained relevance directly, rather than compressing each text before they meet. The cost is that $\mathbf{h}_{\mathbf{x},\mathbf{d}}$ depends on both inputs. Document representations cannot be precomputed, and scoring $M$ candidates requires $M$ joint encoder passes.

![A bi-encoder independently maps the query and document to vectors before comparing them. A cross-encoder processes both texts together so their positions can interact before it predicts relevance.|900](../../../assets/dense-retrieval/bi-encoder-vs-cross-encoder.jpg)

The diagram shows mean pooling and $h=384$ for one bi-encoder implementation. Neither choice defines the architecture. The defining difference is whether query and document representations are computed independently or jointly.

Bi-encoders therefore suit first-stage retrieval over a large corpus. A cross-encoder is normally too expensive to compare with every document. Instead, let $\mathcal{C}_k(\mathbf{x})$ be a set of $k$ candidates returned by a bi-encoder or sparse retriever. The cross-encoder reranks only this set and returns the best $m$:

$$
\mathcal{R}_m(\mathbf{x})
=
\operatorname*{arg\,top\text{-}m}_{
\mathbf{d}\in\mathcal{C}_k(\mathbf{x})
}
s_{\mathrm{cross}}(\mathbf{x},\mathbf{d}),
\qquad
m\leq k.
$$

The first stage provides coverage and corpus-scale efficiency. The cross-encoder spends its richer computation only where the final ordering is uncertain.

## Dense Passage Retrieval

**Dense Passage Retrieval** (DPR) is a bi-encoder for open-domain question answering. It uses separate BERT encoders for questions and passages. Both start from pretrained BERT parameters, and each final [CLS] state supplies an $h=768$ dimensional vector. DPR scores a question and passage with the bi-encoder inner product $s_{\mathrm{bi}}$.

### Contrastive objective

**Contrastive training** makes the desired retrieval geometry explicit. For training example $i$, let $\mathbf{x}^{(i)}$ be the question, let $\mathbf{d}^{+(i)}$ be a relevant passage, and let

$$
\mathcal{N}^{(i)}
=
\left\{
\mathbf{d}_1^{-(i)},\ldots,\mathbf{d}_n^{-(i)}
\right\}
$$

be a set of candidate negatives. Include the positive to form the complete candidate set

$$
\mathcal{C}^{(i)}
=
\left\{\mathbf{d}^{+(i)}\right\}
\cup
\mathcal{N}^{(i)}.
$$

If the model assigns probability $p_i(\mathbf{d})$ to each candidate, the ordinary categorical negative log-likelihood for the one correct passage is

$$
L_i
=
-\log p_i\left(\mathbf{d}^{+(i)}\right).
$$

DPR has scores rather than probabilities. A softmax turns the scores over this finite candidate set into a categorical distribution:

$$
p_i(\mathbf{d})
=
\frac{
\exp s_{\mathrm{bi}}(\mathbf{x}^{(i)},\mathbf{d})
}{
\displaystyle
\sum_{\mathbf{d}'\in\mathcal{C}^{(i)}}
\exp s_{\mathrm{bi}}(\mathbf{x}^{(i)},\mathbf{d}')
}.
$$

Substituting the positive passage into the negative log-likelihood and expanding the denominator gives

$$
L_i
=
-\log
\frac{
\exp s_{\mathrm{bi}}(\mathbf{x}^{(i)},\mathbf{d}^{+(i)})
}{
\exp s_{\mathrm{bi}}(\mathbf{x}^{(i)},\mathbf{d}^{+(i)})
+
\sum_{j=1}^{n}
\exp s_{\mathrm{bi}}(\mathbf{x}^{(i)},\mathbf{d}_j^{-(i)})
}.
$$

For compactness, define

$$
s_i^+
=
s_{\mathrm{bi}}(\mathbf{x}^{(i)},\mathbf{d}^{+(i)}),
\qquad
s_{ij}^-
=
s_{\mathrm{bi}}(\mathbf{x}^{(i)},\mathbf{d}_j^{-(i)}).
$$

Expanding the negative logarithm now exposes the competition between candidates:

$$
L_i
=
\log
\left(
\exp s_i^+
+
\sum_{j=1}^{n}\exp s_{ij}^-
\right)
-
s_i^+.
$$

Let $p_i^+$ and $p_{ij}^-$ be the corresponding softmax probabilities. The score derivatives are

$$
\frac{\partial L_i}{\partial s_i^+}
=
p_i^+-1,
\qquad
\frac{\partial L_i}{\partial s_{ij}^-}
=
p_{ij}^-.
$$

The positive score is pushed upward until its probability approaches 1. A negative with a large softmax probability receives the strongest downward push. The loss therefore learns only relative scores within the candidate set, and the choice of negatives defines the distinction the encoders learn.

### Choosing negatives

- **Random negatives** teach broad topic separation but soon become too easy.
- **In-batch negatives** reuse the other examples' positive passages, giving many alternatives without extra encoding.
- **Hard negatives** from a strong sparse retriever share terms or topic with the question but do not answer it. They force the dense model to learn the finer relevance boundary that lexical matching missed.

Hard-negative mining also creates risk. A supposedly negative passage may contain a valid answer that the labels omitted. The loss then pushes a relevant passage away as a false negative. Better mining is not simply mining the highest-scoring errors. It also requires reliable relevance judgments.

## Approximate nearest-neighbor search

For a corpus $\mathcal{D}$ containing $N=|\mathcal{D}|$ documents, exact retrieval computes

$$
\mathcal{D}_k(\mathbf{x})
=
\operatorname*{arg\,top\text{-}k}_{\mathbf{d}\in\mathcal{D}}
\mathbf{h}_{\mathbf{x}}^\top\mathbf{h}_{\mathbf{d}}.
$$

A direct scan compares the query with all $N$ documents and costs $O(Nh)$ inner-product work. An **approximate nearest-neighbor** (ANN) index reduces latency by avoiding most of those comparisons. It returns an approximate top-$k$ set, trading search time against the chance of recovering every member of the exact top-$k$ set.

Common names in implementations refer to different levels of the stack:

- **Faiss** (Facebook AI Similarity Search) is a vector-search library. It provides exact search as well as several approximate index families.
- **Hierarchical Navigable Small World** (HNSW) builds a multilayer proximity graph and searches it by moving toward increasingly similar vectors.
- **IVFFlat** is an inverted-file index. It partitions vectors into coarse cells, probes only the cells nearest the query, and compares the full stored vectors within those cells. The common name is IVFFlat rather than IVFlat.

Faiss offers HNSW and IVF variants, so choosing the library does not itself choose the search behavior.

The result is approximate at two separate levels. The learned score is only a model of relevance, and ANN search may fail to recover the exact highest-scoring vectors under that model. This distinction separates representation errors from index-search errors without requiring the internal details of any particular ANN index.
