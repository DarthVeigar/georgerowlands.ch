---
title: Sparse retrieval
type: concept
created: 2026-08-01
updated: 2026-08-01
tags: [math, embeddings]
status: draft
sources: ["src:fe139cb491", "src:c5fead394e", "src:d44d17cb61"]
---

# Sparse retrieval

Many tasks ask which terms distinguish one document from the rest of a collection. Search engines are the canonical application. **Sparse retrieval** answers by giving every term in a fixed vocabulary its own coordinate.

Let

$$
\Sigma
=
\{t_1,\ldots,t_V\}
$$

be a vocabulary of $V$ terms. A document $\mathbf{d}$ is represented by one vector

$$
\mathbf{v}(\mathbf{d})
=
\begin{bmatrix}
v_1(\mathbf{d}) & \cdots & v_V(\mathbf{d})
\end{bmatrix}^{\top}
\in
\mathbb{R}^{V},
$$

where coordinate $v_j(\mathbf{d})$ is the value assigned to term $t_j$. The corpus does not share one vector. If it contains $N$ documents, it has $N$ vectors, and stacking them gives an $N\times V$ document-term matrix. A query uses the same $V$ coordinates.

If $t_j$ does not occur in $\mathbf{d}$, then $v_j(\mathbf{d})=0$. A document contains only a tiny fraction of a large vocabulary, so almost all coordinates are zero. This is what **sparse** means here.

The coordinates remain tied to exact terms. This is both the strength and the limitation of sparse retrieval. It reliably matches names, quotations, product codes, and new identifiers, but it cannot match a paraphrase when the query and document share no useful term. [[dense-retrieval|Dense retrieval]] addresses that vocabulary mismatch, and hybrid retrieval can use both signals.

## Bag of words

Let $f_{t,\mathbf{d}}$ be the raw count of term $t\in\Sigma$ in document $\mathbf{d}$.

The document length is the total number of term occurrences:

$$
\ell_{\mathbf{d}}
=
\sum_{t\in\Sigma}
f_{t,\mathbf{d}}.
$$

The most direct sparse representation is the **bag of words**. Coordinate $j$ simply stores the number of times term $t_j$ occurs:

$$
\mathbf{v}_{\mathrm{BoW}}(\mathbf{d})
=
\begin{bmatrix}
f_{t_1,\mathbf{d}}
&
\cdots
&
f_{t_V,\mathbf{d}}
\end{bmatrix}^{\top}.
$$

It is called a bag because it records which terms occur and how many times, but not where they occur. Any permutation of a document has the same vector. The representation is sparse and easy to compute, but raw counts have two immediate problems. Long documents accumulate larger counts, and a common term such as “the” can receive a large coordinate despite saying little about the document's topic.

## Term frequency

**Term frequency-inverse document frequency**, or **TF-IDF**, refines the bag-of-words representation by combining two quantities. Term frequency adjusts a term's raw count within one document. Inverse document frequency discounts terms that occur throughout the corpus.

The first idea is that a term matters to a document if it occurs frequently in that document. Suppose the search query is “the offside rule.” A first filter could keep only documents containing all three terms, but many survivors would still be irrelevant. Counting how often each query term occurs gives a finer signal.

Raw counts introduce a length problem. A long document can mention a term more times than a short document even when the term occupies a smaller share of its content. Term frequency is therefore a family of local weighting schemes rather than one fixed formula.

### Relative frequency

The relative-frequency form divides by the total number of terms in the document:

$$
\mathrm{tf}_{\mathrm{rel}}(t,\mathbf{d})
=
\frac{
f_{t,\mathbf{d}}
}{
\ell_{\mathbf{d}}
}.
$$

This value is a genuine proportion. It answers what fraction of the document consists of term $t$.

### Maximum-normalized frequency

Another normalization divides by the largest term count in the same document:

$$
\mathrm{tf}_{\mathrm{max}}(t,\mathbf{d})
=
\frac{
f_{t,\mathbf{d}}
}{
\displaystyle\max_{t'\in\Sigma} f_{t',\mathbf{d}}
}.
$$

