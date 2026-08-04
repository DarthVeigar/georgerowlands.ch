---
title: Undecidability
type: concept
created: 2026-07-26
updated: 2026-07-26
tags: [theory, math]
status: draft
sources: ["src:affa8c9017"]
---

# Undecidability

There are more languages than there are programs. That one sentence already guarantees that some problem cannot be solved by any algorithm, and it is provable by counting: the set of [[turing-machine|Turing machines]] can be listed one after another, while the set of languages cannot.

Counting alone names no culprit, so the argument is run twice. First **diagonalization** produces one explicit language that no machine recognizes. Then **reduction** transports that single hardness result to everything else, and by the end the halting problem, emptiness, equivalence, and in fact every non-trivial question about program behaviour have all fallen to it. Throughout, $\mathcal{L}_R$ is the class of decidable (recursive) languages and $\mathcal{L}_{RE}$ the class of recognizable (recursively enumerable) ones, as defined in [[turing-machine]].

## Comparing sizes without counting

For finite sets we compare sizes by counting. For infinite ones we compare by matching elements, which needs no numbers at all. For sets $A$ and $B$:

- $|A| \leq |B|$ if there is an **injective** function $f: A \to B$ (distinct elements of $A$ get distinct partners in $B$, so $B$ has at least as much room),
- $|A| = |B|$ if $|A| \leq |B|$ and $|B| \leq |A|$, equivalently if a bijection between them exists,
- $|A| < |B|$ if $|A| \leq |B|$ but no injection $B \to A$ exists.

A set $A$ is **countable** if it is finite or $|A| = |\mathbb{N}|$, and **uncountable** if $|A| > |\mathbb{N}|$. Countable is exactly the property "its elements can be written in one infinite list $a_1, a_2, a_3, \ldots$ that eventually reaches every element", because such a list *is* a surjection from $\mathbb{N}$.

The surprise is how much fits into a list. Proper subsets can be the same size as the whole: the even numbers $\mathbb{N}_2$ satisfy $|\mathbb{N}_2| = |\mathbb{N}|$ via $f(n) = 2n$, and the integers are countable by interleaving the signs,

$$
f(n) =
\begin{cases}
n/2, & n \text{ even},\\
-(n+1)/2, & n \text{ odd}.
\end{cases}
$$

### The first diagonal: listing pairs

The rationals look denser than the integers, since between any two of them lies another. They are still countable. Write $\mathbb{Q}^+$ as the pairs $(a, b)$ standing for $a/b$ and lay them out in an infinite grid. Sweeping row by row fails, because the first row never ends. Sweeping along the **diagonals**, the sets of pairs with a fixed sum $a + b$, works, because each diagonal holds only finitely many pairs.

![A six-by-six grid of fractions a/b, with each cell carrying the position it receives when the grid is enumerated diagonal by diagonal. Each diagonal holds only finitely many pairs, so every fraction is reached after finitely many steps, and dropping the grey repeats turns the surjection into a bijection.|660](../../../assets/undecidability/rational-enumeration.svg)

The pair $(a, b)$ sits on the diagonal numbered $a + b - 1$, after the $\tfrac{(a+b-2)(a+b-1)}{2}$ pairs on the earlier diagonals and $b$ places into its own, so the enumeration is given in closed form by the pairing function

$$
f(a, b) = \frac{(a + b - 1)(a + b - 2)}{2} + b .
$$

This counts every *pair*, so it hits each rational value more than once ($1/1$, $2/2$, $3/3$, and so on), and dropping the repetitions turns the surjection into a bijection. The same construction shows $(\mathbb{N} \setminus \{0\}) \times (\mathbb{N} \setminus \{0\})$ is countable, and shifting everything by one place to make room for $0$ and the negatives extends it to all of $\mathbb{Q}$.

Two facts about machines follow from the same "list them in order" idea. The set $\Sigma^*$ is [[formal-languages|countable]] under the canonical order, and since the encodings $\mathrm{KodTM} \subseteq (\Sigma_{\text{bool}})^*$ are a subset of a countable set, **$\mathrm{KodTM}$ is countable**: there is a first Turing machine, a second, a third, and so on.

### The second diagonal: what cannot be listed

