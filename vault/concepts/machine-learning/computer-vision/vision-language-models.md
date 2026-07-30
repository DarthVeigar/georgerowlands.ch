---
title: Vision-language models
type: concept
created: 2026-07-30
updated: 2026-07-30
tags: [architecture, transformer, training, generative]
status: mature
sources: ["src:d44d17cb61", "src:8c8befcc53"]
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

- **Object-region features:** a pretrained detector selects $M$ regions. Each region has an appearance vector and a normalized location vector

  $$
  \mathbf{b}_m
  =
  [x_1,y_1,x_2,y_2,w,h,wh]^\top.
  $$

  A typical construction projects appearance and location separately, adds the results, and normalizes:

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

  The detector supplies object-centred units and explicit geometry, but its vocabulary and mistakes become part of the VLM's input.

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

The rectangular score matrix has shape $N\times M$. Entry $(n,m)$ records how strongly text token $n$ reads visual unit $m$. Bidirectional co-attention also lets visual queries read text keys and values. Other systems use only image-to-text cross-attention, leaving the visual stream unchanged while the language stream retrieves visual evidence.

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

## VisualBERT as a merged-attention example

VisualBERT illustrates how text encoding and fusion can collapse into one Transformer. A pretrained object detector supplies region features. Text tokens and image regions receive position, segment, and modality information, then enter one BERT-like sequence.

![VisualBERT places text tokens and detected visual regions in one Transformer sequence. Masked-token prediction reads the contextual token states, while a pooled representation supports the paired-versus-mismatched visual-text objective.|820](../../../assets/vision-language-models/visualbert.png)

Self-attention can then discover implicit alignments because a token query may read a region key and a region query may read a token key. VisualBERT pretrains with multimodal MLM and a sentence-image prediction task, which is an instance of ITM. The architecture differs fundamentally from CLIP. VisualBERT fuses the pair before classification, while CLIP learns independent embeddings that can be cached and compared by a dot product.

## From vision-language to broader multimodality

The same interface extends beyond images:

1. a modality-specific encoder converts an input into vectors,
2. a learned projection or cross-attention module connects those vectors to a language model,
3. the language model performs reasoning or generates text,
4. a non-text output requires a modality-specific output projection and generator.

An audio encoder, image encoder, and video encoder can therefore feed one language-model core without sharing their raw input format. Generating an image or waveform is a separate step. Language-model hidden states must condition an image, audio, or video decoder because text-token probabilities are not pixels or samples.

This component view also clarifies what “end-to-end multimodal” can mean. A system may train only the connector, jointly update the connector and language model, or update every modality encoder and decoder. Those choices affect compute, stability, and how much previously learned representation is preserved. They are training decisions layered on top of the architecture, not new modality definitions.