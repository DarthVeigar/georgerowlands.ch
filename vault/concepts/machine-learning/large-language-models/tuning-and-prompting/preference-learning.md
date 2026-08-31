---
title: Preference learning
type: concept
created: 2026-07-29
updated: 2026-07-31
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

## Why a language model is already a policy

A **policy** is a conditional distribution over actions given a state, $\pi(a\mid s)$. A [[language-modeling|language model]] is a conditional distribution over next tokens given the context, $\pi_{\boldsymbol{\theta}}(y_t\mid\mathbf{x},\mathbf{y}_{<t})$. These are the same object. Nothing is wrapped around the model to turn it into an agent, and no new machinery is trained. The identification is a relabeling, and the reason it is exact rather than a loose analogy is worth spelling out.

| Reinforcement learning | Language generation |
| --- | --- |
| State $S_t$ | The context so far, $(\mathbf{x},y_1,\ldots,y_{t-1})$ |
| Action $A_t$ | The next token $y_t$, chosen from the vocabulary |
| Policy $\pi_{\boldsymbol{\theta}}(a\mid s)$ | The language model's next-token distribution |
| Transition $P(s'\mid s,a)$ | Append the token to the context |
| Episode | One prompt-to-stop-token generation |
| Reward $r$ | A score for the finished response |

Three things make the mapping unusually clean.

**The state is Markov by construction.** [[markov-decision-processes|An MDP]] needs a state that contains everything relevant for what happens next. Here the state is not a compressed description of some external world, it is literally the model's input. A Transformer conditions on its context and nothing else, so the context is a sufficient state by definition rather than by assumption.

**The environment is deterministic and known.** Taking action $y_t$ in state $s_t$ always produces the state $s_t$ with $y_t$ appended. There is no world model to learn and no transition noise. Every bit of randomness in a rollout comes from sampling the policy, which is why decoding settings like temperature are exploration settings in disguise (see [[sampling-adapters]]).

**Sampling a response is rolling out an episode.** Autoregressive generation with $T$ tokens is a $T$-step trajectory, and the probability the policy assigns to the whole trajectory is the product of its per-step choices:

$$
\pi_{\boldsymbol{\theta}}(\mathbf{y}\mid\mathbf{x})
=
\prod_{t=1}^{T}
\pi_{\boldsymbol{\theta}}(y_t\mid\mathbf{x},\mathbf{y}_{<t}).
$$

The point of the relabeling is what it buys. Supervised training needs a target token at every position and a loss that is differentiable in the parameters. "This answer is more helpful than that one" is neither. It is a score on a finished, discretely sampled object, and $\arg\max$ and sampling are not differentiable. [[reinforcement-learning]] is the toolkit built for exactly that situation, optimizing an expected score over your own samples using only the ability to evaluate them.

The framing also imports the field's central difficulty. The reward arrives once, at the end, for a sequence of hundreds of decisions, so nothing in the signal says which token deserved the credit.

## Pairwise preferences

Suppose an annotator compares two responses to the same prompt $\mathbf{x}$:

- $\mathbf{y}_w$, the preferred or winning response
- $\mathbf{y}_l$, the rejected or losing response

A reward model $r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})$ maps a prompt-response pair to a scalar.

The **Bradley-Terry model** is a model of paired comparison, and it is a ratio. Give each item a positive **strength** $s>0$ and say the chance one item beats another is its share of the two strengths:

$$
\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
=
\frac{s_w}{s_w+s_l}.
$$

Strengths must stay positive, and a reward model's scalar output does not. The standard repair is to let the reward be the log strength, so $s=\exp(r)$ is positive for every real $r$:

$$
\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
=
\frac{
\exp r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_w)
}{
\exp r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_w)
+
\exp r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_l)
}.
$$

Abbreviate $r_w=r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_w)$ and $r_l=r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_l)$, and let $\Delta=r_w-r_l$. Dividing the numerator and denominator by $\exp r_w$ turns the ratio into the familiar sigmoid form:

$$
\frac{\exp r_w}{\exp r_w+\exp r_l}
=
\frac{1}{1+\exp(-\Delta)}
=
\sigma(\Delta),
$$

