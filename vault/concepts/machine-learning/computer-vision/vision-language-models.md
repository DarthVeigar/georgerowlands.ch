---
title: Vision-language models
type: concept
created: 2026-07-30
updated: 2026-07-31
tags: [architecture, transformer, training, generative, attention]
status: mature
sources: ["src:d44d17cb61", "src:8c8befcc53", "src:aee07abc03", "[[visualbert-2019]]", "[[vilbert-2019]]", "[[flamingo-2022]]"]
---

# Vision-language models

A **vision-language model (VLM)** learns from visual and linguistic inputs together. It may compare an image with text, answer a question about an image, generate a caption, locate the region named by a phrase, or use language to define categories that were not fixed during training.

The broader term **multimodal language model** includes any language model connected to another modality, such as images, video, audio, action, or structured knowledge. Vision-language models are one instance of that idea. Multimodality does not determine one architecture. The important design questions are how each modality becomes a sequence of vectors, where the modalities interact, and which prediction objective trains that interaction.

Text can describe perception, but a text-only corpus does not expose the visual signal itself. Paired multimodal data supplies supervision about objects, relations, action, and physical context that may be absent or underspecified in text. It also matches applications whose inputs are intrinsically nonlinguistic. The extra channel is not automatically useful. Web pairings can be noisy, and the training objective must force the model to use both modalities.

## Tasks determine the required interface

Vision-language tasks fall into three useful families:

- **image-text tasks**, where an image and text appear as inputs or outputs,
- **vision tasks expressed through language**, where text replaces a fixed class index or specifies what to locate,
- **video-text tasks**, where the visual input also contains temporal structure.

![Representative visual-language, language-defined vision, and video-language tasks. The same scene supports answering, captioning, retrieval, classification, detection, segmentation, and temporally grounded video tasks.|820](../../../assets/vision-language-models/task-families.png)

Within the families sit several distinct input-output contracts. What separates them is not the modalities involved but the granularity at which the two must be connected:

- **Visual question answering** takes an image and a question and returns an answer, either generated or selected. The model must link question words to the particular objects, attributes, and relations they refer to.
- **Image captioning** takes an image alone and returns a text sequence, so visual content must drive an autoregressive description.
- **Image-text retrieval** takes a query in one modality and ranks candidates from the other. Only global compatibility matters, which is why one vector per input can suffice.
- **Visual grounding** takes an image and a referring expression and returns a region, connecting phrase-level meaning to spatial evidence.
- **Text-to-image generation** reverses the direction, turning linguistic conditions into a visual sample.
- **Video question answering and captioning** add time, so language must reach spatial and temporal evidence together.

These contracts combine and extend. Visual dialog asks a sequence of questions about one scene, knowledge-based VQA adds external facts to the visual evidence, scene-text VQA must read writing inside the image before answering, and captioning can grow from one sentence into a paragraph or a visually grounded story.

Each contract has settled on a small set of benchmarks, and they recur throughout the work below. **VQAv2** supplies over a million questions about COCO images and is the default for visual question answering, with **OK-VQA** requiring outside knowledge and **TextVQA** requiring the model to read. **NLVR2** asks whether a sentence is true of a *pair* of images, and **VCR** poses multiple-choice commonsense questions over movie scenes. **Flickr30k** serves both retrieval and region-phrase grounding, and **RefCOCO+** covers referring expressions. On the training side the recurring corpora are **COCO**, whose 328k images carry five independent captions each, **Conceptual Captions**, three million web alt-text pairs with specific entities replaced by general terms, and **ALIGN**, 1.8 billion image and alt-text pairs filtered only by frequency.

Image classification, detection, and segmentation become vision-language problems when language specifies the categories. A fixed classifier treats `dog` as an arbitrary output index. A language-supervised model can instead encode the meaning of *dog* and compare it with visual evidence. [[clip|CLIP]] uses this idea for zero-shot classification. Open-vocabulary detection and segmentation apply the same principle at the level of regions or pixels.

Video adds a requirement that an unordered collection of frames cannot satisfy. The model must represent what happens within each frame and how the scene changes across time. An image model applied independently to frames supplies spatial features, but a temporal encoder or temporally aware attention must still relate them.

## A common architecture

Almost every VLM is assembled from four parts, and each one has a distinct job:

