---
title: Preference learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, generative, transformer]
status: mature
sources: ["src:144ca5edc2", "src:4d795014c6", "src:d44d17cb61", "[[instructgpt-2022]]"]
---

# Preference learning

For many language-model behaviors, writing down a useful scalar reward is difficult. It is often much easier for a person to compare two responses and say which one is better. **Preference learning** turns those relative judgments into a training signal.

This changes the supervision from

> What is the correct response?

into

> Given these responses, which one better satisfies the request?

The comparison can reflect helpfulness, correctness, style, safety, or any other criterion represented in the annotation instructions and data. It does not reveal a universal notion of quality. The learned behavior inherits what the preference dataset actually measures.

## Language generation as sequential decision making

A [[language-modeling|language model]] defines a policy over tokens. For a prompt $\mathbf{x}$ and a response $\mathbf{y}=(y_1,\ldots,y_T)$, the corresponding [[markov-decision-processes|sequential decision process]] has:

- a state $S_t=(\mathbf{x},y_1,\ldots,y_{t-1})$ containing the prompt and generated prefix
- an action $A_t=y_t$ selecting the next token
- a policy $\pi_{\boldsymbol{\theta}}(y_t\mid\mathbf{x},\mathbf{y}_{<t})$ given by the language model
- a transition that appends the selected token to the prefix
- a terminal, sequence-level reward $r(\mathbf{x},\mathbf{y})$ for the completed response

The policy assigns the whole response probability

$$
\pi_{\boldsymbol{\theta}}(\mathbf{y}\mid\mathbf{x})
=
\prod_{t=1}^{T}
\pi_{\boldsymbol{\theta}}(y_t\mid\mathbf{x},\mathbf{y}_{<t}).
$$

This framing makes [[reinforcement-learning]] applicable, but it also exposes a difficult credit-assignment problem. A preference normally evaluates the completed response rather than identifying which individual token was responsible for its quality.

## Pairwise preferences

Suppose an annotator compares two responses to the same prompt $\mathbf{x}$:

- $\mathbf{y}_w$, the preferred or winning response
- $\mathbf{y}_l$, the rejected or losing response

A reward model $r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})$ maps a prompt-response pair to a scalar. The Bradley-Terry model converts the difference between two rewards into a preference probability:

$$
\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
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
\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
=
\sigma(0)
=
\frac{1}{2}.
$$

As the winner's reward becomes much larger than the loser's, the probability approaches $1$. Reversing the reward difference makes it approach $0$.

Given a pairwise preference dataset $\mathcal{D}=\{(\mathbf{x},\mathbf{y}_w,\mathbf{y}_l)\}$, the reward model minimizes binary [[maximum-likelihood-estimation|negative log-likelihood]]:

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

## Rankings contain correlated pairs

The [[instructgpt-2022|InstructGPT]] annotators did not usually compare only two outputs. They ranked $K$ responses to one prompt, with $K$ between 4 and 9. The [[binomial-coefficient|binomial coefficient]] $\binom{K}{2}$ counts the pairwise comparisons implied by a complete ranking.

Let $\rho$ denote one ranking and let $\mathcal{P}(\rho)$ contain every ordered winner-loser pair implied by it. The grouped loss is

$$
L_{\mathrm{RM}}(\boldsymbol{\phi})
=
-
\mathbb{E}_{(\mathbf{x},\rho)\sim\mathcal{D}_{\mathrm{rank}}}
\left[
\frac{1}{\binom{K}{2}}
\sum_{(w,l)\in\mathcal{P}(\rho)}
\log\sigma\left(
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_w)
-
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_l)
\right)
\right].
$$

All pairs from one ranking share the same prompt and sampled responses, so they are not independent examples. The paper places the $\binom{K}{2}$ comparisons from one ranking into the same training element. This uses every ordering constraint while avoiding the overfitting observed when correlated pairs were shuffled and treated as separate prompts.

:::example One ranking becomes six constraints
Suppose a labeler ranks four responses as

$$
\mathbf{y}_A \succ \mathbf{y}_B \succ \mathbf{y}_C \succ \mathbf{y}_D.
$$

The ranking implies six comparisons:

$$
(A,B),\ (A,C),\ (A,D),\ (B,C),\ (B,D),\ (C,D).
$$

The reward model should satisfy all six inequalities. They still came from one judgment context, so the grouped loss averages them before moving to another prompt.
:::

## RLHF

**Reinforcement learning from human feedback**, or **RLHF**, separates preference-based alignment into three stages.

![The InstructGPT pipeline first collects demonstrations, then rankings, and finally optimizes the policy against the learned reward.|760](../../../../assets/instructgpt-2022/training-pipeline.png)

### 1. Supervised fine-tuning

