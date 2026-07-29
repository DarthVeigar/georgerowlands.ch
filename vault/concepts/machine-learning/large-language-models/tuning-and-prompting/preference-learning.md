---
title: Preference learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, generative, transformer]
status: mature
sources: [src:144ca5edc2]
---

# Preference learning

For many language-model behaviors, writing down a useful scalar reward is difficult. It is often much easier for a person to compare two responses and say which one is better. **Preference learning** turns those relative judgments into a training signal.

This changes the supervision from

> What is the correct response?

into

> Given these two responses, which one better satisfies the request?

The comparison can reflect helpfulness, correctness, style, safety, or any other criterion represented in the annotation instructions and data. It does not reveal a universal notion of quality. The learned behavior inherits what the preference dataset actually measures.

## Language generation as sequential decision making

A [[language-modeling|language model]] defines a policy over tokens. For a prompt $\mathbf{x}$ and a response $\mathbf{y}=(y_1,\ldots,y_T)$, the corresponding [[markov-decision-processes|sequential decision process]] has:

- a state $S_t=(\mathbf{x},y_1,\ldots,y_{t-1})$ containing the prompt and generated prefix
- an action $A_t=y_t$ selecting the next token
- a policy $\pi_{\boldsymbol{\theta}}(y_t\mid\mathbf{x},y_{<t})$ given by the language model
- a transition that appends the selected token to the prefix
- a terminal, sequence-level reward $r(\mathbf{x},\mathbf{y})$ for the completed response

The policy assigns the whole response probability

$$
\pi_{\boldsymbol{\theta}}(\mathbf{y}\mid\mathbf{x})
=
\prod_{t=1}^{T}
\pi_{\boldsymbol{\theta}}(y_t\mid\mathbf{x},y_{<t}).
$$

This framing makes [[reinforcement-learning]] applicable, but it also exposes a difficult credit-assignment problem. A preference normally evaluates the completed response rather than identifying which individual token was responsible for its quality.

## Pairwise preferences

Suppose an annotator compares two responses to the same prompt $\mathbf{x}$:

- $\mathbf{y}_w$, the preferred or winning response
- $\mathbf{y}_l$, the rejected or losing response

A reward model $r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})$ maps a prompt-response pair to a scalar. The Bradley–Terry model converts the difference between two rewards into a preference probability:

$$
P(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
=
\sigma\left(
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_w)
-
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_l)
\right),
$$

where $\sigma(z)=1/(1+e^{-z})$ is the logistic sigmoid.

The difference matters, not the absolute reward scale. If both responses receive the same reward, then

$$
P(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
=
\sigma(0)
=
\frac{1}{2}.
$$

As the winner's reward becomes much larger than the loser's, the probability approaches $1$. Reversing the reward difference makes it approach $0$.

Given a preference dataset $\mathcal{D}=\{(\mathbf{x},\mathbf{y}_w,\mathbf{y}_l)\}$, the reward model minimizes binary negative log-likelihood:

$$
L_{\mathrm{RM}}(\boldsymbol{\phi})
=
-
\mathbb{E}_{(\mathbf{x},\mathbf{y}_w,\mathbf{y}_l)\sim\mathcal{D}}
\left[
\log\sigma\left(
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_w)
-
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_l)
\right)
\right].
$$

The reward model can rank new responses after training, but optimizing a language model against it introduces another problem. A sufficiently flexible policy may exploit imperfections in the learned reward instead of producing genuinely better responses. This is a form of reward hacking.

## RLHF

**Reinforcement learning from human feedback**, or **RLHF**, separates preference-based alignment into three stages.

### 1. Supervised fine-tuning

First, [[instruction-tuning|supervised fine-tuning]] trains a base model on high-quality demonstrations. The resulting policy is commonly retained as a fixed reference policy $\pi_{\mathrm{ref}}$.

This stage teaches the model the broad format of useful responses. Preference optimization then adjusts which responses within that broad distribution receive more probability.

### 2. Reward-model training

For each prompt, responses are sampled and compared. The pairwise loss above trains $r_{\boldsymbol{\phi}}$ to predict those comparisons.

![The InstructGPT pipeline first collects demonstrations, then comparisons, and finally optimizes the policy against the learned reward.|760](../../../../assets/preference-learning/instructgpt-pipeline.jpg)

A scalar reward makes the comparison data usable by reinforcement-learning algorithms, but it is only a learned proxy for the judgments in the dataset.

### 3. KL-regularized policy optimization

The language model is then optimized to generate high-reward responses while remaining close to the reference policy. For prompts drawn from a dataset $\mathcal{D}_x$, a common idealized objective is

$$
J(\pi)
=
\mathbb{E}_{\mathbf{x}\sim\mathcal{D}_x}
\left[
\mathbb{E}_{\mathbf{y}\sim\pi(\cdot\mid\mathbf{x})}
\left[
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})
\right]
-
\beta
D_{\mathrm{KL}}\left(
\pi(\cdot\mid\mathbf{x})
\mathbin{\|}
\pi_{\mathrm{ref}}(\cdot\mid\mathbf{x})
\right)
\right],
$$

where $\beta>0$ controls how strongly the policy is kept near the reference.

Using the definition of [[kullback-leibler-divergence|KL divergence]], the inner expression can be written as one expectation under the current policy:

$$
\mathbb{E}_{\mathbf{y}\sim\pi(\cdot\mid\mathbf{x})}
\left[
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})
-
\beta
\log
\frac{\pi(\mathbf{y}\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})}
\right].
$$

The individual log-ratio

$$
\log
\frac{\pi(\mathbf{y}\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})}
$$

is a sample-level contribution. It can be positive or negative. Only its expectation over $\mathbf{y}\sim\pi(\cdot\mid\mathbf{x})$ equals

$$
D_{\mathrm{KL}}\left(
\pi(\cdot\mid\mathbf{x})
\mathbin{\|}
\pi_{\mathrm{ref}}(\cdot\mid\mathbf{x})
\right)
\ge 0.
$$

The KL term therefore penalizes distribution-level movement away from the reference. It discourages the policy from placing too much probability on narrow reward-model exploits, although it does not eliminate reward hacking or guarantee desirable behavior.

In the InstructGPT-style pipeline, [[proximal-policy-optimization|PPO]] performs the policy update. PPO's own clipped surrogate and the reference-model KL penalty play different roles. PPO limits the size of successive optimization updates, while the KL term anchors the learned policy to the supervised reference.

## Direct preference optimization

**Direct preference optimization**, or **DPO**, derives a policy loss from the same KL-regularized objective without first fitting an explicit scalar reward model and then running an online reinforcement-learning loop.

For one prompt $\mathbf{x}$, consider the distributional optimization problem

$$
\max_{\pi}
\sum_{\mathbf{y}}
\pi(\mathbf{y}\mid\mathbf{x})
r(\mathbf{x},\mathbf{y})
-
\beta
\sum_{\mathbf{y}}
\pi(\mathbf{y}\mid\mathbf{x})
\log
\frac{\pi(\mathbf{y}\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})},
$$

subject to $\sum_{\mathbf{y}}\pi(\mathbf{y}\mid\mathbf{x})=1$. Introduce a Lagrange multiplier $\lambda$:

$$
\begin{aligned}
\mathcal{J}(\pi,\lambda)
={}&
\sum_{\mathbf{y}}
\pi(\mathbf{y}\mid\mathbf{x})
r(\mathbf{x},\mathbf{y}) \\
&-
\beta
\sum_{\mathbf{y}}
\pi(\mathbf{y}\mid\mathbf{x})
\log
\frac{\pi(\mathbf{y}\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})} \\
&+
\lambda
\left(
\sum_{\mathbf{y}}\pi(\mathbf{y}\mid\mathbf{x})-1
\right).
\end{aligned}
$$

Differentiating with respect to $\pi(\mathbf{y}\mid\mathbf{x})$ gives

$$
r(\mathbf{x},\mathbf{y})
-
\beta
\left(
\log
\frac{\pi(\mathbf{y}\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})}
+1
\right)
+
\lambda
=0.
$$

Solving and normalizing yields the optimal policy

$$
\pi^*(\mathbf{y}\mid\mathbf{x})
=
\frac{1}{Z(\mathbf{x})}
\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})
\exp\left(
\frac{r(\mathbf{x},\mathbf{y})}{\beta}
\right),
$$

where

$$
Z(\mathbf{x})
=
\sum_{\mathbf{y}}
\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})
\exp\left(
\frac{r(\mathbf{x},\mathbf{y})}{\beta}
\right)
$$

is the normalizing constant. Rearranging the optimal-policy equation expresses the reward as

$$
r(\mathbf{x},\mathbf{y})
=
\beta
\log
\frac{\pi^*(\mathbf{y}\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})}
+
\beta\log Z(\mathbf{x}).
$$

Substitute this expression for the winner and loser into the Bradley–Terry model. Because both responses share the same prompt, the $\beta\log Z(\mathbf{x})$ terms cancel:

$$
\begin{aligned}
&P(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x}) \\
&=
\sigma\left(
\beta
\log
\frac{\pi^*(\mathbf{y}_w\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}_w\mid\mathbf{x})}
-
\beta
\log
\frac{\pi^*(\mathbf{y}_l\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}_l\mid\mathbf{x})}
\right).
\end{aligned}
$$

DPO parameterizes $\pi^*$ with the trainable policy $\pi_{\boldsymbol{\theta}}$ and minimizes the negative log-likelihood of the observed preferences:

$$
\begin{aligned}
L_{\mathrm{DPO}}(\boldsymbol{\theta})
=
-
\mathbb{E}_{(\mathbf{x},\mathbf{y}_w,\mathbf{y}_l)\sim\mathcal{D}}
\Bigg[
\log\sigma\Bigg(
&\beta
\log
\frac{\pi_{\boldsymbol{\theta}}(\mathbf{y}_w\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}_w\mid\mathbf{x})} \\
&-
\beta
\log
\frac{\pi_{\boldsymbol{\theta}}(\mathbf{y}_l\mid\mathbf{x})}
{\pi_{\mathrm{ref}}(\mathbf{y}_l\mid\mathbf{x})}
\Bigg)
\Bigg].
\end{aligned}
$$

This loss increases the preferred response's relative log-probability and decreases the rejected response's relative log-probability, both measured against the same reference policy. The reference matters because the derivation is built from KL-regularized reward maximization, not merely from an unanchored winner-versus-loser classifier.

DPO removes the separately trained reward model and the online PPO sampling loop from the optimization procedure. It does not remove the need for preference data, a reference policy, careful dataset construction, or evaluation beyond the training comparisons.