The most frequent term receives 1. Unlike relative frequency, this is not a term share. It expresses a term's count relative to the document's maximum count.

### Augmented frequency

**Augmented term frequency** introduces a parameter $k\in[0,1]$:

$$
\mathrm{tf}_{\mathrm{aug}}(t,\mathbf{d})
=
\begin{cases}
k
+
(1-k)
\frac{
f_{t,\mathbf{d}}
}{
\displaystyle\max_{t'\in\Sigma} f_{t',\mathbf{d}}
},
&
f_{t,\mathbf{d}}>0,
\\[6pt]
0,
&
f_{t,\mathbf{d}}=0.
\end{cases}
$$

Start with the maximum-normalized value, which lies in $(0,1]$ for a present term. The transformation $u\mapsto k+(1-k)u$ compresses that interval into $(k,1]$. Every present term receives a baseline close to $k$, while the most frequent term still receives 1 and the ordering of present terms is preserved.

The parameter $k$ controls how much the exact counts matter. At $k=0$, augmented TF is maximum-normalized TF. As $k$ approaches 1, all present terms receive nearly the same value, so the representation approaches binary presence or absence. The usual $k=0.5$ is halfway between these behaviors. These values are relative scores, not percentages of the document.

### Log-scaled frequency

A fourth common choice is the **log-scaled term frequency**:

$$
\mathrm{tf}_{\log}(t,\mathbf{d})
=
\log\bigl(1+f_{t,\mathbf{d}}\bigr).
$$

It keeps increasing with the raw count but with diminishing returns. No single term can dominate merely by being repeated many times.

:::example “Rule” in a short document
Take the eight-term document “the offside rule is a rule in football.” The term “rule” occurs twice, so

$$
f_{\mathrm{rule},\mathbf{d}}=2.
$$

Relative frequency gives

$$
\mathrm{tf}_{\mathrm{rel}}(\mathrm{rule},\mathbf{d})
=
\frac{2}{8}
=
0.25.
$$

The term therefore occupies 25% of the document. Its count is also the largest count, so maximum normalization gives

$$
\mathrm{tf}_{\mathrm{max}}(\mathrm{rule},\mathbf{d})
=
\frac{2}{2}
=
1.
$$

With $k=0.5$, augmented frequency gives

$$
\mathrm{tf}_{\mathrm{aug}}(\mathrm{rule},\mathbf{d})
=
0.5
+
(1-0.5)\frac{2}{2}
=
1.
$$

This substitution is worth inspecting. Augmentation does not compromise between 0.25 and 1 for a maximum-frequency term. It maps every maximum-frequency term to 1, independent of $k$. “Rule” may be important, but this local statistic cannot separate it from another tied maximum. The terms “offside” and “football” still need the corpus-level comparison supplied by IDF.
:::

## Inverse document frequency

Term frequency alone can overvalue common terms. In the query “the offside rule,” the term “the” may appear often in almost every document. Its local count is high, but it contributes little evidence that a document is specifically about football rules.

IDF measures how much information a term provides by asking how rare it is across all documents. Let $\mathcal{D}$ be a corpus of $N=|\mathcal{D}|$ documents and let

$$
n_t
=
\left|
\left\{
\mathbf{d}\in\mathcal{D}:t\in\mathbf{d}
\right\}
\right|
$$

be the number of documents containing term $t$. The unsmoothed inverse document frequency is

$$
\mathrm{idf}(t,\mathcal{D})
=
\log\frac{N}{n_t}.
$$

A rare term has small $n_t$ and high IDF. A term present in every document has $n_t=N$ and IDF zero. The logarithm base changes every score by the same positive scale and therefore does not change rankings when used consistently.

The unsmoothed expression is undefined at $n_t=0$. It is tempting to add one only to the denominator, but $\log\frac{N}{1+n_t}$ becomes negative when $n_t=N$. A standard nonnegative smoothing is

$$
\mathrm{idf}_{\mathrm{smooth}}(t,\mathcal{D})
=
\log
\frac{N+1}{n_t+1}
+1.
$$

