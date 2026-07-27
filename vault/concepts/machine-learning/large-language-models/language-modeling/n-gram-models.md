---
title: n-gram models
type: concept
created: 2026-07-16
updated: 2026-07-23
tags: [generative, probability, training]
status: draft
sources: ["src:19b60293fd"]
---

# n-gram models

The **n-gram model** is the original language model: the count-based, pre-neural way of putting a distribution over text. It is worth knowing in its own right, because every later model, [[recurrent-neural-networks|RNN]] and [[transformer]] alike, is a response to exactly where it breaks, and because it is the simplest concrete instance of the [[language-modeling#representation-based-models|representation-based framework]].

The task is the one [[language-modeling]] defines: assign a probability to a whole string $\mathbf{y} = (y_1, \ldots, y_T)$ over a vocabulary $\Sigma$. The chain rule turns that joint probability into a product of next-token conditionals with no approximation,

$$
p(\mathbf{y}) = \prod_{t=1}^{T} p(y_t \mid y_1, \ldots, y_{t-1}),
$$

so, as with any locally normalized model, the whole problem is the conditional $p(y_t \mid \mathbf{y}_{<t})$: the distribution over the next token given the entire string before it. That conditioning string is the difficulty. As the sentence grows, the prefix $\mathbf{y}_{<t}$ can be any of unboundedly many token sequences, so a model that kept one distribution per distinct prefix would need an unbounded table. The prefix has to be squeezed down to a bounded amount of information before it can be stored or computed.

## The Markov assumption

The n-gram model shrinks the prefix with one explicit assumption: **the next token depends only on the last $n-1$ tokens**, and everything before them is discarded. This is the **Markov assumption** (see [[markov-chains]]), applied to language:

$$
p(y_t \mid \mathbf{y}_{<t}) \approx p(y_t \mid y_{t-n+1}, \ldots, y_{t-1}).
$$

The order $n$ names the model, and small values have their own names:

| $n$ | name | conditions on | $p(\mathbf{y})$ factorizes as |
| --- | --- | --- | --- |
| 1 | unigram | nothing | $\prod_t p(y_t)$ |
| 2 | bigram | the previous token | $\prod_t p(y_t \mid y_{t-1})$ |
| 3 | trigram | the previous two | $\prod_t p(y_t \mid y_{t-2}, y_{t-1})$ |

So the order $n$ is a dial on how much history the model keeps: a unigram keeps none and scores each token on its own, a bigram conditions on one previous token, a trigram on two. A larger $n$ captures longer dependencies, but, as the rest of the page shows, its table quickly becomes impossible to estimate and to store.

## Learning is counting

There is no gradient descent here. The parameters of an n-gram model *are* the conditional probabilities, one number per (context, next-token) pair, and the **maximum-likelihood estimate** (see [[maximum-likelihood-estimation]]) works out to a plain ratio of counts.

Write $c(\cdot)$ for a count in the training corpus $\mathcal{D}$: $c(v)$ is how often word $v$ occurs, and $c(u, v)$ how often the ordered pair $u\,v$ occurs consecutively. (The letter $n$ is already the order, so counts get $c$.) Let $N$ be the total number of tokens, and let $\theta$ collect the probability-table entries being estimated.

Every derivation below opens with the same move, which is worth naming once because it is doing real work.

:::note The token-to-type switch
The log-likelihood is a sum over **positions in the corpus**, one term per token. There are $N$ of them, and $N$ is large. But the terms are not all distinct: two positions carrying the same $n$-gram contribute the identical term, because an n-gram model's parameter depends on the n-gram and nothing else. Collecting the repeats,

$$
\ell(\mathcal{D}) \;=\; \underbrace{\sum_{m=1}^{M} \sum_{t=1}^{|\mathbf{y}^{(m)}|} \log \theta_{\,y_t \mid \mathbf{y}_{t-n+1:t-1}}}_{\text{one term per \textit{token}}}
\;=\; \underbrace{\sum_{\mathbf{y} \in \Sigma^{n}} c(\mathbf{y})\, \log \theta_{\,y_n \mid \mathbf{y}_{<n}}}_{\text{one term per \textit{type}}} .
$$

The sum stops ranging over a corpus and starts ranging over the parameter table, with each entry weighted by how often it was used. That is what makes the optimization tractable: the right-hand side has one term per parameter, so the Lagrangian below separates by context, and the counts $c(\mathbf{y})$ are the *only* thing the estimate depends on. It is also the reason a trained n-gram model can be thrown away and rebuilt from counts alone.
:::

:::proof Unigram MLE is the relative frequency
With no context, the model is a single distribution over $\Sigma$, so $\theta = \{p(v)\}_{v \in \Sigma}$. Grouping the corpus product by word type, the log-likelihood is

$$
\ell(\theta) = \log \prod_{t=1}^{N} p(y_t) = \sum_{v \in \Sigma} c(v)\,\log p(v),
$$

to be maximized subject to $\sum_{v} p(v) = 1$. Attach a Lagrange multiplier $\lambda$ to that constraint and solve:

$$
\begin{aligned}
\mathcal{J}(\theta, \lambda) &= \sum_{v} c(v)\log p(v) - \lambda\Big(\textstyle\sum_{v} p(v) - 1\Big), \\
\frac{\partial \mathcal{J}}{\partial p(v)} &= \frac{c(v)}{p(v)} - \lambda = 0 \;\Longrightarrow\; p(v) = \frac{c(v)}{\lambda}, \\
1 = \sum_{v} p(v) &= \frac{1}{\lambda}\sum_{v} c(v) = \frac{N}{\lambda} \;\Longrightarrow\; \lambda = N.
\end{aligned}
$$

Each estimate is the word's share of all tokens:

$$
\hat{p}(v) = \frac{c(v)}{N}.
$$
:::

With no context to condition on, the unigram is nothing but the corpus's word-frequency table. Sampling from it draws words in proportion to how often they appear, so its output is dominated by the commonest tokens, overwhelmingly function words like *the*, *of*, and *and*. It records which words are frequent, not which ones go together.

:::proof Bigram MLE is the conditional relative frequency
Conditioning on the previous token gives one distribution per context, $\theta = \{p(v \mid u)\}$. Grouping the corpus product by pair type, the log-likelihood is

$$
\ell(\theta) = \sum_{u \in \Sigma} \sum_{v \in \Sigma} c(u, v)\,\log p(v \mid u),
$$

now subject to a separate constraint $\sum_{v} p(v \mid u) = 1$ for every context $u$. The contexts do not interact, so this splits into one independent problem per $u$, each with its own multiplier $\lambda_u$ and each identical in form to the unigram case:

$$
\begin{aligned}
\mathcal{J} &= \sum_{u}\Big[\sum_{v} c(u, v)\log p(v \mid u) - \lambda_u\Big(\textstyle\sum_{v} p(v \mid u) - 1\Big)\Big], \\
\frac{\partial \mathcal{J}}{\partial p(v \mid u)} &= \frac{c(u, v)}{p(v \mid u)} - \lambda_u = 0 \;\Longrightarrow\; p(v \mid u) = \frac{c(u, v)}{\lambda_u}, \\
1 = \sum_{v} p(v \mid u) &= \frac{1}{\lambda_u}\sum_{v} c(u, v) = \frac{c(u)}{\lambda_u} \;\Longrightarrow\; \lambda_u = c(u),
\end{aligned}
$$

using $\sum_{v} c(u, v) = c(u)$, since every occurrence of $u$ is followed by exactly one token. The estimate is the fraction of $u$'s occurrences that $v$ followed:

$$
\hat{p}(v \mid u) = \frac{c(u, v)}{c(u)}.
$$
:::

So "how likely is *sang* after *robin*?" is answered by "of all the times *robin* appeared, what fraction were followed by *sang*?". Higher orders repeat the same rule with a longer context: a trigram divides $c(u_1 u_2 v)$ by $c(u_1 u_2)$. Training is one pass over the text to accumulate the counts, and the whole "model" is the resulting table of ratios.

### Where sentences start and stop

The ratios above are silent about the first and last token: the first word has no predecessor to condition on, and nothing yet makes a sentence *end*. The fix is **padding**, the same device as the boundary and filler [[tokenization|special tokens]] a tokenizer inserts. Wrap each string in a pad symbol so that every real token appears in every position of some window. For a 4-gram ending in `... T`, padding the end yields the windows `E X T _`, `X T _ _`, `T _ _ _`, so `T` is counted first as the last word of the context, then the second-last, then the first; padding the front does the same for the opening tokens. An order-$n$ model pads each end with $n - 1$ copies of the pad symbol.

Two things then come for free. The first real token has a context (the pad), and *ending* becomes the ordinary event of emitting a pad, the role the stop symbol $\mathrm{EOS}$ plays in [[language-modeling]]. A bigram scores a padded sentence $\_\ y_1 \cdots y_L\ \_$ as

$$
p(\mathbf{y}) = p(y_1 \mid \_)\ \Big[\textstyle\prod_{t=2}^{L} p(y_t \mid y_{t-1})\Big]\ p(\_ \mid y_L),
$$

where $p(\_ \mid y_L)$, the fraction of sentences that ended right after $y_L$, is what lets generation stop.

:::example A bigram from a small corpus
Three sentences, each wrapped in the pad symbol: `_ a robin sang _`, `_ the sparrow sang _`, and `_ a robin flew _`. Counting each adjacent pair against its left-context word (the pad `_` heads three windows, one per sentence, while *robin* and *sang* each occur twice) gives

$$
\begin{aligned}
\hat{p}(\texttt{a} \mid \_) &= \tfrac{2}{3}, & \hat{p}(\texttt{the} \mid \_) &= \tfrac{1}{3}, & \hat{p}(\texttt{robin} \mid \texttt{a}) &= \tfrac{2}{2} = 1, \\
\hat{p}(\texttt{sang} \mid \texttt{robin}) &= \tfrac{1}{2}, & \hat{p}(\texttt{flew} \mid \texttt{robin}) &= \tfrac{1}{2}, & \hat{p}(\texttt{sang} \mid \texttt{sparrow}) &= 1.
\end{aligned}
$$

The whole model is this table of ratios, built in one pass. Notice that *robin* and *sparrow* are all but interchangeable here, both are birds that *sang*, yet each gets its own separate row: nothing in the table records that they are alike.
:::

This makes precise a description used elsewhere in the vault: an n-gram model's parameters are [[language-modeling#the-objective-as-a-choice-of-divergence|a pile of simplices, one per context]]. For each of the $\lvert\Sigma\rvert^{\,n-1}$ possible histories there is one probability distribution over the next token, a point on the $\lvert\Sigma\rvert$-simplex, and the counts fill them in.

That count $\lvert\Sigma\rvert^{\,n-1}$ is the first warning sign, and it is a hard one. A full table needs a distribution of size $\lvert\Sigma\rvert$ for each of those contexts, on the order of $\lvert\Sigma\rvert^{\,n}$ entries, so each extra token of context multiplies the model's size by $\lvert\Sigma\rvert$.

Two corrections make that count exact rather than merely indicative, and neither changes the verdict. Contexts shorter than $n-1$ occur at the start of a sentence and need their own distributions, so the number of contexts is $\sum_{j=0}^{n-1}\lvert\Sigma\rvert^{\,j}$ rather than just the last term. And a distribution over $\overline{\Sigma}$ has $\lvert\overline{\Sigma}\rvert - 1$ **free** parameters, not $\lvert\overline{\Sigma}\rvert$, because the last one is fixed by the others summing to one. So the honest total is

$$
\big(\lvert\overline{\Sigma}\rvert - 1\big)\sum_{j=0}^{n-1}\lvert\Sigma\rvert^{\,j} = O\big(\lvert\Sigma\rvert^{\,n}\big),
$$

which is the same order. Counting free parameters rather than table entries matters when comparing model families, since it is the free ones that have to be estimated from data. Long contexts are unaffordable to store before there is any question of estimating them. It is also why the n-gram is the crudest [[language-modeling#representing-the-context|representation of context]]: its "encoder" throws away all but the last $n-1$ tokens and looks the result up in a table, where an [[recurrent-neural-networks|RNN]] folds the whole history into a state and a [[transformer]] attends over all of it.

## The sparsity wall

The bigger the $n$, the longer the dependencies the model can reach, and the worse a second problem gets: **most n-grams are never seen**. Two forces empty out longer contexts. The first is pure counting: each extra word of context multiplies the number of *distinct* possible n-grams by roughly $\lvert\Sigma\rvert$, while the corpus stays the same size, so the average count spread over them falls off a cliff and most cells end up zero. The second is language itself: the set of grammatical four- or five-word sequences is astronomically larger than anything anyone has actually written, so most perfectly sensible combinations simply never occur, however large the corpus. And the high-$n$ counts that *do* survive are usually tiny, a handful of occurrences, so even a nonzero estimate is built from too few examples to trust. This is the trade the order $n$ controls: more context, but each context seen far less often, so the estimates get sharper in principle and noisier in practice.

The zeros are the fatal part. Any n-gram absent from the training data gets count zero, hence probability zero, hence forces the probability of *any* string containing it to **exactly zero**. A single unseen pair vetoes an otherwise reasonable sentence.

:::example One unseen pair, zero probability
Reuse the bigram from the corpus above and score the perfectly ordinary sentence *the sparrow flew*:

$$
p(\text{the sparrow flew}) = \underbrace{\hat{p}(\texttt{the} \mid \_)}_{1/3}\ \cdot\ \hat{p}(\texttt{sparrow} \mid \texttt{the})\ \cdot\ \underbrace{\hat{p}(\texttt{flew} \mid \texttt{sparrow})}_{?}\ \cdot\ \hat{p}(\_ \mid \texttt{flew}).
$$

The corpus contains *robin flew* and *sparrow sang*, but never *sparrow flew*, so $c(\texttt{sparrow}, \texttt{flew}) = 0$ and $\hat{p}(\texttt{flew} \mid \texttt{sparrow}) = 0$. That single zero collapses the entire product to zero: the model declares a fluent sentence impossible, purely because one adjacent pair was missing from training, even though *robin flew* was seen and sparrows plainly fly.
:::

The standard patch is **smoothing**, which moves a little probability mass onto the unseen. The simplest is **Laplace (add-$\varepsilon$) smoothing**, which adds a constant to every count before normalizing. For a bigram, with $m = \lvert\Sigma\rvert$ the vocabulary size,

$$
\hat{p}(v \mid u) = \frac{c(u, v) + \varepsilon\,\hat{p}(v)}{c(u) + \varepsilon}.
$$

This is still a valid distribution over the next token, and it is worth checking why, because a patched estimate that no longer summed to one would be useless.

:::proof Add-$\varepsilon$ smoothing stays a distribution
Every term is nonnegative, since counts, $\varepsilon$, and the unigram $\hat{p}(v)$ are. For the sum over next tokens, the shared denominator pulls out and the numerators collapse using $\sum_{v} c(u, v) = c(u)$ and $\sum_{v} \hat{p}(v) = 1$:

$$
\sum_{v \in \Sigma} \hat{p}(v \mid u)
= \frac{\sum_{v} c(u, v) + \varepsilon \sum_{v} \hat{p}(v)}{c(u) + \varepsilon}
= \frac{c(u) + \varepsilon}{c(u) + \varepsilon}
= 1.
$$

The $\varepsilon\,\hat{p}(v)$ added to each numerator is exactly balanced by the $\varepsilon$ added to the denominator, so mass is moved onto unseen pairs without any leaking away.
:::

The parameter $\varepsilon$ dials between two extremes: at $\varepsilon = 0$ it is the raw count estimate, and as $\varepsilon \to \infty$ every conditional flattens toward the unigram (and, if the added mass is uniform, toward $1/m$). A small $\varepsilon$ leaves the seen counts nearly intact while lifting the zeros just off the floor. Better smoothers (Kneser-Ney, and backoff schemes that fall back from a trigram to a bigram to a unigram when counts run out) do the same job more carefully, but the ceiling is the same.

Smoothing rescues the zeros but not the deeper limitation they expose. Look again at *the sparrow flew*. The model had every reason to expect it: it had seen *robin flew*, and *robin* and *sparrow* occur in almost the same contexts. A person reading the count table would spot the resemblance at once. The bigram cannot, because $c(\texttt{robin}, \texttt{flew})$ and $c(\texttt{sparrow}, \texttt{flew})$ are separate cells, and a large count in one places nothing in the other. Each word is an atomic symbol with its own independent row, so *sparrow flew* stays zero however often *robin flew* was seen. The point is not that the similarity is undetectable, it is that a table of counts over atomic symbols has nowhere to store it. That is the wall smoothing cannot touch, and it is exactly the signal [[word-embeddings|learned embeddings]] were built to capture.

:::note Generation can get stuck in a loop
The same short memory that limits scoring also traps generation. Because each next token depends only on the last $n-1$, the generator is a walk over the model's finite-state machine (the note at the end of the page), and a corpus with repetitive phrasing can leave it in a cycle it cannot leave. Train a bigram where *my dog* is reliably followed by *chased a cat* and *a cat* by *ran towards my dog*. Seeded with *my dog*, it then emits *my dog chased a cat ran towards my dog chased a cat* and on forever: with no memory beyond the current token it cannot notice it is repeating.
:::

## The first neural language model

The **neural probabilistic language model** ([[nplm-2003|Bengio et al. 2003]]) breaks that wall by changing what the model reads. It keeps the n-gram window, still a next-word predictor over the last $n-1$ tokens, but replaces the lookup table of counts with a small neural network that represents each word as a learned vector. It is widely regarded as the first neural language model, and it is where learned [[word-embeddings|word vectors]] came from.

The architecture is the [[language-modeling#representation-based-models|represent-compare-project]] chain in its earliest concrete form. Map each of the $n-1$ context tokens through a shared **embedding** matrix $\mathbf{E}$ to a vector, concatenate them into one context vector $\mathbf{x}$, pass it through a $\tanh$ hidden layer, and softmax the result over the vocabulary:

$$
\mathbf{x} = \big[\,\mathbf{E}\,y_{t-n+1};\ \ldots;\ \mathbf{E}\,y_{t-1}\,\big],
\qquad
p(y_t \mid \mathbf{y}_{<t}) = \mathrm{softmax}\!\big(\mathbf{b} + \mathbf{W}\mathbf{x} + \mathbf{U}\tanh(\mathbf{d} + \mathbf{H}\mathbf{x})\big).
$$

![Each context word is looked up in the shared embedding matrix E, the vectors are concatenated into x, and a tanh hidden layer feeds a softmax over the vocabulary. The direct connection W is an optional shortcut from x to the output. Reaching one word further back adds a slab of weights, not a multiplicative blow-up in table size.|470](../../../../assets/n-gram-models/bengio-nplm.svg)

The two weight matrices do the work the counts used to. The hidden layer $\mathbf{H}$ mixes the context vectors into features of the whole $(n-1)$-word window, $\mathbf{U}$ turns those features into a score for every vocabulary word, and the optional $\mathbf{W}$ is a direct linear shortcut from the embeddings to the output. The whole thing is trained end to end by [[language-modeling#maximum-likelihood-estimation|maximizing the log-likelihood]] of the corpus, the same objective the counts maximized in closed form above, now reached by gradient descent because no closed form exists. Nothing is counted.

The generalization wall falls first, and the sparsity wall with it, both for the same reason: the shared embedding $\mathbf{E}$. Because the network reads *vectors* rather than symbols, and similar words are pushed to nearby vectors, it **generalizes across words**. This is exactly the cell the count table could not fill. *robin* and *sparrow* occur in near-identical contexts, so training pushes their embeddings close together, and the network then reads *sparrow flew* almost the way it reads the well-attested *robin flew*: the zero of our earlier example becomes a sensible nonzero probability, with no cell for that pair ever having been touched. Bengio's own example is the same effect one step larger: having seen *"the cat is walking in the bedroom"*, the model raises the probability of *"a dog was running in a room"*, because *(cat, dog)*, *(the, a)*, *(bedroom, room)* land close together, something a count of the second sentence's trigrams (zero) could never do. That same continuity dissolves the **sparsity wall**: the model is a smooth function of the embeddings, so an unseen n-gram is interpolated from nearby seen ones instead of being assigned probability zero, no smoothing hack required.

The storage wall falls too, and this is the paper's headline structural claim. The parameter count is $\lvert\Sigma\rvert(1 + nm + h) + h(1 + (n-1)m)$, dominated by $\lvert\Sigma\rvert(nm + h)$: it grows only *linearly* with the vocabulary and with the order $n$, where a count table grows like $\lvert\Sigma\rvert^{\,n}$. Reaching one token further back adds a slab of weights instead of multiplying the whole model, which is why the network could actually use more context than the n-grams it beat. What does *not* fall is the fixed window itself: like any n-gram the model still cannot see past $n-1$ tokens, which is exactly what the [[recurrent-neural-networks|RNN]] later removed, a successor [[nplm-2003|the paper itself proposes]].

This is the hinge of the whole track. The embeddings that were a mere by-product here became the target in their own right once [[word2vec]] stripped the expensive hidden layer away to learn them cheaply, and the represent-compare-project shape survived intact all the way to the [[transformer]].

:::note An n-gram is a weighted finite-state machine
A bigram model has a state for the current token and a transition to each possible next token weighted by $\hat{p}(y_t \mid y_{t-1})$, which is exactly a probabilistic finite-state automaton. That every n-gram is a [[classical-language-models|weighted automaton]] (indeed a probabilistic one) is what lets the whole automaton toolkit apply to it directly: it is automatically [[language-modeling|locally normalized]] (each state's outgoing weights form a normalized distribution by construction), and its [[language-modeling#tightness|tightness]] reduces to a reachability condition on the states.
:::