Cantor's diagonal argument turns a supposed list into a contradiction, by building an element that differs from the $n$-th entry in the $n$-th position. Run on infinite binary strings it shows that the [[formal-languages|infinite words]] $\Sigma^\infty$ are uncountable, and read as binary expansions the same strings show the interval $(0,1)$, and hence $\mathbb{R}$, is uncountable.

What matters here is the consequence for languages. A language over $\Sigma_{\text{bool}}$ is a subset of $(\Sigma_{\text{bool}})^*$, so the set of all languages is the power set $\mathcal{P}((\Sigma_{\text{bool}})^*)$. Mapping a real number in $(0,1)$ to the set of positions where its binary expansion carries a $1$ is injective, once the expansion ending in all ones is ruled out for the numbers that have two, so

$$
|\mathcal{P}((\Sigma_{\text{bool}})^*)| \geq |(0,1)| > |\mathbb{N}| = |\mathrm{KodTM}| .
$$

There are strictly more languages than machines. Since each machine recognizes exactly one language, **uncountably many languages are recognized by no Turing machine at all**. Under the [[turing-machine|Church-Turing thesis]] that means uncountably many problems no algorithm whatsoever can solve.

:::note What counting does and does not give you
The argument is pure arithmetic of infinities: it proves unrecognizable languages are the overwhelming majority, and yet exhibits none. Every language anyone would naturally write down is described by finitely many words, and finite descriptions are countable. To get an *explicit* unrecognizable language, the diagonal has to be applied to the machines themselves.
:::

## The diagonal language

Now make it concrete. Both axes are countable, so lay them out against each other: let $M_i$ be the $i$-th Turing machine in the [[turing-machine|encoding order]] and $w_j$ the $j$-th word of $(\Sigma_{\text{bool}})^*$ in canonical order, and fill an infinite matrix with

$$
d_{ij} =
\begin{cases}
1, & M_i \text{ accepts } w_j,\\
0, & \text{otherwise}.
\end{cases}
$$

Row $i$ of the matrix *is* the language $L(M_i)$, written as a membership bit for every word. So the matrix lists every recursively enumerable language, one per row. Flip the diagonal to build a row that is in no row:

![An acceptance matrix with machines as rows and words as columns, the diagonal highlighted, and below it the row obtained by flipping every diagonal bit|680](../../../assets/undecidability/diagonal-language.svg)

$$
L_{\text{diag}} := \{ w \in (\Sigma_{\text{bool}})^* \mid w = w_i \text{ for some } i \geq 1 \text{ and } M_i \text{ does not accept } w_i \} .
$$

**$L_{\text{diag}} \notin \mathcal{L}_{RE}$** (**Satz 5.5**): it is not even recognizable.

:::proof No machine recognizes the diagonal language
Suppose $L_{\text{diag}} = L(M)$ for some Turing machine $M$. Every machine appears in the encoding order, so $M = M_k$ for some $k$. Ask whether $M_k$ accepts its own word $w_k$:

- if $M_k$ accepts $w_k$, then by the definition of $L_{\text{diag}}$ the word $w_k$ is *not* in $L_{\text{diag}} = L(M_k)$, so $M_k$ does not accept it,
- if $M_k$ does not accept $w_k$, then $w_k$ *is* in $L_{\text{diag}} = L(M_k)$, so $M_k$ accepts it.

Both branches contradict themselves, so no such $k$, and no such $M$, exists.
:::

The self-reference is the whole trick, and it is available only because a machine can be fed its own description as input. That is why the [[turing-machine|encoding]] $\mathrm{Kod}(M)$ had to be built first.

## Reduction: moving hardness around

Diagonalization is laborious, and doing it once per problem would be unbearable. A reduction reuses the work: to show a new problem is hard, solve an already-known hard problem *with* it. If solving $L_2$ would let you solve $L_1$, then $L_2$ is at least as hard as $L_1$, and if $L_1$ is known to be unsolvable, so is $L_2$.

The direction is the part that is easy to get backwards. **You reduce the known-hard problem to the new one**, never the other way round.

### Turing reducibility

$L_1$ is **recursively reducible** to $L_2$, written $L_1 \leq_R L_2$, if

$$
L_2 \in \mathcal{L}_R \implies L_1 \in \mathcal{L}_R,
$$

realized concretely by an algorithm for $L_1$ that uses a decider for $L_2$ as a subroutine and itself always halts. This is also called a **Turing reduction**.

