---
title: Transfer learning
type: concept
created: 2026-07-08
updated: 2026-07-28
tags: [training]
status: draft
sources: ["src:d44d17cb61", "src:7be2edb99d", "src:077c26b3cb", "src:da59f9489c"]
---

# Transfer learning

**Transfer learning** uses information learned in a source setting to improve a model in a different but related target setting. The source may have far more data, cheaper labels, or a mature pretrained model. The target is the setting that matters at deployment.

This is a general machine-learning idea. Examples include transferring from ImageNet to medical images, from a simulator to a physical robot, from one hospital to another, or from broad text pretraining to a specialized task.

## The source-target gap

Let $p_S(\mathbf{x}, y)$ describe the **source distribution** used for training and let $p_T(\mathbf{x}, y)$ describe the **target distribution** encountered in the real application. For a predictor $f$ and loss function $L$, the quantity that actually matters is the target risk

$$
R_T(f) = \mathbb{E}_{(\mathbf{x}, y) \sim p_T}
\left[L(f(\mathbf{x}), y)\right].
$$

Ordinary training can only estimate risk on the data it sees. It therefore tends to reduce

$$
R_S(f) = \mathbb{E}_{(\mathbf{x}, y) \sim p_S}
\left[L(f(\mathbf{x}), y)\right].
$$

If $p_S = p_T$, source performance is informative about deployment performance. If $p_S \neq p_T$, low source risk does not guarantee low target risk. Transfer learning tries to exploit structure shared by the two settings so that source training also helps reduce $R_T$.

This formulation avoids treating a task as a mysterious mapping to be learned. The model learns a predictor from finite data. The practical question is whether the regularities learned from the source remain useful under the target distribution.

## Out-of-distribution data

An input is **out of distribution (OOD)** relative to training data when it comes from a region or process that the source distribution represented poorly or not at all. Distribution shift is the broader statement that the source and target distributions differ.

![A reinforcement-learning agent may encounter familiar situations, harmless visual changes, or genuinely unfamiliar situations after deployment.|620](../../assets/transfer-learning/ood-reinforcement-learning.png)