where $\sigma(z)=1/(1+e^{-z})$ is the logistic sigmoid. So the ratio form and the difference form are the same equation. The ratio of strengths *is* the difference of rewards, seen through $\exp$.

The log-odds view makes the reward difference read directly off the probabilities. The two responses partition the outcomes, so $\mathbb{P}(\mathbf{y}_l\succ\mathbf{y}_w\mid\mathbf{x})=1-\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})$, and

$$
\log
\frac{
\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
}{
\mathbb{P}(\mathbf{y}_l\succ\mathbf{y}_w\mid\mathbf{x})
}
=
\log\frac{s_w}{s_l}
=
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_w)
-
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}_l).
$$

**A reward difference is a log odds ratio.** That is the whole content of the model, and it is why only differences ever matter. Adding a constant $c$ to every reward multiplies every strength by $e^c$, which cancels in the ratio and leaves all predicted preferences unchanged. The scale is not identified by the data, which is why InstructGPT normalizes the reward model with a bias so that labeler demonstrations score $0$ on average before RL begins.

Two limits fall out. If both responses receive the same reward the ratio is $1$, so

$$
\mathbb{P}(\mathbf{y}_w\succ\mathbf{y}_l\mid\mathbf{x})
=
\sigma(0)
=
\frac{1}{2},
$$

and as the winner's reward runs far above the loser's the probability approaches $1$, with the reversed difference approaching $0$.

### From the model to the loss

The model gives a probability for each observed comparison. Fitting it is then ordinary [[maximum-likelihood-estimation|maximum likelihood]], and the log appears for the usual reason.

Each annotation is one Bernoulli outcome, "the labeler picked $\mathbf{y}_w$", whose probability under the model is $\sigma(\Delta)$. Assuming the $N$ comparisons in $\mathcal{D}=\{(\mathbf{x},\mathbf{y}_w,\mathbf{y}_l)\}$ are independent given the parameters, the likelihood of the whole dataset is a product:

$$
\mathcal{L}(\boldsymbol{\phi})
=
\prod_{i=1}^{N}
\sigma\!\left(
r_{\boldsymbol{\phi}}(\mathbf{x}^{(i)},\mathbf{y}_w^{(i)})
-
r_{\boldsymbol{\phi}}(\mathbf{x}^{(i)},\mathbf{y}_l^{(i)})
\right).
$$

A product of thousands of numbers below $1$ underflows to zero in floating point, and its gradient needs the product rule across every factor. Taking $\log$ fixes both, since $\log$ is strictly increasing and therefore has the same maximizer, and it turns the product into a sum whose gradient is a sum of independent terms. Negating turns maximization into minimization and dividing by $N$ makes the objective a sample average, which is the empirical form of an expectation:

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

This is where the cost argument for preference learning shows up in the data. Ranking is cheaper per prompt than demonstrating, because the labeler orders responses the model already produced instead of writing one, and InstructGPT's dataset sizes follow: 12,725 prompts for demonstrations against 33,207 for rankings, and the ranking set is dominated by real customer prompts while the demonstration set is mostly labeler-written. The 31,144 prompts used for PPO need no new human label at all, because the reward model scores each rollout.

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

Ignore the reference policy for a moment and write down what we want. The parameters should maximize the reward the policy earns on its own samples:

$$
\hat{\boldsymbol{\theta}}
=
\underset{\boldsymbol{\theta}}{\arg\max}
\;
\mathbb{E}_{\mathbf{y}\sim\pi_{\boldsymbol{\theta}}(\cdot\mid\mathbf{x})}
\left[
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y})
\right],
$$

and the obvious attack is gradient ascent, $\boldsymbol{\theta}_{t+1}\leftarrow\boldsymbol{\theta}_t+\alpha\nabla_{\boldsymbol{\theta}_t}\mathbb{E}[r_{\boldsymbol{\phi}}]$. The obstacle is that $\boldsymbol{\theta}$ sits in the *distribution being averaged over*, not in the function being averaged. Sampling $\mathbf{y}$ is discrete and not differentiable, and $r_{\boldsymbol{\phi}}$ need not be differentiable at all.