![An algorithm B for L1 wrapping a decider A for L2: input is pre-processed into a question for A, the answer is post-processed into B's verdict, and A may be called repeatedly|700](../../../assets/undecidability/turing-reduction.svg)

The wrapper is unrestricted. It may transform the input before asking, ask several questions, let each answer decide what to ask next, and combine or invert the answers before committing. The single requirement is that the whole construction **halts on every input**, since it is supposed to be a decider.

Read contrapositively, which is how it is always used: if $L_1 \notin \mathcal{L}_R$ and $L_1 \leq_R L_2$, then $L_2 \notin \mathcal{L}_R$. Assuming a decider for $L_2$ exists yields a decider for a language known to have none.

### Many-one reducibility

The wrapper above is generous, and generosity costs precision. The restricted version transforms the input and then keeps quiet:

$L_1$ is **many-one reducible** (in this source's notation **EE-reducible**) to $L_2$, written $L_1 \leq_{EE} L_2$, if some Turing machine $M$ computes a total function $f_M: \Sigma_1^* \to \Sigma_2^*$ with

$$
x \in L_1 \iff f_M(x) \in L_2 \qquad \text{for all } x \in \Sigma_1^* .
$$

![Input x passes through a machine M computing a total function f, and the resulting f(x) goes to a decider A for L2 whose answer is passed straight out. The reduction never inspects, delays, or overrides the decider's answer, so a no cannot be turned into a yes.|700](../../../assets/undecidability/many-one-reduction.svg)

Two constraints do the work. The transformation must **always halt**, and its output is handed to $L_2$ **once**, with whatever $L_2$ says taken as the final answer. Because the answer is passed through untouched, the equivalence has to hold in both directions: mapping a non-member of $L_1$ to a member of $L_2$ would produce a wrong "yes" with no chance to correct it.

Every many-one reduction is a Turing reduction that happens to call its subroutine once and copy the reply (**Lemma 5.3**), so

$$
L_1 \leq_{EE} L_2 \implies L_1 \leq_R L_2 .
$$

:::warning Do not reject early
A reduction that rejects malformed inputs itself is *not* a many-one reduction, because it decides something on its own. The fix is to map every malformed input to a **fixed** string that is known to be outside $L_2$, which delegates the rejection. The constructions below do this by outputting the encoding of a machine that accepts nothing, or one that never halts, depending on which answer is wanted.
:::

The payoff for the extra discipline is that many-one reductions preserve recognizability, not just decidability. If $L_1 \leq_{EE} L_2$ and $L_2 \in \mathcal{L}_{RE}$, then $L_1 \in \mathcal{L}_{RE}$: transform, then run the recognizer, and if it loops, loop. Contrapositively, a many-one reduction from a language known to be **unrecognizable** proves the target unrecognizable, which is a stronger conclusion than undecidability. Turing reductions cannot do this, because they are allowed to invert an answer and inverting is exactly what a recognizer cannot do, as the next section shows.

So the two forms have different jobs. Use $\leq_R$ when the argument needs to inspect or invert an answer, and $\leq_{EE}$ when a claim about $\mathcal{L}_{RE}$ is wanted.

### Complements are free for deciders only

For any language $L \subseteq \Sigma^*$ (**Lemma 5.4**),

$$
L \leq_R L^C \quad \text{and} \quad L^C \leq_R L .
$$

One direction suffices, since $(L^C)^C = L$ lets the same argument be applied to $L^C$. The reduction is as simple as reductions get: run the decider for $L$ and output the opposite answer. It halts, so the requirement is met.

This is why $\mathcal{L}_R$ is closed under complement: $L \in \mathcal{L}_R \iff L^C \in \mathcal{L}_R$. The same trick fails for a *recognizer*, which may run forever instead of rejecting, and there is no way to invert "still running".

:::note The shape of an undecidability proof
Nearly every proof in the rest of this page has the same four lines.

1. Assume the target $L_2$ is decidable, by some algorithm $A$.
2. Take a language $L_1$ already known not to be decidable.
3. Build an always-halting algorithm for $L_1$ that uses $A$.
4. Conclude $L_1 \in \mathcal{L}_R$, contradicting step 2, so $A$ never existed.

The creative step is 3, and it is usually a small trick: pad the input, hard-code part of it, or wrap the given machine in a new machine whose behaviour encodes the question.
:::

## Recognizing is genuinely weaker than deciding

The complement of the diagonal language is the first payoff, and it separates two classes that the [[turing-machine|definition]] left only nested:

$$
(L_{\text{diag}})^C = \{ w_i \mid M_i \text{ accepts } w_i \} .
$$

It **is** recognizable (**Lemma 5.5**). A machine $D$ on input $x$ computes the index $i$ with $x = w_i$, generates the $i$-th machine's encoding with $\mathrm{Gen}$, the total computable function from [[turing-machine]] that returns $\mathrm{Kod}(M_i)$, and simulates $M_i$ on $w_i$. If the simulation accepts, $D$ accepts. If it rejects, $D$ rejects. If it never stops, $D$ never stops either, which is allowed for a recognizer. So $L(D) = (L_{\text{diag}})^C$ and $(L_{\text{diag}})^C \in \mathcal{L}_{RE}$.

It is **not** decidable. If it were, the complement lemma would make $L_{\text{diag}}$ decidable too, and a decidable language is in particular recognizable, contradicting $L_{\text{diag}} \notin \mathcal{L}_{RE}$. Hence

$$
(L_{\text{diag}})^C \in \mathcal{L}_{RE} \setminus \mathcal{L}_R,
\qquad\text{so}\qquad
\mathcal{L}_R \subsetneq \mathcal{L}_{RE} .
$$

Recognizing really is weaker than deciding, and the gap between them is exactly the freedom to run forever. The pair $L_{\text{diag}}$ and $(L_{\text{diag}})^C$ sits on either side of that gap: the complement is recognizable, the language itself is not.

## The universal language

Everything from here is reduction. The first target is the problem every interpreter secretly solves. The **universal language** packs a machine and an input into a single string:

$$
L_U := \{ \mathrm{Kod}(M) \# w \mid w \in (\Sigma_{\text{bool}})^*, \ M \text{ accepts } w \},
$$

where $\#$ is a separator. Deciding $L_U$ means answering "does this program accept this input?" for arbitrary programs, so it is the general program-analysis problem.

Something can be done: a **universal Turing machine** $U$ recognizes it (**Satz 5.6**), so $L_U \in \mathcal{L}_{RE}$. On input $x$ it first checks that $x$ has the form $\mathrm{Kod}(M)\#w$ for a well-formed encoding, rejecting if not, then writes $M$'s start configuration on its tape and repeatedly applies $M$'s transition table, reading $\delta$ off the encoding, one simulated step at a time. It accepts when the simulated configuration reaches $q_{\text{accept}}$, rejects when it reaches $q_{\text{reject}}$, and runs forever exactly when $M$ does.

That last clause is the catch, and it is not a defect of this construction. $U$ is a single fixed machine that can run any machine, which is the theoretical statement that a general-purpose computer exists: hardware is fixed, and the program is data on the tape. The [[kolmogorov-complexity|invariance theorem]] uses the same idea for interpreters between languages.

$L_U$ is **not decidable** (**Satz 5.7**), and the reduction is short: $(L_{\text{diag}})^C \leq_R L_U$. Given input $x$, compute the index $i$ with $x = w_i$, generate $\mathrm{Kod}(M_i)$ with $\mathrm{Gen}$, and ask a hypothetical decider for $L_U$ about $\mathrm{Kod}(M_i)\#w_i$. Every step halts, and

$$
x = w_i \in (L_{\text{diag}})^C
\iff M_i \text{ accepts } w_i
\iff \mathrm{Kod}(M_i) \# w_i \in L_U .
$$

So a decider for $L_U$ would decide $(L_{\text{diag}})^C$, which has none. The interpreter cannot be upgraded into an analyzer.

## Halting

The **halting problem** asks only whether the computation stops, dropping the question of the verdict:

$$
L_H := \{ \mathrm{Kod}(M) \# w \mid w \in \{0,1\}^*, \ M \text{ halts on } w \} .
$$

It is recognizable, $L_H \in \mathcal{L}_{RE}$, by the same simulation: run $M$ on $w$ and accept as soon as it stops, either way. Only the non-halting inputs go unanswered, and on those the recognizer is allowed to hang.

It is not decidable (**Satz 5.8**), by $L_U \leq_R L_H$.

![Algorithm B deciding the universal language: a syntax check, then an oracle for the halting problem, and only then the simulation, so every branch terminates. U only ever simulates a computation already known to stop, so B always halts and would decide the undecidable universal language, meaning no such oracle can exist.|760](../../../assets/undecidability/universal-from-halting.svg)

Suppose $A$ decides $L_H$. Build $B$ for $L_U$: on input $x$, check that $x = \mathrm{Kod}(M)\#w$ and reject if not. Then ask $A$ whether $M$ halts on $w$. If the answer is no, reject, since a machine that never halts certainly never accepts. If the answer is yes, run the universal machine $U$ on $\mathrm{Kod}(M)\#w$ and copy its verdict. The dangerous case has been ruled out in advance, so $B$ always halts and decides $L_U$, which is impossible. Hence $L_H \notin \mathcal{L}_R$.

:::example The same result as a many-one reduction
$L_U \leq_{EE} L_H$ also holds, and shows the "do not reject early" discipline in action. The transformation may not answer anything itself, so it rejects by construction instead:

- if the input is not of the form $\mathrm{Kod}(M)\#w$, output the encoding of a fixed machine that loops on every input, which $L_H$ rejects,
- otherwise output $\mathrm{Kod}(M')\#w$, where $M'$ is $M$ with every transition into $q_{\text{reject}}$ redirected into a deliberate infinite loop.

$M'$ accepts exactly what $M$ accepts, but instead of rejecting it now hangs. So $M'$ halts on $w$ precisely when $M$ accepts $w$, which is the required equivalence $\mathrm{Kod}(M)\#w \in L_U \iff \mathrm{Kod}(M')\#w \in L_H$. Rewriting a machine's transition table is a purely syntactic edit on a finite string, so the transformation itself always halts.
:::

## Emptiness

Undecidability is not confined to questions about one input. Ask instead whether a machine accepts *anything*:

$$
L_{\text{empty}} := \{ \mathrm{Kod}(M) \mid L(M) = \emptyset \},
\qquad
(L_{\text{empty}})^C = \{ x \mid x \neq \mathrm{Kod}(M) \text{ for any } M, \text{ or } L(M) \neq \emptyset \} .
$$

Note what falls into the complement: strings that are not valid encodings at all, together with encodings of machines accepting at least one word.

The complement is recognizable (**Lemma 5.6**). The quickest argument uses a [[turing-machine|nondeterministic machine]]: accept immediately if the input is not a valid encoding, otherwise guess a word $x$, simulate $M$ on it, and accept if $M$ accepts. Some branch succeeds exactly when $L(M) \neq \emptyset$, and nondeterminism costs no recognizing power.

A deterministic recognizer has to work harder, because it cannot commit to one candidate word: simulating $M$ on $w_1$ might hang forever while $M$ happily accepts $w_2$. The fix is to diagonalize over *both* the word and the effort:

```python
def recognize_nonempty(code):
    if not valid(code):        # not an encoding at all
        return True
    for i, j in pairs():       # all (i, j), enumerated diagonally
        if simulate(code, word(i), steps=j) == ACCEPT:
            return True        # M accepts w_i within j steps
```

Enumerating pairs $(i, j)$ along diagonals, exactly the pairing used for the rationals above, guarantees that if $M$ accepts some $w_i$ after some finite number $j$ of steps, that pair is reached. This technique of running many simulations in interleaved time slices is called dovetailing, and it is the standard way to trade an unbounded wait for an unbounded search.

Neither language is decidable. $L_U \leq_{EE} (L_{\text{empty}})^C$ (**Lemma 5.7**) via a construction that reappears in Rice's theorem below. From an input $x = \mathrm{Kod}(M)\#w$, build a machine $B_x$ that **ignores its own input** $y$, erases it, writes $\mathrm{Kod}(M)\#w$ on the tape instead, and simulates $M$ on $w$, accepting $y$ if that simulation accepts. Then

$$
L(B_x) =
\begin{cases}
\{0,1\}^*, & \text{if } M \text{ accepts } w,\\
\emptyset, & \text{otherwise},
\end{cases}
$$

so $x \in L_U \iff \mathrm{Kod}(B_x) \in (L_{\text{empty}})^C$. Malformed inputs are mapped to a fixed machine accepting nothing, which delegates the rejection. Since deciders are closed under complement, $L_{\text{empty}} \notin \mathcal{L}_R$ as well (**Korollar 5.4**).

The key move is worth naming: **$B_x$ is written down but never run**. The reduction only prints a program text, an operation that always terminates. Whether that program loops is the target problem's business.

## Equivalence

Comparing two machines is undecidable too (**Korollar 5.5**):

$$
L_{EQ} := \{ \mathrm{Kod}(M) \# \mathrm{Kod}(M') \mid L(M) = L(M') \} \notin \mathcal{L}_R .
$$

Emptiness is the special case where one side is fixed, so $L_{\text{empty}} \leq_{EE} L_{EQ}$ needs nothing more than padding: map $\mathrm{Kod}(M)$ to $\mathrm{Kod}(M)\#\mathrm{Kod}(B)$, where $B$ is a fixed machine that accepts nothing. Then $L(M) = L(B) = \emptyset$ exactly when the original was in $L_{\text{empty}}$.

Read as software engineering, this says there is no general algorithm that checks whether two programs are equivalent, so no compiler can verify in general that an optimized version does the same thing as the original.

## Rice's theorem

Four different questions about machines have now turned out undecidable, each by its own reduction. Rice's theorem says the effort was unnecessary:

:::quote Rice's theorem
Every semantically non-trivial decision problem about Turing machines is undecidable.
:::

Anything you might want to know about *what a program computes*, as opposed to what its text looks like, cannot be decided by a program. This is the strongest negative result in basic computability, and it is proved once.

### Halting on the empty word

The reduction starts from a stripped-down halting problem (**Lemma 5.8**):

$$
L_{H, \epsilon} := \{ \mathrm{Kod}(M) \mid M \text{ halts on } \epsilon \} .
$$

The input word is gone, only the machine remains, and it may halt on other words too. It is undecidable, $L_{H,\epsilon} \notin \mathcal{L}_R$, by $L_H \leq_{EE} L_{H, \epsilon}$: hard-code the input into the machine.

Given $x$, if $x$ is not of the form $\mathrm{Kod}(M)\#w$, output the encoding of a fixed machine that never halts, which $L_{H,\epsilon}$ rejects. Otherwise output $\mathrm{Kod}(H_x)$, where $H_x$ on **any** input $y$ erases $y$, writes $w$ on the tape, and simulates $M$ on $w$, halting exactly when that simulation does. Since $H_x$ ignores its input, its behaviour is the same everywhere:

$$
\mathrm{Kod}(M)\#w \in L_H
\iff M \text{ halts on } w
\iff H_x \text{ halts on every } y
\iff H_x \text{ halts on } \epsilon .
$$

### What "semantically non-trivial" means

The theorem needs the questions restricted, because trivially some questions about machines *are* decidable, for instance "does this encoding have more than 500 bits?". The line is drawn between syntax and semantics.

A language $L \subseteq \mathrm{KodTM}$ is a **semantically non-trivial decision problem about Turing machines** if:

1. some machine $M_1$ has $\mathrm{Kod}(M_1) \in L$, so $L \neq \emptyset$,
2. some machine $M_2$ has $\mathrm{Kod}(M_2) \notin L$, so $L$ does not contain all encodings,
3. whenever $L(A) = L(B)$, it holds that $\mathrm{Kod}(A) \in L \iff \mathrm{Kod}(B) \in L$.

Conditions 1 and 2 are non-triviality: the question must have a yes instance and a no instance, ruling out the constant answers. Condition 3 is the semantic part, and it is the strong one: membership may depend **only on the language the machine accepts**, never on how it is written. Two machines with the same behaviour and completely different code must get the same verdict.

Under condition 3 the property is really a property of languages, lifted to encodings. Examples that qualify:

- does the machine accept nothing? ($L_{\text{empty}}$),
- does it accept anything? ($(L_{\text{empty}})^C$),
- does it accept the empty word?
- does it accept at least ten words, or only finitely many, or a regular language?

Examples that do not: "does the encoding contain the substring $11011$?" and "does the machine have more than seven states?" both violate condition 3, since a machine can be rewritten without changing its language. Those questions are about the text, and can be decided by inspection.

### The proof

Let $L$ be semantically non-trivial. Let $M_\emptyset$ be a machine with $L(M_\emptyset) = \emptyset$. By condition 3, whether $\mathrm{Kod}(M_\emptyset) \in L$ is already determined, so there are two cases. They are interchangeable: $L \in \mathcal{L}_R \iff L^C \in \mathcal{L}_R$, and $L^C$ is semantically non-trivial whenever $L$ is, because the three conditions are symmetric under complement. So assume without loss of generality

$$
\mathrm{Kod}(M_\emptyset) \notin L .
$$

By condition 1 fix a machine $M_{\text{in}}$ with $\mathrm{Kod}(M_{\text{in}}) \in L$. Its language is not empty, since $L(M_{\text{in}}) = \emptyset$ together with condition 3 would put $\mathrm{Kod}(M_\emptyset)$ into $L$.

Now reduce $L_{H,\epsilon} \leq_{EE} L$. Given input $x$: if $x$ is not a valid encoding, output $\mathrm{Kod}(M_\emptyset)$, which is outside $L$. Otherwise $x = \mathrm{Kod}(M)$, and output the encoding of the machine $M_{\text{crazy}}$ described below.

![The constructed machine M_crazy: it discards its input, runs M on the empty word, and only if that stops does it run M_in, so its language is either L(M_in) or empty. Semantic nontriviality licenses both arrows, because membership in L depends only on the language a machine accepts, so M halts on the empty word exactly when M_crazy lands in L.|720](../../../assets/undecidability/rice-construction.svg)

$M_{\text{crazy}}$, on input $y$, throws $y$ away and simulates $M$ on $\epsilon$. If that simulation ever stops, it then simulates $M_{\text{in}}$ on $y$ and accepts exactly when $M_{\text{in}}$ accepts. So its language depends on one thing only:

- if $M$ halts on $\epsilon$, the first phase always completes and $L(M_{\text{crazy}}) = L(M_{\text{in}})$, so by condition 3, $\mathrm{Kod}(M_{\text{crazy}}) \in L$,
- if $M$ does not halt on $\epsilon$, the first phase never completes, no input is ever accepted, $L(M_{\text{crazy}}) = \emptyset$, and $\mathrm{Kod}(M_{\text{crazy}}) \notin L$.

That is exactly $x \in L_{H,\epsilon} \iff \mathrm{Kod}(M_{\text{crazy}}) \in L$. Writing down $M_{\text{crazy}}$'s transition table from $M$ and $M_{\text{in}}$ is a finite syntactic operation, so the reduction halts. Since $L_{H,\epsilon}$ is undecidable, $L \notin \mathcal{L}_R$. $\blacksquare$

The proof needs both halves of "semantically non-trivial". Non-triviality supplies the two anchor machines $M_{\text{in}}$ and $M_\emptyset$ whose verdicts differ, and the semantic condition is what lets $M_{\text{crazy}}$ inherit an anchor's verdict just from having the same language.

### What it rules out

Take any recursive language $L$ and ask which machines accept exactly it:

$$
\mathrm{Kod}_L := \{ \mathrm{Kod}(M) \mid M \text{ is a TM and } L(M) = L \} .
$$

This is non-empty because $L$ is decidable, it misses some encodings, and it depends only on the accepted language, so it is semantically non-trivial and therefore $\mathrm{Kod}_L \notin \mathcal{L}_R$.

Read that as a statement about software: even for a problem that *is* algorithmically solvable, no algorithm can check whether a given program solves it. General program verification against a specification is undecidable, and so is every non-trivial static analysis of behaviour: does this function ever return, is this branch reachable, does it ever dereference null, do these two implementations agree.

:::note Why real tools exist anyway
Rice's theorem forbids a decider that is correct on every program, not useful tools. Practical analyzers escape it by giving up one of the assumptions: they answer "yes, no, or don't know", they are sound but incomplete (a type checker rejects programs that would in fact have been fine), they restrict the input language to something weaker than a Turing machine (total languages, [[finite-automata|finite automata]], terminating fragments), or they bound the search and report what they found within it. What is impossible is the exact, always-correct, fully general version.
:::

Undecidability closes the question of *whether* a problem can be solved at all. The remaining question is what solving one costs, which is where [[computational-complexity|complexity theory]] takes over, and where the reduction technique returns with a running-time budget attached.