The added 1 outside the logarithm is a convention, not a mathematical requirement. It keeps even a corpus-wide term at weight 1 instead of zero, so smoothed and unsmoothed IDF have different baselines.

The combined score is

$$
\mathrm{tfidf}(t,\mathbf{d},\mathcal{D})
=
\mathrm{tf}(t,\mathbf{d})
\mathrm{idf}(t,\mathcal{D}).
$$

:::example A term that cannot distinguish the documents
Consider the corpus:

- Document 1: “the offside rule is a rule in football”
- Document 2: “the offside rule is a rule in soccer”
- Document 3: “in hockey there is no such thing as the offside rule”

The term “rule” occurs in all three documents, so under unsmoothed IDF

$$
\mathrm{idf}(\mathrm{rule},\mathcal{D})
=
\log\frac{3}{3}
=
0.
$$

Every local TF variant is multiplied by zero. For Document 1 this gives

- relative TF-IDF: $0.25\cdot0=0$,
- maximum-normalized TF-IDF: $1\cdot0=0$,
- augmented TF-IDF: $1\cdot0=0$.

This does not say that “rule” is meaningless inside Document 1. It says that “rule” cannot distinguish Document 1 from this particular corpus. The terms “football,” “soccer,” and “hockey” carry that contrast.

:::

## Searching with TF-IDF

TF-IDF instantiates the sparse-vector definition from the introduction. For vocabulary term $t_j$, set

$$
\begin{aligned}
v_j(\mathbf{d})
&=
\mathrm{tf}(t_j,\mathbf{d})
\mathrm{idf}(t_j,\mathcal{D}),
\\
v_j(\mathbf{x})
&=
\mathrm{tf}(t_j,\mathbf{x})
\mathrm{idf}(t_j,\mathcal{D}).
\end{aligned}
$$

The query IDF is computed from the document corpus $\mathcal{D}$, not from the one-query collection. Query and document vectors therefore assign the same meaning to coordinate $j$. A simple retrieval score sums the document's TF-IDF coordinates for the query terms. The vector-space version compares the complete query and document vectors.

For later sums, write

$$
\Sigma_{\mathbf{x}}
=
\left\{
t\in\Sigma:f_{t,\mathbf{x}}>0
\right\}
$$

for the set of distinct terms present in the query.

The full calculation is easiest to see on a small corpus.

:::example From documents to TF-IDF vectors
Start with four documents:

- Document 1: “The sky is blue.”
- Document 2: “The sun is bright today.”
- Document 3: “The sun in the sky is bright.”
- Document 4: “We can see the shining sun, the bright sun.”

After lowercasing, removing selected stop terms, and stemming where necessary, use:

- Document 1: “sky blue”
- Document 2: “sun bright today”
- Document 3: “sun sky bright”
- Document 4: “can see shining sun bright sun”

The first figure builds the term-count matrix on the left and converts each row to relative term frequency on the right.

![The four document rows first record raw counts for blue, bright, can, see, shining, sky, sun, and today. Dividing each row by its term count produces the relative term-frequency matrix.|820](../../../assets/sparse-retrieval/tfidf-term-frequency.png)

The second figure counts in how many documents each term appears. With $N=4$ and base-10 logarithms, a term appearing once receives $\log_{10}(4/1)\approx0.602$, while a term appearing three times receives $\log_{10}(4/3)\approx0.125$.

![Document frequencies are accumulated below the count matrix, then converted into one inverse-document-frequency weight per vocabulary term.|820](../../../assets/sparse-retrieval/tfidf-inverse-document-frequency.png)

The last step multiplies each column of the TF matrix by the corresponding IDF value.

![Broadcasting the IDF row across the term-frequency matrix yields one TF-IDF row per document. The largest value in each row is highlighted.|820](../../../assets/sparse-retrieval/tfidf-scores.png)

This operation is an elementwise [[hadamard-product|Hadamard product]] with the IDF row [[broadcasting|broadcast]] across documents, not an ordinary matrix product. The output makes the corpus-relative interpretation visible. “Blue” is strongest in Document 1 because it appears nowhere else. “Today” is strongest in Document 2 for the same reason. “Bright” and “sun” receive smaller weights because they occur in three documents.
:::

