---
title: Vision-language models
type: concept
created: 2026-07-30
updated: 2026-07-31
tags: [architecture, transformer, training, generative, attention]
status: mature
sources: ["src:d44d17cb61", "src:8c8befcc53", "[[visualbert-2019]]", "[[vilbert-2019]]", "[[flamingo-2022]]"]
---

# Vision-language models

A **vision-language model (VLM)** learns from visual and linguistic inputs together. It may compare an image with text, answer a question about an image, generate a caption, locate the region named by a phrase, or use language to define categories that were not fixed during training.

The broader term **multimodal language model** includes any language model connected to another modality, such as images, video, audio, action, or structured knowledge. Vision-language models are one instance of that idea. Multimodality does not determine one architecture. The important design questions are how each modality becomes a sequence of vectors, where the sequences interact, and which prediction objective trains that interaction.

Text can describe perception, but a text-only corpus does not expose the visual signal itself. Paired multimodal data supplies supervision about objects, relations, action, and physical context that may be absent or underspecified in text. It also matches applications whose inputs are intrinsically nonlinguistic. The extra channel is not automatically useful. Web pairings can be noisy, and the training objective must force the model to use both modalities.

## Tasks determine the required interface

Vision-language tasks fall into three useful families:

- **image-text tasks**, where an image and text appear as inputs or outputs,
- **vision tasks expressed through language**, where text replaces a fixed class index or specifies what to locate,
- **video-text tasks**, where the visual input also contains temporal structure.

![Representative visual-language, language-defined vision, and video-language tasks. The same scene supports answering, captioning, retrieval, classification, detection, segmentation, and temporally grounded video tasks.|820](../../../assets/vision-language-models/task-families.png)

The families contain several distinct input-output contracts:

| Task | Input | Output | What the model must connect |
| --- | --- | --- | --- |
| Visual question answering | image and question | answer text or a selected answer | question words to relevant objects, attributes, and relations |
| Image captioning | image | text sequence | visual content to an autoregressive description |
| Image-text retrieval | image or text query | ranked candidates from the other modality | global cross-modal compatibility |
| Visual grounding | image and referring expression | region or bounding box | phrase-level meaning to spatial evidence |
| Text-to-image generation | text | generated visual sample | linguistic conditions to a visual generator |
| Video question answering or captioning | video and optional text | answer or caption | language to spatial and temporal evidence |

These contracts can also be combined or extended. Visual dialog asks a sequence of questions about one scene. Knowledge-based VQA combines visual evidence with external facts. Scene-text VQA must read writing inside the image before answering. Captioning can grow from one sentence into a paragraph or a visually grounded story.

Image classification, detection, and segmentation become vision-language problems when language specifies the categories. A fixed classifier treats `dog` as an arbitrary output index. A language-supervised model can instead encode the meaning of *dog* and compare it with visual evidence. [[clip|CLIP]] uses this idea for zero-shot classification. Open-vocabulary detection and segmentation apply the same principle at the level of regions or pixels.

Video adds a requirement that an unordered collection of frames cannot satisfy. The model must represent what happens within each frame and how the scene changes across time. An image model applied independently to frames supplies spatial features, but a temporal encoder or temporally aware attention must still relate them.

## A common architecture

A VLM usually contains:

1. a visual encoder,
2. a text encoder,
3. a cross-modal comparison or fusion mechanism,
4. an optional decoder.

![A general vision-language framework. Visual and text encoders produce features, a comparison or fusion module connects them, and an optional decoder supports generative outputs. Different pretraining objectives can supervise the same broad architecture.|860](../../../assets/vision-language-models/general-architecture.png)

Let an image encoder produce a matrix

$$
\mathbf{H}^{I}
\in
\mathbb{R}^{M \times d_I},
$$

where row $\mathbf{h}^{I}_m$ represents visual unit $m$. Let the text encoder produce

$$
\mathbf{H}^{T}
\in
\mathbb{R}^{N \times d_T},
$$

where row $\mathbf{h}^{T}_n$ represents text token $n$. The number of visual units $M$ need not equal the number of text tokens $N$. Learned projections can map $d_I$ and $d_T$ into the dimensions expected by the fusion module.