The cube-stacking example shows why OOD is not just visual novelty. A larger cube differs from training images but may still permit the learned stacking policy. A sphere changes the interaction itself and may invalidate that policy. Illustration from [Fraunhofer IKS](https://safe-intelligence.fraunhofer.de/en/articles/out-of-distribution-detection-for-reinforcement-learning).

Common causes include:

- training a robot in simulation, then deploying it with real camera noise, friction, lighting, and object shapes,
- collecting scans at one hospital, then deploying with a different scanner, patient population, or clinical workflow,
- constructing a balanced fraud dataset even though fraudulent transactions are rare at deployment,
- using historical purchasing behaviour after prices, policies, or user habits have changed,
- training an autonomous vehicle only in clear daytime weather, leaving snow and night driving uncovered.

Several changes can occur, often together:

- **Covariate shift:** $p_S(\mathbf{x}) \neq p_T(\mathbf{x})$ while $p(y \mid \mathbf{x})$ is approximately stable. For example, nighttime images look different from daytime images, but a pedestrian is still a pedestrian.
- **Label shift:** $p_S(y) \neq p_T(y)$ while $p(\mathbf{x} \mid y)$ is approximately stable. For example, a disease may be much more common in a specialist clinic than in the general population even if patients with that disease present similarly in both places.
- **Concept shift:** $p_S(y \mid \mathbf{x}) \neq p_T(y \mid \mathbf{x})$, so the correct decision itself changes. For example, a transaction pattern that once indicated fraud may become normal after a payment system changes.
- **Support mismatch:** the target contains regions with little or no source data. For example, a driving model trained only on dry roads has no evidence for how black ice affects braking.

![Covariate shift changes which inputs are common while preserving the decision rule. Label shift changes class proportions. Concept shift changes the correct rule. Support mismatch introduces target regions absent from the source.|840](../../assets/transfer-learning/distribution-shifts.svg)

The diagrams isolate one change at a time. Real deployments often combine several of them.

Support mismatch is the hardest case. Reweighting existing source examples cannot create evidence for a region that was never observed. Solving it requires assumptions that connect the regions, broader source coverage, or new target data.

OOD robustness and transfer learning are related but not identical. OOD evaluation diagnoses performance under a changed distribution. Transfer learning is one response: use knowledge from a related source and adapt it to the target. A model may also face a shift with no target data at all, which is usually called **domain generalization** rather than domain adaptation.

## What transfers

The source labels themselves are usually not the reusable object. What transfers can be:

- **A learned [[representation-learning|representation]]:** an ImageNet encoder may already detect edges, textures, and shapes that are useful for classifying crop disease from leaf images.
- **Pretrained weights as an initialization:** a broadly pretrained language model gives legal-document extraction a useful starting point before it sees a smaller set of labeled contracts.
- **A reusable backbone with a new output head:** a vision backbone can be retained while its 1,000-class ImageNet classifier is replaced by a three-class defect classifier.
- **A policy, prior, similarity measure, or invariance:** a simulated grasping policy may transfer its understanding of object geometry, while randomizing camera pose can teach that the action should not depend on one viewpoint.
- **Source predictions or examples as a training signal:** a source teacher can provide soft targets for unlabeled target images, regularizing a student that has only a small labeled target set.

![Transfer learning in vision: a convolutional backbone trained on a large source dataset is reused for a smaller medical-imaging target, while the source classifier is replaced by a target head.|720](../../assets/transfer-learning/source-target-transfer.jpeg)

The shared structure matters more than superficial similarity. Features for edges and textures may transfer between image-label spaces because both tasks use natural images. A simulator may transfer useful geometry and control structure even when its pixels do not look perfectly real.

## Ways to transfer

The right method depends on how much target data exists and how large the source-target gap is:

![Frozen feature extraction trains only a new head. Partial adaptation trains a small subset such as adapters. Full finetuning updates the entire model. Domain adaptation uses target data to align domains, while joint training lets source and target tasks shape shared features together.|840](../../assets/transfer-learning/ways-to-transfer.svg)

- **Frozen feature extraction:** keep the source model fixed and train only a target head. For example, freeze a text encoder and train a small sentiment classifier.
- **Partial adaptation:** update a subset of the model or add small trainable modules, as in [[parameter-efficient-finetuning|parameter-efficient finetuning]]. For example, train [[adapter-tuning|adapters]] or [[low-rank-adaptation|LoRA]] weights for a support-ticket classifier while keeping the base language model frozen.
- **Full finetuning:** initialize from the source model and update all parameters on target data. This is useful when enough target data exists and its visual or linguistic patterns differ substantially from the source.
- **Domain adaptation:** use labeled or unlabeled target examples to align source and target representations or predictions. For example, align features from labeled synthetic street scenes with unlabeled images from a real camera.
- **Reweighting:** give source examples weights that better approximate the target population. A hospital model can upweight source patients whose age and condition frequencies resemble the deployment hospital.
- **Domain randomization and augmentation:** broaden source variation so that the target is less novel. A robot simulator can vary lighting, textures, camera pose, mass, and friction.
- **Multi-task or joint training:** learn shared parameters from source and target tasks at the same time. A shared image encoder can learn from a large source classification set and a small target defect-detection set, with a separate head for each task.

More adaptation is not automatically better. Full finetuning gives the model freedom to specialize, but small target datasets can cause overfitting or catastrophic forgetting. A frozen representation is more stable, but it cannot correct features that encode the wrong source-specific assumptions.

## When transfer fails

**Negative transfer** occurs when source knowledge makes the target model worse than a suitable target-only baseline. Common failure modes include:

- **Little reusable structure:** an audio model trained to recognize bird calls is unlikely to provide useful features for tabular credit-risk prediction.
- **A source shortcut does not survive the move:** a pneumonia model may associate one hospital's scanner markings with positive cases, then fail at a hospital where that marking has no relation to disease.
- **The target lies outside source support:** a robot trained only with rigid cubes may apply an unsafe grip to deformable bags.
- **The concept has changed:** a fraud detector may preserve rules that became obsolete after the payment platform introduced a new authentication flow.
- **Target adaptation overfits:** fully finetuning a large vision model on 50 target images can memorize them and destroy otherwise useful general features.
- **The label meanings differ:** transferring a source model that treats every abnormal scan as one class can be harmful when the target must distinguish several abnormalities requiring different decisions.

A sound evaluation therefore needs:

- validation and test data that resemble the intended target population, such as data from the actual deployment hospital rather than another random split of the source hospital,
- subgroup and environment-specific results, such as performance by age group, camera, weather, or location, rather than only one average,
- a target-only baseline to show whether transfer genuinely helped,
- checks for leakage between pretraining, adaptation, and evaluation data,
- continued monitoring because $p_T$ can change after deployment.

Transfer can reduce the data required in the target setting. It cannot guarantee performance on unobserved cases, remove bias inherited from source data, or replace target-representative evaluation.