### Cosine scoring

Using the sparse query and document vectors defined above, cosine retrieval scores

$$
s_{\mathrm{TFIDF}}(\mathbf{x},\mathbf{d})
=
\frac{
\mathbf{v}(\mathbf{x})^\top\mathbf{v}(\mathbf{d})
}{
\lVert\mathbf{v}(\mathbf{x})\rVert_2
\lVert\mathbf{v}(\mathbf{d})\rVert_2
}.
$$

Expanding the inner product over the nonzero query coordinates gives the equivalent term-wise form

$$
s_{\mathrm{TFIDF}}(\mathbf{x},\mathbf{d})
=
\frac{
\displaystyle
\sum_{t\in\Sigma_{\mathbf{x}}}
\mathrm{tfidf}(t,\mathbf{x},\mathcal{D})
\mathrm{tfidf}(t,\mathbf{d},\mathcal{D})
}{
\lVert\mathbf{v}(\mathbf{x})\rVert_2
\lVert\mathbf{v}(\mathbf{d})\rVert_2
}.
$$

### The short-query approximation

A common ranking approximation exploits the fact that queries are usually short, so most query terms occur once. It then goes one step further and assigns every present query term the same query-side value:

$$
\mathrm{tfidf}(t,\mathbf{x},\mathcal{D})
\approx
1
\qquad
\text{for }t\in\Sigma_{\mathbf{x}}.
$$

Count one alone does not make the query-side TF-IDF values identical because their IDFs may differ. Setting them all to 1 is therefore a deliberate simplification that discards query-term weighting.

The query norm is also constant while ranking documents for one fixed query. With binary query coordinates it equals $\sqrt{|\Sigma_{\mathbf{x}}|}$, so dropping it cannot change the document order. The resulting ranking score is

$$
s_{\mathrm{short}}(\mathbf{x},\mathbf{d})
\propto
\frac{
\displaystyle
\sum_{t\in\Sigma_{\mathbf{x}}}
\mathrm{tfidf}(t,\mathbf{d},\mathcal{D})
}{
\lVert\mathbf{v}(\mathbf{d})\rVert_2
}.
$$

The document norm must remain because it varies across candidates and prevents a long document from winning merely by accumulating more weighted terms. The vector norm $\lVert\mathbf{v}(\mathbf{d})\rVert_2$ is different from the document length $\ell_{\mathbf{d}}$. The former measures the magnitude of the TF-IDF vector, while the latter counts the document's term occurrences.

## The inverted index

The vector equations describe the score, but a search engine does not materialize every query-document dot product. Doing so would repeatedly inspect coordinates that are zero.

A forward representation answers, “Which terms occur in this document?” An **inverted index** reverses that mapping and answers, “Which documents contain this term?” For each vocabulary term $t$, its posting list is

$$
\mathcal{P}(t)
=
\left\{
\bigl(\mathbf{d},f_{t,\mathbf{d}},\ell_{\mathbf{d}}\bigr)
:
f_{t,\mathbf{d}}>0
\right\}.
$$

The index may store the final normalized TF-IDF coordinate instead of the raw count, or retain the count and document length so that a score such as BM25 can be computed at query time. Corpus-wide values such as $n_t$ and IDF are stored once per term.

![The query terms select two posting lists. Only documents in their union are scored, while every other document is skipped. Posting entries also store the term statistics that TF-IDF and BM25 need.|760](../../../assets/sparse-retrieval/inverted-index.svg)

For an additive sparse score, initialize an accumulator $S[\mathbf{d}]=0$. For each $t_j\in\Sigma_{\mathbf{x}}$, traverse only $\mathcal{P}(t_j)$. The inner-product numerator, for example, is accumulated as

$$
S[\mathbf{d}]
\mathrel{+}=
v_j(\mathbf{x})v_j(\mathbf{d}).
$$

Finally, return the $k$ largest nonzero accumulators. A document outside

$$
\bigcup_{t\in\Sigma_{\mathbf{x}}}\mathcal{P}(t)
$$

shares no term with the query and must have score zero, so it is never visited.