The boundaries between these components are conceptual. One Transformer can act as both the text encoder and the multimodal fusion module. A decoder-only language model can also perform text encoding, fusion, and generation inside one stack after visual features have been projected into its input space.

### Visual encoders

Three common visual encoders turn an image into $\mathbf{H}^{I}$:

- **Object-region features:** a pretrained detector selects $M$ regions. Each region has an appearance vector $\mathbf{a}_m$, typically a pooled convolutional feature, and a normalized location vector $\mathbf{b}_m$. A common construction projects appearance and location separately, adds the results, and normalizes:

  $$
  \mathbf{h}^{I}_m
  =
  \mathrm{LayerNorm}
  \left(
  \mathbf{W}_a\mathbf{a}_m
  +
  \mathbf{W}_b\mathbf{b}_m
  \right).
  $$

  What goes into $\mathbf{b}_m$ is a design choice rather than a standard. UNITER uses seven numbers, $[x_1,y_1,x_2,y_2,w,h,wh]^\top$, giving both corners, width, height, and area. ViLBERT uses five, the two normalized corners plus the fraction of image area covered. VisualBERT carries no geometry at all unless word-region alignments are supplied with the task, so its regions enter the model as an unordered bag. The detector supplies object-centred units, but its vocabulary and its mistakes become part of the VLM's input.

- **Convolutional grid features:** a convolutional network produces a spatial feature map. Flattening its grid gives one vector per location. This avoids committing to detector proposals, although each vector covers a receptive field rather than one guaranteed object.

- **Vision Transformer patches:** split the image into patches, flatten each patch, apply a learned linear projection, and add [[positional-encoding|position information]]. A learned `[CLS]` vector can be prepended when the model needs a global state. A [[transformer]] then contextualizes the patch sequence. This makes the visual side structurally similar to a token sequence, but a patch remains a fixed spatial cell rather than a discovered semantic object.

The term **end-to-end** concerns gradient flow, not merely the encoder family. If the downstream or pretraining loss updates the visual feature extractor from raw pixels, visual learning is end-to-end. A system that runs a frozen detector once and trains only the modules above its saved region features is not. A model may also occupy the middle ground by freezing the backbone while training a projection or a subset of its layers.

### Text encoders

The text side may use a dedicated encoder such as [[bert|BERT]] or RoBERTa, producing one contextual vector per subword. Earlier merged-attention models sometimes supplied only token embeddings to a BERT-initialized fusion Transformer. In that design, the shared Transformer performs text contextualization and cross-modal fusion together, so there is no meaningful standalone text-encoder stack.

### The optional decoder

A decoder is unnecessary when the output is a score, class, or retrieved item. A pooled representation and a small prediction head may suffice.

Captioning and open-ended visual question answering require a conditional [[language-modeling|language model]]:

$$
p_{\mathrm{LN}}(\mathbf{y}\mid I)
=
\prod_{t=1}^{n}
p_{\mathrm{SM}}
\left(
y_t
\mid
\mathbf{y}_{<t}, I
\right).
$$

An encoder-decoder model keeps a separate autoregressive text decoder. A decoder-only multimodal model instead projects visual features into the language model and lets its causal stack perform both fusion and generation.

## Three ways to connect vision and language

The term **multimodal fusion** covers mechanisms with very different computational properties.

### Dual encoders compare after pooling

A **dual encoder** processes the modalities independently, pools each into one vector, and computes a similarity such as

$$
s(I,T)
=
\mathbf{u}(I)^\top\mathbf{v}(T).
$$

The visual vectors for a database can be cached before a text query arrives. This makes dual encoders effective for large-scale retrieval and for language-defined classification. The limitation is visible in the formula: the model reduces each input to one vector before the comparison. A word cannot inspect a particular patch during the scoring pass.

CLIP is the canonical dual-encoder example. Its complete normalization, temperature, symmetric contrastive loss, prompting, and retrieval construction are developed on the CLIP page.

### Merged attention creates one sequence

A **merged-attention encoder** concatenates visual and text features:

