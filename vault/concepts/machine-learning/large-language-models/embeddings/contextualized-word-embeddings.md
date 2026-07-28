---
title: Contextualized word embeddings
type: concept
created: 2026-07-08
updated: 2026-07-27
tags: [embeddings, training, architecture]
status: draft
sources: ["src:d44d17cb61", "src:7be2edb99d", "[[cove-2017]]", "[[elmo-2018]]", "src:e99b21bf44"]
---

# Contextualized word embeddings

A [[word-embeddings|static word embedding]] such as [[word2vec]] or [[glove]] gives each word type a single fixed vector. That vector has to average every sense of the word: "play" gets one embedding whether it means a theater play or to play a game. A **contextualized** word embedding instead produces a different vector for each token occurrence, computed from the whole sentence it appears in, so "play" in "games or play online" and in "watch a play" get different representations.

![A contextualized model looks at the whole sentence before assigning each word an embedding, so the same word gets different vectors when it carries different meanings in different contexts.|560](../../../../assets/contextualized-word-embeddings/elmo-robin-williams.png)

These models were the first successful use of [[transfer-learning|transfer learning]] in NLP. A network is pretrained on a large corpus, then its internal representations are reused as **features** for downstream tasks: the pretrained weights are frozen and their outputs are fed, alongside ordinary word embeddings, into a task-specific model. They are the immediate predecessors of [[bert]].

## CoVe: context vectors from a translation encoder

**CoVe** (Context Vectors, [[cove-2017|McCann et al. 2017]]) gets contextual representations as a by-product of machine translation. The motivation is an analogy with computer vision, where deep models are routinely initialized with a CNN pretrained on ImageNet: NLP had been transferring only its lowest layer, the word vectors, so CoVe transfers a whole pretrained encoder instead. The recipe has two stages:

1. Train an attentional sequence-to-sequence English-to-German translation model whose encoder is a two-layer bidirectional [[long-short-term-memory|LSTM]] (see [[recurrent-neural-networks|bidirectional RNNs]]), the **MT-LSTM**, fed fixed [[glove|GloVe]] vectors.
2. Throw away the decoder and reuse the frozen MT-LSTM as a feature extractor. For a sentence of GloVe vectors, it emits a sequence of 600-dimensional context vectors:

$$
\mathrm{CoVe}(w) = \mathrm{MT\text{-}LSTM}(\mathrm{GloVe}(w)).
$$

The transfer step is simply to concatenate each word's GloVe vector with its CoVe vector and use the result as the input embedding to any downstream model:

$$
\tilde{w} = [\,\mathrm{GloVe}(w);\ \mathrm{CoVe}(w)\,].
$$

Adding CoVe on top of GloVe improved sentiment, question classification, entailment, and question answering, with the largest gains where context matters most. A telling detail: the more translation data the MT-LSTM was trained on, the more its context vectors helped downstream, and translation data is far more plentiful than labeled data for most NLP tasks.

![Adding CoVe to GloVe improves downstream accuracy over GloVe alone across sentiment (SST, IMDb), question classification (TREC), entailment (SNLI), and question answering (SQuAD).|560](../../../../assets/cove-2017/cove-vs-glove.png)

## ELMo: context vectors from a language model

**ELMo** (Embeddings from Language Models, [[elmo-2018|Peters et al. 2018]]) took the same feature-based idea but replaced translation with [[language-modeling|language modeling]] as the pretraining task, which needs no parallel data, only raw text. Because a standard language model is left-to-right and would only see context on one side, ELMo trains **two** LSTMs: a forward LM predicting each token from its left context, and a backward LM predicting it from its right context, sharing their token and softmax layers. Together they form a bidirectional LM (biLM). Its input layer is a character CNN, so the biLM has no fixed vocabulary and can represent even out-of-vocabulary words.

The two directions are trained jointly, maximizing the log-likelihood of each token under both its left and its right context:

$$
\sum_{k=1}^{N} \Big( \log p(t_k \mid t_1, \dots, t_{k-1};\ \Theta_x, \overrightarrow{\Theta}_{\text{LSTM}}, \Theta_s) + \log p(t_k \mid t_{k+1}, \dots, t_N;\ \Theta_x, \overleftarrow{\Theta}_{\text{LSTM}}, \Theta_s) \Big),
$$

where the token-representation parameters $\Theta_x$ and the softmax parameters $\Theta_s$ are shared across the two directions, while each keeps its own LSTM weights. Sharing the input and output layers ties the two LMs together rather than training them as fully separate models.

ELMo adds two innovations over CoVe:

**Use all layers, not just the top one.** A biLM with $L$ layers produces $L+1$ representations for the token at position $k$: the raw token embedding plus one hidden state per layer (each the concatenation of the forward and backward states),

$$
R_k = \{\, \mathbf{h}_{k,j}^{LM} \mid j = 0, \dots, L \,\}, \qquad \mathbf{h}_{k,j}^{LM} = [\,\overrightarrow{\mathbf{h}}_{k,j};\ \overleftarrow{\mathbf{h}}_{k,j}\,].
$$

**Learn a task-specific combination of those layers.** Rather than keep only the last layer, ELMo collapses the $L+1$ representations into one vector using weights learned per downstream task:

$$
\mathbf{ELMo}_k^{\text{task}} = \gamma^{\text{task}} \sum_{j=0}^{L} s_j^{\text{task}}\, \mathbf{h}_{k,j}^{LM},
$$

where the $s_j^{\text{task}}$ are softmax-normalized layer weights and $\gamma^{\text{task}}$ is a scalar scale. The scale is not cosmetic: it lets the downstream model match the magnitude of the frozen biLM vectors to the rest of its own features. In some tasks the paper also layer-normalizes each biLM layer before weighting, because the token layer, first LSTM layer, and second LSTM layer can have different activation distributions.

![Assembling an ELMo embedding: the biLM hidden states at each layer are concatenated (forward with backward), then collapsed across layers by a weighted sum into one contextualized vector per token. The layer weights $s_j$ and the scale $\gamma$ are not fixed; the biLM stays frozen while these are learned anew for each downstream task, so every task dials in its own mixture of the biLM's layers.|520](../../../../assets/contextualized-word-embeddings/elmo-embedding.png)

This matters because different layers capture different things (lower layers lean syntactic, higher layers lean semantic), so a parsing task and a sentiment task can each dial in the mixture they need. ELMo showed this concretely by probing the frozen biLM: its **top** layer is best at word-sense disambiguation (a semantic probe), while its **first** layer is best at part-of-speech tagging (a syntactic probe), and on both probes the biLM beats CoVe, which is part of why ELMo transfers better.

To use ELMo in practice, concatenate the ELMo vector for each token with that token's input embedding at the lowest layer of the target model, and train the small task-specific weights on top. Some architectures also benefit from adding ELMo again at the output of the task RNN, especially when an attention layer follows and can attend directly to the biLM features. Sequence-labeling tasks can prefer the input-only version, where the task model's own contextual states stay in charge. On its release ELMo pushed the state of the art on question answering (SQuAD), entailment (SNLI), coreference, named-entity recognition, and sentiment.

## Why BERT superseded them

CoVe and ELMo are **feature-based**: the pretrained network is frozen and only supplies inputs to a separate task model. And ELMo's bidirectionality is shallow, a forward LM and a backward LM trained independently and concatenated, rather than a single model that reads both directions jointly. [[bert]] keeps the contextual-embedding idea but is built on a deeply bidirectional [[transformer]] encoder and is **finetuned** end to end on each task, which turned out to transfer better.
