---
title: Diffusion
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, probability, math]
status: draft
sources: ["src:7c2af65529"]
---

# Diffusion

Information, disease and fashion all spread through contact, and a [[graphs|network]] is a map of who contacts whom. **Diffusion** models that spread: start from a set of initial vertices and follow how the state propagates.

The practical question is usually the reverse one. Given a budget of $k$ vertices to start from, which $k$ maximize the eventual spread? That is what an advertising campaign, a vaccination programme and a rumour all ask.

## Rogers' innovation diffusion

Before any network model, Everett Rogers' *Diffusion of Innovations* (1962) described adoption at the level of a population. Rogers split an individual's adoption into five stages: **knowledge** of the innovation, **persuasion** and active interest, the **decision** to adopt or reject, **implementation** as a trial, and **confirmation** of the choice.

Aggregated over a population, adoption times follow a bell curve, and Rogers named the segments:

| Segment | Share | Character |
| --- | --- | --- |
| Innovators | 2.5% | first to adopt, risk-tolerant, often young and high status |
| Early adopters | 13.5% | the opinion leaders, deliberate more than innovators |
| Early majority | 34% | adopt once the innovation has proved useful for others |
| Late majority | 34% | approach with scepticism, adopt after the average member |
| Laggards | 16% | last, most bound by existing habits |

![A normal curve split into five segments by adoption time, from innovators at the left tail through the two majorities to laggards at the right.](../../../assets/diffusion/rogers-curve.png)

:::example The first iPhone
- **Innovators** camped outside the stores, embracing a device that was expensive and, by later standards, limited.
- **Early adopters** followed the reviews and bought once the first reports were positive, seeing what it would do to communication.
- **The early majority** joined as the utility became evident, persuaded by the early adopters' experience rather than by the product itself.
- **The late majority** waited for the bugs to be fixed and the price to fall, and adopted because the phone had become the norm.
- **Laggards** kept their existing phones, unconvinced the benefits were worth the change.
:::

Rogers' account says nothing about **who** is connected to whom, which is exactly what the network models add.

## The independent cascade model

The **independent cascade model** (ICM) is probabilistic, and its name describes its assumption: each attempt to infect a neighbour succeeds independently of every other.

The assumptions are worth stating, because they are what make it tractable and what limits it:

- a vertex influences only its neighbours;
- a vertex is either **active** or **inactive**, with no third state;
- a vertex gets **one** chance to activate each neighbour, on the step after it becomes active;
- activation is irreversible, so a vertex never goes back to inactive.

Each edge carries a probability $p_{vu} \in [0,1]$ that $v$ activates $u$. Where that number comes from depends on the application: for disease it might reflect age and immunity, for advertising the strength of the tie.

Starting from a set $S$ of active vertices, each step does the following. Every $v$ newly activated in the previous step attempts each inactive neighbour $u$ once, succeeding with probability $p_{vu}$, and every success joins $S_{\text{new}}$. If $S_{\text{new}}$ is empty the process has ended; otherwise it becomes the newly active set for the next step.

![A network over several steps, active vertices spreading to neighbours along edges whose probability test succeeded and stopping where it failed.](../../../assets/diffusion/independent-cascade.png)

### Spread maximization

Write $f(S)$ for the number of vertices active when a cascade started from $S$ finishes. The problem is to choose $S$ with $|S| \leq k$ maximizing $f(S)$, and it is **NP-hard**, in the same family as the [[np-completeness|other hard covering problems]].

Two difficulties have to be handled before an algorithm can run. The model is **random**, so $f(S)$ is a random variable rather than a number; in practice it is estimated by averaging many simulations, or the randomness is removed by fixing the outcome of each edge in advance, or by replacing the probability with a deterministic **activation function** such as

$$
a(u,v) = |u - v| \leq 2
$$

The greedy algorithm then builds $S$ one vertex at a time:

1. start with $S = \emptyset$;
2. for every $v \notin S$, compute $f(S \cup \{v\})$;
3. add the $v$ giving the largest value, breaking ties arbitrarily;
4. stop when $|S| = k$, otherwise return to step 2.

Greedy is not optimal, and it is not merely a heuristic either. Because $f$ is monotone and **submodular**, meaning each additional seed adds less than it would have to a smaller set, the greedy solution is guaranteed within a factor $1 - 1/e \approx 0.63$ of the best possible. That result, due to Kempe, Kleinberg and Tardos, is why greedy is the standard approach rather than one option among many.

:::note An open question from the source
The source asks, of the spread maximization problem, "how is this an NP-hard problem?" and does not answer it. That is left open here.
:::

## The linear threshold model

The **linear threshold model** shares ICM's assumptions but replaces chance with accumulation. A vertex is not persuaded by any single neighbour; it is persuaded when **enough** of them have been.

Each vertex $v$ has a threshold $t_v \in [0,1]$, the fraction of its neighbours that must be active before it activates. With $t_v = 0.5$, half of $v$'s neighbours must be active.

Each step computes, for every inactive $v$, the fraction $p_v$ of its neighbours that are active, and activates $v$ when $p_v \geq t_v$. Newly activated vertices join the active set and the process repeats until a step activates nobody.

![A network under the linear threshold model with every threshold at one half, spreading only to vertices where at least half the neighbours are already active.](../../../assets/diffusion/linear-threshold.png)

The contrast with ICM is the whole point. In ICM one enthusiastic neighbour can convert you, and repeated exposure does not accumulate because each neighbour tries only once. Under the threshold model a single neighbour never suffices and exposure is cumulative. Which is right depends on what is spreading: disease behaves more like a cascade, costly behaviour change more like a threshold.

## The voter model

The **voter model** drops irreversibility entirely, which makes it a model of opinion rather than infection.

Every vertex starts in state $0$ or $1$, chosen at random. Each step picks a vertex at random, picks one of its neighbours at random, and the first **adopts the neighbour's state**. States therefore move in both directions, and a vertex may change many times.

On a finite connected graph the process ends in consensus with probability $1$, since the all-zero and all-one states are the only ones nothing can leave. Which consensus it reaches is not determined: the probability of finishing all-ones is the initial share of ones, weighted by degree, so a well-connected vertex's opinion counts for more.
