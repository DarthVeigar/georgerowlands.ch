---
title: "Neural Machine Translation by Jointly Learning to Align and Translate"
type: paper
created: 2026-07-15
updated: 2026-07-15
tags: [paper, attention, architecture]
status: draft
sources: ["src:84801c8410", "src:d414ff5b97"]
authors: [Bahdanau D., Cho K., Bengio Y.]
year: 2014
venue: ICLR 2015
url: https://arxiv.org/abs/1409.0473
raw: "src:84801c8410"
---

# Neural Machine Translation by Jointly Learning to Align and Translate

**Paper:** [arXiv](https://arxiv.org/abs/1409.0473)

This is the paper that invented [[attention]]. It is worth reading for what it was *trying* to fix, because the mechanism that now defines the [[transformer]] arrived as a repair to a specific bottleneck in machine translation, three years before anyone proposed dropping recurrence entirely.

## The problem

The encoder-decoder models of the day squeezed an entire source sentence into **one fixed-length vector**, and the decoder generated the translation from that vector alone. The paper's conjecture, stated plainly in its abstract, is that this fixed-length vector is the bottleneck: a 5-word sentence and a 50-word sentence get the same budget, so quality falls off as sentences get longer. Their evidence is a performance curve that degrades with source length for the fixed-vector model and stays flat for theirs.

## Key contribution

Let the decoder **(soft-)search** the source instead. Rather than one context vector for the whole sentence, the encoder keeps a hidden state per source word, and at each output step the decoder computes a fresh context vector as a weighted average of all of them, with the weights produced by a small feed-forward network scoring each source state against the decoder's current state. Every step gets its own view of the source.

Two things make this more than an engineering fix.

The weights are **learned jointly** with the translation objective. Nothing supervises the alignment, and no alignment is annotated. It falls out of training to translate well, which is why the paper's title says *jointly*.

The search is **soft**. The model does not commit to a source segment, it spreads weight over all of them, so the whole thing stays differentiable and trains by backpropagation like any other layer. That is the move later work generalizes: a hard lookup replaced by a differentiable weighted average.

## Results

![Alignment matrix for the English sentence "The agreement on the European Economic Area was signed in August 1992" and its French translation. Each cell is the weight of a source word for a target word, white being high. The weights track the diagonal, except where "European Economic Area" maps to the reversed "zone économique européenne".|420](../assets/align-and-translate-2014/alignment-matrix.png)

The alignment weights can be read directly as a matrix, and this is the paper's most reproduced figure. It is mostly diagonal because English and French mostly share word order, and the interesting part is where it is not: "European Economic Area" becomes "zone économique européenne", the order reverses, and the weights cross over to follow it. The model was never told these languages reorder adjectives. It learned that because translating well required it.

The paper also reports translation quality comparable to the state-of-the-art phrase-based statistical system on English-to-French, which is what made the neural approach credible rather than promising.

## Takeaways

- Attention was a fix for an information bottleneck, not a general theory of computation. That framing explains its shape: it exists to let one position pull from many.
- The alignment matrix is a cheap and honest interpretability artifact, and one of the few in deep learning that shows a model doing something recognizable to a linguist.
- The scoring network here is **additive attention**, a one-hidden-layer feed-forward net. [[attention-2017]] later swaps it for a scaled dot product, which is the same idea run through a matrix multiply.
- "Soft" is doing the work. Making the lookup differentiable is what let the alignment be learned rather than annotated.