:::example Querying two posting lists
Suppose “offside” occurs in Documents 1, 2, and 3, while “football” occurs only in Document 1. For the query “offside football,” retrieval reads those two posting lists. Document 1 receives contributions from both terms, Documents 2 and 3 receive only the “offside” contribution, and every other document is untouched.
:::

This is similar to caching, with one important distinction. The index does not cache final query-document scores because the future queries are unknown. It caches reusable document-term facts, then combines only the facts selected by the current query. Before top-$k$ selection, the work is proportional to

$$
\sum_{t\in\Sigma_{\mathbf{x}}}|\mathcal{P}(t)|
$$

rather than to all $N$ documents or all $V$ vocabulary coordinates. This reuse, together with compact posting lists and pruning, makes sparse retrieval an efficient first stage for large-scale search.

## BM25

**BM25** is a refinement of TF-IDF for the same exact-term retrieval setting. It remains a common default because it needs no training, uses the same inverted index, and adds only two main parameters. Its scoring rule addresses two problems:

- repeated occurrences of a term should help, but with diminishing returns,
- the same term count should mean less in a long document than in a short one.

Cosine TF-IDF compares two complete vectors and therefore contains a vector-norm denominator. BM25 instead defines the document score directly as a sum over the distinct query terms:

$$
s_{\mathrm{TFIDF}}^{\mathrm{sum}}(\mathbf{x},\mathbf{d})
=
\sum_{t\in\Sigma_{\mathbf{x}}}
\mathrm{idf}(t,\mathcal{D})
\mathrm{tf}(t,\mathbf{d}).
$$

There is no outer ratio because BM25 does not use cosine similarity. Instead, document-length normalization will enter the TF factor for each matched term. The product

$$
\mathrm{idf}(t,\mathcal{D})
\mathrm{tf}(t,\mathbf{d})
$$

is the amount added to the document score by term $t$. IDF depends on the corpus, while TF depends on the term count inside this document. BM25 retains this product but gives both factors precise forms.

### Saturating term frequency

First ignore document length and write $f=f_{t,\mathbf{d}}$. The TF function should have these properties:

- $\mathrm{tf}(0)=0$, so an absent term contributes nothing,
- $\mathrm{tf}(f)$ is monotonically increasing, so another occurrence never lowers the score,
- $\mathrm{tf}(f)$ is bounded, so repetition alone cannot make the score arbitrarily large,
- $\mathrm{tf}(f)$ is concave, so its increase from $f$ to $f+1$ becomes smaller as $f$ grows.

These requirements do not determine one unique function. BM25 uses a simple one-parameter rational curve. Begin with

$$
u(f)
=
\frac{f}{f+k_1},
\qquad
k_1>0.
$$

The numerator makes $u(0)=0$. Because the numerator and denominator both grow linearly with $f$, their ratio approaches 1 rather than growing without bound. The parameter $k_1$ locates the halfway point because

$$
u(k_1)
=
\frac{k_1}{k_1+k_1}
=
\frac{1}{2}.
$$

Multiplying by $k_1+1$ anchors one occurrence at 1:

$$
\mathrm{tf}_{\mathrm{sat}}(f)
=
\frac{(k_1+1)f}{f+k_1}.
$$

The three reference values follow by direct substitution:

$$
\begin{aligned}
\mathrm{tf}_{\mathrm{sat}}(0)
&=
\frac{(k_1+1)0}{0+k_1}
=0,
\\
\mathrm{tf}_{\mathrm{sat}}(1)
&=
\frac{k_1+1}{1+k_1}
=1,
\\
\lim_{f\to\infty}\mathrm{tf}_{\mathrm{sat}}(f)
&=
k_1+1.
\end{aligned}
$$

Before length normalization, a term occurring once therefore has TF equal to 1, so that term adds exactly its IDF to the summed score. Repeated occurrences can add more, but their TF can never exceed $k_1+1$.

Term counts are integers, so diminishing returns can be seen directly from the increase caused by one more occurrence:

$$
\begin{aligned}
\Delta(f)
&=
\mathrm{tf}_{\mathrm{sat}}(f+1)
-
\mathrm{tf}_{\mathrm{sat}}(f)
\\
&=
\frac{(k_1+1)k_1}
{(f+k_1)(f+k_1+1)}.
\end{aligned}
$$

This quantity is positive, which proves monotonicity, and its denominator grows with $f$, which proves that successive occurrences add less. Treating $f$ as continuous gives the equivalent calculus statements

$$
\frac{\partial\mathrm{tf}_{\mathrm{sat}}}{\partial f}
=
\frac{(k_1+1)k_1}{(f+k_1)^2}
>0,
\qquad
\frac{\partial^2\mathrm{tf}_{\mathrm{sat}}}{\partial f^2}
=
-\frac{2(k_1+1)k_1}{(f+k_1)^3}
<0.
$$

The negative second derivative is precisely what concavity means here. The curve still rises, but its slope decreases.

The parameter $k_1$ controls the transition between binary occurrence and raw counting:

$$
\lim_{k_1\to0^+}\mathrm{tf}_{\mathrm{sat}}(f)=1
\quad\text{for }f>0,
\qquad
\lim_{k_1\to\infty}\mathrm{tf}_{\mathrm{sat}}(f)=f.
$$

Small $k_1$ makes one occurrence almost as valuable as many. Large $k_1$ delays saturation and approaches raw-count TF-IDF.

### Document-length normalization

Recall that $\ell_{\mathbf{d}}$ is the number of term occurrences in the document being scored. If the corpus is $\mathcal{D}=\{\mathbf{d}_1,\ldots,\mathbf{d}_N\}$, its average document length is

$$
\bar{\ell}
=
\frac{1}{N}
\sum_{i=1}^{N}
\ell_{\mathbf{d}_i}.
$$

The ratio $\ell_{\mathbf{d}}/\bar{\ell}$ says how long the current document is relative to that average. BM25 turns it into the length multiplier

$$
a(\mathbf{d})
=
1-b+b\frac{\ell_{\mathbf{d}}}{\bar{\ell}},
\qquad
b\in[0,1].
$$

The earlier saturation formula had $f+k_1$ in its denominator. Length normalization replaces only that $k_1$ by $k_1a(\mathbf{d})$:

$$
\begin{aligned}
f_{t,\mathbf{d}}+k_1
&\longrightarrow
f_{t,\mathbf{d}}+k_1a(\mathbf{d})
\\
&=
f_{t,\mathbf{d}}
+
k_1
\left(
1-b+b\frac{\ell_{\mathbf{d}}}{\bar{\ell}}
\right).
\end{aligned}
$$

The resulting BM25 term frequency is

$$
\mathrm{tf}_{\mathrm{BM25}}(t,\mathbf{d})
=
\frac{
(k_1+1)f_{t,\mathbf{d}}
}{
f_{t,\mathbf{d}}
+
k_1a(\mathbf{d})
}.
$$

The average length is called the **pivot** because it is the point at which the adjustment changes direction. For an average-length document, $a(\mathbf{d})=1$, so the original saturation formula is unchanged. When $b>0$, a shorter document has $a(\mathbf{d})<1$ and a longer document has $a(\mathbf{d})>1$.

The count required to reach a chosen TF value makes the effect precise. Let $0<c<k_1+1$ be the desired value and solve

$$
\begin{aligned}
c
&=
\frac{(k_1+1)f}
{f+k_1a(\mathbf{d})}
\\
\Longrightarrow\qquad
f
&=
\frac{c}
{k_1+1-c}
\,k_1a(\mathbf{d}).
\end{aligned}
$$

The required count is proportional to $a(\mathbf{d})$. When $b>0$, a document twice the average length therefore needs more occurrences than an average-length document to reach the same TF value.

The parameter $b$ controls the strength of this correction:

- At $b=0$, $a(\mathbf{d})=1$ for every document and length is ignored.
- At $b=1$, $a(\mathbf{d})=\ell_{\mathbf{d}}/\bar{\ell}$ and the correction uses the full length ratio.
- Between 0 and 1, the correction interpolates between those endpoints.

:::example Saturation and length normalization are different effects
Let $k_1=1.2$ and $b=0.75$.

