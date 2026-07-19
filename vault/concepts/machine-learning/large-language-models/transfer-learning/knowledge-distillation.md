---
title: Knowledge distillation
type: concept
created: 2026-07-09
updated: 2026-07-09
tags: [training, architecture]
status: draft
sources: ["src:0dd9d4578e"]
---

# Knowledge distillation

Knowledge distillation compresses a large, accurate **teacher** model into a small, fast **student** by training the student to imitate the teacher's outputs rather than only the ground-truth labels (Hinton, Vinyals & Dean, 2015). The student ends up far more accurate than an equally small model trained on the labels alone, because the teacher hands it much richer supervision.

![The student is trained against two signals: the frozen teacher's full softened distribution (the soft distillation loss) and the one-hot true label (the hard loss).](../../../../assets/knowledge-distillation/distillation.svg)

## Why soft targets carry more information

A one-hot label says an image is a "7" and nothing else. A trained classifier says it is 92% a "7", 5% a "1", 3% a "9", and essentially 0% a "cat". Those small probabilities on the wrong classes, sometimes called **dark knowledge**, encode the similarity structure the model has learned: sevens look a bit like ones, not at all like cats. The teacher's full output distribution over classes is therefore a much more informative training signal per example than the hard label, and it is exactly what distillation transfers to the student.

## Temperature

The extra information lives in the small probabilities, which a normal softmax squashes almost to zero. Distillation exposes them by softening the teacher's logits $\mathbf{z}$ with a **temperature** $T > 1$:

$$
q_i = \frac{\exp(z_i / T)}{\sum_j \exp(z_j / T)}.
$$

At $T = 1$ this is the ordinary softmax. Raising $T$ flattens the distribution, making the relative sizes of the non-target probabilities visible. The student is trained with the same temperature and then run at $T = 1$ at inference.

## The distillation loss

The student is trained to match the teacher's softened distribution, usually together with the ordinary hard-label loss so it still uses the true answers:

$$
\mathcal{L} = \alpha\, \mathrm{CE}\big(\mathbf{y},\, \mathrm{softmax}(\mathbf{z}_s)\big) + (1 - \alpha)\, T^2\, \mathrm{KL}\big(\mathrm{softmax}(\mathbf{z}_t / T)\ \|\ \mathrm{softmax}(\mathbf{z}_s / T)\big),
$$

where $\mathbf{z}_s$ and $\mathbf{z}_t$ are the student and teacher logits, $\mathbf{y}$ is the true label, and $\alpha$ balances the two terms. The soft-target term is the KL divergence between the teacher's and student's softened distributions. The $T^2$ factor rescales its gradient: softening by $T$ shrinks the logit gradients by about $1/T^2$, so multiplying back by $T^2$ keeps the two loss terms on a comparable footing.

## DistilBERT: distilling a pretrained encoder

Distillation applies cleanly to [[bert|BERT]]. **DistilBERT** trains a 6-layer student from the 12-layer BERT-base teacher, distilling the pretrained model itself (not a task-specific one) so the small model stays general. The student is trained on a weighted sum of three losses: the [[bert#pretraining-objectives|masked-language-modeling]] loss, the distillation loss above against the teacher's token distributions, and a cosine loss aligning the student's and teacher's hidden vectors. The result keeps about 97% of BERT's language-understanding performance with roughly 40% fewer parameters and 60% faster inference.

Because the teacher's target is just a probability distribution, the same idea transfers to [[language-modeling|language models]], where the teacher's softened **next-token** distribution is the signal the student learns to reproduce.
