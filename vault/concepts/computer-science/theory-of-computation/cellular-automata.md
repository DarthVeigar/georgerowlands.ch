---
title: Cellular automata
type: concept
created: 2026-12-31
updated: 2026-12-31
tags: [theory, math]
status: draft
sources: ["src:7e26b088b6", "src:3041ec3e03"]
---

# Cellular automata

A flock of birds can turn in the air almost as if it were one large animal, but there is no bird that leads the others. Each bird only looks at the birds next to it and adjusts how it flies. A traffic jam is similar: it can appear without any accident, just because every driver reacts to the car in front. So how can something this complex come from many small parts that all follow a simple rule and only know what is right next to them?

A **cellular automaton** is one of the simplest models we can use to study this question. It consists of a grid of cells, and in each step every cell looks at its neighbours and then follows a rule that decides what it becomes next. The idea goes back to John von Neumann and the question of whether a machine can build an exact copy of itself. Today cellular automata are also used to simulate things such as gases, traffic and flocks of birds.

## The model

We can think of every cell as a small [[finite-automata|finite automaton]]. It is always in one of a few states, for example black or white, but instead of reading the letters of a word it reads the states of the cells around it. All cells follow the same rule and they are all updated at the same time. This is important, because otherwise the result would depend on the order in which we go through the cells: a cell could then already see the new state of one neighbour but still the old state of another.

We can write the grid as a matrix, where each entry is the state of one cell. To find the next state of a cell we then look at the $3 \times 3$ block around it, so the cell itself in the middle and its eight neighbours. More formally:

:::definition Cellular automaton
A cellular automaton consists of:

- a finite set of states $Q$,
- a matrix $\mathbf{X}^{(t)}$ for every step $t = 0, 1, 2, \dots$, where the entry $X^{(t)}_{ij} \in Q$ is the state of the cell in row $i$ and column $j$. The matrix has no border, so $i$ and $j$ can be any integers,
- a rule $\delta: Q^{3 \times 3} \to Q$.

In each step the rule is applied to the block around every cell:

$$
X^{(t+1)}_{ij} = \delta \begin{pmatrix} X^{(t)}_{i-1,j-1} & X^{(t)}_{i-1,j} & X^{(t)}_{i-1,j+1} \\[4pt] X^{(t)}_{i,j-1} & X^{(t)}_{i,j} & X^{(t)}_{i,j+1} \\[4pt] X^{(t)}_{i+1,j-1} & X^{(t)}_{i+1,j} & X^{(t)}_{i+1,j+1} \end{pmatrix}
$$
:::

There are also cellular automata with more than two dimensions, but the idea stays the same. Notice that nothing here is random, so the first matrix $\mathbf{X}^{(0)}$ already decides everything that happens afterwards. However, we will see that this can still be very hard to predict.

### Neighbourhoods

The $3 \times 3$ block is only one possible choice. The cells that a cell looks at are called its **neighbourhood**, and we can define it however we want, as long as it is the same for every cell. The two most common ones are:

- the **Moore neighbourhood**, which consists of all eight cells around the cell, so this is the $3 \times 3$ block from above,
- the **von Neumann neighbourhood**, which only consists of the four cells above, below, to the left and to the right.

![The neighbourhood of the orange cell in purple. The faded cells are added if we increase the radius from one to two. On the right is a neighbourhood that only looks to the left.|720](../../../assets/cellular-automata/neighbourhoods.webp)

Both of them can also be made larger. For a radius $r$, the cell in row $i + a$ and column $j + b$ belongs to the neighbourhood of the cell in row $i$ and column $j$ if

$$
\begin{align*}
\max(|a|, |b|) &\leq r && \text{(Moore)} \\
|a| + |b| &\leq r && \text{(von Neumann)}
\end{align*}
$$

