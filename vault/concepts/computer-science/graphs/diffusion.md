---
title: Diffusion
type: concept
created: 2026-09-10
updated: 2026-12-31
tags: [theory, probability, math]
status: draft
sources: ["src:7c2af65529"]
---

# Diffusion

In [[graphs|networks]], we can model the spread of information, disease, or other phenomena as a **diffusion** process. The process usually starts with an initial vertex or a set of initial vertices. The goal is then to model how the information spreads through the network. For example, we might want to know how many people a disease will infect, or how many people an advertising campaign on social media will reach.

The name comes from physics. There, diffusion describes how particles that [[stochastic-differential-equations#ito-sdes-and-brownian-motion|move around randomly]] spread out over time, like a drop of ink in a glass of water. This is also the idea behind [[diffusion-models|diffusion models]], which slowly turn an image into noise and learn to reverse this. On this page we mean something different. The amount of ink stays the same while it spreads out, but a person who passes on information still has it afterwards.

Often we are also interested in the reverse question. If we are on a budget and can only select $k$ vertices to start from, which ones should we pick to reach as many vertices as possible?

## Rogers' innovation diffusion

Already in 1962, Everett Rogers published a book called *Diffusion of Innovations*, which describes the spread of a new idea or technology through a population. Rogers split the adoption of a new idea into five stages: **knowledge** of the innovation, **persuasion** and active interest, the **decision** to adopt or reject, **implementation** as a trial, and **confirmation** of the choice.

Rogers looked at the population as a whole, so the model says nothing about who is connected to whom. This is exactly what the network models further down add. Aggregated over a population, adoption times follow a bell curve, and Rogers named the segments:

![A normal curve in purple, split into five segments by adoption time, from innovators at the left tail through the two majorities to laggards at the right. The orange curve is the share of the population that has adopted so far.|720](../../../assets/diffusion/rogers-curve.webp)

The segments are cut at the average adoption time $\mu$ and at one and two standard deviations $\sigma$ from it, so their shares come from the [[normal-distribution#the-three-sigma-rule|normal distribution]]. For example, the early majority adopts between $\mu - \sigma$ and $\mu$, which is about 34% of everyone. The orange curve adds up everyone who has adopted so far, which gives us the market share. It grows slowly at first, because there are only a few innovators. It grows the fastest around the average, and then it slows down again because only the laggards are left. The people in the segments also differ in their character:

| Segment | Share | Character |
| --- | --- | --- |
| Innovators | 2.5% | first to adopt, risk-tolerant, often young and high status |
| Early adopters | 13.5% | the opinion leaders, deliberate more than innovators |
| Early majority | 34% | adopt once the innovation has proved useful for others |
| Late majority | 34% | approach with scepticism, adopt after the average member |
| Laggards | 16% | last, most bound by existing habits |

:::example The first iPhone
- **Innovators** camped outside the stores, embracing a device that was expensive and, by later standards, limited.
- **Early adopters** followed the reviews and bought once the first reports were positive, seeing what it would do to communication.
- **The early majority** joined as the utility became evident, persuaded by the early adopters' experience rather than by the product itself.
- **The late majority** waited for the bugs to be fixed and the price to fall, and adopted because the phone had become the norm.
- **Laggards** kept their existing phones, unconvinced the benefits were worth the change.
:::

## The independent cascade model

The **independent cascade model** (ICM) is a probabilistic diffusion model. It is based on the idea that information travels through neighbours in a network and therefore has a cascading effect. It is called independent because each attempt to activate a neighbour succeeds independently of all the others.

This is similar to a [[cellular-automata|cellular automaton]] such as [[cellular-automata#conways-game-of-life|Conway's Game of Life]], just not on a grid. There every cell is alive or dead, and in each step a cell looks at its neighbours to decide what happens to it next. The difference is that the Game of Life follows fixed rules and cells can also die again, whereas here it is random whether a vertex is activated and it then stays active.

The model is based on the following assumptions:

1. A vertex influences only its neighbours. Information and diseases are passed on from one person to another, which is the reason why we use a network in the first place.
2. A vertex is either **active** or **inactive**, with no third state. A person has either heard the news or not, so the set of active vertices is all we have to keep track of.
3. A vertex gets **one** chance to activate each neighbour, on the step after it becomes active. We usually tell our friends about something while it is still new to us. If they weren't interested the first time, telling them again doesn't change much.
4. Activation is irreversible, so a vertex never goes back to inactive. Once we have heard the news we can't unhear it. For a disease, active therefore means that a person was infected at some point, and not that they are still ill.

Each edge carries a probability $p_{ab} \in [0,1]$ that $a$ activates $b$. Where that number comes from depends on the application: for disease it might reflect age and immunity, for advertising the strength of the tie. More formally:

:::definition Independent cascade model
Let $G = (V, E)$ be a graph where every edge from $a$ to $b$ has a probability $p_{ab} \in [0,1]$, and let $S_0 \subseteq V$ be the vertices that are active at the start. In every step $i = 1, 2, \dots$ each vertex $a \in S_{i-1}$ tries once to activate each of its inactive neighbours $b$. A try succeeds with probability $p_{ab}$, independently of all other tries. The vertices that are activated in this step form the set $S_i$. The process ends when $S_i = \varnothing$.
:::

So $S_i$ only contains the vertices that are newly active, and all active vertices together are $S_0 \cup S_1 \cup \dots \cup S_i$. The process always ends, because every step except the last one activates at least one new vertex and there are only finitely many. If all probabilities are $1$, then nothing is random anymore and we get a [[breadth-first-search|breadth-first search]], where $S_i$ are the vertices with distance $i$ from the start.

:::example A cascade on seven vertices
We start with $S_0 = \{1\}$, and the number next to an edge is its probability in both directions. To simulate a try, we draw a random number between $0$ and $1$, and the try succeeds if this number is at most $p_{ab}$. In the first step vertex $1$ tries to activate $2$ and $3$. For $2$ we draw $0.4 \leq 0.5$, so the try succeeds. For $3$ we draw $0.9 > 0.8$, so it fails and we get $S_1 = \{2\}$.

![The six steps of a cascade. Orange vertices are newly active, purple ones were active before, and a dashed edge is a try that failed.|700](../../../assets/diffusion/independent-cascade.webp)

In the third step vertex $3$ gets a second chance, but this time from vertex $4$ and not from vertex $1$. This try fails as well. In the last step vertex $6$ has no inactive neighbours left, so $S_5 = \varnothing$ and the cascade ends. The vertices $3$ and $7$ were never activated.
:::

If several neighbours of $b$ become active in the same step, then each of them gets its own try. So $b$ only stays inactive if all of them fail, and because the tries are independent we can multiply the probabilities. If $b$ is still inactive before step $i$, this gives us

$$
\mathbb{P}[b \in S_i] = 1 - \prod_{a \in N(b) \cap S_{i-1}} (1 - p_{ab}) .
$$

For example, if both $2$ and $3$ had been activated in the first step, then vertex $4$ would have been activated with a probability of $1 - 0.8 \cdot 0.9 = 0.28$.

### Spread maximization

Let's come back to the question from the beginning. If we are on a budget and can only select $k$ vertices to start from, for example because we can only give away $k$ free products, which ones should we pick? The model is random, so even the same start doesn't always reach the same number of vertices. What we want to maximize is therefore the number of vertices that we reach on average:

:::definition Spread maximization
Let $f(S)$ be the [[expectation|expected]] number of active vertices when a cascade that started from $S_0 = S$ has ended. For a given $k$ we want to find a set $S \subseteq V$ with $|S| \leq k$ that maximizes $f(S)$.
:::

There are two difficulties. The first one is the randomness. To calculate $f(S)$ exactly we would have to go through all possible outcomes, and there are far too many of them. In practice we therefore estimate it by averaging many simulations, which works because of the [[law-of-large-numbers|law of large numbers]]. We can also remove the randomness, either by fixing the outcome of each edge in advance, or by replacing the probability with a deterministic **activation function** such as

$$
g(a, b) = \begin{cases} 1 & \text{if } |a - b| \leq 2 \\ 0 & \text{otherwise} \end{cases}
$$

Here the vertices are numbers, and $a$ always activates $b$ if the two numbers differ by at most $2$ and otherwise never does.

The second difficulty is that there are $\binom{n}{k}$ ways to pick $k$ of the $n$ vertices, so we can't just try all of them. There is most likely no fast way around this, because the problem is in the same family as the [[np-completeness|other hard covering problems]]:

:::theorem Hardness of spread maximization
Spread maximization in the independent cascade model is NP-hard.
:::

The idea is that finding a small vertex cover, so $k$ vertices that touch every edge of a graph, is a special case of spread maximization. For this we build a network in which a vertex activates exactly the edges that it touches:

![A graph with the vertex cover {b, d} in purple, and the network that we build from it. If we start from the two purple vertices on the left side, all four edges on the right side become active.|640](../../../assets/diffusion/vertex-cover-network.webp)

:::proof By reduction from vertex cover
Let $G = (V, E)$ be a graph with $m$ edges and let $k \leq |V|$. We want to know if $G$ has a [[np-completeness#cooks-theorem-and-the-reduction-chain|vertex cover]] of size $k$. We build a directed network with a vertex $x_a$ for every $a \in V$ and a vertex $y_e$ for every $e \in E$. For every edge $e = \{a, b\}$ we add an arrow from $x_a$ to $y_e$ and an arrow from $x_b$ to $y_e$, both with probability $1$. We show that

$$
G \text{ has a vertex cover of size } k \iff \text{there is a set } S \text{ with } |S| \leq k \text{ and } f(S) \geq k + m .
$$

**$\Rightarrow$** Let $C$ be a vertex cover of size $k$ and let $S = \{x_a \mid a \in C\}$. Every edge $e$ has an endpoint $a \in C$, so $y_e$ is activated by $x_a$. Together with the $k$ vertices in $S$ we get $f(S) = k + m$.

**$\Leftarrow$** Let $S$ be a set with $|S| \leq k$ and $f(S) \geq k + m$. If $S$ contains a vertex $y_e$ with $e = \{a, b\}$, we replace it by $x_a$. Then $y_e$ is still activated, so $f(S)$ doesn't get smaller. We can therefore assume that $S$ only contains vertices $x_a$. No arrow points to such a vertex, so at most $k$ of them are active in the end. This means that all $m$ vertices $y_e$ and exactly $k$ vertices $x_a$ have to be active to reach $k + m$. So every edge $e$ has an endpoint $a$ with $x_a \in S$, and $\{a \mid x_a \in S\}$ is a vertex cover of size $k$.

The network can be built in polynomial time, and because all probabilities are $1$ we can also calculate $f(S)$ in polynomial time. So if we could solve spread maximization in polynomial time, we could also solve vertex cover, which is NP-complete.
:::

Instead of looking for the best set we therefore use a greedy algorithm, which builds $S$ one vertex at a time:

1. start with $S = \varnothing$,
2. for every $v \notin S$, compute $f(S \cup \{v\})$,
3. add the $v$ giving the largest value, breaking ties arbitrarily,
4. stop when $|S| = k$, otherwise return to step 2.

The greedy algorithm finds a good but not necessarily optimal solution. However, a vertex helps less the more vertices we already have, and because of this the greedy solution is guaranteed to reach at least $1 - 1/e \approx 0.63$ of the best possible spread.

:::example Picking two vertices
We use the network with the seven vertices from above and have a budget of $k = 2$. The best single vertex is $5$ with $f(\{5\}) \approx 3.15$, and the second best is $7$ with $f(\{7\}) \approx 3.02$. But picking both of them is not a good idea, because $5$ already activates $7$ with a probability of $0.9$. Adding $7$ to $\{5\}$ therefore only increases the spread by $0.1$.

The greedy algorithm notices this and adds vertex $1$ instead, which increases the spread by about $2.10$ to $f(\{1, 5\}) \approx 5.25$. In this case it is also the best possible pair.
:::

## The linear threshold model

The **linear threshold model** is based on the idea that a vertex can only be activated if a certain proportion of its neighbours are already active. For example, we might only switch to a new messaging app once half of our friends use it, because before that there is almost nobody to write to. Apart from that it is based on almost the same assumptions as the ICM. The only other difference is that an active vertex doesn't just get one chance, but keeps counting in every later step.

Each vertex $v$ has a threshold $t_v \in [0,1]$, the fraction of its neighbours that must be active before it activates. With $t_v = 0.5$, half of $v$'s neighbours must be active. More formally:

:::definition Linear threshold model
Let $G = (V, E)$ be a graph without isolated vertices where every vertex $v$ has a threshold $t_v \in [0,1]$, and let $A_0 \subseteq V$ be the vertices that are active at the start. In every step $i = 1, 2, \dots$ we calculate for every inactive vertex $v \notin A_{i-1}$ the fraction of its neighbours that are active,

$$
p_v = \frac{|N(v) \cap A_{i-1}|}{\deg(v)} ,
$$

and activate all vertices with $p_v \geq t_v$. Together with $A_{i-1}$ they form the new set of active vertices $A_i$. The process ends when a step activates nobody, so when $A_i = A_{i-1}$.
:::

Unlike in the ICM nothing here is random, so the same start always leads to the same result. This makes the model even more similar to a cellular automaton.

:::example A threshold of one half
All vertices have the threshold $t_v = 0.5$ and we start with $A_0 = \{8, 9\}$. The fraction $p_v$ is written next to every vertex that was still inactive before the step.

![A network under the linear threshold model with every threshold at one half. Orange vertices are activated in this step and purple ones were active before.|680](../../../assets/diffusion/linear-threshold.webp)

In the first step only vertex $5$ is activated, because two of its four neighbours are active. For vertex $6$ it was only one of four, but now that $5$ is active as well it follows in the second step, and then vertex $7$ in the third step. Vertex $1$ has to wait until three of its five neighbours are active, which is the case in the fourth step.

After that the process ends. The vertices $2$, $3$ and $4$ are all neighbours of each other, so each of them has two inactive neighbours and at most one active one. This means that they keep each other inactive. In general, a group of vertices that has many edges inside and only a few to the outside can stop the spread.
:::

The threshold is also the main difference to the ICM. There a single neighbour can be enough to activate a vertex, and each neighbour only tries once. In the threshold model the active neighbours add up, and usually a single one is not enough. Which model fits better depends on what is spreading. A disease behaves more like a cascade, and a change in behaviour that takes some effort behaves more like a threshold.

We can also use the greedy algorithm in this model, but its guarantee no longer holds, because if a vertex needs two active neighbours, then the first one doesn't help at all and only the second one activates it.

## The voter model

The **voter model** is a simple probabilistic diffusion model. Unlike in the other two models a vertex can change its state many times, so it is better suited for opinions than for infections.

Our opinions depend a lot on the people around us, such as our friends, our family and our colleagues. If most of them think differently than we do, we hear their arguments again and again, and at some point we might change our mind. But we can also change it back later, for example because the people around us have changed their mind as well. The voter model makes this as simple as possible and assumes that we just copy the opinion of a random neighbour.

Every vertex starts in state $0$ or $1$, usually chosen at random. Each step picks a vertex at random, picks one of its neighbours at random, and the first **adopts the neighbour's state**. States therefore move in both directions, and a vertex may change many times. More formally:

:::definition Voter model
Let $G = (V, E)$ be a finite connected graph with at least two vertices, and let $X_0(v) \in \{0, 1\}$ be the opinion of the vertex $v$ at the start. In every step $i = 1, 2, \dots$ we pick a vertex $a \in V$ and then one of its neighbours $b \in N(a)$, both uniformly at random. Then $a$ adopts the opinion of $b$ and all other vertices keep theirs:

$$
X_i(v) = \begin{cases} X_{i-1}(b) & \text{if } v = a \\ X_{i-1}(v) & \text{otherwise} \end{cases}
$$
:::

![One step of the voter model. Vertex a is picked, then its neighbour b, and a adopts the opinion of b.|720](../../../assets/diffusion/voter-step.webp)

So if $a$ is picked, the probability that it ends up with a certain opinion is the share of its neighbours that have this opinion. In the figure three of the four neighbours of $a$ are purple, so $a$ becomes purple with a probability of $\frac34$. If all neighbours already have the same opinion as $a$, then nothing can happen. Opinions can therefore only change where two groups with different opinions meet.

We can see this nicely on a [[graphs#grid-graphs|grid]]. At the start all opinions are random. We call as many steps as there are vertices a round, so in every round a vertex is picked once on average. After a few rounds there are already larger areas where everyone has the same opinion, and from then on only the borders of these areas move:

![The voter model on a grid with 48 times 48 vertices at the start and after 10, 100 and 1000 rounds. The random opinions turn into larger and larger areas.|760](../../../assets/diffusion/voter-grid.webp)

At some point one of the two opinions is gone. Then everyone agrees, which is called **consensus**, and nothing can change anymore. Which consensus it reaches is random, but we can calculate the probability. It is the initial share of the opinion, weighted by degree, so a well-connected vertex's opinion counts for more:

:::theorem Consensus in the voter model
On a finite connected graph the voter model reaches consensus with probability $1$. The probability that everyone ends up with opinion $1$ is

$$
\frac{1}{2|E|} \sum_{\substack{v \in V \\ X_0(v) = 1}} \deg(v) .
$$
:::

For example, below are ten runs on a grid with 100 vertices, where 30 random vertices start with opinion $1$. The share weighted by degree goes up and down until it reaches $0$ or $1$ and then stays there. Most runs end with opinion $0$, but about 30% of them end with opinion $1$ even though it started as the minority:

![Ten runs of the voter model on a 10 times 10 grid. The seven orange runs end with opinion 0 and the three purple ones with opinion 1.|660](../../../assets/diffusion/voter-runs.webp)

The reason for the first part is that there is always a chance that one opinion wins in the next few steps, and if we wait long enough this happens at some point. For the second part we look at two neighbours with different opinions. Either one of them can copy the other. A vertex with many neighbours picks this particular neighbour less often, but if it does, then it changes the share weighted by degree by more. These two effects cancel out exactly, so on average the weighted share never changes.

:::proof Consensus in the voter model
**Consensus is reached.** Let $n = |V|$. As long as there is no consensus, there is an edge $\{a, b\}$ where $a$ has opinion $0$ and $b$ has opinion $1$, because $G$ is connected. We pick exactly $a$ and then $b$ with a probability of $\frac1n \cdot \frac{1}{\deg(a)} \geq \frac{1}{n^2}$, and then there is one more vertex with opinion $1$. If this happens $n - 1$ times in a row, everyone has opinion $1$. So no matter what the opinions look like, the next $n - 1$ steps lead to consensus with a probability of at least $q = n^{-2(n-1)} > 0$. The probability that there is still no consensus after $j(n-1)$ steps is therefore at most $(1 - q)^j$, which goes to $0$ for $j \to \infty$.

**The probability of each opinion.** Let $Z_i = \sum_{v \in V} \deg(v) X_i(v)$ be the sum of the degrees of all vertices with opinion $1$ after step $i$. If we pick $a$ and then $b$, only the opinion of $a$ changes, so $Z$ changes by $\deg(a) \big( X_{i-1}(b) - X_{i-1}(a) \big)$. On average over all choices of $a$ and $b$ this is

$$
\begin{align*}
\mathbb{E}[Z_i - Z_{i-1} \mid X_{i-1}] &= \sum_{a \in V} \frac1n \sum_{b \in N(a)} \frac{1}{\deg(a)} \cdot \deg(a) \big( X_{i-1}(b) - X_{i-1}(a) \big) \\
&= \frac1n \sum_{a \in V} \sum_{b \in N(a)} \big( X_{i-1}(b) - X_{i-1}(a) \big) = 0 .
\end{align*}
$$

The last sum is $0$ because every edge $\{a, b\}$ appears twice in it, once as $X_{i-1}(b) - X_{i-1}(a)$ and once as $X_{i-1}(a) - X_{i-1}(b)$. So we have $\mathbb{E}[Z_i] = Z_0$ after every step.

Let $p$ be the probability that everyone ends up with opinion $1$. In this case $Z$ is the sum of all degrees, which is $2|E|$ because of the [[graphs#the-handshaking-lemma|handshaking lemma]], and otherwise $Z$ is $0$ in the end. Because consensus is reached with probability $1$ and $Z_i$ is never larger than $2|E|$, the expected value $\mathbb{E}[Z_i]$ goes to $p \cdot 2|E|$. It is also always equal to $Z_0$, so $p = \frac{Z_0}{2|E|}$.
:::

:::example One against ten
Let's say one person is friends with ten people who don't know each other. This graph has $10$ edges, so the degrees add up to $20$. If only the person in the middle has opinion $1$, then everyone ends up with this opinion with a probability of $\frac{10}{20} = \frac12$, even though it is one against ten. If instead only one of the ten friends has opinion $1$, the probability is just $\frac{1}{20}$.
:::

Consensus is also related to a **Nash equilibrium** from game theory, which is a state where nobody can gain anything by only changing their own decision. The voter model itself is not a game, because opinions are just copied at random. But if we give every vertex one point for each neighbour with the same opinion, then consensus is a Nash equilibrium, because a vertex that changes its opinion alone loses all of its points. However, it is not the only one. If there are two groups with different opinions and every vertex has more neighbours in its own group than in the other one, then nobody gains anything by changing their opinion either. The voter model doesn't stop there, because at some point a vertex copies a neighbour from the other group.
