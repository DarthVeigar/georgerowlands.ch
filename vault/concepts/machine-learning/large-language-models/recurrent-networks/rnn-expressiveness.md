---
title: RNN expressiveness
type: concept
created: 2026-07-27
updated: 2026-07-27
tags: [theory, architecture]
status: draft
sources: ["src:0d13127bf0", "[[recurrent-neural-networks]]"]
---

# RNN expressiveness

Which distributions over strings can a [[recurrent-neural-networks|recurrent neural network]] represent at all? The question is worth asking precisely because the answer is not one thing. Under realistic assumptions, fixed-point arithmetic and a constant amount of work per symbol, a recurrent network is **exactly a deterministic probabilistic finite-state automaton**, sitting at the bottom of the [[context-free-languages|hierarchy]]. Relax those two assumptions to infinite precision and unbounded computation between symbols, and the same architecture becomes **Turing complete**, sitting at the top. Both results are real theorems about the same update rule, so the interesting content is not the headline but the assumptions that separate them.

This is a **capacity** question and only that: which functions some parameter setting realizes, not which ones training finds or which ones generalize (see [[representational-capacity]]). A capacity result is most useful as a negative one. If a task provably falls outside a model's class, no amount of data will fix it, and a correct-looking output is luck rather than computation.

The standard way to make the question precise is to ask which class of formal languages a model can recognize, which is why the classical machines are worth the trouble. Throughout, the architecture is the **Elman** recurrent network in its language-model form,

$$
\mathbf{h}_t = \phi\big(\mathbf{U}\mathbf{h}_{t-1} + \mathbf{V}\llbracket y_t \rrbracket + \mathbf{b}\big),
\qquad
p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) = \mathrm{softmax}\big(\mathbf{W}_u \mathbf{h}_{t-1}\big)_y ,
$$

with recurrence matrix $\mathbf{U}$, input matrix $\mathbf{V}$ whose columns are the symbol embeddings, bias $\mathbf{b}$, unembedding $\mathbf{W}_u$, and $\llbracket y \rrbracket$ the one-hot encoding of $y$. Only the activation $\phi$ and the arithmetic change from section to section.

## The practical regime: recurrent networks are finite-state

Non-linearities are what make analysis hard, so the standard move is to pick one that is easy to reason about. The **Heaviside function**

$$
H(x) = \begin{cases} 1 & \text{if } x > 0 \\ 0 & \text{otherwise}\end{cases}
$$

maps every real to a bit, and a **Heaviside Elman network** (HRNN) is the Elman cell with $\phi = H$. Its hidden state then lives in $\mathbb{B}^D$ with $\mathbb{B} = \{0,1\}$, so there are $2^D$ possible states rather than a continuum.

:::warning Heaviside is an analysis device, not a trainable one
Only the *activations* are restricted to $\{0,1\}$. The **parameters** $\mathbf{U}, \mathbf{V}, \mathbf{b}, \mathbf{W}_u$ stay real-valued, and they have to: a network whose weights were also bits could only express unweighted languages, with no room for probabilities. The output matrix is even allowed the extended values $\pm\infty$, which is how a symbol is given probability exactly zero.

What this restriction costs is trainability. $H$ has derivative zero wherever it is defined and no derivative at the jump, so [[gradient-descent|gradient-based learning]] has nothing to work with and no HRNN is ever produced by training. It is a proof device that makes the state space finite and legible. The results still bear on real networks, because *any* activation with a finite image, which includes every floating-point implementation, gives the same argument.
:::

The central result is an equivalence in both directions.

$$
\textbf{Heaviside Elman networks and deterministic probabilistic finite-state automata are equally expressive.}
$$