$$
\mathbf{H}^{0}
=
\begin{bmatrix}
\mathbf{H}^{I}\mathbf{W}_{I}\\
\mathbf{H}^{T}\mathbf{W}_{T}
\end{bmatrix}
\in
\mathbb{R}^{(M+N)\times d}.
$$

Modality-type and position embeddings tell the model which rows came from which source. Ordinary [[attention#self-attention|self-attention]] over the combined sequence then contains four kinds of interaction in one score matrix:

- visual-to-visual,
- text-to-text,
- visual-to-text,
- text-to-visual.

This gives every layer access to fine-grained cross-modal evidence. Its attention matrix has $(M+N)^2$ entries, so long patch or video sequences make merged attention expensive. It also ties the two inputs together during computation, which prevents the model from caching one independent representation for every database item.

VisualBERT, VL-BERT, UNITER, OSCAR, ViLT, and GIT are all merged-attention models. VisualBERT is developed in full below.

### Co-attention keeps two streams

A **co-attention encoder** keeps visual and text streams separate, then inserts [[attention#cross-attention|cross-attention]] between them. If text reads from vision, the operation is

$$
\operatorname{Attention}
\left(
\mathbf{Q}=\mathbf{H}^{T}\mathbf{W}_{Q},
\mathbf{K}=\mathbf{H}^{I}\mathbf{W}_{K},
\mathbf{V}=\mathbf{H}^{I}\mathbf{W}_{V}
\right).
$$

The rectangular score matrix has shape $N\times M$. Entry $(n,m)$ records how strongly text token $n$ reads visual unit $m$.

Two variants matter, and both are developed below. **Bidirectional co-attention**, as in [[vilbert-2019|ViLBERT]] and LXMERT, also lets visual queries read text keys and values, so each stream is rewritten in terms of the other. **One-directional cross-attention**, as in ALBEF, BLIP, and [[flamingo-2022|Flamingo]], keeps the visual stream unchanged and only lets the language stream retrieve visual evidence. The second is the natural choice when the visual side is a frozen encoder that should not be disturbed.

![Co-attention preserves separate modality streams and connects them with cross-attention. Merged attention concatenates both streams and lets one self-attention block perform within-modality and cross-modal interactions.|760](../../../assets/vision-language-models/fusion-architectures.png)

Co-attention makes the interaction points explicit. It can preserve pretrained modality-specific backbones and control which layers pay the cross-modal cost. Merged attention makes every layer a potential fusion layer. Neither design is universally stronger. The right choice depends on sequence length, retrieval requirements, how much token-region reasoning the task needs, and which pretrained components should remain reusable.

## Four pretraining objective families

Architecture specifies where information can flow. A pretraining objective specifies what the model must predict. One VLM can combine several objectives in one training run.

| Objective | Training construction | Prediction | Typical prediction point |
| --- | --- | --- | --- |
| Multimodal masked language modeling | hide selected text tokens in an image-text pair | original token identities | token states after fusion |
| Image-text matching | present one matched or mismatched pair | binary match label | pooled state after fusion |
| Image-text contrastive learning | score every pairing in a batch | paired item among batch candidates | global encoder outputs before fusion |
| Masked image modeling | hide visual regions or patches | feature, class, code, or candidate patch | masked visual states after fusion |

### Multimodal masked language modeling

Choose a set of masked text positions $\mathcal{M}$ and corrupt those positions to obtain $\widetilde{\mathbf{y}}$. **Multimodal masked language modeling (MLM)** minimizes

$$
L_{\mathrm{MLM}}(\boldsymbol{\theta})
=
-
\mathbb{E}_{(I,\mathbf{y})\sim\mathcal{D}}
\left[
\sum_{t\in\mathcal{M}}
\log
p_{\boldsymbol{\theta}}
\left(
y_t
\mid
\widetilde{\mathbf{y}}, I
\right)
\right].
$$

The text context and the paired image can both help recover the target. For example, the sentence *a [MASK] hits the ball* may leave several plausible nouns until the visual input shows a tennis player. The BERT-style construction selects 15% of positions. The precise 80/10/10 corruption rule and the reason some selected tokens remain visible are explained on [[bert#pretraining-objectives]].

Three related objectives should not be conflated:

- **Bidirectional MLM** lets a masked position use visible text on both sides and the image,
- **causally masked or sequential MLM** restricts which text positions can be used, making the visibility pattern closer to generation,
- **image-conditioned language modeling** predicts each next token without inserting `[MASK]`:

  $$
  L_{\mathrm{caption}}(\boldsymbol{\theta})
  =
  -
  \mathbb{E}_{(I,\mathbf{y})\sim\mathcal{D}}
  \left[
  \sum_{t=1}^{n}
  \log
  p_{\boldsymbol{\theta}}
  \left(
  y_t
  \mid
  \mathbf{y}_{<t},I
  \right)
  \right].
  $$

A **prefix language-model objective** exposes an image and an initial text segment bidirectionally, then predicts the remaining text causally. Despite the similar name, this is an attention pattern and training objective. It is not [[prefix-tuning|prefix tuning]], which freezes a model and learns continuous prefix parameters for adaptation.

### Image-text matching

**Image-text matching (ITM)** is a binary classification task. Let $r=1$ for an observed pair and $r=0$ for a mismatched pair. A fusion encoder produces a pooled cross-modal state $\mathbf{h}_{\mathrm{pool}}$, then a head computes

$$
s_{\boldsymbol{\theta}}(I,T)
=
\sigma
\left(
\mathbf{w}^\top\mathbf{h}_{\mathrm{pool}}+b
\right).
$$

The binary cross-entropy loss is

$$
L_{\mathrm{ITM}}(\boldsymbol{\theta})
=
-
\mathbb{E}
\left[
r\log s_{\boldsymbol{\theta}}(I,T)
+
(1-r)
\log
\left(
1-s_{\boldsymbol{\theta}}(I,T)
\right)
\right].
$$

The computation is therefore concrete. The model runs one image-text pair through fusion, reads a pooled state such as `[CLS]`, and returns one match probability.

Random mismatches can be too easy. A dog caption paired with a diagram of a circuit teaches less than the same caption paired with a different dog. Contrastive similarities can therefore mine **hard negatives** that look plausible globally but are not the observed pair.

### Image-text contrastive learning

**Image-text contrastive learning (ITC)** is not merely ITM with another name. For a batch of $N$ pairs, independently encoded and normalized vectors define

$$
Z_{ij}
=
\alpha
\mathbf{u}_i^\top\mathbf{v}_j.
$$

The model predicts the diagonal partner in both directions:

$$
L_{\mathrm{i2t}}
=
-
\frac{1}{N}
\sum_{i=1}^{N}
\log
\frac{\exp(Z_{ii})}
{\sum_{j=1}^{N}\exp(Z_{ij})},
$$

$$
L_{\mathrm{t2i}}
=
-
\frac{1}{N}
\sum_{i=1}^{N}
\log
\frac{\exp(Z_{ii})}
{\sum_{j=1}^{N}\exp(Z_{ji})},
\qquad
L_{\mathrm{ITC}}
=
\frac{L_{\mathrm{i2t}}+L_{\mathrm{t2i}}}{2}.
$$

ITC ranks $N$ candidates using global representations before fusion. ITM classifies one fused pair. The objectives can complement each other: ITC supplies efficient retrieval geometry and hard negatives, while ITM can inspect fine-grained token-region interactions before deciding.

### Masked image modeling

**Masked image modeling (MIM)** hides visual units and asks the model to reconstruct targets using the visible visual units and the text. The word *reconstruct* does not specify one universal loss.

For continuous region or patch features, a regression form is

$$
L_{\mathrm{MIM-reg}}(\boldsymbol{\theta})
=
\mathbb{E}
\left[
\sum_{m\in\mathcal{M}_I}
\left\lVert
\mathbf{h}^{I}_m
-
\widehat{\mathbf{h}}^{I}_m
\right\rVert_2^2
\right].
$$

Detector-based models may replace a masked region feature with zeros and regress its original feature. They may instead predict the detector's object class, which changes the target from a continuous vector to a semantic label.

End-to-end patch models can assign each patch a discrete visual code $z_m$ using a pretrained vector-quantized tokenizer. They then minimize

$$
L_{\mathrm{MIM-disc}}(\boldsymbol{\theta})
=
-
\mathbb{E}
\left[
\sum_{m\in\mathcal{M}_I}
\log
p_{\boldsymbol{\theta}}
\left(
z_m
\mid
I_{\setminus\mathcal{M}_I},\mathbf{y}
\right)
\right].
$$

Another variant treats the patches from the current batch as a temporary vocabulary and asks each masked position to identify its original patch among those candidates. This turns visual reconstruction into a contrastive classification problem.

MIM is optional rather than a defining ingredient of a VLM. Reconstructing low-level appearance may help some representations while competing with the semantic alignment needed by other tasks. Its value therefore depends on the visual targets, architecture, data, and downstream evaluation.

## VisualBERT puts both modalities in one sequence

[[visualbert-2019|VisualBERT]] is the minimal merged-attention model. Take [[bert|BERT]], add visual vectors to its input, and change nothing else. A pretrained object detector supplies the regions, and each visual embedding is a sum of three parts:

- $\mathbf{f}_o$, the region's appearance feature from a convolutional network,
- $\mathbf{f}_s$, a segment embedding marking the vector as visual rather than textual,
- $\mathbf{f}_p$, a position embedding, used only when the task supplies word-region alignments, in which case it is the sum of the position embeddings of the aligned words.

The third component repays a careful reading. In the default setting no alignments are supplied, so $\mathbf{f}_p$ contributes nothing and VisualBERT sees an unordered bag of regions carrying no coordinates. Any spatial relation must be recovered from appearance.

![VisualBERT places text tokens and detected visual regions in one Transformer sequence. Masked-token prediction reads the contextual token states, while a pooled representation supports the sentence-image objective.|820](../../../assets/visualbert-2019/architecture.png)

Self-attention then discovers alignments implicitly, because a token query may read a region key and a region query may read a token key. Nothing in the model designates a cross-modal pathway, which is exactly the claim being tested.

### Two visually grounded objectives

Pretraining runs on COCO, whose images carry five captions each:

1. **Masked language modeling with the image.** Text positions are masked and predicted. Visual vectors are never masked, so the image is always fully visible context.
2. **Sentence-image prediction.** The text segment holds *two* captions. The first describes the image. The second is another genuine caption for the same image half the time and a randomly drawn caption otherwise. The model predicts which case it is from the pooled state.

The second objective is an instance of ITM, but the negative is manufactured inside the text rather than by swapping the image, and the two captions differ only in whether the *second* one belongs. That is a harder discrimination than pairing a caption with an unrelated photograph.

Training then runs in three phases: task-agnostic pretraining on COCO, task-specific pretraining that reruns the masked-language objective on the target task's own images and text, and ordinary fine-tuning.

### What actually matters

The ablation on NLVR2, with every variant trained on 36 regions per image:

| Variant | Dev accuracy |
| --- | --- |
| VisualBERT | 66.7 |
| without the sentence-image objective | 64.9 |
| without BERT initialization | 64.7 |
| pretrained on COCO text only | 63.9 |
| without task-agnostic pretraining | 62.9 |
| without early fusion | 61.4 |

Two design choices carry the model. Pretraining must be on *paired* data, since pretraining on COCO's captions alone recovers only one point of the four that pretraining is worth. And fusion must be early: moving the image into a single Transformer layer at the very end, after the text has been processed alone, costs 5.3 points and is the largest drop in the table. Losing the BERT initialization costs only 2.0, which suggests grounded pretraining relearns much of what language-only pretraining provided.

### Heads that ground without supervision

The paper's most interesting result is diagnostic rather than competitive. Take the trained model before any task fine-tuning, and for each attention head ask which region an entity word attends to most. Compare that against Flickr30k's human region annotations.

![Entity-grounding accuracy of all 144 attention heads, organized by layer. A baseline that always picks the highest-confidence detection sits near 0.17. The best heads exceed 0.4 and peak near 0.51 in layer 10.|620](../../../assets/visualbert-2019/entity-grounding.png)

A baseline that always picks the highest-confidence detection scores about 0.17. The best heads exceed 0.4 and peak near 0.51 at layer 10, and accuracy rises with depth, so the model commits to an alignment gradually rather than reading it off the input. Some heads are further sensitive to syntax: at a verb, they attend to the region corresponding to the verb's argument. None of this was supervised. The only training signal was a masked word and a caption-consistency label.

## ViLBERT exchanges keys between two streams

[[vilbert-2019|ViLBERT]] rejects the assumption that makes VisualBERT simple. Treating region vectors as ordinary tokens forces the two modalities through identical processing, even though region features are already the output of a deep detector while subwords are not, and even though the extra visual vocabulary can damage the pretrained language weights. ViLBERT therefore runs two parallel BERT-style stacks and connects them only at chosen depths.

![ViLBERT runs a visual stream and a linguistic stream in parallel. The text passes through L-k ordinary Transformer blocks alone before the first co-attentional block, and the two streams then alternate Co-TRM and TRM layers k times.|900](../../../assets/vilbert-2019/architecture.png)

The asymmetry is deliberate. The text stream gets substantially more processing before it meets the image, matching the intuition that high-level region features need less context aggregation than raw subwords.

### The co-attentional transformer layer

A **Co-TRM** block is an ordinary Transformer block with one change: each stream computes its own queries, keys, and values, then hands its keys and values to the other stream.

![In a co-attentional transformer layer the visual stream's multi-head attention takes queries from vision and keys and values from language, and the linguistic stream does the reverse. Everything after the attention block, including the residual add, is unchanged.|560](../../../assets/vilbert-2019/co-attention-layer.png)

Writing $V$ for the visual stream and $W$ for the word stream, as the figure does, the visual stream computes $\operatorname{Attention}(\mathbf{Q}_V,\mathbf{K}_W,\mathbf{V}_W)$ and the linguistic stream computes $\operatorname{Attention}(\mathbf{Q}_W,\mathbf{K}_V,\mathbf{V}_V)$. The queries come from $\mathbf{H}^{I}$ and $\mathbf{H}^{T}$ respectively, so this is the rectangular cross-attention above, run in both directions inside one block. The first is image-conditioned language attention and the second is language-conditioned image attention. Residual adds and feed-forward layers proceed as normal, so each stream leaves the block still shaped like itself, merely rewritten in terms of the other.

Region inputs carry a five-number spatial vector, the two normalized corners plus the fraction of image area covered, projected and added to the appearance feature. A special `IMG` token holds mean-pooled features over the whole image and plays the role `[CLS]` plays for text.

### Predicting classes, not features

ViLBERT masks about 15% of both words and regions. Masked regions have their features zeroed 90% of the time and left alone 10%, mirroring BERT's corruption rule.

The target is where it departs from the generic MIM recipe. Rather than regressing the original region feature, the model predicts a **distribution over the detector's semantic classes** for that region and minimizes the KL divergence against the detector's own output distribution. Two reasons are given, and both are about what the objective can actually demand:

- language identifies high-level semantics, so requiring exact feature reconstruction asks for information the text cannot supply,
- a squared-error regression loss and a cross-entropy language loss are hard to balance against each other in one sum, while two distributional losses are commensurable.

The second objective is multi-modal alignment prediction. The pooled states $\mathbf{h}_{\texttt{IMG}}$ and $\mathbf{h}_{\texttt{CLS}}$ are combined by an elementwise product, and a linear layer predicts whether the caption describes the image. Because Conceptual Captions contains only aligned pairs, negatives are made by replacing either the image or the caption.

### What the two streams buy

Pretraining runs on roughly 3.1 million Conceptual Captions pairs. The paper's controlled comparison holds training fixed and varies only the architecture:

| Model | VQA test-dev | RefCOCO+ val | Flickr30k retrieval R1 |
| --- | --- | --- | --- |
| Single-stream, no pretraining | 65.90 | 65.64 | not evaluated |
| Single-stream, pretrained | 68.85 | 69.21 | not evaluated |
| ViLBERT, no pretraining | 68.93 | 68.61 | 45.50 |
| ViLBERT, pretrained | 70.55 | 72.34 | 58.20 |

Two streams beat one at matched training, and pretraining helps both. The retrieval column carries a separate point: the single-stream baseline is not evaluated on it at all, because every image-caption pair must be run through the joint stack and the cost is prohibitive. ViLBERT can cache the linguistic stream up to the first Co-TRM layer, which is the concrete form of the caching argument made above. Co-attention lets you choose the depth at which the two inputs stop being independent.

Zero-shot retrieval makes the same point from the other side. Applying the alignment head directly to Flickr30k, with no fine-tuning on it, reaches 31.86 R1 against a fine-tuned prior state of the art of 48.60, while the model without pretraining scores 0.00. Grounding transfers.

The depth ablation resists a single recommendation. Counting repeated Co-TRM blocks, VQA and retrieval improve monotonically to six or eight, while VCR and referring expressions do better shallower. How much cross-modal aggregation a task wants is a property of the task.

## Flamingo conditions a frozen language model

[[flamingo-2022|Flamingo]] changes the question. VisualBERT and ViLBERT both pretrain a joint model and then fine-tune it per task. Flamingo trains once and adapts through the prompt, the way [[gpt3-2020|GPT-3]] does, so a new task is a few interleaved image-text examples rather than a gradient step.

That goal forces the architecture. The model must generate open-ended text, which rules out a [[clip|CLIP]]-style dual encoder that can only score supplied candidates. It must accept images and text interleaved in arbitrary order, which rules out a fixed image-then-caption input format. And it should preserve a large pretrained language model rather than retrain one.

![Flamingo keeps a frozen vision encoder and a frozen language model. A Perceiver Resampler and gated cross-attention layers are the only trained components, and images and text enter as one interleaved sequence.|860](../../../assets/flamingo-2022/architecture.png)

The vision encoder is a frozen NFNet-F6, itself pretrained with CLIP's two-term contrastive loss. The language model is a frozen Chinchilla, at 1.4B, 7B, or 70B parameters. Everything trained sits between them.

### The Perceiver Resampler fixes the token budget

A high-resolution image or a multi-frame video produces a large and variable number of feature vectors, and cross-attention cost grows with them. The **Perceiver Resampler** solves this by learning a fixed set of latent query vectors that cross-attend to the flattened visual features and emit exactly 64 output tokens, whatever came in.

![The Perceiver Resampler adds temporal position encodings to per-frame features, flattens them, and lets a fixed set of learned latent queries cross-attend to the result. The number of output tokens equals the number of latents and is independent of resolution or frame count.|760](../../../assets/flamingo-2022/perceiver-resampler.png)

Two details are worth keeping. Keys and values concatenate the learned latents with the visual features rather than using the visual features alone, which the authors found slightly better. And only *temporal* position encodings are added, no spatial grid, because a convolutional encoder already carries spatial information channel-wise. Replacing the resampler with an MLP or a plain Transformer at equal parameter count performs worse and runs slower.

### Gating keeps the frozen model intact at initialization

The 64 visual tokens reach the language model through **gated cross-attention dense** blocks, inserted between frozen language-model layers and trained from scratch. Queries come from language, keys and values from vision, so this is one-directional cross-attention: the visual side is never rewritten.

![A gated cross-attention dense block sits below each frozen language-model layer. Cross-attention and a feed-forward layer each pass through a tanh gate whose scalar is initialized to zero, so the block contributes nothing at initialization.|860](../../../assets/flamingo-2022/gated-xattn-dense.png)

The gate is the load-bearing piece. Each new sublayer's output is multiplied by $\tanh(\alpha)$ before the residual add, where $\alpha$ is a learnable scalar initialized to $0$. At initialization $\tanh(0)=0$, so every inserted block is an exact identity and the conditioned model reproduces the frozen language model token for token. Training then moves $\alpha$ away from zero at whatever rate helps. Removing the gate costs 4.2% on the aggregate score and introduces training instabilities.

How often to insert the blocks is a compute tradeoff rather than a principle. Inserting one at every layer scores best, inserting one every fourth layer accelerates training by 66% and costs 1.9% of the score, and the released models insert one every layer at 3B, every fourth at 9B, and every seventh at 80B.

### One objective, and a masking rule

Flamingo drops three of the four objective families. There is no ITM, no ITC, and no MIM. It minimizes a weighted sum of per-dataset negative log-likelihoods of text given the visual input, which is the image-conditioned language modeling loss $L_{\mathrm{caption}}$ from above with the conditioning generalized to an interleaved sequence:

$$
p(\mathbf{y}\mid \mathbf{x})
=
\prod_{t=1}^{n}
p
\left(
y_t
\mid
\mathbf{y}_{<t},\ \mathbf{x}_{\leq t}
\right).
$$

The conditioning variable is now a sequence $\mathbf{x}$ of images and videos rather than the single image $I$ used above, and $\mathbf{x}_{\leq t}$ is the subset of it preceding token $y_t$.

The cross-attention mask restricts that conditioning further than the notation suggests. Each text token attends only to the visual tokens of the **single most recent preceding image**, not to all earlier ones.

![Text and images enter as one sequence with image tags inserted at the image positions. Each text token cross-attends only to the visual tokens of the last image before it, shown as the unmasked entries of the cross-attention matrix.|860](../../../assets/flamingo-2022/interleaved-masking.png)

Dependence on earlier images survives through the language model's own self-attention, so nothing is lost, and the scheme generalizes to any number of images. Flamingo trains on at most five images per sequence and still benefits from 32 at evaluation.

### Data, and what freezing is worth

Training mixes three kinds of web data: M3W, an interleaved corpus scraped from 43 million webpages with image tags placed at the images' positions in the text, plus conventional image-text pairs (ALIGN at 1.8 billion, and a higher-quality 312-million set) and 27 million video-text pairs. No dataset annotated for machine learning is used.

The ablations say which choices are structural:

| Change | Effect on aggregate score |
| --- | --- |
| Remove the interleaved M3W corpus | $-17\%$ |
| Train the language model from scratch | $-12.9\%$ |
| Remove the paired image-text data | $-9.8\%$ |
| Fine-tune the pretrained language model instead of freezing it | $-8.0\%$ |
| Remove the tanh gating | $-4.2\%$ |

The interleaved data is what makes few-shot prompting work, which is unsurprising given that a prompt of worked examples *is* an interleaved sequence. The freezing result is sharper: fine-tuning the language model is worse than leaving it alone, an instance of catastrophic forgetting where adapting to the new objective erodes the pretraining that made the model useful.

![Left: Flamingo-80B with 32 shots against the fine-tuned state of the art on 15 benchmarks, exceeding it on six. Right: aggregate performance against the number of shots for the 3B, 9B, and 80B models.|880](../../../assets/flamingo-2022/results-scaling.png)

Across 16 benchmarks the largest model beats every previous zero-shot or few-shot method, and on six it beats the fine-tuned state of the art using 32 examples, roughly a thousandth of the task-specific data. Performance rises with both model size and shot count, and the largest model exploits extra shots best, reproducing the [[prompting|in-context learning]] scaling pattern seen in text-only models.

The paper is direct about the cost of generality. Flamingo's classification accuracy lags contrastive models, because those optimize image-text retrieval directly and classification is a special case of retrieval. Generating text is a strictly harder interface than scoring a fixed candidate set, and it is not free.

## From vision-language to broader multimodality

The same interface extends beyond images:

1. a modality-specific encoder converts an input into vectors,
2. a learned projection or cross-attention module connects those vectors to a language model,
3. the language model performs reasoning or generates text,
4. a non-text output requires a modality-specific output projection and generator.

An audio encoder, image encoder, and video encoder can therefore feed one language-model core without sharing their raw input format. Generating an image or waveform is a separate step. Language-model hidden states must condition an image, audio, or video decoder because text-token probabilities are not pixels or samples.

Flamingo is the clean instance of steps one to three. Its resampler and gated cross-attention layers are the connector, and both the modality encoder and the language model stay frozen. That also gives empirical content to what “end-to-end multimodal” can mean. A system may train only the connector, jointly update the connector and language model, or update every modality encoder and decoder. Flamingo measured the middle option and found it worse than the first, by 8.0%, because updating the language model erodes what pretraining put there. The choice is a training decision layered on top of the architecture, not a new modality definition, and more end-to-end is not automatically better.