For an average-length document, $a(\mathbf{d})=1$. Its BM25 TF values are

- if $f_{t,\mathbf{d}}=1$, then $\mathrm{tf}_{\mathrm{BM25}}(t,\mathbf{d})=1$,
- if $f_{t,\mathbf{d}}=2$, then $\mathrm{tf}_{\mathrm{BM25}}(t,\mathbf{d})=1.375$,
- if $f_{t,\mathbf{d}}=10$, then $\mathrm{tf}_{\mathrm{BM25}}(t,\mathbf{d})\approx1.964$,
- as $f_{t,\mathbf{d}}\to\infty$, the TF approaches $2.2$.

The second occurrence adds $0.375$, not another full unit, and even ten repetitions remain below the ceiling.

Now take a document twice the average length. Its length multiplier is

$$
a(\mathbf{d})
=
1-0.75+0.75\cdot2
=
1.75,
$$

so the denominator's half-saturation term is $k_1a(\mathbf{d})=1.2\cdot1.75=2.1$. Two occurrences now give

$$
\mathrm{tf}_{\mathrm{BM25}}(t,\mathbf{d})
=
\frac{(1.2+1)2}{2+2.1}
\approx
1.073.
$$

Saturation explains why the second occurrence is worth less than the first. Length normalization explains why the same two occurrences are worth less in the longer document.
:::

### BM25 variants

Like TF-IDF, BM25 appears in several formulations with small adaptations or approximations. Implementations differ in their IDF smoothing, whether they include a constant numerator factor, and whether they model repeated query terms. One compact form combines unsmoothed IDF with the unscaled, length-aware saturation curve:

$$
s_{\mathrm{BM25}}^{\mathrm{unscaled}}(\mathbf{x},\mathbf{d})
=
\sum_{t\in\Sigma_{\mathbf{x}}}
\log\frac{N}{n_t}
\frac{
f_{t,\mathbf{d}}
}{
f_{t,\mathbf{d}}
+
k_1
\left(
1-b+b\frac{\ell_{\mathbf{d}}}{\bar{\ell}}
\right)
}.
$$

The two parameters have distinct effects:

- $k_1$ controls how quickly repeated occurrences saturate and therefore how much term frequency can influence the score relative to IDF,
- $b$ controls how strongly document length moves the saturation point.

Another common form includes the factor $k_1+1$ in the numerator. For a fixed $k_1$, that factor multiplies every document score by the same positive constant, so it changes the scale but not the ranking. The formulation below includes this factor and replaces $\log(N/n_t)$ with a smoothed BM25 IDF.

### The BM25 IDF

The TF factor above asks how strongly $t$ occurs within one document. The IDF factor asks a separate question: how strongly does the presence of $t$ distinguish relevant from non-relevant documents?

BM25 answers through the **binary independence model**. For each query term, define a binary feature

$$
X_t(\mathbf{d})
=
\mathbb{1}[t\in\mathbf{d}],
$$

and let $Z\in\{0,1\}$ indicate whether the document is relevant. The model assumes that the features $X_t$ are conditionally independent once $Z$ is known. This assumption is not literally true because terms co-occur, but it makes the document's relevance log odds decompose into a sum of contributions from individual query terms.

For one term, define

$$
\begin{aligned}
p_t
&=
\mathbb{P}(X_t=1\mid Z=1),
\\
q_t
&=
\mathbb{P}(X_t=1\mid Z=0).
\end{aligned}
$$

Thus $p_t$ is the probability that a relevant document contains $t$, while $q_t$ is the probability that a non-relevant document contains it. Relative to a document without $t$, observing $t$ changes the relevance log odds by

$$
\begin{aligned}
\log\frac{p_t}{q_t}
-
\log\frac{1-p_t}{1-q_t}
&=
\log
\frac{
p_t(1-q_t)
}{
q_t(1-p_t)
}.
\end{aligned}
$$

This is an odds ratio. If $p_t>q_t$, the term is more common among relevant documents and its contribution is positive. If $p_t=q_t$, the term tells us nothing about relevance and the contribution is zero.