The score-function identity removes the obstacle. Using $\nabla\pi=\pi\nabla\log\pi$ to move the gradient inside the expectation,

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

The last step is the trajectory factorization from the top of the page, since the log of a product of per-token probabilities is a sum of log-probabilities.

Everything on the right is computable. The gradient is now an expectation of quantities we can evaluate, so $n$ sampled responses give an unbiased estimate and the update rule:

$$
\boldsymbol{\theta}_{t+1}
\leftarrow
\boldsymbol{\theta}_t
+
\alpha
\frac{1}{n}
\sum_{i=1}^{n}
r_{\boldsymbol{\phi}}(\mathbf{x},\mathbf{y}^{(i)})
\nabla_{\boldsymbol{\theta}}
\log\pi_{\boldsymbol{\theta}}(\mathbf{y}^{(i)}\mid\mathbf{x}).
$$

Read it as a weighted [[maximum-likelihood-estimation|maximum-likelihood]] step. The term $\nabla_{\boldsymbol{\theta}}\log\pi_{\boldsymbol{\theta}}(\mathbf{y}^{(i)}\mid\mathbf{x})$ is the direction that makes the sampled response *more* likely, and the reward is its coefficient. A high-reward sample gets a large step toward itself, a low-reward sample a small one, and a negative reward pushes away. The model is reinforcing its own good outputs, which is the sense in which this is reinforcement learning. Note also that $r_{\boldsymbol{\phi}}$ appears only as a number multiplying a gradient, never differentiated, so it could be any scoring function at all, including a non-differentiable one such as a unit test or a human.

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

This is the bridge to [[policy-gradients]], and the raw estimator is also where the difficulties start. One scalar multiplies the log-probability of every token in the response, so a good answer containing one bad clause reinforces the bad clause too, and the estimator's variance is high because it is an average over a handful of long samples. PPO addresses both with advantage estimates in place of the raw reward and clipped probability ratios to bound how far one update can move the policy.

The other problem is that a policy maximizing a learned reward will happily leave the space of sensible text. Keeping it near the SFT model is the standard fix. For prompts drawn from $\mathcal{D}_x$, a common idealized objective is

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

where $\mathbf{z}$ is a sequence from the pretraining distribution, $\beta$ is the **KL reward coefficient**, and $\gamma$ is the **pretraining loss coefficient**. Setting $\gamma=0$ gives the paper's PPO-only variant.

The suffix names the last term. The paper introduces "PPO-ptx" for the models that mix pretraining gradients into the PPO gradients without ever expanding the abbreviation, and `ptx` is its shorthand for that pretraining mix. So PPO and PPO-ptx are the same objective at $\gamma=0$ and $\gamma>0$, which is why both appear as separate bars in the paper's result plots.

The terms prevent two different kinds of movement:

- The **KL term** discourages the current policy from moving too far from the SFT policy on generated responses.
- The **pretraining term** actively rehearses broad next-token capabilities on the original data distribution.

These are not equivalent. Staying near an SFT model does not tell the policy which pretraining capabilities to preserve. The pretraining term supplies direct gradients for those capabilities.

## Alignment tax

The paper calls a capability regression caused by alignment training an **alignment tax**. PPO improved human preferences while reducing few-shot performance on SQuAD, DROP, HellaSwag, and WMT 2015 French-to-English translation.

