---
title: Adversarial Examples
type: concept
created: 2026-08-03
updated: 2026-08-04
tags: [security, optimization]
status: draft
sources: ["src:71ae2133fa", "src:53957e6d3d"]
---

# Adversarial Examples

An **adversarial example** is an input built on purpose to make a model get something wrong. Not a hard input, and not an unusual one: a normal input with a small, deliberate change that a person would not notice and the model cannot survive.

![A tabby cat classified with 90 percent confidence, plus a field of colored noise, giving an image that looks identical to the original but is classified as guacamole with 100 percent confidence.|660](../../../../assets/adversarial-examples/perturbation-imperceptible.png)

:::definition Adversarial example
Given a classifier $f$, a true label $y$, and a **perturbation set** $S$, an adversarial example is an input $x + \delta$ with

$$
f(x + \delta) \ne y, \qquad \delta \in S.
$$
:::

## The perturbation set

Everything rests on $S$. What we want it to mean is that $x + \delta$ still *looks like* $x$ to a person, so that the model has no excuse for changing its answer. Perceptual similarity is hard to define precisely, for images and harder still for text, so $S$ is instead defined by a norm:

$$
S = \{\delta : \lVert\delta\rVert_p \le \varepsilon\},
$$

the set of perturbations whose norm is at most $\varepsilon$. The usual choice is $p = \infty$. The $\ell_\infty$ norm, also called the **maximum norm**, returns the largest coordinate in absolute value,

$$
\lVert\delta\rVert_\infty = \max_i |\delta_i|,
$$

so bounding it by $\varepsilon$ says exactly that no single pixel may change by more than $\varepsilon$. That is easy to optimize over and easy to check.

This choice does not capture perceptual similarity, only approximates it. The $\ell_\infty$ set admits changes a person would notice, since $\varepsilon$ on every pixel at once is visible, and excludes changes a person would not, such as rotating the image by a degree, which moves every pixel arbitrarily far while looking identical. Robustness on this set is therefore robustness to one convenient family of perturbations rather than the property that was wanted.

## Ascent on the loss

Take the cross-entropy loss $L(f(x), y) = -\log f(x)_y$, the negative log probability the model assigns to the correct class (see [[entropy]]). It is small when the model is right and grows as probability drains away from the true label, so "make the model wrong" and "make this number large" are the same instruction. The attacker's problem is therefore

$$
\max_{\delta \in S}\; L\big(f(x + \delta),\, y\big),
$$

a constrained maximization in $\delta$, with the weights of $f$ held fixed.

The direction to move follows from what a gradient is. $\nabla_\delta L$ points in the direction of steepest *increase* of $L$. [[gradient-descent|Training]] wants the loss small, so it steps **against** the gradient and the parameters are the variable. An attack wants the loss large, so it steps **along** the gradient and the input is the variable. Same derivative, opposite sign, different argument. That is why anything trainable by gradients is attackable by them.

Stepping along the gradient can leave $S$, so each step is followed by a **projection**: replace the result with the closest point of $S$. Doing this every iteration is **projected gradient descent** (**PGD**), the standard method for constrained first-order optimization, and it is run here as ascent because the problem is a maximization.

:::definition PGD attack
Starting from $\delta_0 \in S$, iterate

$$
\delta_{t+1} = \mathrm{proj}_S\Big(\delta_t + \alpha \cdot \mathrm{sign}\big(\nabla_\delta L(f(x + \delta_t), y)\big)\Big),
$$

where $\mathrm{proj}_S$ maps a point to the nearest point of $S$ and $\alpha$ is the step size.
:::

For the $\ell_\infty$ set, $\mathrm{proj}_S$ is just a coordinatewise clamp, since a coordinate that exceeds $\varepsilon$ is brought back to $\varepsilon$ and one below $-\varepsilon$ to $-\varepsilon$, leaving the rest untouched:

$$
\left(\mathrm{proj}_S(\delta)\right)_i = \min\!\big(\varepsilon,\, \max(-\varepsilon,\, \delta_i)\big).
$$

### Why the sign, and not the gradient itself

Replacing $\nabla_\delta L$ by $\mathrm{sign}(\nabla_\delta L)$ throws away every magnitude and keeps only a direction per coordinate. That looks lossy, and it is exactly right, because which step is best depends on how step size is measured.

Take one step $d$ and read off the first-order change in the loss, $\nabla^\top d$. Ask for the $d$ that maximizes it, subject to no coordinate moving more than $\alpha$, which is the same $\ell_\infty$ measure that defines $S$:

$$
\max_{\lVert d\rVert_\infty \le \alpha} \nabla^\top d
= \max_{|d_i| \le \alpha} \sum_i \nabla_i d_i .
$$

The sum separates. Each term $\nabla_i d_i$ is maximized on its own by pushing $d_i$ to whichever end of $[-\alpha, \alpha]$ shares the sign of $\nabla_i$, that is $d_i = \alpha\,\mathrm{sign}(\nabla_i)$, giving

$$
\max = \alpha\sum_i |\nabla_i| = \alpha\lVert\nabla\rVert_1, \qquad \arg\max = \alpha\,\mathrm{sign}(\nabla).
$$

So $\mathrm{sign}(\nabla)$ *is* the steepest-ascent direction when the step is limited in $\ell_\infty$. It is not an approximation of the gradient step, it is the exact answer to a different question.

The contrast makes it concrete. Limit the step in $\ell_2$ instead and the same calculation returns $d = \alpha\nabla/\lVert\nabla\rVert_2$, ordinary gradient ascent, where a coordinate with a small derivative moves only a little. Under $\ell_\infty$ every coordinate moves the full $\alpha$ regardless, because the budget is per coordinate and spending less on one buys nothing anywhere else. Matching the step norm to the constraint norm is what keeps the attack efficient.

## Attacking without gradients

PGD needs the model's gradients, which a deployed model does not hand out. There are 2 ways to get around that.

**Transfer attacks.** Build the adversarial example against a surrogate model $g$ you control, then use it against the target $f$. This works far more often than it has any right to, and it is why [[model-extraction|a distilled copy]] of a target is useful even when it is a poor imitation.

**Query-based attacks.** Estimate the gradient from the outputs themselves. If $f$ returns a score, a finite difference along a random direction $u$ gives

$$
\nabla_x f(x) \approx \frac{f(x + \eta u) - f(x)}{\eta}\, u
$$

for small $\eta$. Averaging over many random $u$ recovers enough of the gradient to run the attack, at the cost of many queries per step. This is the same observation that drives [[model-extraction]]: a real-valued output is a measurement of the model, and enough measurements reconstruct what you were not given.

## Vision-language models

A [[vision-language-models|vision-language model]] takes a text prompt $x$ and an image $z$, encodes each separately, and computes $f(E_1(x), E_2(z))$. The image branch is continuous, so the classifier attack applies unchanged: hold the text fixed and optimize $\delta$ on the image.

![An image perturbed so that a vision-language model produces an attacker-chosen response, while the image is visually unchanged.|420](../../../../assets/adversarial-examples/vlm-adversarial-image.jpg)

This matters more than it might appear. A multimodal model has a continuous input channel, and continuous inputs admit the full strength of gradient-based attack. The discreteness of text is a genuine obstacle for an attacker, as [[jailbreaks]] shows, and attaching an image removes it. Adding a modality adds an attack surface with better properties than the one already there.