This gives us a square and a diamond, just like the unit circles of the $L_\infty$ and the $L_1$ [[inner-product#the-p-norm|norm]]. The choice matters even if the rule stays the same. For example, if a cell becomes black as soon as one of its neighbours is black, then a single black cell grows into a square with the Moore neighbourhood and into a diamond with the von Neumann neighbourhood.

The neighbourhood can also be something completely different. If we want to simulate a fire and the wind comes from the left, then a cell could only look at the cells to its left. In general, a neighbourhood is a list of positions $(a_1, b_1), \dots, (a_k, b_k)$ relative to the cell, and with a rule $\delta: Q^k \to Q$ we get

$$
X^{(t+1)}_{ij} = \delta\big(X^{(t)}_{i+a_1,j+b_1},\ \dots,\ X^{(t)}_{i+a_k,j+b_k}\big) .
$$

Usually the next state also depends on the cell itself, so $(0, 0)$ is then in the list as well.

## A row of cells

The simplest case is a matrix with only a single row. This is just a vector $\mathbf{x}^{(t)}$, where $x^{(t)}_i$ is the state of the $i$-th cell. A cell then only has a left and a right neighbour, so instead of a $3 \times 3$ block the rule looks at three cells:

$$
x^{(t+1)}_i = \delta\big(x^{(t)}_{i-1},\ x^{(t)}_i,\ x^{(t)}_{i+1}\big)
$$

Let each cell be either white ($0$) or black ($1$). Three cells can be in $2^3 = 8$ different situations, and for each of them the rule has to say whether the cell is white or black in the next step. This means that there are only $2^8 = 256$ different rules. They are called the **elementary cellular automata**.

Stephen Wolfram gave each of these rules a number. We write down the eight situations from $111$ to $000$ and below each of them the new state of the cell. These eight bits can then be read as a binary number.

:::example Rule 90
Here the eight bits are $01011010$, and as a binary number this is $64 + 16 + 8 + 2 = 90$. If we look at the eight situations we can see that a cell becomes black if exactly one of its two neighbours is black. Its own state doesn't matter.

![One step of rule 90. The new state of a cell only depends on the three cells above it, marked in orange, and below are the eight possible situations with the new state for each of them.|700](../../../assets/cellular-automata/row-update.webp)
:::

To see what a rule does over time we can draw each step as a new row below the previous one, so first $\mathbf{x}^{(0)}$, then $\mathbf{x}^{(1)}$ and so on. Let us start with a single black cell:

![The first 63 steps of rule 90 and rule 30, both starting with a single black cell.|760](../../../assets/cellular-automata/rule-90-and-30.webp)

Rule 90 draws a triangle that is made out of smaller copies of itself, the Sierpinski triangle. We get the same picture if we only colour the odd numbers in [[binomial-coefficient#pascals-triangle|Pascal's triangle]]. This is because each number there is the sum of the two numbers above it, and a sum is odd if exactly one of the two numbers is odd, which is the same as rule 90.

Rule 30 is just as simple, but most of the triangle it draws looks random, even though there is nothing random about the rule. And rule 110 can even compute everything that a computer can. More precisely it is **Turing complete**, which means that it can simulate any [[turing-machine|Turing machine]].

## Conway's Game of Life

The most famous cellular automaton is probably the **Game of Life**, which the mathematician John Conway introduced in 1970. Back then it was played by hand with counters on a checkerboard. It isn't really a game, because there are no players that make moves. We only choose which cells are alive at the start and then watch what happens.

Now we need the whole matrix again. Each cell is either alive ($1$) or dead ($0$), and we use the Moore neighbourhood, so the cells on the diagonals also count. The rules are:

- a living cell with two or three living neighbours survives,
- a living cell with fewer than two living neighbours dies of loneliness, and with more than three it dies of overpopulation,
- a dead cell with exactly three living neighbours becomes alive, and all other dead cells stay dead.

We can also write this as a formula. To count the living neighbours of a cell we add up the $3 \times 3$ block around it and subtract the cell itself:

$$
S^{(t)}_{ij} = \sum_{a=-1}^{1} \sum_{b=-1}^{1} X^{(t)}_{i+a,j+b} - X^{(t)}_{ij}
$$

The rules are then

$$
X^{(t+1)}_{ij} = \begin{cases} 1 & \text{if } S^{(t)}_{ij} = 3, \\[6pt] 1 & \text{if } S^{(t)}_{ij} = 2 \text{ and } X^{(t)}_{ij} = 1, \\[6pt] 0 & \text{otherwise.} \end{cases}
$$

:::example Three cells in a row
We start with three living cells next to each other and count the living neighbours of every cell. The cell in the middle has two, so it survives. The two outer cells only have one, so they die. The cells above and below the middle are dead but have exactly three living neighbours, so they become alive.

![One step of the Game of Life. The number in each cell is the number of its living neighbours, and the cells that change are marked in orange.|640](../../../assets/cellular-automata/life-update.webp)

If we only write down the $3 \times 3$ block in the middle, because everything around it is $0$, then this step is

$$
\begin{bmatrix} 0 & 0 & 0 \\ 1 & 1 & 1 \\ 0 & 0 & 0 \end{bmatrix} \quad \to \quad \begin{bmatrix} 0 & 1 & 0 \\ 0 & 1 & 0 \\ 0 & 1 & 0 \end{bmatrix} .
$$

The row is now standing upright. In the next step the same thing happens again and we are back at the start.
:::

Conway tried out many rules before choosing these, because the goal was that it should be hard to predict what happens to a pattern. Some patterns die out and others keep changing for a very long time, but there are three kinds that we see again and again:

- **Still lifes** never change. For example in the block every cell has three living neighbours, so they all survive, and no dead cell next to it has more than two, so nothing new appears.
- **Oscillators** come back to where they started. The three cells from the example are called the blinker, which repeats every two steps.
- **Spaceships** move across the grid. The glider looks the same again after four steps, but it is then one cell further along the diagonal.

![A block, a blinker and a glider over 24 steps. The block never changes, the blinker repeats every two steps and the glider moves one cell along the diagonal every four steps.|680](../../../assets/cellular-automata/life-patterns.webp)

If we want to program this, then the problem is that the matrix is infinite. However, a cell can only be alive in the next step if it has at least two living neighbours now. So it is enough to store the row and column $(i, j)$ of each living cell and to only count for the cells around them:

```python life.py
from collections import Counter

def step(alive):
    # Count for every cell how many living neighbours it has
    count = Counter(
        (i + a, j + b)
        for i, j in alive
        for a in (-1, 0, 1)
        for b in (-1, 0, 1)
        if (a, b) != (0, 0)
    )
    return {cell for cell, s in count.items() if s == 3 or (s == 2 and cell in alive)}

glider = {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}

alive = glider
for _ in range(4):
    alive = step(alive)

# The same shape, but one row further down and one column further to the right
print(alive == {(i + 1, j + 1) for i, j in glider})  # True
```

The function returns a new set and doesn't change the old one, so all cells are updated at the same time.

### Can we predict what happens?

Conway believed that no pattern can keep growing forever, and offered 50 dollars to the first person who could prove or disprove this. Still in the same year, a team at MIT led by Bill Gosper found the **glider gun**. After 30 steps the gun looks the same as at the start, but it has also shot out a new glider. So the number of living cells grows without a limit.

![The glider gun. Every 30 steps it shoots out a new glider, shown in orange.|720](../../../assets/cellular-automata/glider-gun.webp)

Gliders are also useful for something else. We can think of a stream of gliders as a signal, where a glider is a $1$ and a missing glider is a $0$. When two gliders hit each other they can both disappear, and this is enough to build logic gates and in the end a whole computer. So just like rule 110 the Game of Life is Turing complete.

This also answers whether we can predict what happens. If there were an algorithm that could tell us for every start whether all cells die at some point, then we could also use it to solve the [[undecidability#halting|halting problem]], which is impossible. So there is no such algorithm, even though the rules are so simple.

## From grids to networks

The cells don't have to be on a grid. If we use a [[graphs|graph]] instead, then each vertex looks at its neighbours, and this is how many models for [[diffusion]] in networks work. In the [[diffusion#the-linear-threshold-model|linear threshold model]] for example, a vertex becomes active as soon as enough of its neighbours are active. If the graph is a grid and all vertices have the same threshold, then this is a cellular automaton. The rule can also use random numbers, like in the [[diffusion#the-independent-cascade-model|independent cascade model]], and we then call it a **probabilistic cellular automaton**.