First, [[instruction-tuning|supervised fine-tuning]] trains a base model on high-quality demonstrations. The resulting policy is retained as a fixed reference policy $\pi_{\mathrm{ref}}$.

This stage teaches the model the broad format of useful responses. Preference optimization then adjusts which responses within and around that distribution receive more probability. In InstructGPT, the SFT training set contained 12,725 prompts. The paper trained for 16 epochs and selected the final checkpoint by reward-model score, even though validation loss began to overfit after the first epoch. This is a reminder that token likelihood and judged response quality need not select the same checkpoint.

### 2. Reward-model training

For each prompt, responses are sampled and ranked. The grouped comparison loss trains $r_{\boldsymbol{\phi}}$ to predict those rankings.

InstructGPT removes the language-model unembedding from a 6B GPT-3 model and adds a scalar reward head. The authors found a 175B reward model unstable and prohibitively expensive, so the same 6B reward model supplied training rewards for policies at all three tested sizes.

A scalar reward makes comparison data usable by reinforcement-learning algorithms, but it remains a learned proxy for the judgments in the dataset.

The reward model can also guide generation without another training stage. [[language-modeling#sequence-level-methods|Best-of-N decoding]] samples $n$ responses from a fixed policy and returns

$$
\mathbf{y}^*
\in
\underset{\mathbf{y}\in\{\mathbf{y}^{(1)},\ldots,\mathbf{y}^{(n)}\}}{\arg\max}
\;
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}).
$$

This spends more inference compute but does not change the policy. It can only choose among responses the current policy actually sampled, and the selection cost is paid again for every prompt. Policy optimization instead tries to move the preference signal into the policy's weights.

### 3. KL-regularized policy optimization

The language model is optimized to generate high-reward responses while remaining close to the SFT reference.

Direct backpropagation through a sampled discrete response is unavailable, but the fixed reward model itself need not be differentiated. The score-function identity gives

$$
\begin{aligned}
&\nabla_{\boldsymbol{\theta}}
\mathbb{E}_{\mathbf{y}\sim\pi_{\boldsymbol{\theta}}(\cdot\mid\mathbf{x})}
\left[
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})
\right] \\
&=
\mathbb{E}_{\mathbf{y}\sim\pi_{\boldsymbol{\theta}}(\cdot\mid\mathbf{x})}
\left[
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})
\nabla_{\boldsymbol{\theta}}
\log\pi_{\boldsymbol{\theta}}(\mathbf{y}\mid\mathbf{x})
\right] \\
&=
\mathbb{E}
\left[
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})
\sum_{t=1}^{T}
\nabla_{\boldsymbol{\theta}}
\log\pi_{\boldsymbol{\theta}}
\left(
y_t\mid\mathbf{x},\mathbf{y}_{<t}
\right)
\right].
\end{aligned}
$$

This is the bridge to [[policy-gradients]]. Under the raw estimator, a positive sequence reward increases all the sampled tokens' log-probabilities, while a negative reward decreases them. Assigning one scalar to the entire sequence creates credit-assignment and variance problems. PPO uses advantage estimates and clipped probability ratios to make the update more stable.

For prompts drawn from $\mathcal{D}_x$, a common idealized objective is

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

In the InstructGPT pipeline, [[proximal-policy-optimization|PPO]] performs the policy update. PPO's clipped surrogate and the reference-model KL penalty play different roles. PPO limits the size of successive optimization updates. The KL term anchors the learned policy to the supervised reference.

## The InstructGPT data flow

The three datasets came from different kinds of human work and should not be collapsed into one count:

| Stage | Labeler prompts | Customer prompts | Total training prompts |
| --- | ---: | ---: | ---: |
| SFT demonstrations | 11,295 | 1,430 | 12,725 |
| RM rankings | 6,623 | 26,584 | 33,207 |
| PPO rollouts | 0 | 31,144 | 31,144 |

The SFT set is demonstration-heavy because labelers must write a complete target response. Rankings scale to more customer prompts because a labeler only has to order sampled alternatives. PPO then needs prompts but no new response labels for each rollout because the fixed reward model supplies the score.

Prompts were taken from earlier InstructGPT API use and from labeler-written tasks, with personally identifiable information filtered out. The distribution included many open-ended assistant requests that were poorly represented by academic NLP datasets. This choice is central to the result. The system was optimized and evaluated on a distribution close to its intended use.

## The InstructGPT objective

InstructGPT found that optimizing only the learned reward could reduce performance on some academic language tasks. Its final **PPO-ptx** objective combines reward maximization, a KL anchor to the SFT policy, and continued [[language-modeling|next-token training]] on the pretraining distribution:

$$
\begin{aligned}
J_{\mathrm{PPO\text{-}ptx}}(\boldsymbol{\theta})
={}&
\mathbb{E}_{
\substack{
\mathbf{x}\sim\mathcal{D}_x,\\
\mathbf{y}\sim\pi_{\boldsymbol{\theta}}(\cdot\mid\mathbf{x})
}}
\left[
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})
-
\beta
\log
\frac{
\pi_{\boldsymbol{\theta}}(\mathbf{y}\mid\mathbf{x})
}{
\pi_{\mathrm{ref}}(\mathbf{y}\mid\mathbf{x})
}
\right] \\
&+
\gamma
\mathbb{E}_{\mathbf{z}\sim\mathcal{D}_{\mathrm{pretrain}}}
\left[
\log
\pi_{\boldsymbol{\theta}}(\mathbf{z})
\right],
\end{aligned}
$$

where $\mathbf{z}$ is a sequence from the pretraining distribution, $\beta$ weights the KL anchor, and $\gamma$ weights the auxiliary pretraining log-likelihood. Setting $\gamma=0$ gives the paper's PPO-only variant.

The terms prevent two different kinds of movement:

- The **KL term** discourages the current policy from moving too far from the SFT policy on generated responses.
- The **pretraining term** actively rehearses broad next-token capabilities on the original data distribution.

These are not equivalent. Staying near an SFT model does not tell the policy which pretraining capabilities to preserve. The pretraining term supplies direct gradients for those capabilities.

## Alignment tax

The paper calls a capability regression caused by alignment training an **alignment tax**. PPO improved human preferences while reducing few-shot performance on SQuAD, DROP, HellaSwag, and WMT 2015 French-to-English translation.

![Mixing pretraining updates into PPO recovers much of the academic-task performance lost by PPO alone while retaining the preference gains.|700](../../../../assets/instructgpt-2022/pretraining-mix-ablation.png)

PPO-ptx recovered most of these regressions. The ablation is important because it distinguishes two explanations. If the regressions came only from moving too far from SFT, a stronger KL penalty should have solved them. It did not.

![Increasing the KL coefficient alone did not reproduce the capability recovery from mixing in pretraining updates.|700](../../../../assets/instructgpt-2022/kl-penalty-ablation.png)

The broader lesson is that an alignment objective can improve the measured target and still damage behavior outside that target distribution. A reference-policy penalty limits change. Rehearsal data specifies capabilities that should remain practiced.

## Whose preferences?

InstructGPT used about 40 contractors, primarily English-speaking, recruited through Upwork and Scale AI and selected through a screening process. Their rankings were shaped by written instructions, researcher feedback, customer prompts, and OpenAI policy. The resulting reward model therefore represents this data-collection process, not a universal human preference function.

The paper does test one kind of generalization. Reward-model accuracy was $72.4 \pm 0.4\%$ on comparisons from labeler groups represented during training and $69.6 \pm 0.9\%$ on a held-out labeler group. That small drop is evidence against simple memorization of individual annotators. It is not evidence that the reward generalizes across cultures, languages, or groups with materially different values because the held-out labelers came from the same contractor population.

Preference learning also inherits disagreements hidden by aggregation. If one group values a concise answer and another values a detailed one, one scalar reward may learn the average ordering without representing either group faithfully. More consequential disagreements about safety, politics, or effects on minority groups make this limitation sharper.

## What improved and what did not

On held-out API prompts, the 175B InstructGPT model was preferred to 175B GPT-3 $85 \pm 3\%$ of the time and to prompted GPT-3 $71 \pm 4\%$ of the time. A 1.3B InstructGPT model was also preferred to 175B GPT-3. The result shows that preference training strongly improved evaluated assistant behavior. It does not show that the smaller model had the larger model's full capability set.

The behavioral improvements had clear boundaries:

- InstructGPT attempted the requested task more often, followed explicit constraints more reliably, and used more appropriate assistant language.
- On closed-domain tasks, the measured hallucination rate fell from 41% for GPT-3 to 21% for InstructGPT.
- TruthfulQA improved, but factuality remained unsolved.
- Toxicity decreased most clearly when the prompt asked for a respectful response. Without that instruction, the advantage largely disappeared.
- Bias did not significantly improve on Winogender or CrowS-Pairs.
- Better instruction following can make unsafe requests easier to execute. Reliable refusal was not solved by the helpfulness-focused training data.

The reward model optimizes what labelers can recognize in sampled outputs. It can miss latent errors, reward persuasive style, and be exploited by the policy. Human preference is a powerful signal, but neither the signal nor its learned proxy is automatically correct.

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

Substitute this expression for the winner and loser into the Bradley-Terry model. Because both responses share the same prompt, the $\beta\log Z(\mathbf{x})$ terms cancel:

$$
\begin{aligned}
&\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x}) \\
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
