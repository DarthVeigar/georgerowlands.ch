---
title: NP-completeness
type: concept
created: 2026-07-26
updated: 2026-07-27
tags: [theory]
status: draft
sources: ["src:affa8c9017"]
---

# NP-completeness

$\mathbf{NP}$ was defined by [[computational-complexity|nondeterministic time]], which is a strange thing to hang a theory on: no machine branches. The class earns its importance through a second, entirely deterministic characterization, that of problems whose solutions can be **checked** quickly. NP-completeness then identifies the hardest problems in the class, and shows that thousands of unrelated-looking problems are really one problem in disguise.

## Verifying instead of solving

Let $L \subseteq \Sigma^*$ and $p: \mathbb{N} \to \mathbb{N}$. A deterministic machine $A$ is a **$p$-verifier for $L$**, written $V(A) = L$, if it runs on pairs $(w, x)$ with $w \in \Sigma^*$ and $x \in (\Sigma_{\text{bool}})^*$ and:

1. $\mathrm{Time}_A(w, x) \leq p(|w|)$ for every pair, so the check is fast in the size of the *instance*,
2. for every $w \in L$ there is some $x$ with $|x| \leq p(|w|)$ that $A$ accepts alongside $w$, the **certificate** or **witness** for $w \in L$,
3. for every $y \notin L$, no $z$ whatsoever gets $(y, z)$ accepted.

Condition 3 is what makes a verifier trustworthy: it can never be talked into a false yes. When $p$ is a polynomial, $A$ is a **polynomial-time verifier**, and

$$
\mathbf{VP} := \{ V(A) \mid A \text{ is a polynomial-time verifier} \} .
$$

**Satz 6.8:** $\mathbf{VP} = \mathbf{NP}$.

:::proof Guessing and checking are the same thing
$\mathbf{NP} \subseteq \mathbf{VP}$. Let $M$ be a nondeterministic machine deciding $L$ in time $n^k$. An accepting computation makes at most $n^k$ choices, so write it down: the certificate for $w$ is the string $x$ of choices taken along one accepting branch. The verifier simulates $M$ on $w$ deterministically, at each step taking the choice $x$ dictates, and accepts if that run accepts. It is polynomial, and a valid certificate exists exactly when an accepting branch does.

$\mathbf{VP} \subseteq \mathbf{NP}$. Let $A$ be a $p$-verifier. A nondeterministic machine guesses a string $x$ of length at most $p(|w|)$ symbol by symbol, then runs $A$ on $(w, x)$ and copies its verdict. Guessing takes $p(|w|)$ steps and checking takes $p(|w|)$ more, so the machine is polynomial, and some branch accepts precisely when a certificate exists.
:::

Nondeterminism was never mysterious then: a branch *is* a guessed certificate, and $\mathbf{NP}$ is the class of problems where being right is easy to demonstrate even if being right is hard to become. The open question $\mathbf{P} = \mathbf{NP}$ asks whether finding is as easy as checking.

## Two problems to keep in mind

**Satisfiability.** A boolean formula is in **conjunctive normal form** (CNF) when it is a conjunction of clauses, each a disjunction of literals, as in $(x_1 \vee \neg x_2) \wedge (\neg x_1 \vee x_3 \vee x_4)$. Then

$$
\mathrm{SAT} := \{ \varphi \mid \varphi \text{ encodes a satisfiable CNF formula} \} .
$$

Its certificate is an assignment of truth values to the variables. The verifier checks that the input really is a CNF formula and that the certificate assigns one bit per variable, then substitutes and evaluates, which is linear in the length of the formula. **3SAT** is the same problem restricted to exactly three literals per clause.

**Clique.** A **clique** in an undirected graph is a set of vertices that are pairwise adjacent, and

$$
\mathrm{CLIQUE} := \{ (G, k) \mid G \text{ is an undirected graph containing a clique of size } k \} .
$$

The certificate is the list of $k$ vertices. The verifier checks that they are vertices of $G$, that $k$ does not exceed their number, and that all $\binom{k}{2}$ pairs are edges.

In both cases searching seems to need exponentially many candidates while checking one candidate is trivial. That is the shape of every problem in $\mathbf{NP}$.

## Polynomial reduction

The [[undecidability|many-one reduction]] returns, now with a budget. $L_1$ is **polynomially reducible** to $L_2$, written $L_1 \leq_p L_2$, if a polynomial-time machine $A$ computes for every $x \in \Sigma_1^*$ a word $A(x)$ with

$$
x \in L_1 \iff A(x) \in L_2 .
$$

This is $\leq_{EE}$ with efficiency added, and it says $L_2$ is at least as hard as $L_1$ up to polynomial overhead. Note that a polynomial-time transformation can only write a polynomially longer output, which is what keeps the composition honest.

A language $L$ is:

- **NP-hard** if $L' \leq_p L$ for every $L' \in \mathbf{NP}$,
- **NP-complete** if it is NP-hard **and** $L \in \mathbf{NP}$.

![Two overlapping regions: NP-hard above, NP below with P inside it, and the lens where they meet labelled NP-complete. NP-hardness alone says nothing about membership, so a language can be NP-hard and undecidable.|660](../../../assets/np-completeness/np-hard-and-complete.svg)

Keep the two apart. NP-hardness is a statement about difficulty only, and says nothing about membership: the [[undecidability|halting problem]] is NP-hard while not even being decidable. NP-complete problems are the hardest problems *inside* the class, and they are the interesting ones because they are all equivalent.