The probabilities must be estimated from counts. Suppose $R$ judged documents are relevant and $r_t$ of them contain $t$. Then the unsmoothed estimates would be

$$
\widehat{p}_t
=
\frac{r_t}{R},
\qquad
\widehat{q}_t
=
\frac{n_t-r_t}{N-R}.
$$

A zero presence count, a zero absence count, or no judgments at all can make these estimates 0, 1, or undefined. The resulting log odds would be infinite or undefined. **Half-count smoothing** prevents this by adding $0.5$ to both the presence and absence counts. Equivalently, it is the posterior mean under a $\operatorname{Beta}(0.5,0.5)$ prior:

$$
\widehat{p}_t
=
\frac{r_t+0.5}{R+1},
\qquad
\widehat{q}_t
=
\frac{n_t-r_t+0.5}{N-R+1}.
$$

The extra 1 in each denominator is the total pseudocount, $0.5+0.5$. Substituting the smoothed estimates into the odds ratio gives the Robertson-Spärck Jones IDF with relevance information:

$$
\mathrm{idf}_{\mathrm{RSJ}}(t\mid R,r_t)
=
\log
\frac{
(r_t+0.5)(N-R-n_t+r_t+0.5)
}{
(R-r_t+0.5)(n_t-r_t+0.5)
}.
$$

When no relevance judgments are available, set $R=r_t=0$. The smoothed estimate of $p_t$ then remains at the neutral prior value $0.5$, while $q_t$ is estimated from the whole corpus. The result is the classical BM25 IDF:

$$
\mathrm{idf}_{\mathrm{RSJ}}(t,\mathcal{D})
=
\log
\frac{
N-n_t+0.5
}{
n_t+0.5
}.
$$

The numerator counts documents without the term and the denominator counts documents with it. The half-counts smooth both groups. This weight is negative when a term occurs in more than half of the corpus, which is consistent with the original log-odds interpretation but often undesirable in a search engine. A common nonnegative variant is

$$
\mathrm{idf}_{+}(t,\mathcal{D})
=
\log
\left(
1+
\frac{
N-n_t+0.5
}{
n_t+0.5
}
\right).
$$

Other implementations use $\log(N/n_t)$ or clip negative values. These choices change the exact scores, but all preserve the TF-IDF idea that rare terms should contribute more.

The probabilistic argument explains the corpus-wide IDF factor. It is separate from the TF construction above, which explains how counts and document length change the strength of a match. BM25 multiplies the two factors just as TF-IDF does.

Combining the nonnegative IDF with the length-normalized TF gives a common BM25 form:

$$
s_{\mathrm{BM25}}(\mathbf{x},\mathbf{d})
=
\sum_{t\in\Sigma_{\mathbf{x}}}
\mathrm{idf}_{+}(t,\mathcal{D})
\frac{
(k_1+1)f_{t,\mathbf{d}}
}{
f_{t,\mathbf{d}}
+
k_1
\left(
1-b+b\frac{\ell_{\mathbf{d}}}{\bar{\ell}}
\right)
},
$$

where the sum is over distinct query terms. Every part now has a defined role: $\mathrm{idf}_{+}$ measures corpus rarity, $f_{t,\mathbf{d}}$ measures the within-document count, $k_1$ controls saturation, and $b$ controls length normalization.

Classical presentations may also multiply each summand by a query-frequency factor

$$
\mathrm{tf}_{\mathrm{query}}(t,\mathbf{x})
=
\frac{
(k_3+1)f_{t,\mathbf{x}}
}{
k_3+f_{t,\mathbf{x}}
},
\qquad
k_3>0.
$$

Modern search queries are usually short and contain each informative term once. In that case $f_{t,\mathbf{x}}=1$ and the factor is exactly 1, so it is commonly omitted.

The final score is still a sum of additive term contributions, so the inverted-index procedure above applies unchanged. A posting needs the term count and document length, and no neural model or document re-encoding is required when the corpus changes. The score can also be explained term by term. Together with robust starting values around $k_1=1.2$ to $2$ and $b=0.75$, these properties explain why BM25 is both a strong baseline and a common production retriever.
