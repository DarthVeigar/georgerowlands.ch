---
title: Elliptic Curve Cryptography
type: concept
created: 2026-09-27
updated: 2026-09-27
tags: [security, math]
status: draft
sources: ["src:19d2a47f59"]
---

# Elliptic Curve Cryptography

What [[diffie-hellman]] really needs is a way to mix a private number into a public starting value so thoroughly that nobody can pull the number back out. Raising $g$ to the power $a$ modulo a prime is one way to do that. **Elliptic curve cryptography** (ECC) is another, built on adding points on a curve instead of multiplying numbers, and it does the same job with far shorter keys. Every step of Diffie-Hellman carries over unchanged, with "raise $g$ to the power $a$" replaced by "add the point $G$ to itself $a$ times".

## Elliptic curves

An **elliptic curve** is the set of points $(x, y)$ satisfying

$$
y^2 = x^3 + ax + b ,
$$

for two fixed parameters $a$ and $b$. Their only restriction is $4a^3 + 27b^2 \neq 0$, which rules out curves with a sharp point or a place where the curve crosses itself. The shape varies with $a$ and $b$, sometimes one connected piece and sometimes a closed loop plus an open branch. Every such curve is mirror-symmetric about the $x$-axis, because $y$ appears only as $y^2$: whenever $(x, y)$ is on the curve, so is $(x, -y)$.

## Adding points

The curve comes with a way of adding two of its points to get a third.

- **To add two different points $P$ and $Q$,** draw the straight line through them. It meets the curve in exactly one more point. Reflect that point in the $x$-axis, and the reflection is $P + Q$.
- **To add a point to itself,** use the tangent line at $P$ instead. It meets the curve in exactly one more point, and its reflection is $P + P$, written $2P$.

![Point addition on y^2 = x^3 - 2x + 2: the tangent at G meets the curve once more, and reflecting that point gives 2G. The line through G and 2G meets the curve once more, and reflecting gives 3G.|440](../../../assets/elliptic-curve-cryptography/point-addition.webp)

**Why there is always exactly one more point.** Your notes ask why the line always hits the curve at just one other point. Substitute the line $y = mx + c$ into the curve's equation:

$$
(mx + c)^2 = x^3 + ax + b \quad\Longrightarrow\quad x^3 - m^2 x^2 + (a - 2mc)\,x + (b - c^2) = 0 .
$$

This is a cubic in $x$, so it has exactly three roots counted with multiplicity. Two of them are already known, $x_P$ and $x_Q$. A real cubic cannot have exactly two real roots, because non-real roots come in pairs, so the third root is real and there is exactly one of it. It can even be written down without solving anything. The three roots of $x^3 - m^2 x^2 + \ldots$ add up to $m^2$, the negated $x^2$ coefficient, so the third one is

$$
x_R = m^2 - x_P - x_Q .
$$

For a tangent the same holds with $P$ counted twice, since a tangent touches the curve with multiplicity two at $P$.

This gives the addition formulas in full. With the slope

$$
m = \frac{y_Q - y_P}{x_Q - x_P} \ \text{ if } P \neq Q, \qquad m = \frac{3x_P^2 + a}{2 y_P} \ \text{ if } P = Q ,
$$