Only [[finite-automata#probabilistic-automata|probabilistic]] automata appear in the statement, which costs nothing: a normalizable weighted automaton can always be locally normalized into a probabilistic one by weight pushing, so restricting to PFSAs loses no distributions.

### Every Heaviside network is an automaton

One direction is almost a definition once the hidden state is recognized as a state. Given an HRNN with conditionals $p_{\mathrm{SM}}$, let $s: \mathbb{B}^D \to \mathbb{Z}_{2^D}$ be any bijection, which just gives the $2^D$ binary hidden states the names $0, 1, \dots, 2^D - 1$. Build the automaton on the state set $Q = \mathbb{B}^D$ by reading the pieces off the network:

- **transitions**: for every state $\mathbf{h}$ and symbol $y$, one transition $s(\mathbf{h}) \xrightarrow{y / w} s(\mathbf{h}')$ where $\mathbf{h}' = \phi(\mathbf{U}\mathbf{h} + \mathbf{V}\llbracket y \rrbracket + \mathbf{b})$ is what the update rule produces, carrying the weight $w = p_{\mathrm{SM}}(y \mid \mathbf{h})$,
- **initial weights**: $\lambda(s(\mathbf{h})) = \mathbb{1}\{\mathbf{h} = \mathbf{h}_0\}$, so the start state is the network's initial state and nothing else can begin a run,
- **final weights**: $\rho(s(\mathbf{h})) = p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{h})$, the stop probability, which is exactly what a final weight means.

The automaton is **deterministic**, since the update rule returns one state, and **complete**, since it returns one for every symbol. So each string $\mathbf{y}$ labels exactly one path from the start state, and the stringsum, in general a sum over all paths yielding $\mathbf{y}$, has a single term:

$$
\mathcal{A}(\mathbf{y}) = \lambda(s(\mathbf{h}_0)) \left[\prod_{t=1}^{T} w_t \right] \rho(s(\mathbf{h}_T))
= \prod_{t=1}^{T} p_{\mathrm{SM}}(y_t \mid \mathbf{h}_{t-1}) \cdot p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{h}_T)
= p_{\mathrm{LN}}(\mathbf{y}) .
$$

The other paths do not need to be argued away one by one: any path starting elsewhere is multiplied by $\lambda = 0$. The automaton's weight for every string is the network's probability for it.

:::example An RNN read as an automaton
Take $\Sigma = \{a, b\}$, $D = 2$, identity recurrence and input matrices, and

$$
\mathbf{h}_t = H\big(\mathbf{h}_{t-1} + \llbracket y_t \rrbracket\big),
\qquad
\mathbf{W}_u = \begin{pmatrix} 1 & 0 \\ 0 & 1 \\ 1 & -\infty \end{pmatrix},
\qquad
\mathbf{h}_0 = \begin{pmatrix} 0 \\ 0\end{pmatrix},
$$

with the rows of $\mathbf{W}_u$ ordered $a$, $b$, $\mathrm{EOS}$. Only four hidden states exist, written $q_{ij}$ for $\mathbf{h} = (i, j)^\top$.

**Transitions.** Adding a one-hot and thresholding just sets a coordinate: reading $a$ sets the first coordinate to $1$, reading $b$ sets the second, and neither can ever be cleared. So $q_{00}$ goes to $q_{10}$ on $a$ and $q_{01}$ on $b$, both $q_{01}$ and $q_{10}$ go to $q_{11}$ on the symbol they are missing, and $q_{11}$ loops on everything.

**Probabilities.** Each state's distribution is one softmax of the column $\mathbf{W}_u\mathbf{h}$. At $q_{10}$, where $\mathbf{h} = (1,0)^\top$,

$$
\mathbf{W}_u \mathbf{h} = \begin{pmatrix} 1 \\ 0 \\ 1\end{pmatrix}
\ \longrightarrow \
\mathrm{softmax} = \left(\frac{e}{2e+1},\ \frac{1}{2e+1},\ \frac{e}{2e+1}\right) \approx (0.422,\ 0.155,\ 0.422),
$$

so from $q_{10}$ the network emits $a$ or stops with probability $\approx 0.42$ each and emits $b$ with probability $\approx 0.16$. At $q_{01}$ the logits are $(0, 1, -\infty)$, giving $\left(\tfrac{1}{1+e}, \tfrac{e}{1+e}, 0\right)$, and at $q_{11}$ they are $(1,1,-\infty)$, giving $(\tfrac12, \tfrac12, 0)$. The $-\infty$ entry is what removes $\mathrm{EOS}$ from those two states: it fires whenever the second coordinate is on, which is exactly when a $b$ has been read. At the start state $q_{00}$ the hidden state is $\mathbf{0}$, so every logit is $0$ and the distribution is uniform, $(\tfrac13, \tfrac13, \tfrac13)$, giving the empty string probability $\tfrac13$. (The source's drawing of this automaton omits that stop probability and splits $q_{00}$ evenly between $a$ and $b$, which these parameters do not produce.)

![A four-state weighted automaton corresponding to the two-dimensional Heaviside network. State q00 is initial and emits a to q10, b to q01, and stops, each with probability one third. State q01 loops on b and emits a to q11, with no stop probability. State q10 loops on a, emits b to q11, and has stop probability e over 2e plus 1. State q11 loops on both symbols with probability one half and never stops|600](../../../../assets/rnn-expressiveness/rnn-as-automaton.svg)

Two things are visible in the picture that the equations hide. The automaton has $2^D$ states for a hidden state of width $D$, so the network is an exponentially compact encoding of it. And only $q_{00}$ and $q_{10}$ carry a stop probability, so any string containing a single $b$ lands in $q_{01}$ or $q_{11}$ and can never terminate. Writing $r = \tfrac{e}{2e+1}$ for the shared $a$-loop and stop weight at $q_{10}$, the whole finite support is $\{\epsilon\} \cup \{a^n\}$ and its mass is a geometric series,

$$
p_{\mathrm{LN}}(\epsilon) + \sum_{n \ge 1} p_{\mathrm{LN}}(a^n)
= \tfrac13 + \sum_{n\ge 1} \tfrac13 r^{n}
= \tfrac13\left(1 + \frac{r}{1-r}\right)
= \frac{2e+1}{3(e+1)} \approx 0.577 .
$$

So this network is a textbook non-[[language-modeling#tightness|tight]] model, and the automaton view makes the leak concrete: it is the mass that walks into a region with no exit.
:::

### Every automaton is a Heaviside network

The converse is a construction due to Minsky, extended from unweighted automata to weighted ones. Given a **deterministic** PFSA $\mathcal{A} = (\Sigma, Q, \delta, \lambda, \rho)$, build an HRNN with

$$
D = |Q|\,|\Sigma| ,
$$

whose hidden state is the one-hot encoding of a **state-symbol pair**,

$$
\mathbf{h}_t = \llbracket (q_t, y_t) \rrbracket \in \mathbb{B}^{|Q||\Sigma|},
$$

recording both the state the automaton is in and the symbol it arrived on. Fix orderings $n: Q \times \Sigma \to \mathbb{Z}_{|Q||\Sigma|}$ and $m: \Sigma \to \mathbb{Z}_{|\Sigma|}$ to index coordinates.

Why carry the incoming symbol as well as the state? Because the update has to happen in one matrix step, and one step can only work with what the vector holds. The idea is to compute two sets from the current hidden state and the new symbol, then intersect them:

- from $\mathbf{h}_t$, the **out-neighbourhood** of $q_t$, that is every pair $(q', y')$ with $q_t \xrightarrow{y'} q'$, computed by $\mathbf{U}$,
- from $\llbracket y_{t+1} \rrbracket$, every pair reachable **by that symbol from any state**, computed by $\mathbf{V}$,
- their **conjunction**, which by determinism is the single pair $(q_{t+1}, y_{t+1})$.

![The Minsky construction on a fragment of an automaton. From the hidden state encoding the pair q and a, the recurrence matrix marks every state in the out-neighbourhood of q, and the input matrix marks every state reachable by the symbol read. The Heaviside threshold with bias minus one keeps only the coordinate active in both, which by determinism is the single next state-symbol pair. Projecting the output matrix on that pair gives the next-symbol distribution|700](../../../../assets/rnn-expressiveness/minsky-construction.svg)

The three parameter blocks encode exactly that:

$$
U_{n(q',y'),\, n(q,y)} = \mathbb{1}\big\{ q \xrightarrow{y'} q' \in \delta \big\},
\qquad
V_{n(q',y'),\, m(y')} = \mathbb{1}\big\{ \circ \xrightarrow{y'} q' \in \delta \big\},
\qquad
\mathbf{b} = -\mathbf{1} .
$$

The column of $\mathbf{U}$ indexed by $(q,y)$ does not depend on $y$ at all, so each column is repeated $|\Sigma|$ times. That is why the symbol half of the state is disposable once it has been used, and why the initial hidden state may be $\llbracket (q_\iota, a) \rrbracket$ for *any* symbol $a$ rather than needing a $\mathrm{BOS}$ token: the symbol component only ever helps pick the current transition's target, never a later one.

The conjunction itself is a one-line fact about thresholding a sum of bits.

:::note Conjunction with one neuron
Let $\mathbf{v} \in \mathbb{B}^D$ select $m$ coordinates $i_1, \dots, i_m$, so $v_i = \mathbb{1}\{i \in \{i_1,\dots,i_m\}\}$. Then for $\mathbf{x} \in \mathbb{B}^D$,

$$
H\big(\mathbf{v}^\top \mathbf{x} - (m-1)\big) = x_{i_1} \wedge \cdots \wedge x_{i_m}.
$$

The inner product counts how many of the selected coordinates are on. Subtracting $m-1$ leaves a positive number only when the count reaches $m$, so the threshold fires exactly on the conjunction. With $m = 2$ and bias $-1$, which is the case used above, $H(\mathbf{v}^\top\mathbf{x} - 1)$ is the AND of two bits.
:::

Finally the probabilities. Since $\mathbf{h}_t$ is one-hot, $\mathbf{W}_u \mathbf{h}_t$ simply *selects a column*, so each column is filled with the log-weights of the corresponding state's outgoing arcs,

$$
(\mathbf{W}_u)_{\,\overline{m}(y'),\, n(q,y)} =
\begin{cases}
\log w \ \ \text{for the transition } q \xrightarrow{y'/w} \circ & \text{if } y' \in \Sigma \\
\log \rho(q) & \text{if } y' = \mathrm{EOS}
\end{cases}
$$

with $\log 0 \coloneqq -\infty$ and $\overline{m}$ ordering $\Sigma \cup \{\mathrm{EOS}\}$. Because the automaton is probabilistic, that column already sums to one, so exponentiating and renormalizing returns it unchanged: $\mathrm{softmax}(\mathbf{W}_u\mathbf{h}_t)$ *is* the automaton's local distribution. (With a sparsemax projection the weights can be stored directly, with no logarithm and no infinities.)

:::example Minsky's construction, end to end
Take the three-state automaton with $\lambda(q_0) = 1$, $\rho(q_2) = 0.5$, and transitions

$$
q_0 \xrightarrow{a/0.1} q_1, \quad
q_0 \xrightarrow{b/0.9} q_2, \quad
q_1 \xrightarrow{a/0.5} q_0, \quad
q_1 \xrightarrow{b/0.5} q_2, \quad
q_2 \xrightarrow{b/0.5} q_2 .
$$

Every state's outgoing weights plus its final weight sum to one, so this is a PFSA. With $|Q| = 3$ and $|\Sigma| = 2$ the hidden state has $D = 6$ dimensions, ordered

$$
(q_0,a),\ (q_0,b),\ (q_1,a),\ (q_1,b),\ (q_2,a),\ (q_2,b).
$$

**The recurrence matrix.** Column $(q,\cdot)$ marks $q$'s out-neighbourhood. From $q_0$ the machine reaches $q_1$ by $a$ (row 3) and $q_2$ by $b$ (row 6). From $q_1$ it reaches $q_0$ by $a$ (row 1) and $q_2$ by $b$ (row 6). From $q_2$ it reaches $q_2$ by $b$ (row 6). Each column is duplicated across the two symbols:

$$
\mathbf{U} = \begin{pmatrix}
0&0&1&1&0&0\\
0&0&0&0&0&0\\
1&1&0&0&0&0\\
0&0&0&0&0&0\\
0&0&0&0&0&0\\
1&1&1&1&1&1
\end{pmatrix},
\qquad
\mathbf{V} = \begin{pmatrix}
1&0\\ 0&0\\ 1&0\\ 0&0\\ 0&0\\ 0&1
\end{pmatrix}.
$$

$\mathbf{V}$'s column for $a$ marks the pairs reachable by an $a$ from anywhere, $(q_0,a)$ and $(q_1,a)$, and its column for $b$ marks $(q_2,b)$, the only pair reachable by a $b$.

**The output matrix** holds each state's log-weights, with $-\infty$ where an arc is missing:

$$
\mathbf{W}_u = \begin{pmatrix}
\log 0.1 & \log 0.1 & \log 0.5 & \log 0.5 & -\infty & -\infty \\
\log 0.9 & \log 0.9 & \log 0.5 & \log 0.5 & \log 0.5 & \log 0.5 \\
-\infty & -\infty & -\infty & -\infty & \log 0.5 & \log 0.5
\end{pmatrix},
$$

last row $\mathrm{EOS}$. Note $q_2$'s columns: no $a$-transition, so $-\infty$, and a genuine stop probability $0.5$.

**One update.** Start in $\mathbf{h}_0 = \llbracket (q_0, a)\rrbracket = \mathbf{e}_1$ and read $b$, which should follow $q_0 \xrightarrow{b/0.9} q_2$:

$$
\mathbf{U}\mathbf{h}_0 =
\begin{pmatrix}0\\0\\1\\0\\0\\1\end{pmatrix}\!,
\quad
\mathbf{V}\llbracket b \rrbracket =
\begin{pmatrix}0\\0\\0\\0\\0\\1\end{pmatrix}\!,
\quad
H\!\left(
\begin{pmatrix}0\\0\\1\\0\\0\\1\end{pmatrix}
+\begin{pmatrix}0\\0\\0\\0\\0\\1\end{pmatrix}
-\begin{pmatrix}1\\1\\1\\1\\1\\1\end{pmatrix}
\right)
= H\!\begin{pmatrix}-1\\-1\\0\\-1\\-1\\1\end{pmatrix}
= \begin{pmatrix}0\\0\\0\\0\\0\\1\end{pmatrix}.
$$

The result is $\llbracket (q_2, b)\rrbracket$, the correct configuration. The interesting coordinate is the third: $(q_1,a)$ *is* in $q_0$'s out-neighbourhood, so $\mathbf{U}\mathbf{h}_0$ marks it, but it is not reachable by the symbol just read, so $\mathbf{V}\llbracket b\rrbracket$ does not, and the sum lands on exactly $0$. Since $H$ is strict, $H(0) = 0$ kills it. That single coordinate is the conjunction doing its work.

**The string probability.** For $\mathbf{y} = b$,

$$
p_{\mathrm{LN}}(b) = \underbrace{\mathrm{softmax}(\mathbf{W}_u\mathbf{h}_0)_b}_{\mathrm{softmax}(\log 0.1,\, \log 0.9,\, -\infty)_b \,=\, 0.9}
\cdot
\underbrace{\mathrm{softmax}(\mathbf{W}_u\mathbf{h}_1)_{\mathrm{EOS}}}_{\mathrm{softmax}(-\infty,\, \log 0.5,\, \log 0.5)_{\mathrm{EOS}} \,=\, 0.5}
= 0.45 ,
$$

which is exactly $\mathcal{A}(b) = \lambda(q_0)\cdot 0.9 \cdot \rho(q_2) = 0.45$. The softmax denominators are $1$ in both cases because the columns were already normalized.
:::

### What the equivalence buys, and what it costs

The two directions together pin the practical regime down exactly, and the word *deterministic* in the statement is not decoration.

:::warning A Heaviside network cannot express every finite-state distribution
An HRNN is equivalent to a **deterministic** PFSA, so it is strictly weaker than a general one. A four-state witness suffices: from $q_0$, an $a$ leads with probability $0.5$ to each of two states, one looping on $b$ with $0.9$ and exiting on $c$ with $0.1$, the other with those numbers swapped. It assigns

$$
\mathcal{A}(a\,b^n c) = 0.5 \cdot 0.9^n \cdot 0.1 + 0.5 \cdot 0.1^n \cdot 0.9 ,
$$

a *sum of two geometrics*, which for arbitrary $n$ is not expressible as the single product along one path that a deterministic machine would have to produce. No amount of hidden width fixes this, because the obstruction is the shape of the function, not its size.

Even when a PFSA can be determinized, the determinized machine may need exponentially many more states. Non-determinism is therefore a genuine compression of finite-state models, and it is compression an HRNN cannot use: it has to be undone before the network can encode it.
:::

The same argument applies far beyond Heaviside activations. Any RNN whose activation has a **finite image** is finite-state, which includes every network actually run on a computer, since floating-point numbers are a finite set. In that sense every deployed RNN language model is a probabilistic finite-state automaton. Three caveats keep the statement from being deflationary:

- the implied automaton has up to $2^D$ states, astronomically large for the usual $D$ of hundreds or thousands, so the network is a *compressed* representation of it,
- its transition structure is fixed entirely by the update rule, so it is **learned** rather than tabulated, and
- the parameters are **shared** across the whole implicit transition graph, instead of one free parameter per transition as in a [[finite-automata#weighted-automata|parametrized WFSA]] or an [[n-gram-models|n-gram]] table.

So the useful question about a real RNN is not whether it is finite-state, but *which* enormous automaton it represents and whether that one is learnable from data.

## What the variants add

Vanilla Elman networks are the object of the theory above because they are the easiest to reason about, while [[long-short-term-memory|LSTMs and GRUs]] are what get used. The two are not interchangeable formally.

Under bounded time and precision, LSTMs learn languages that require **counting**, such as $\{a^n b^n\}$ and $\{a^n b^n c^n\}$, while GRUs struggle with the same tasks. Inspecting a trained LSTM shows why: one or more dimensions of its cell state $\mathbf{C}_t$ behave as literal counters, incrementing on $a$ and decrementing on $b$. The additive cell-state path is what makes this natural, since a counter needs a coordinate that persists and accumulates rather than being squashed each step.

![Activation of the LSTM memory cell and the GRU hidden state against input position, for networks trained on a to the n b to the n and a to the n b to the n c to the n. The LSTM traces rise and fall linearly, showing dimensions used as counters, while the GRU traces saturate without any counting structure|660](../../../../assets/rnn-expressiveness/weiss-counting.png)

That invites comparing LSTMs with **counter machines**, finite automata with an unbounded counter they can increment and decrement. Counter machines cut *across* the [[context-free-languages|hierarchy]] rather than sitting inside a level. They recognize the context-free $\{a^n b^n\}$ and also the context-sensitive $\{a^n b^n c^n\}$, yet fail on the context-free Dyck languages, because balanced brackets of several types require remembering the *order* in which brackets opened and a counter records only how many.

A complementary analysis asks whether an architecture is **rationally recurrent**, meaning its state update can be expressed by finite-state computation. Under saturation, where parameter norms are taken to infinity and every squashing function pins to its extremes, Elman networks and GRUs are rationally recurrent and therefore at most regular, while LSTMs are not. Both lines of work agree on the ranking: the gating in an LSTM buys expressive power, not only better gradients.

## The idealized regime: Turing completeness

Now drop the two assumptions that made the practical regime finite-state. Allow **infinite precision**, so a hidden coordinate is an exact rational rather than a float, and drop **real time**, so the network may take unboundedly many update steps between consuming symbols. With both relaxed, the same Elman cell becomes Turing complete. The activation used is the **saturated sigmoid**

$$
\sigma(x) = \begin{cases} 0 & \text{if } x \le 0 \\ x & \text{if } 0 < x \le 1 \\ 1 & \text{if } x > 1 \end{cases}
$$

which clips into $[0,1]$ and is the identity in between, so it can both hold an exact fractional value and snap a control signal to a clean $0$ or $1$.

The route runs through machines rather than tapes: a [[context-free-languages|two-stack pushdown automaton]] is Turing complete, so it suffices to simulate stacks. The single-stack case carries all the ideas.

The automaton being simulated is assumed to be in a restricted form: a transition inspects only the **topmost** stack symbol and pushes at most one symbol, and the run starts and ends with an **empty** stack. Nothing is lost by this. A transition that pops or pushes a block of $k$ symbols can be replaced by $k$ single-symbol steps through fresh intermediate states connected by non-scanning transitions, and a machine that wants to finish with junk on the stack can be given a cleanup loop that pops it. So the restricted machines recognize the same languages, and the restriction is what makes the update rule below implementable by a fixed affine map.

### A stack is a number

The whole trick is that an unbounded stack fits in **one** hidden coordinate, if that coordinate holds an exact rational. Read a stack $\boldsymbol{\gamma} \in \Gamma^*$ as the digits of a fraction, top of stack first:

$$
\mathrm{rep}(\gamma_1 \cdots \gamma_N) = \sum_{n=1}^{N} \mathrm{digit}(\gamma_n)\, 10^{-(N - n + 1)},
\qquad
\mathrm{digit}(\gamma) = \begin{cases} 1 & \text{if } \gamma = 0 \\ 3 & \text{if } \gamma = 1 \end{cases}
$$

for the binary stack alphabet $\Gamma = \{0,1\}$. The orientation flips: the *last* symbol of $\boldsymbol{\gamma}$ is the top of the stack and becomes the *first* digit after the point.

![The stack 00110111 drawn as a row of cells with its bottom at the left and its top at the right, above the decimal number 0.33313311. Each stack symbol maps to a digit, zero to one and one to three, and crossing arrows show that the top of the stack becomes the first digit after the point. Push is given as dividing by ten and adding the new digit over ten, pop as multiplying by ten and subtracting the old digit|660](../../../../assets/rnn-expressiveness/stack-as-fraction.svg)

Both stack operations are then arithmetic, which is what makes them implementable by an affine map:

$$
\text{push } \gamma: \quad x \mapsto \tfrac{1}{10}x + \tfrac{\mathrm{digit}(\gamma)}{10},
\qquad\qquad
\text{pop } \gamma: \quad x \mapsto 10\,x - \mathrm{digit}(\gamma).
$$

:::example Encoding, pushing, and popping
The stack $\boldsymbol{\gamma} = 00110111$ has $1$ on top (its right end). Reading it from the top down gives the symbols $1,1,1,0,1,1,0,0$, hence digits $3,3,3,1,3,3,1,1$ and

$$
\mathrm{rep}(00110111) = 0.33313311 .
$$

Starting from the empty stack $x = 0$ and pushing a $0$: $\tfrac{1}{10}\cdot 0 + \tfrac{1}{10} = 0.1$, the encoding of the one-element stack $0$. Popping it again: $10 \cdot 0.1 - 1 = 0$, the empty stack. Pushing a $1$ onto $0.1$ instead gives $\tfrac{1}{10}(0.1) + \tfrac{3}{10} = 0.31$, whose leading digit $3$ says the new top is a $1$ and whose second digit $1$ still holds the $0$ underneath.
:::

The digits $1$ and $3$ look arbitrary and are not. The network must **read** the top of the stack with the only tool it has, an affine map through a saturating non-linearity, and that means thresholding $10x$. Digits $0$ and $1$ would put the two cases adjacent, with no gap for a threshold that also has to exclude the empty stack. Digits $1$ and $3$ leave a clear separation, and three neurons then classify the top of the stack exactly:

$$
\begin{aligned}
h_{\text{top}=\epsilon} &= \sigma(-10x + 1), \\
h_{\text{top}=0} &= \sigma(-10x + 3), \\
h_{\text{top}=1} &= \sigma(10x - 2).
\end{aligned}
$$

Checking the three cases, with $x$ the stack coordinate:

- **empty**, $x = 0$: the flags are $\sigma(1) = 1$, $\sigma(3) = 1$, $\sigma(-2) = 0$. Both the "empty" and the "top is $0$" flags fire, an overlap a later component cancels with a negative weight from the empty flag.
- **top is $0$**, $x = 0.1\ldots$, so $10x \in [1,2)$: $\sigma(-10x+1) = 0$, $\sigma(-10x+3) = 1$ since $-10x + 3 > 1$, and $\sigma(10x - 2) = 0$ since $10x - 2 \le 0$.
- **top is $1$**, $x = 0.3\ldots$, so $10x \in [3,4)$: $\sigma(-10x+1) = 0$, $\sigma(-10x+3) = 0$, and $\sigma(10x-2) = 1$ since $10x - 2 \ge 1$.

The saturation is doing real work here. A value such as $10x - 2 = 1.7$ is clipped to exactly $1$, so a flag never leaks a fractional value into the logic built on top of it.

### The rest of the machine

Around that one stack coordinate the hidden state carries the bookkeeping. For a PDA over $\Sigma = \{a,b\}$ and $\Gamma = \{0,1\}$ it has $3 + 3 + 9 + 5 + 1 = 21$ dimensions in five components:

- the **data** component: the stack value plus two buffer cells, forming a queue that shifts each sub-step,
- the **top of stack** component: the three flags above,
- the **configuration** component: nine cells, one per (top of stack, input symbol) pair over $\{\epsilon, 0, 1\} \times \{a, b, \mathrm{EOS}\}$, each the conjunction of a stack flag and the current symbol,
- the **computation** component: five cells that carry out *all* candidate actions at once, push $0$, push $1$, pop $0$, pop $1$, and no-op,
- the **acceptance** component: one cell, on exactly when the input symbol is $\mathrm{EOS}$ and the stack is empty.

One input symbol is processed by applying the Elman update **four times**, each pass computing one stage: detect the top of the stack, combine it with the input symbol into a configuration, execute every candidate stack operation while zeroing out the ones the automaton's transition relation does not license, and copy the single surviving result back into the stack cell. Computing all five actions and discarding four is what lets a *fixed* affine map implement a *conditional* update: the condition is applied by erasure, not by branching.

:::example Tracing $ab$ on a one-state pushdown automaton
Let $\mathcal{P}$ be the single-state PDA that, on reading $a$, pushes $0$ onto an empty stack, and, on reading $b$ with a $0$ on top, pops it. Both stack and input start empty, and the run accepts if the stack is empty when $\mathrm{EOS}$ arrives.

The network's stack coordinate follows the arithmetic exactly:

$$
0 \ \xrightarrow{\ \text{read } a,\ \text{push } 0\ } \ \tfrac{1}{10}\cdot 0 + \tfrac{1}{10} = 0.1
\ \xrightarrow{\ \text{read } b,\ \text{pop } 0\ } \ 10 \cdot 0.1 - 1 = 0 .
$$

After the first symbol the stack cell holds $0.1$, which the flag neurons read as "top is $0$": $\sigma(-1 + 3) = 1$ and $\sigma(1 - 2) = 0$. After the second it holds $0$ again, so the "empty" flag fires, and with the next input symbol being $\mathrm{EOS}$ the acceptance cell turns on. Both stack updates are affine maps of one coordinate, selected by which configuration cell was active.
:::

Three small facts are used repeatedly in wiring this up, and each is one matrix row.

- **Copy a coordinate.** Setting row $i$ of $\mathbf{M}$ to the basis vector $\mathbf{e}_i$ makes $(\mathbf{M}\mathbf{x})_i = x_i$, so a matrix whose rows are basis vectors is a permutation or duplication of coordinates. Setting a row to $\mathbf{0}$ erases that coordinate. This is how the data queue shifts.
- **Detect a conjunction.** Row $j$ set to $1$ on coordinates $i_1,\dots,i_m$ with bias $-(m-1)$ gives $\sigma(\mathbf{M}\mathbf{x}+\mathbf{b})_j = 1$ exactly when all $m$ are on, the saturated-sigmoid version of the Heaviside AND above.
- **Turn a coordinate off.** Row $j$ set to $-1$ on those coordinates with bias $+1$ gives $0$ as soon as *any* of them is on. This is the erasure that discards the four wrong candidate actions.

Extending to **two stacks** changes nothing structural. Every component is duplicated or widened: two data queues, flags for pairs of stack tops, configuration cells over both tops and the input symbol, and both stacks' actions computed side by side. Since a two-stack pushdown automaton simulates a Turing machine, and since restricting to a binary input alphabet is harmless (encode any finite alphabet in bits), the conclusion follows.

$$
\textbf{Elman networks with the saturated sigmoid, infinite precision, and unbounded time are Turing complete.}
$$

Notice exactly which relaxation each half of the hypothesis pays for. **Infinite precision** is what lets one coordinate hold an unbounded stack, since $\mathrm{rep}(\boldsymbol{\gamma})$ needs as many digits as the stack is deep. **Unbounded time** is what lets the network run a simulated machine to completion between output symbols. The four sub-steps per symbol are a constant and would be harmless on their own, but a Turing machine may compute for arbitrarily long before the next symbol is due.

## Turing completeness has a price

Being as powerful as a Turing machine means inheriting everything that is [[undecidability|undecidable]] about Turing machines. Each of the following is proved by the same move: encode an arbitrary machine $\mathcal{M}$ and input $\mathbf{y}$ in a rationally weighted RNN so that the property in question flips exactly when $\mathcal{M}$ halts, which would decide the halting problem.

- **Tightness is undecidable.** Build an RNN that simulates $\mathcal{M}$ on $\mathbf{y}$ and stops generating if and only if $\mathcal{M}$ halts, while otherwise producing a distribution that is tight over finite strings. It is tight exactly when $\mathcal{M}$ halts. (No contradiction with the sufficient condition on the [[recurrent-neural-networks#tightness-of-a-recurrent-language-model|softmax RNN]]: that condition is sufficient, checkable, and does not decide the general case.)
- **Equivalence is undecidable.** Build an RNN that agrees with a second one until $\mathcal{M}$ halts and diverges from it afterwards. The two are equivalent exactly when $\mathcal{M}$ never halts.
- **Minimization is undecidable.** Ask whether some RNN with at most $D$ hidden units defines the same weighted language. Taking $D = 0$ forces constant output probabilities, which happens exactly when the simulated machine runs forever.
- **The highest-probability string is uncomputable.** With a one-symbol alphabet, an RNN can be built whose most probable output is an infinite string unless $\mathcal{M}$ halts, in which case a string of length $3T - 5$ takes over. So $\arg\max_{\mathbf{y}} p_{\mathrm{LN}}(\mathbf{y})$ is not computable in general, which is worth remembering next to [[beam-search|search-based decoding]]: exact mode-finding is not merely expensive, it is impossible in general.

The pattern is worth stating plainly, because it recurs for every Turing-complete model family. Expressive power and analyzability trade off. The properties one most wants to verify about a trained model, that it halts, that it matches a reference, that it can be compressed, are exactly the ones a sufficiently powerful model class puts out of reach.

## Reading the two regimes together

The two headline results are not in tension, and the honest summary keeps their assumptions attached.

| Regime | Assumptions | Expressive class |
| --- | --- | --- |
| Practical | finite precision, constant work per symbol | deterministic probabilistic finite-state automata |
| Idealized | infinite precision, unbounded work per symbol | recursively enumerable, Turing complete |

Both are proofs about capacity and neither describes training. The Turing-complete construction hides an unbounded stack in the digits of one coordinate, which is exactly the kind of encoding that finite precision destroys and gradient descent has no reason to discover. The finite-state result, meanwhile, is not deflationary either, since $2^D$ states is a vast space and the parameter sharing that comes with it is what makes learning feasible at all. What the pair of theorems really delimits is where to look for a model's real limits: not in the idealized capacity, but in the arithmetic it is run with and the amount of computation it is allowed per symbol.