1. a **visual encoder**, which turns pixels into a sequence of vectors the rest of the model can treat like tokens,
2. a **text encoder**, which turns subwords into contextual vectors,
3. a **fusion or comparison mechanism**, which lets the two sequences influence each other, and which is the choice that most distinguishes one VLM from another,
4. an **optional decoder**, needed only when the output is generated text rather than a score or a label.

![A general vision-language framework. Visual and text encoders produce features, a comparison or fusion module connects them, and an optional decoder supports generative outputs. Different pretraining objectives can supervise the same broad architecture.|860](../../../assets/vision-language-models/general-architecture.png)

Each encoder produces a matrix. Let the image encoder produce

$$
\mathbf{H}_{\mathrm{I}}
\in
\mathbb{R}^{M \times d_{\mathrm{I}}},
$$

and the text encoder produce

$$
\mathbf{H}_{\mathrm{T}}
\in
\mathbb{R}^{N \times d_{\mathrm{T}}}.
$$

Both are sequences of embeddings rather than images or attention maps. Row $\mathbf{h}_{\mathrm{I},m}$ is one **visual unit**, meaning whatever the encoder decided a unit should be: the pooled feature of a detected object, one cell of a convolutional feature grid, or one image patch. So $M$ counts regions or patches, typically a few dozen regions or a few hundred patches. Row $\mathbf{h}_{\mathrm{T},n}$ is the contextual embedding of subword $n$, the same object [[bert|BERT]] emits, so $N$ counts the tokens of the caption or question.

Nothing makes the two line up. $M$ need not equal $N$, and $d_{\mathrm{I}}$ need not equal $d_{\mathrm{T}}$, so learned projections map both into whatever width the next stage expects. Bringing these two sequences into contact is the whole problem, and the fusion mechanisms below are three different answers to it.

The boundaries between the four parts are conceptual rather than physical. One Transformer can act as both the text encoder and the fusion module, and a decoder-only language model can perform text encoding, fusion, and generation inside a single stack once visual features have been projected into its input space.

### Visual encoders

Three common visual encoders turn an image into $\mathbf{H}_{\mathrm{I}}$, and they differ in what they are willing to assume a visual unit is.

- **Object-region features:** this is ordinary object detection used as a tokenizer. Run an off-the-shelf detector, in practice R-CNN or Faster R-CNN with a ResNet backbone trained on a detection dataset, keep its highest-scoring boxes, and take the pooled convolutional feature inside each box as that region's vector. A typical VLM keeps between 10 and 100 boxes per image, so an image arrives as a short sequence of *things* rather than a grid of pixels.

  Each region therefore has an appearance vector $\mathbf{a}_m$, the pooled feature, and a normalized location vector $\mathbf{b}_m$ derived from its box coordinates. A common construction projects the two separately, adds them, and normalizes:

  $$
  \mathbf{h}_{\mathrm{I},m}
  =
  \mathrm{LayerNorm}
  \left(
  \mathbf{W}_a\mathbf{a}_m
  +
  \mathbf{W}_b\mathbf{b}_m
  \right).
  $$

  Location has to be supplied explicitly because, unlike words in a sentence, regions have no natural order and a Transformer would otherwise see them as a set. What goes into $\mathbf{b}_m$ is a design choice rather than a standard. UNITER uses seven numbers, $[x_1,y_1,x_2,y_2,w,h,wh]^\top$, giving both corners, width, height, and area. ViLBERT uses five, the two normalized corners plus the fraction of image area covered. VisualBERT carries no geometry at all unless word-region alignments are supplied with the task, so its regions really do enter as an unordered bag.

  The appeal is that the units are already object-shaped, which suits tasks phrased in terms of objects and relations. The cost is that the detector's vocabulary and its mistakes become part of the VLM's input. Anything the detector has no class for is invisible to everything downstream.

- **Convolutional grid features:** run a convolutional network and flatten its output feature map, giving one vector per spatial location. The assumption is weaker: a unit is a position, not an object. That avoids inheriting a detector's proposals and its class vocabulary, at the price that each vector covers a receptive field which may contain part of an object, several objects, or none.