![Sweeping the pretraining loss coefficient on the 1.3B model. Left: F1 on DROP (red) and SQuAD v2 (green) against the coefficient on a log axis, with each dashed line marking GPT-3's F1 on that dataset. Right: validation reward over the same sweep. Raising the coefficient lifts both F1 curves to their dashed baselines and above, and costs reward.|700](../../../../assets/instructgpt-2022/pretraining-mix-ablation.png)

Read the left panel first. Each dashed line is where the untuned GPT-3 model sits, so a solid curve below its dashed line is the alignment tax being paid, and a curve reaching the line is the capability recovered. Both do reach it, at a pretraining loss coefficient of roughly 20 or more, and the paper settled on $\gamma=27.8$ as a single value that worked from 1.3B to 175B.

The right panel is the price. Validation reward, the quantity PPO is actually maximizing, falls as $\gamma$ rises, because gradient updates spent rehearsing pretraining data are updates not spent chasing the reward model. The two panels are the tradeoff curve: choose $\gamma$ too low and the model forgets, too high and it stops improving on what the humans wanted. What makes the setting practical is that human Likert scores turned out to be insensitive to the exact value, so the reward drop in the right panel overstates the cost that a labeler would notice.

The ablation matters because it distinguishes two explanations for the regressions. If capabilities were lost simply by drifting too far from the SFT policy, then tightening the KL anchor should restore them.

![The same two panels for a sweep of the KL reward coefficient, with the pretraining mix switched off. Left: DROP and SQuAD v2 F1 plateau below their dashed GPT-3 baselines no matter how large the coefficient. Right: validation reward collapses once the coefficient passes about 0.01.|700](../../../../assets/instructgpt-2022/kl-penalty-ablation.png)

Tightening it restores nothing. Sweeping $\beta$ up to 2.0, a hundred times the default, leaves SQuAD v2 and DROP short of their dashed baselines, while the right panel shows validation reward collapsing well before that. Staying close to the SFT policy is not the same as keeping the pretraining capabilities, because the KL term constrains the *distribution over responses to prompts*, and says nothing about the abilities that no prompt in $\mathcal{D}_x$ happens to exercise.

The broader lesson is that an alignment objective can improve the measured target and still damage behavior outside that target distribution. A reference-policy penalty limits change. Rehearsal data specifies which capabilities should stay practiced.

## What the reward model actually represents

The reward model is a fitted model of a labeling process, so read $r_{\boldsymbol{\phi}}$ as "what this group of annotators, under these written instructions, tended to pick" rather than as a measure of quality. Three limits follow from that reading, and none of them are fixed by more data.

**Generalization across annotators is tested only weakly.** Splitting InstructGPT's labelers into five groups and holding one out, reward-model accuracy fell from $72.4 \pm 0.4\%$ within training groups to $69.6 \pm 0.9\%$ on the held-out group. The small drop rules out memorizing individual annotators. It says nothing about generalizing across cultures, languages, or groups with materially different values, because the held-out labelers were drawn from the same contractor population. Who those annotators were, and what the demonstrations and rankings cost, is covered on [[instruction-tuning#what-the-human-data-cost|the instruction-tuning page]].

**Aggregation hides disagreement.** A single scalar orders responses, so genuine disagreement is resolved by averaging rather than represented. If one group prefers a concise answer and another a detailed one, the fitted reward learns the average ordering and serves neither faithfully. Bradley-Terry makes this concrete: the model assumes one latent strength per response, so two populations with opposite orderings can only be fit by placing the strengths somewhere between them. Disagreements about safety, politics, or effects on minority groups make the limitation sharper than a length preference does.

**The reward captures what a labeler can notice.** Judgments come from reading a sampled output, which favors errors that are visible over errors that are latent, and rewards confident, well-organized prose whether or not it is correct. A policy optimizing against that proxy is under pressure to find exactly the gap between what is good and what looks good, which is reward hacking stated precisely. The KL anchor limits how far it can go, but does not change the direction it is pushed.

The empirical consequences on InstructGPT, including where truthfulness and toxicity improved and where bias did not, are on [[instructgpt-2022]].

## Direct preference optimization

**Direct preference optimization**, or **DPO**, derives a policy loss from the same KL-regularized objective without first fitting an explicit scalar reward model and then running an online reinforcement-learning loop.

The critical observation is that the KL-regularized objective has a closed-form optimum. Once that solution is written down it can be inverted, expressing the reward in terms of the policy that would be optimal for it. Substituting that expression back into Bradley-Terry then leaves a loss in the policy alone, and the intractable normalizer cancels because both responses share a prompt. Three moves, and the reward model and the sampling loop are gone.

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