**Lemma 6.7.** If $L \in \mathbf{P}$ and $L$ is NP-hard, then $\mathbf{P} = \mathbf{NP}$. Given any $L' \in \mathbf{NP}$, reduce in polynomial time and then decide $L$ in polynomial time. A polynomial of a polynomial is a polynomial, so $L' \in \mathbf{P}$.

So a single polynomial-time algorithm for a single NP-complete problem would collapse the class, and conversely one proof that some NP-complete problem needs superpolynomial time would separate $\mathbf{P}$ from $\mathbf{NP}$. Decades of failure on thousands of such problems is the main empirical reason to believe the two classes differ.

**Lemma 6.8.** If $L_1 \leq_p L_2$ and $L_1$ is NP-hard, then $L_2$ is NP-hard. Reductions compose, so hardness travels forward along them. This is what makes the theory usable: after the first NP-complete problem, no further argument about *all* of $\mathbf{NP}$ is ever needed.

## Cook's theorem and the reduction chain

**Cook's theorem** (**Satz 6.9**): $\mathrm{SAT}$ is NP-complete. Membership is the verifier above. Hardness is proved directly, by encoding an entire nondeterministic computation as a formula: given $L \in \mathbf{NP}$ decided by a machine in time $n^k$, variables describe which symbol sits in each cell at each time step, where the head is, and which state holds, and clauses assert that the start configuration is right, that consecutive rows follow the transition table, and that some row accepts. The formula is satisfiable exactly when an accepting computation exists, and it is polynomial because the tableau is $n^k \times n^k$.

With one complete problem in hand, everything else is a chain of reductions.

$$
\mathrm{SAT} \leq_p 3\mathrm{SAT}, \qquad \mathrm{SAT} \leq_p \mathrm{CLIQUE} \leq_p \mathrm{IS} \leq_p \mathrm{VC} .
$$

:::example Cutting clauses down to three literals
$\mathrm{SAT} \leq_p 3\mathrm{SAT}$ (**Lemma 6.11**) rewrites each clause without changing satisfiability.

Short clauses are padded by repeating a literal, since $(x_1)$ and $(x_1 \vee x_1 \vee x_1)$ are equivalent. Long clauses are cut into a chain using fresh variables $y_i$:

$$
(\ell_1 \vee \ell_2 \vee \ell_3 \vee \ell_4)
\;\longrightarrow\;
(\ell_1 \vee \ell_2 \vee y_1) \wedge (\neg y_1 \vee \ell_3 \vee \ell_4),
$$

and in general a clause of $t > 3$ literals, $(\ell_1 \vee \cdots \vee \ell_t)$, becomes

$$
(\ell_1 \vee \ell_2 \vee y_1) \wedge (\neg y_1 \vee \ell_3 \vee y_2) \wedge \cdots \wedge (\neg y_{t-3} \vee \ell_{t-1} \vee \ell_t) .
$$

The chain works because the $y_i$ can only pass responsibility along. If some $\ell_j$ is true, set every $y_i$ with $i \leq j-2$ true and the rest false, and every clause is satisfied. If all $\ell_j$ are false, the first clause forces $y_1$ true, which forces $y_2$ true, and so on until the last clause has nothing left to satisfy it. So the new formula is satisfiable exactly when the old one is, and it has grown only linearly.
:::

:::example Satisfiability as a clique
$\mathrm{SAT} \leq_p \mathrm{CLIQUE}$ (**Lemma 6.9**) turns a formula $\varphi = C_1 \wedge \cdots \wedge C_m$ into a graph. Put one vertex for each occurrence of a literal, labelled by which clause it came from, and join two vertices when they lie in **different** clauses and are **not** each other's negation. Ask for a clique of size $m$.

A clique of size $m$ must take exactly one vertex per clause, since vertices inside a clause are never joined. Its labels are pairwise non-contradictory, so all of them can be made true at once, which satisfies every clause. Conversely a satisfying assignment picks one true literal per clause, and those vertices are pairwise adjacent by construction. The graph has at most $3m$ vertices for a 3-CNF formula, so it is built in polynomial time.
:::

The last two steps are the same fact viewed three ways. An **independent set** is a set of pairwise non-adjacent vertices, and a **vertex cover** is a set of vertices touching every edge:

$$
\mathrm{IS} := \{ (G, k) \mid G \text{ has an independent set of size } k \},
\qquad
\mathrm{VC} := \{ (G, k) \mid G \text{ has a vertex cover of size } k \} .
$$

![The same vertex set shown three times: a clique of size k in the complement graph, an independent set of size k in the graph, and its complement as a vertex cover of size n minus k|700](../../../assets/np-completeness/clique-independent-set-vertex-cover.png)

For a graph $G = (V, E)$ on $n = |V|$ vertices, with complement $\overline{G}$, and any subset $V' \subseteq V$:

$$
V' \text{ is a clique of size } k \text{ in } \overline{G}
\iff V' \text{ is an independent set of size } k \text{ in } G
\iff V \setminus V' \text{ is a vertex cover of size } n - k \text{ in } G .
$$

The first equivalence is the definition of the complement graph: non-edges of $G$ are edges of $\overline{G}$. The second holds because $V'$ is independent exactly when no edge has both endpoints in $V'$, which is exactly the statement that every edge has an endpoint outside $V'$. Both directions are computed by flipping edges or complementing a vertex set, in quadratic time. All three problems are in $\mathbf{NP}$, each certified by naming the vertex set in question, so all three are NP-complete.

Nothing in that chain mentions Turing machines. That is the point of the theory: after Cook's theorem, hardness is established by pure combinatorics, and the reason a scheduling problem, a packing problem, and a logic problem all resist fast algorithms is that they are the same problem seen through polynomial-time translation.