- **Vision Transformer patches:** cut the image into fixed patches, flatten each, apply a learned linear projection, and add [[positional-encoding|position information]], optionally prepending a learned `[CLS]` vector for a global state. A [[transformer]] then contextualizes the sequence. Here a unit is a fixed spatial cell, assumed to be nothing in particular, and semantics are left for the model to discover. The payoff is that the visual side becomes structurally identical to a token sequence, so the same machinery applies to both modalities.

The three arrived roughly in that order, and the direction of travel is toward assuming less. Detectors supply the most structure and the most baggage, patches the least of both.

The three choices also decide something the diagram does not show, namely whether gradients reach the pixels at all. A VLM is called **end-to-end** when the pretraining or downstream loss updates the visual feature extractor from raw pixels. Detector features usually break that chain: the detector runs once, its region vectors are cached, and only the modules above them are trained. Patch encoders keep the chain intact, which is one reason they displaced detectors. In between, a model can freeze the backbone and train only a projection or a few of its layers. The term is about gradient flow, not about which encoder family was chosen.

### Text encoders

The text side offers far less to decide, because a solved answer already existed. A dedicated encoder such as [[bert|BERT]] or RoBERTa produces $\mathbf{H}_{\mathrm{T}}$ directly, one contextual vector per subword, and most VLMs simply initialize from one.

The only real question is whether a separate text stack exists at all, and that is decided by the fusion choice rather than by the text. A model that pools each side independently needs a genuine text encoder, since there is nothing else to produce the vector it compares. Several merged-attention models instead feed bare token embeddings into a BERT-initialized fusion Transformer, so contextualization and cross-modal fusion happen in the same layers and no standalone text encoder is identifiable.

## Three ways to connect vision and language

Part three of the architecture is where the design space really opens up. **Multimodal fusion** is the name for it, but the name covers mechanisms with very different computational properties, and the choice between them decides how finely the two modalities can interact, what the model costs to run, and which downstream tasks are even reachable.

The three options differ in one respect: how much of each input survives to the moment of comparison.

### Dual encoders compare after pooling

A **dual encoder** refuses to fuse at all. It processes the modalities independently, pools each into a single vector, and compares them with a similarity such as

$$
s(I,T)
=
\mathbf{u}(I)^\top\mathbf{v}(T).
$$

Training pushes $\mathbf{u}$ and $\mathbf{v}$ into a shared, **aligned representation space**, one in which a picture of a dog and the words *a dog* land near each other while unrelated pairs do not. Once such a space exists, cross-modal comparison is a dot product, and everything the model can do follows from that geometry.

Two consequences follow. Because each side is encoded alone, embeddings for a whole database can be computed once and cached before any query arrives, which is what makes dual encoders the practical choice for large-scale retrieval and for language-defined classification. And because each input is reduced to one vector before the comparison, no word can inspect a particular patch during scoring. The model can say that an image and a caption match, but it cannot say which region the word *dog* refers to.

[[clip|CLIP]] is the canonical dual encoder. Its normalization, learned temperature, symmetric contrastive loss, prompt construction, and retrieval geometry are developed on that page.

### Merged attention creates one sequence

A **merged-attention encoder** goes to the opposite extreme. It keeps every unit of both inputs and stacks them into a single sequence:

$$
\mathbf{H}^{0}
=
\begin{bmatrix}
\mathbf{H}_{\mathrm{I}}\mathbf{W}_{\mathrm{I}}\\
\mathbf{H}_{\mathrm{T}}\mathbf{W}_{\mathrm{T}}
\end{bmatrix}
\in
\mathbb{R}^{(M+N)\times d}.
$$

