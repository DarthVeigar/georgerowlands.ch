---
title: MinHash and LSH
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, probability, embeddings]
status: draft
sources: ["src:5cebff1261"]
---

# MinHash and LSH

> Among $n$ items, find every pair that is similar.

The question is everywhere: near-duplicate web pages, mirrored sites, plagiarism, and **deduplicating a training corpus**, which is how large text datasets are built before a model ever sees them. Image retrieval poses it too, as when filling a hole in a photograph from a library of similar scenes.

![A photograph with a region removed, beside candidate images from a large collection that could plausibly complete the scene.](../../../assets/minhash-and-lsh/scene-completion.png)

The obvious method fails on scale rather than on accuracy. Vectorize each item, pick a distance $d$, and report the pairs with $d(x_i, x_j) \leq t$. That is $\binom{n}{2}$ comparisons, so $O(n^2)$, and a million documents means half a trillion pairs.

Three ideas together bring that down to roughly linear in $n$:

1. **shingling** turns each document into a set;
2. **min-hashing** compresses each set into a short signature that preserves similarity;
3. **locality-sensitive hashing** avoids comparing most pairs at all.

![The pipeline from documents to shingle sets to minhash signatures to candidate pairs.](../../../assets/minhash-and-lsh/pipeline.png)

## Jaccard similarity

The similarity measure throughout is the **Jaccard similarity** of two sets, the fraction of their union that lies in their intersection:

$$
\mathrm{sim}(A, B) = \frac{|A \cap B|}{|A \cup B|}
$$

and the corresponding **Jaccard distance**

$$
d(A, B) = 1 - \frac{|A \cap B|}{|A \cup B|}
$$

so similar sets are close. Normalizing by the union is what stops a long document being similar to everything simply by containing more.

## Shingling

To compare documents as sets, each document must first *become* one.

Taking the set of words fails, and the reason is instructive: it discards **order**, so two documents with the same vocabulary in different arrangements come out identical. Taking only the important words, by [[sparse-retrieval|TF-IDF]], has the same defect.

A **$k$-shingle**, or $n$-gram, is any run of $k$ consecutive tokens, where a token may be a character or a word. The document becomes the set of all its $k$-shingles. Order now survives inside each shingle, so rearranging the text changes the set.

The choice of $k$ is a real trade-off. Small $k$ makes almost every document share almost every shingle; large $k$ makes even near-duplicates share few. Character shingles of $k \approx 5$ to $10$ are common for text.

Shingles are long and there are many, so they are usually **hashed** to fixed-width integers, say four bytes giving $2^{32}$ possible values, where collisions are rare enough to ignore.

## Min-hashing

A shingle set is still large. Represent the corpus as a matrix with one row per possible shingle and one column per document, a $1$ meaning that document contains that shingle. Column similarity is then exactly Jaccard similarity, and set intersection and union are bitwise AND and OR.

The matrix is enormous and extremely sparse, so the goal becomes a short **signature** per column that preserves similarity between columns.

**Min-hashing** produces one. Fix $k$ hash functions over the rows. For each document and each hash function, the signature entry is the smallest hash value among the rows where that document has a $1$:

1. give every column a slot per hash function, initialized to infinity;
2. scan the rows; for each row and each column with a $1$ there, replace the slot with the row's hash value if it is smaller.

One pass over the matrix produces every signature, which matters because the matrix is far too large to hold.

:::info Why min-hashing preserves similarity
The property the whole construction rests on, which the source flags for expansion and does not state, is:

$$
\Pr\big[h_{\min}(A) = h_{\min}(B)\big] = \mathrm{sim}(A, B)
$$

The minimum over $A \cup B$ is equally likely to fall on any of its members, and the two minima agree exactly when that member also lies in $A \cap B$. So the chance of agreement is $|A \cap B| / |A \cup B|$, which is the Jaccard similarity itself.

Each hash function is therefore one Bernoulli trial with success probability equal to the similarity, and the fraction of the $k$ signature entries that agree estimates it. More hash functions mean a tighter estimate, which is the only thing $k$ controls.
:::

## Locality-sensitive hashing

Signatures are short, and comparing all pairs of them is still $O(n^2)$. The last step avoids most comparisons entirely.

Fix a threshold $t$, say $0.8$, so a pair is a **candidate** when its signatures agree on at least $80\%$ of their entries. Rather than testing every pair, hash the signatures so that similar ones land in the same bucket, and compare only within buckets.

**Locality-sensitive hashing** does this by banding. Split the signature matrix into $b$ **bands** of $r$ rows each, so $k = br$. Hash each document's portion of each band into a table with as many buckets as possible. A pair is a candidate if it collides in **at least one** band.

The reasoning is that a genuinely similar pair agrees on most entries and so will match entirely within some band, while a dissimilar pair is unlikely to match across a whole band even once. Requiring agreement over a run of $r$ entries, rather than one, is what makes an accidental collision expensive.

$b$ and $r$ are the tuning parameters, trading false negatives against the number of pairs actually compared. For a pair of similarity $s$, the probability of becoming a candidate is

$$
1 - (1 - s^r)^b
$$

which as a function of $s$ is an S-curve with its steep rise near $s \approx (1/b)^{1/r}$. Choosing $b$ and $r$ so that the rise sits at the desired threshold is what tunes the scheme.

:::note Mostly a skeleton in the source
The source carries six open markers on this material, and one section's worked example is a literal placeholder. Left open here: an example separating Jaccard similarity from other measures, a worked shingling example showing two documents that a bag of words cannot tell apart, worked examples for the bit-vector and min-hashing steps and code for them, and a derivation of the S-curve above. The source also asks whether Jaccard similarity and shingling deserve pages of their own.
:::

Approximate nearest-neighbour search over dense vectors, as covered on [[dense-retrieval]], addresses the same scaling problem for embeddings rather than sets, and LSH is one of the family of methods there alongside HNSW and inverted file indexes.