where the second is the slope of the tangent (differentiate $y^2 = x^3 + ax + b$ implicitly: $2y\,y' = 3x^2 + a$), the sum $P + Q = (x_R, y_R)$ is

$$
x_R = m^2 - x_P - x_Q, \qquad y_R = m\,(x_P - x_R) - y_P ,
$$

and the minus sign in $y_R$ is the reflection.

:::example Doubling G on the curve in the figure
The figure's curve is $y^2 = x^3 - 2x + 2$ with $G = (-1, \sqrt{3})$, which is on it because $-1 + 2 + 2 = 3$. The tangent slope is

$$
m = \frac{3 \cdot (-1)^2 - 2}{2\sqrt{3}} = \frac{1}{2\sqrt{3}} \approx 0.289 .
$$

Then $x_{2G} = m^2 - 2x_G = \tfrac{1}{12} + 2 = \tfrac{25}{12} \approx 2.083$ and $y_{2G} = m\,(x_G - x_{2G}) - y_G \approx 0.289 \cdot (-3.083) - 1.732 \approx -2.622$. So $2G \approx (2.083, -2.622)$, and before the reflection the tangent met the curve at $(2.083, 2.622)$, the faint dot at the top right of the figure.
:::

**The point at infinity.** One case has no third point: adding $P$ to its own reflection $-P$. The line through them is vertical and never meets the curve again. The fix is to add one extra point $\mathcal{O}$, the **point at infinity**, imagined as sitting at the far end of every vertical line. It acts as zero: $P + \mathcal{O} = P$ and $P + (-P) = \mathcal{O}$. With $\mathcal{O}$ included, the points of the curve form a [[algebraic-structures|group]] under this addition. That the addition is associative, $(P + Q) + R = P + (Q + R)$, is true but far from obvious from the picture, and it is what makes everything below work.

### Multiplying a point by a number

Adding $G$ to itself over and over gives $2G$, $3G$, and so on. The $k$-fold sum is written

$$
[k]G = \underbrace{G + G + \cdots + G}_{k \text{ times}} .
$$

The square brackets are there to mark $k$ as an ordinary integer counting additions, not a coordinate or another point, since the result $[k]G$ is a point. Your notes ask how to read this, and it is the curve's version of $g^k$ from Diffie-Hellman.

As with powers, nobody computes $[k]G$ by $k$ separate additions. **Double-and-add** builds $G, [2]G, [4]G, [8]G, \ldots$ by repeated doubling and adds up the ones matching the $1$ bits of $k$. That takes about $\log_2 k$ doublings, a few hundred for a $256$-bit $k$.

## Curves over a finite field

Real numbers are no good for cryptography. They need rounding, and the smooth curve gives away too much, since you can see roughly where a multiple of $G$ ought to be. So the same equation is used with arithmetic modulo a prime $p$: the points are the pairs of integers $0 \leq x, y < p$ with

$$
y^2 \equiv x^3 + ax + b \pmod p .
$$

The addition formulas are unchanged, with every division replaced by multiplication by a modular inverse. The "curve" is now a scatter of points with no visible shape. The mirror symmetry survives, about the line $y = p/2$ this time, since $-y \equiv p - y$.

![Every point of y^2 = x^3 + 3x + 2 modulo 97, a scatter with no visible curve but a mirror symmetry about y = 97/2, with the multiples G, 2G, up to 6G joined in order, jumping about with no pattern.|440](../../../assets/elliptic-curve-cryptography/curve-mod-p.webp)

There are only finitely many points now. A curve modulo $p$ always has close to $p$ of them (Hasse's theorem puts the count within $2\sqrt{p}$ of $p + 1$). The multiples of a point $G$ run through the points in a scrambled order and eventually come back to $\mathcal{O}$ and start again, just like the powers of $g$ on the Diffie-Hellman clock. The number of distinct multiples is the **order** of $G$.

```notebook cryptography/explore.ipynb
cells: ec-arithmetic, ec-group
```

This small curve has $102$ points plus $\mathcal{O}$, so $103$ in all. Since $103$ is prime, every point except $\mathcal{O}$ generates the whole group, and $G = (0, 14)$ reaches all $103$ elements before repeating. Real curves are chosen the same way, with a prime number of points (or a small multiple of one), but $p$ is around $2^{256}$.

## Elliptic-curve Diffie-Hellman

The protocol is [[diffie-hellman]] with the notation swapped. The public parameters are the curve (its $a$, $b$ and $p$) and a generator point $G$.

1. Alice picks a secret number $a$ and sends the point $A = [a]G$. Bob picks $b$ and sends $B = [b]G$.
2. Alice computes $[a]B$ and Bob computes $[b]A$.
3. Both get the same point, $[a]B = [a]([b]G) = [ab]G = [b]([a]G) = [b]A$.

The private key is a number, the public key is a point. Eve, holding $A$ and $B$, can add them, but $A + B = [a + b]G$, the same dead end as $g^{a+b}$. Recovering $a$ from $G$ and $[a]G$ is the **elliptic-curve discrete logarithm problem** (ECDLP).

```notebook cryptography/explore.ipynb
cells: ecdh-toy
```

### Why bother: key sizes

ECC is more complicated to explain, but it is much cheaper to run. The ECDLP is harder than the ordinary discrete logarithm. The fast attacks on Diffie-Hellman modulo $p$ exploit the fact that numbers factor into small primes, and points on a curve have no such notion of "small" to exploit. The best known general attack on a well-chosen curve is Pollard's rho method, which takes about $\sqrt{n}$ steps for a group of $n$ points, so a $256$-bit curve gives about $2^{128}$ security. NIST's recommended sizes for the same security level show the gap:

| Security level | RSA or Diffie-Hellman modulus | Elliptic curve |
| --- | --- | --- |
| 112 bits | 2048 bits | 224 bits |
| 128 bits | 3072 bits | 256 bits |
| 192 bits | 7680 bits | 384 bits |
| 256 bits | 15360 bits | 512 bits |

Shorter numbers mean faster arithmetic and smaller messages. That hardly matters for one laptop, but it matters a great deal to a server doing thousands of handshakes a second.

### Keeping only the x-coordinate

The shared secret $[ab]G$ is a point, and usually only its $x$-coordinate is kept and hashed into the session key. Your notes ask whether that is enough. It is. For any $x$ there are at most two points, $(x, y)$ and $(x, -y)$, so dropping $y$ throws away at most one bit, a sign, and the $x$-coordinate is as unpredictable as the whole point. Some modern designs never compute $y$ at all.

## Who chose the curve?

Almost nobody generates their own curve. Everyone uses a handful of standard ones, and the most widely deployed is **NIST P-256**, published by NIST in 2000 as part of FIPS 186-2. Its parameter $b$ was generated at the NSA by hashing a seed with SHA-1. That is meant to show that nothing was hidden: the hash proves $b$ came from the seed, and a hash output cannot be steered. But the seed itself, a $160$-bit number, came with no explanation. If some rare class of weak curves existed that only the NSA knew about, they could have hashed seed after seed until they landed in it, and the published derivation would look exactly as it does now.

No weakness in P-256 has ever been found, and it protects a large share of the world's traffic. The objection is to the process: its security partly rests on trusting whoever chose the seed. Curves such as **Curve25519** (Daniel Bernstein, 2006, $y^2 = x^3 + 486662x^2 + x$ modulo $2^{255} - 19$) take the opposite approach. Every constant is justified as the simplest choice meeting a published list of criteria, so there is nothing left for a designer to have chosen. These are called **nothing-up-my-sleeve numbers**. Most browsers now prefer Curve25519 for key exchange, in recent versions paired with a post-quantum algorithm.

The suspicion is not paranoia, because an elliptic-curve standard with unexplained constants from the NSA has been backdoored before.

### Dual EC DRBG: a backdoor in a standard

Cryptography runs on random numbers. The Diffie-Hellman secrets $a$ and $b$, session keys and one-time values all have to be unpredictable, because an attacker who can predict your $a$ computes your shared key as easily as you do. Computers are deterministic, so an operating system collects a little real randomness, called **entropy**, from sources such as keystroke timing, disk latency and hardware noise. It uses that to seed a **cryptographically secure pseudorandom number generator** (CSPRNG), which stretches the seed into as many random-looking bits as needed.

![A generator's secret state s_t feeds one one-way function g to produce output bits and another one-way function f to produce the next state s_t+1, with fresh entropy mixed into the state whenever it is available.|600](../../../assets/elliptic-curve-cryptography/generator-loop.webp)

The generator keeps a secret internal **state** $s$. Asked for random bits, it passes $s$ through one one-way function to produce the output, and through another to produce the next state. Both functions must be one-way. If an attacker could work back from the output to the state, they could run the generator forward themselves and predict everything it will ever produce. Hash functions are the usual choice for both.

In 2006 NIST published four generators in SP 800-90. Three were built from hash functions or block ciphers. The fourth, the **Dual Elliptic Curve Deterministic Random Bit Generator** (Dual EC DRBG), used two fixed points $P$ and $Q$ on P-256 as its one-way functions:

1. multiply the state by $P$ and keep the $x$-coordinate, $r = x([s]P)$,
2. multiply $r$ by $Q$, take the $x$-coordinate, drop its top $16$ bits, and output the remaining $240$,
3. multiply $r$ by $P$ and take the $x$-coordinate as the next state, $s' = x([r]P)$.

The selling point was that its security could be tied to the ECDLP, a problem with a well-understood difficulty, rather than to a hash function that is merely believed to be good. The costs were that it was around a thousand times slower than its hash-based siblings, and that as early as 2006 two separate papers (Gjøsteen, and Schoenmakers and Sidorenko) showed its output was measurably non-random, because dropping only $16$ bits leaves too much structure.

![Dual EC in grey: the state s times P gives r, r times Q gives x(rQ), whose top 16 bits are dropped to form the output, and r times P gives the next state. The backdoor in purple: guessing the 16 dropped bits recovers the point rQ, and multiplying it by the secret e gives rP, whose x-coordinate is the next state.|640](../../../assets/elliptic-curve-cryptography/dual-ec-backdoor.webp)

**The backdoor.** An attacker who sees one output block knows $x(rQ)$ except for $16$ bits. Trying all $2^{16} = 65536$ possibilities and keeping those that are valid $x$-coordinates on the curve leaves about $2^{15}$ candidate points for $rQ$, since about half of all $x$-values have a point above them. (The video says about ten candidates remain. It is more like thirty thousand, which is still trivial to search.) The one-way step should stop the attack here, because going from $rQ$ back to $r$ is the ECDLP.

Now suppose the two points are related by a secret number $e$, with $P = [e]Q$. Anyone who knows $e$ can multiply each candidate by it:

$$
[e]\big([r]Q\big) = [r]\big([e]Q\big) = [r]P ,
$$

and the $x$-coordinate of $[r]P$ is the generator's next state. Checking each candidate state against the next output block picks out the right one, and from then on every bit the generator will ever produce is predictable. Dan Shumow and Niels Ferguson showed this at CRYPTO 2007 using about $32$ bytes of output.

If $P$ and $Q$ were chosen independently at random, finding such an $e$ would itself be an ECDLP, and nobody could do it. The whole question is therefore who chose $P$ and $Q$, and how. The standard fixed them without explanation, and they had been supplied by the NSA. Implementations were allowed to generate their own points, but only the published ones could get FIPS 140-2 validation, which government customers required.

The rest of the story came out in 2013:

- **September 2013.** Documents leaked by Edward Snowden described an NSA programme to insert weaknesses into encryption standards, and pointed at this one. NIST advised against using Dual EC the same month, and withdrew it in 2014.
- **December 2013.** Reuters reported that the NSA had paid RSA Security 10 million US dollars to make Dual EC the default generator in its widely used BSAFE library.

Nobody outside the NSA knows whether an $e$ exists, and nobody could ever prove it from the published points, since that would mean solving the ECDLP. The consensus of the cryptographic community is to treat it as a backdoor. The lesson carries straight over to curves such as P-256. A trapdoor in public parameters can be mathematically undetectable, so parameters are only as trustworthy as the process that produced them. That is why constants that are explained, rather than merely published, are now the expectation.

:::note Sources used
| Type | Author | Resource |
|------|--------|----------|
| Video | Computerphile (Mike Pound) | [Elliptic Curves](https://youtu.be/NF1pwjL9-DE) |
| Video | Computerphile (Mike Pound) | [Elliptic Curve Back Door](https://youtu.be/nybVFJVXbww) |
| Talk | Shumow & Ferguson | [On the Possibility of a Back Door in the NIST SP800-90 Dual EC PRNG](http://rump2007.cr.yp.to/15-shumow.pdf) |
| Paper | Bernstein | [Curve25519: new Diffie-Hellman speed records](https://cr.yp.to/ecdh/curve25519-20060209.pdf) |
| Standard | NIST | [SP 800-57 Part 1, Recommendation for Key Management](https://doi.org/10.6028/NIST.SP.800-57pt1r5) |
:::