Modality-type and position embeddings tell the model which rows came from which source, and from there ordinary [[attention#self-attention|self-attention]] does all the work. No cross-modal pathway is designed, because the combined sequence already contains one. Splitting the score matrix along the boundary between the two blocks shows why. Its four quadrants are visual queries reading visual keys, text reading text, visual reading text, and text reading visual, and the last two are cross-modal attention obtained for free.

![A merged-attention model in practice. Text tokens and detected image regions are embedded, summed with position, segment, and modality information, and passed through one Transformer, whose output states then serve both a masked-token objective and a pooled matching objective.|860](../../../assets/visualbert-2019/architecture.png)

Every layer therefore reaches fine-grained cross-modal evidence, which is the design's real advantage. The costs are visible in the same picture. The matrix has $(M+N)^2$ entries, so long patch or video sequences make merged attention expensive, and that quadratic growth is why the design struggled once detectors giving a few dozen regions gave way to encoders giving hundreds of patches. Worse for retrieval, the two inputs are entangled from the first layer, so neither can be encoded independently and cached.

### Co-attention keeps two streams

A **co-attention encoder** takes the middle position. It keeps the two streams separate, as a dual encoder does, but connects them at chosen depths with [[attention#cross-attention|cross-attention]], so full sequences still meet.

The mechanism is not new. It is exactly the cross-attention an encoder-decoder [[transformer]] already uses to let a decoder read the encoder's output, with the two roles filled by modalities instead of by source and target text. Queries come from one sequence, keys and values from the other. If text reads from vision, the operation is

$$
\operatorname{Attention}
\left(
\mathbf{Q}=\mathbf{H}_{\mathrm{T}}\mathbf{W}_{Q},
\mathbf{K}=\mathbf{H}_{\mathrm{I}}\mathbf{W}_{K},
\mathbf{V}=\mathbf{H}_{\mathrm{I}}\mathbf{W}_{V}
\right).
$$

The score matrix is now rectangular, of shape $N\times M$, and entry $(n,m)$ records how strongly text token $n$ reads visual unit $m$. Compared with merged attention, this is the same cross-modal quadrant computed on its own, without also paying for the two within-modality blocks.

Two variants matter, and both are developed below. **Bidirectional co-attention**, as in [[vilbert-2019|ViLBERT]], also lets visual queries read text keys and values, so each stream is rewritten in terms of the other. **One-directional cross-attention**, as in [[flamingo-2022|Flamingo]], keeps the visual stream unchanged and only lets the language stream retrieve visual evidence. The second is the natural choice when the visual side is a frozen encoder that should not be disturbed.

![Co-attention preserves separate modality streams and connects them with cross-attention. Merged attention concatenates both streams and lets one self-attention block perform within-modality and cross-modal interactions.|760](../../../assets/vision-language-models/fusion-architectures.png)

Co-attention makes the interaction points explicit, which is what the other two designs give up. A dual encoder never lets the sequences meet, and merged attention makes every layer a fusion layer whether or not that helps. Choosing where the streams touch means pretrained modality-specific backbones survive intact, only the chosen layers pay the cross-modal cost, and everything below the first fusion layer can still be cached.

## The optional decoder

Fusion produces contextual vectors. What happens to them depends entirely on what the task wants back, and for a large class of tasks the answer is almost nothing.

When the output is a score, a class, or a retrieved item, a pooled representation and a small head suffice:

- **a score.** Read the pooled state after fusion, apply one linear layer and a sigmoid, and the number is a match probability. This is the image-text matching head described below.
- **a class.** Visual question answering is often posed as classification over the few thousand most frequent answers, so the head is a linear layer into that answer vocabulary followed by a softmax. VisualBERT uses 3,129 answers this way. The model never generates language, it picks an index.
- **a retrieved item.** No head at all. The dot product between two cached embeddings is the score, and ranking is a nearest-neighbour search.

A decoder becomes necessary only when the output is text nobody supplied in advance, which is the case for captioning and for open-ended visual question answering. Then the model needs a conditional [[language-modeling|language model]] over the caption $\mathbf{y} = (y_1,\ldots,y_n)$:

$$
p(\mathbf{y}\mid I)
=
\prod_{t=1}^{n}
p
\left(
y_t
\mid
\mathbf{y}_{<t}, I
\right).
$$

The conditioning variable $I$ is where fusion reappears. Each next-token distribution must depend on the image, so the decoder needs the fused representation on every step, and the two standard ways of arranging that are the same two options seen above. An **encoder-decoder** model keeps a separate autoregressive text decoder and feeds it visual evidence through cross-attention, which is co-attention used one-directionally. A **decoder-only** model instead projects visual features into the language model's own input space and lets its causal stack perform fusion and generation together, which is merged attention with a causal mask.

The decoder-only route has a consequence worth naming, because it decides how a *pretrained* language model can be given sight. If the language model is frozen and only the projection trains, the projected visual vectors are a learned **visual prefix**: a short sequence prepended to the text that the model reads as though it were tokens. The idea is [[prefix-tuning|prefix tuning]] with the prefix computed from an image rather than learned as free parameters, and it is cheap because the language model is never touched. The alternative leaves the input sequence alone and inserts cross-attention layers *inside* the frozen stack, which is what Flamingo does below. Prefix or insertion is the real fork once you have decided not to retrain the language model.

Either way, generation is the strictly harder interface: a model that scores candidates only has to rank what it is given, while a decoder has to produce a sequence no one proposed.

## Four pretraining objective families

Architecture specifies where information can flow. It does not make anything flow. A merged-attention model can perfectly well learn to answer every masked word from the surrounding text and ignore the image entirely, and nothing in the architecture forbids it. The objective is what makes the visual channel load-bearing, by choosing a prediction that cannot be made from one modality alone.

The concern is not hypothetical, and the sharpest demonstration is a baseline that blacks the image out entirely at both training and test time. Such a model still answers visual questions at a respectable rate, because a language model that has read enough text knows bananas are yellow and that the answer to *how many* is usually *two*. Any claim that a VLM uses its visual input has to beat that blind baseline, not merely score well.

Four families dominate, and they differ in what they withhold:

- **masked language modeling** withholds words, so the image becomes useful context for recovering them,
- **image-text matching** withholds nothing but asks a yes-or-no question about a pair, forcing a global judgment of whether the two belong together,
- **image-text contrastive learning** asks the same question as a ranking problem across a whole batch, which is what produces a reusable shared space,
- **masked image modeling** withholds visual units instead, making text useful context for recovering them.

One VLM can combine several of these in a single training run, and most of the models below do.

### Multimodal masked language modeling

This is [[bert#pretraining-objectives|BERT's masked language modeling]] with one term added to the conditioning. BERT hides a token and asks the model to recover it from the surrounding words. The multimodal version hides the same token and lets the model use the surrounding words *and* the paired image. Nothing else about the objective changes, which is much of why it was adopted so quickly: any BERT-initialized stack can run it on the first day of training.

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

The example that makes the point is a sentence like *a [MASK] hits the ball*, which leaves several plausible nouns open until the image shows a tennis player. The image is not decoration here, it is the only thing that disambiguates. As in BERT, 15% of positions are selected, and the 80/10/10 corruption rule and the reason some selected tokens are left visible carry over unchanged.

Three related objectives should not be conflated:

- **Bidirectional MLM** lets a masked position use visible text on both sides and the image,
- **causally masked or sequential MLM** restricts which text positions can be used, making the visibility pattern closer to generation,
- **image-conditioned language modeling** inserts no `[MASK]` at all and simply predicts each next token. Its loss is the expected negative log of the decoder factorization above,

  $$
  L_{\mathrm{caption}}(\boldsymbol{\theta})
  =
  -
  \mathbb{E}_{(I,\mathbf{y})\sim\mathcal{D}}
  \left[
  \log
  p_{\boldsymbol{\theta}}(\mathbf{y}\mid I)
  \right],
  $$

  which is the only one of the three that trains a model able to generate.

A **prefix language-model objective** exposes an image and an initial text segment bidirectionally, then predicts the remaining text causally. Despite the similar name, this is an attention pattern and training objective. It is not [[prefix-tuning|prefix tuning]], which freezes a model and learns continuous prefix parameters for adaptation.

### Image-text matching

**Image-text matching (ITM)** is a binary classification task. Let $r=1$ for an observed pair and $r=0$ for a mismatched one. A fusion encoder produces a pooled cross-modal state $\mathbf{h}_{\mathrm{pool}}$, and the score head from the decoder section computes

$$
s(I,T)
=
\sigma
\left(
\mathbf{w}^\top\mathbf{h}_{\mathrm{pool}}+b
\right),
$$

reusing $s$ for a compatibility score as in the dual-encoder formula above, with the difference that this score comes from a fused state rather than from a dot product. The binary cross-entropy loss is then

$$
L_{\mathrm{ITM}}
=
-
\mathbb{E}
\left[
r\log s(I,T)
+
(1-r)
\log
\left(
1-s(I,T)
\right)
\right].
$$

The computation is concrete: run one image-text pair through fusion, read a pooled state such as `[CLS]`, return one probability.

Two things limit it. The first is that the observed data contains only positives, so every negative has to be manufactured, and the usual manufacturing method is to pair a caption with a random other image. Random mismatches are mostly trivial. A dog caption against a circuit diagram can be rejected on gist alone, and a model that only ever sees such negatives learns a coarse topic detector rather than anything about grounding. The fix is to mine **hard negatives**, pairs that look plausible globally but are not the observed pair, such as the same caption against a different dog, which the contrastive similarities below can supply cheaply.

The second limit is cost. Because the score depends on a fused state, every candidate pair needs its own forward pass through the fusion stack. Scoring one image against a million captions means a million passes, which is exactly the situation the next objective avoids.

### Image-text contrastive learning

**Image-text contrastive learning (ITC)** is [[clip|CLIP]]'s objective, written in the vocabulary of this page. It also goes by **InfoNCE**, a name the CLIP page earns by deriving the connection to mutual information. All three names refer to the same loss.

It is not ITM with another name, though. ITM asks a yes-or-no question about one fused pair. ITC asks a ranking question about a whole batch at once, using only the global embeddings each encoder produced on its own, which is what makes it cheap and what makes the resulting space reusable.

For a batch of $N$ pairs, independently encoded and normalized vectors $\mathbf{u}_i$ and $\mathbf{v}_j$ define scaled similarities

$$
Z_{ij}
=
\beta\,
\mathbf{u}_i^\top\mathbf{v}_j,
$$

where $\beta$ is the learned logit scale, the reciprocal of a softmax temperature.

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

This is what the CLIP page calls $L_{\mathrm{CLIP}}$, and the two are the same expression.

ITC and ITM are complements rather than rivals, and several models train both. ITC ranks $N$ candidates from cached global embeddings, so it is cheap enough to run over a large batch and it produces the aligned space that retrieval needs. Its similarities also identify which negatives are hard, which is exactly what ITM's manufactured negatives were missing. ITM then takes the few surviving candidates and inspects them at token-region granularity before deciding. The usual arrangement is ITC to shortlist and ITM to rerank.

### Masked image modeling

**Masked image modeling (MIM)** is masked language modeling with the modalities swapped. Hide visual units instead of words, and ask the model to recover them from the visible visual units and the text.

The symmetry is appealing but incomplete, and the reason is worth stating because it explains everything that follows. A masked word has a correct answer: one token from a finite vocabulary, so cross-entropy applies directly. A masked region has no such thing. Its "answer" is a real-valued feature vector, there is no vocabulary to index into, and any number of visually different regions could be equally consistent with the caption. So the word *reconstruct* does not name one loss, and each model has to decide what a visual target even is.

For continuous region or patch features, a regression form is

$$
L_{\mathrm{MIM-reg}}(\boldsymbol{\theta})
=
\mathbb{E}
\left[
\sum_{m\in\mathcal{M}_{\mathrm{I}}}
\left\lVert
\mathbf{h}_{\mathrm{I},m}
-
\widehat{\mathbf{h}}_{\mathrm{I},m}
\right\rVert_2^2
\right].
$$

Detector-based models such as LXMERT and UNITER take this route, zeroing a masked region's feature and regressing the original. The same models also try the alternative of predicting the detector's object class instead, which replaces a continuous target with a semantic label and so restores the vocabulary that made MLM straightforward. ViLBERT pushes that further and predicts the detector's whole class distribution, for reasons developed below.

End-to-end patch models, including ViLT and METER, cannot call a detector, so they manufacture a vocabulary instead. A pretrained vector-quantized tokenizer assigns each patch a discrete visual code $z_m$, and the model minimizes

$$
L_{\mathrm{MIM-disc}}(\boldsymbol{\theta})
=
-
\mathbb{E}
\left[
\sum_{m\in\mathcal{M}_{\mathrm{I}}}
\log
p_{\boldsymbol{\theta}}
\left(
z_m
\mid
I_{\setminus\mathcal{M}_{\mathrm{I}}},\mathbf{y}
\right)
\right].
$$

Another variant treats the patches from the current batch as a temporary vocabulary and asks each masked position to identify its original patch among those candidates. This turns visual reconstruction into a contrastive classification problem.

Unlike the other three, MIM is optional rather than a defining ingredient, and the field has largely dropped it. ViLT and METER both report that it does not help downstream performance, and VinVL, ALBEF, and VLMo do not pretrain with it at all. The likely reason is the mismatch above: reconstructing low-level appearance spends capacity on detail that the semantic alignment other tasks need does not use, and can compete with it. Whether MIM pays therefore depends on the visual target chosen, and choosing that target well is the interesting part.

## VisualBERT puts both modalities in one sequence

None of these choices were made in the abstract. Three systems take three positions on them, and each is a reaction to what the previous one gave up, so they are worth reading in order. The first takes the simplest position available.

[[visualbert-2019|VisualBERT]] is the minimal merged-attention model. Take [[bert|BERT]], add visual vectors to its input, and change nothing else. A pretrained object detector supplies the regions, and each visual embedding is a sum of three parts:

- $\mathbf{a}_m$, the region's appearance feature from a convolutional network,
- $\mathbf{s}_{\mathrm{I}}$, a segment embedding marking the vector as visual rather than textual,
- $\mathbf{p}_m$, a position embedding, used only when the task supplies word-region alignments, in which case it is the sum of the position embeddings of the aligned words.

Read against the general construction above, this is the design that leaves out $\mathbf{b}_m$ entirely. No alignments are supplied in the default setting, so $\mathbf{p}_m$ contributes nothing either, and any spatial relation has to be recovered from appearance alone.

Its architecture is the merged-attention diagram shown earlier. Self-attention discovers alignments implicitly, because a token query may read a region key and a region query may read a token key, and nothing in the model designates a cross-modal pathway. That is exactly the claim being tested.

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

Keeping the page's markers, the visual stream computes

$$
\operatorname{Attention}
\left(
\mathbf{Q}_{\mathrm{I}},
\mathbf{K}_{\mathrm{T}},
\mathbf{V}_{\mathrm{T}}
\right),
\qquad
\text{and the text stream}
\qquad
\operatorname{Attention}
\left(
\mathbf{Q}_{\mathrm{T}},
\mathbf{K}_{\mathrm{I}},
\mathbf{V}_{\mathrm{I}}
\right),
$$

where each stream's queries come from its own hidden states and its keys and values from the other's. The paper's figure writes these streams $V$ and $W$ rather than $\mathrm{I}$ and $\mathrm{T}$. This is the rectangular cross-attention above, run in both directions inside one block: the first is image-conditioned language attention and the second is language-conditioned image attention. Residual adds and feed-forward layers proceed as normal, so each stream leaves the block still shaped like itself, merely rewritten in terms of the other.

On the input side, ViLBERT makes the opposite choice to VisualBERT and supplies the five-number $\mathbf{b}_m$ described above. It also adds a special `IMG` token holding mean-pooled features over the whole image, which plays the role `[CLS]` plays for text and gives the visual stream a global state to pool from.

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

## Connecting the two without training

Every design above trains something, even if only a connector. It is worth knowing that a fourth option exists in which nothing is trained at all, and pretrained vision and language models are composed at inference time. Two mechanisms do this.

**Score-guided decoding** leaves the language model's next-token distribution alone and adds a visual term to the selection rule. At each step, take the model's top-$k$ candidate tokens, score each continuation against the image with a dual encoder such as CLIP, and pick the token that balances the language model's own confidence against that visual score. The image never enters the language model. It only reweights choices the language model was already considering, which is enough to keep a caption on topic. This is [[controlled-generation|guided decoding]] with the guidance signal supplied by a cross-modal similarity.

**Language as the interface** goes further and refuses to exchange vectors at all. Run an existing captioner or tagger to describe the image in words, drop those words into a prompt, and let a text-only language model do the reasoning. Nothing multimodal is trained, or even executed, inside the language model. Several models of different modalities can be chained this way, each one's output becoming the next one's prompt, with natural language as the only interchange format. For knowledge-heavy visual questions this works surprisingly well, because the hard part is the world knowledge rather than the perception.

Both trail trained VLMs, and the reason is the same in each case. A caption or a similarity score is a narrow channel compared with a sequence of visual vectors, so whatever the description leaves out is unrecoverable. What they buy is that the composition costs nothing, needs no paired data, and upgrades for free whenever either component is replaced.
