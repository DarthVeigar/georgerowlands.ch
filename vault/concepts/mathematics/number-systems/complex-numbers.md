---
title: Complex Numbers
type: concept
created: 2026-08-10
updated: 2026-08-10
tags: [math, theory]
status: draft
sources: ["src:1d94be593a"]
---

# Complex Numbers

Every extension in the chain of [[number-sets]] was forced by an operation that kept escaping the set. Subtraction pushed $\mathbb{N}$ to $\mathbb{Z}$, division pushed $\mathbb{Z}$ to $\mathbb{Q}$, and the diagonal of a unit square pushed $\mathbb{Q}$ to $\mathbb{R}$. One equation still has no solution:

$$
x^2 = -1
$$

because the square of a real number is never negative, as shown on [[real-numbers]]. The last extension invents a number whose square is $-1$ and finds that, unlike the earlier steps, this one ends the process for good.

## The imaginary unit

The **imaginary unit** $i$ is defined by

$$
i^2 = -1
$$

and is commonly introduced as $i = \sqrt{-1}$, which is the right idea and slightly dangerous notation.

:::warning
The identity $\sqrt{a}\sqrt{b} = \sqrt{ab}$ holds for non-negative reals and fails once negatives are allowed. Applying it blindly gives

$$
-1 = i^2 = \sqrt{-1}\sqrt{-1} = \sqrt{(-1)(-1)} = \sqrt{1} = 1
$$

The defining property is $i^2 = -1$, and the square-root notation is safe only in the direction it is used below, namely $\sqrt{-c} = \sqrt{c}\,i$ for $c > 0$, which is a definition rather than a consequence.
:::

### Powers of the imaginary unit

Powers of $i$ cycle with period four:

$$
\begin{align*}
i &= i \\
i^2 &= -1 \\
i^3 &= i^2 \cdot i = -i \\
i^4 &= i^2 \cdot i^2 = (-1)(-1) = 1 \\
i^5 &= i^4 \cdot i = i
\end{align*}
$$

Once $i^4 = 1$, multiplying by four more factors changes nothing, so only the exponent modulo 4 matters:

$$
i^{k + 4n} = i^k \quad \text{for all } k, n \in \mathbb{Z}
$$

This is congruence modulo 4 from [[equivalence-relations]] appearing in the exponent, and it reduces any power to one of four cases. For instance $i^{69} = i^{1 + 4 \cdot 17} = i$.

:::example
Quadratics with no real roots now have solutions.

$$
\begin{align*}
x^2 + 4 &= 0 \\
x^2 &= -4 \\
x_{1,2} = \pm\sqrt{-4} = \pm\sqrt{4}\sqrt{-1} &= \pm 2i
\end{align*}
$$

Completing the square handles the general case:

$$
\begin{align*}
x^2 + x + 1 &= 0 \\
\left(x + \tfrac{1}{2}\right)^2 + \tfrac{3}{4} &= 0 \\
\left(x + \tfrac{1}{2}\right)^2 &= -\tfrac{3}{4} \\
x + \tfrac{1}{2} &= \pm\sqrt{-\tfrac{3}{4}} \\
x_{1,2} &= -\tfrac{1}{2} \pm \tfrac{\sqrt{3}}{2}\,i
\end{align*}
$$

The two roots are conjugates of each other, which is no accident: a polynomial with real coefficients always has its non-real roots in conjugate pairs.
:::

## Cartesian form

A **complex number** is

$$
z = a + bi \quad \text{with } a, b \in \mathbb{R}
$$

where $a$ is the **real part** and $b$ the **imaginary part**, written $a = \mathrm{Re}(z)$ and $b = \mathrm{Im}(z)$. Note that the imaginary part is the real number $b$, not $bi$. This way of writing $z$ is the **Cartesian form**, also called the arithmetic or algebraic form. The set of all of them is

$$
\mathbb{C} = \{z \mid z = a + bi \text{ with } a, b \in \mathbb{R}\}
$$

Every real $r$ is the complex number $r + 0i$, so $\mathbb{R} \subset \mathbb{C}$ and the extension loses nothing.

Two complex numbers are equal exactly when both parts match, which is what makes the two coefficients independent coordinates:

$$
a + bi = c + di \iff a = c \land b = d
$$

## Arithmetic

### Addition and subtraction

Real and imaginary parts are combined separately, since $i$ behaves as a symbol that is carried along:

$$
(a + bi) \pm (c + di) = (a \pm c) + (b \pm d)i
$$

:::example
$$
\begin{align*}
(1 + 2i) + (4 + 5i) &= 5 + 7i \\
(1 - 2i) + (-4 + 5i) &= -3 + 3i \\
(1 + 2i) - (4 + 5i) &= -3 - 3i
\end{align*}
$$
:::

### Multiplication

Expand as usual and then use $i^2 = -1$ to collapse the one term that leaves the pattern:

$$
\begin{align*}
z_1 z_2 = (a + bi)(c + di) &= ac + adi + bci + bd\,i^2 \\
&= ac + adi + bci - bd \\
&= (ac - bd) + (ad + bc)i
\end{align*}
$$

so

$$
(a+bi)(c+di) = (ac - bd) + (ad + bc)i
$$

:::example
$$
\begin{align*}
(1 + 2i)(3 - 4i) &= \big(3 - (2)(-4)\big) + \big((1)(-4) + (2)(3)\big)i = 11 + 2i \\
(7 + 0i)(-8 + 0i) &= -56 + 0i \\
(a + bi)(a - bi) &= a^2 + b^2
\end{align*}
$$

The second line confirms that multiplying two reals inside $\mathbb{C}$ gives the real answer, so the old arithmetic survives. The third is the one to remember: a number times its conjugate is real, which is what makes division possible.
:::

### Powers

Since multiplication works, so do powers, and the binomial theorem from [[binomial-coefficient]] applies unchanged:

$$
(a + bi)^n = \sum_{k=0}^{n} \binom{n}{k} a^{n-k}(bi)^k
$$

:::example
$$
\begin{align*}
(1+2i)^5 &= \sum_{k=0}^{5}\binom{5}{k} 1^{5-k}(2i)^k \\
&= 1 + 5(2i) + 10(2i)^2 + 10(2i)^3 + 5(2i)^4 + (2i)^5 \\
&= 1 + 10i - 40 - 80i + 80 + 32i \\
&= 41 - 38i
\end{align*}
$$

Each power of $2i$ was reduced using the four-step cycle, so $(2i)^2 = -4$, $(2i)^3 = -8i$, $(2i)^4 = 16$ and $(2i)^5 = 32i$. This is already tedious at $n = 5$, and the polar form below replaces it with one line.
:::

### Conjugation

Two complex numbers differing only in the sign of the imaginary part are **complex conjugates**:

$$
z = a + bi
\qquad\qquad
\bar{z} = a - bi
$$

### Division

Division has an unwanted $i$ in the denominator, and conjugation removes it. Multiplying numerator and denominator by the conjugate of the denominator makes that denominator real, using $(c+di)(c-di) = c^2 + d^2$:

$$
\begin{align*}
\frac{z_1}{z_2} = \frac{z_1 \bar{z_2}}{z_2 \bar{z_2}}
&= \frac{a+bi}{c+di}\cdot\frac{c-di}{c-di}
= \frac{(ac + bd) + (bc - ad)i}{c^2 + d^2} \\
&= \frac{ac+bd}{c^2+d^2} + \frac{bc-ad}{c^2+d^2}\,i
\end{align*}
$$

This is the same trick as rationalizing a denominator, and it shows that $\mathbb{C}$ is closed under division by anything non-zero, so it is a field in the sense of [[algebraic-structures]].

## The complex plane

A complex number $z = a + bi$ is determined by the ordered pair $(a,b)$, so the map

$$
f: \mathbb{C} \to \mathbb{R}^2, \quad a + bi \mapsto (a,b)
$$

is a bijection onto the plane. Drawing complex numbers this way gives the **complex plane**, also called the Gaussian plane, with the real part on the horizontal axis and the imaginary part on the vertical one.

![One complex number is two real coordinates: $z = a + bi$ sits where its real and imaginary parts put it, which is why the complex numbers fill a plane rather than extending the real line.|420](../../../assets/complex-numbers/gaussian-plane.webp)

:::warning
Complex numbers are drawn as arrows, and they are not [[vectors]]. The picture is the same and the operations are not: two complex numbers can be multiplied and divided by each other, while two vectors in $\mathbb{R}^2$ cannot. The arrow is a phasor, and the resemblance holds only for addition.
:::

### Modulus

The **modulus** $|z|$ is the distance from the origin to the point $(a,b)$, which is the length of the arrow:

$$
|z| = |a+bi| = \sqrt{a^2 + b^2} = \sqrt{z\bar{z}}
$$

The second form follows from $z\bar{z} = a^2 + b^2$ computed above, and it is the more useful one in algebra. For a real number this is exactly the [[absolute-value]], since $b = 0$ leaves $\sqrt{a^2} = |a|$.

:::example
$$
|1 - 2i| = \sqrt{1^2 + (-2)^2} = \sqrt{5}
$$
:::

### Argument

The **argument** $\arg(z)$ is the angle from the positive real axis to the arrow, measured counterclockwise. Recovering it from the coordinates needs cases, because $\arctan$ only covers half the plane:

$$
\arg(a + bi) =
\begin{cases}
\arctan\left(\frac{b}{a}\right) & a > 0 \\
\pi + \arctan\left(\frac{b}{a}\right) & a < 0 \\
\frac{\pi}{2} & a = 0,\ b > 0 \\
-\frac{\pi}{2} & a = 0,\ b < 0 \\
\text{undefined} & a = 0,\ b = 0
\end{cases}
$$

The origin has no argument, since an arrow of zero length points nowhere. A shorter but less common formulation uses $r = |z|$ and splits on the sign of the imaginary part instead:

$$
\varphi = \arg(a+bi) =
\begin{cases}
\arccos\left(\frac{a}{r}\right) & b \geq 0 \\
-\arccos\left(\frac{a}{r}\right) & b < 0
\end{cases}
$$

:::example
$$
\arg(1 - 2i) = \arctan(-2) \approx -1.1071 \text{ rad} = -1.1071 \cdot \frac{180}{\pi} \approx -63.43^\circ
$$
:::

The argument is only defined up to multiples of $2\pi$, since turning a full circle returns to the same point. Restricting it to $[0, 2\pi)$ or to $(-\pi, \pi]$ gives the principal argument, and which convention is in force has to be stated.

### Polar form

The modulus and argument are polar coordinates for the same point, and converting back gives a second way to write any complex number.

![The same point pinned down by length and direction instead of two coordinates: $r$ says how far from the origin, $\varphi$ at what angle. This is the form in which multiplying becomes easy.|420](../../../assets/complex-numbers/polar-coordinates.webp)

Reading the components off the triangle gives $a = r\cos\varphi$ and $b = r\sin\varphi$, so

$$
z = r\big(\cos\varphi + i\sin\varphi\big) = r\,\mathrm{cis}(\varphi)
$$

with $r = |z| \in \mathbb{R}_{0}^{+}$ and $\varphi = \arg(z)$. This is the **polar form**, also called the goniometric or trigonometric form, and $\mathrm{cis}$ is shorthand for "cosine plus i sine".

:::example
$$
\begin{align*}
z &= 1 + \sqrt{3}\,i \\
r = |z| = \sqrt{1 + 3} = 2, \quad &\varphi = \arg(z) = \arctan(\sqrt{3}) = \frac{\pi}{3} \\
z &= 2\left(\cos\tfrac{\pi}{3} + i\sin\tfrac{\pi}{3}\right) = 2\,\mathrm{cis}\!\left(\tfrac{\pi}{3}\right)
\end{align*}
$$
:::

## Operations as geometry

Each operation defined algebraically above has a geometric meaning in the plane, and for multiplication and division the geometric view is far easier to compute with.

### Conjugation and negation

![Two different ways to move $z$: conjugation flips it across the real axis, negation turns it half way around the origin. Both leave the modulus alone, and doing either twice returns $z$.|440](../../../assets/complex-numbers/conjugate-and-negation.webp)

Conjugation flips the sign of the imaginary part, so it is a reflection in the real axis. Negation flips both parts, so it is a point reflection through the origin.

### The parallelogram rule

![Complex numbers add like arrows, tip to tail, so the sum closes the parallelogram from the origin. The difference is the other diagonal, which is why $z_1 - z_2$ measures the gap between the two numbers.|440](../../../assets/complex-numbers/addition-and-subtraction.webp)

Addition combines the parts separately, which is the parallelogram rule. This is the one operation that looks like vector arithmetic. It is also the operation the polar form is bad at, since there is no simple formula for the modulus and argument of a sum, so sums are computed in Cartesian form.

### Rotation-scaling

In polar form, multiplication becomes strikingly simple. Expanding the product and applying the angle-addition identities for sine and cosine:

$$
\begin{align*}
z_1 z_2 &= r_1\big(\cos\varphi_1 + i\sin\varphi_1\big)\, r_2\big(\cos\varphi_2 + i\sin\varphi_2\big) \\
&= r_1 r_2 \Big[\big(\cos\varphi_1\cos\varphi_2 - \sin\varphi_1\sin\varphi_2\big) + i\big(\cos\varphi_1\sin\varphi_2 + \sin\varphi_1\cos\varphi_2\big)\Big] \\
&= r_1 r_2 \big(\cos(\varphi_1 + \varphi_2) + i\sin(\varphi_1+\varphi_2)\big) \\
&= r_1 r_2\,\mathrm{cis}(\varphi_1 + \varphi_2)
\end{align*}
$$

so **moduli multiply and arguments add**:

$$
z_1 z_2 = \big(r_1\,\mathrm{cis}\,\varphi_1\big)\big(r_2\,\mathrm{cis}\,\varphi_2\big) = r_1 r_2\,\mathrm{cis}(\varphi_1 + \varphi_2)
$$

![Multiplication acts on the polar form: lengths multiply and angles add, so the product's arc reaches exactly as far as the two factors' arcs together. Every product is a rotation plus a scaling.|440](../../../assets/complex-numbers/multiplication.webp)

Geometrically, multiplying by $z_2 = s\,\mathrm{cis}(\alpha)$ stretches an arrow by the factor $s$ and rotates it counterclockwise by $\alpha$. That combined action is called a rotation-scaling.

This is what the four-cycle of $i$ was all along. Since $i = 1\,\mathrm{cis}\!\left(\tfrac{\pi}{2}\right)$, multiplying by $i$ leaves lengths alone and turns by a quarter of a full circle, so four of them return to where they started.

![$i^2 = -1$ made geometric: multiplying by $i$ is a quarter turn, so two turns land on $-1$ and four return to $1$, and the powers of $i$ cycle forever through the same four values.|400](../../../assets/complex-numbers/powers-of-i.webp)

:::example
Two special cases are worth seeing.

Multiplying by the conjugate, where $z_2 = \bar{z_1} = r\,\mathrm{cis}(-\varphi)$, cancels the angles entirely:

$$
z_1\bar{z_1} = r\,\mathrm{cis}(\varphi)\cdot r\,\mathrm{cis}(-\varphi) = r^2\,\mathrm{cis}(0) = r^2
$$

which recovers $z\bar{z} = |z|^2$ geometrically.

Multiplying by a number of modulus 1, where $z_2 = 1\,\mathrm{cis}(\alpha)$, changes nothing but the angle:

$$
z_1 z_2 = r\,\mathrm{cis}(\varphi + \alpha)
$$

so the unit-modulus complex numbers act as pure rotations of the plane. This is why complex multiplication is the compact way to write a two-dimensional rotation, and it is the same rotation that appears block by block in the rotary embeddings of [[positional-encoding]].
:::

### Reversing a rotation-scaling

Division reverses multiplication, so moduli divide and arguments subtract:

$$
\frac{z_1}{z_2} = \frac{r_1\,\mathrm{cis}(\varphi_1)}{r_2\,\mathrm{cis}(\varphi_2)} = \frac{r_1}{r_2}\,\mathrm{cis}(\varphi_1 - \varphi_2)
$$

![Division undoes the multiplication rule: lengths divide and angles subtract, so the quotient's arc is the gap between the two arguments rather than their sum.|440](../../../assets/complex-numbers/division.webp)

Compared with the conjugate trick in Cartesian form, this is one line instead of four.

## De Moivre's theorem

### Raising to a power

Repeating the multiplication rule with $z_1 = z_2 = z$ squares the modulus and doubles the argument:

$$
z^2 = \big(r\,\mathrm{cis}\,\varphi\big)^2 = r \cdot r\,\mathrm{cis}(\varphi + \varphi) = r^2\,\mathrm{cis}(2\varphi)
$$

and repeating gives **de Moivre's theorem**, valid for every integer $n$:

$$
z^n = \big(r\,\mathrm{cis}\,\varphi\big)^n = r^n\,\mathrm{cis}(n\varphi)
$$

This is the one-line replacement for the binomial expansion above. Raising to a power now costs one real power and one multiplication of an angle.

### Roots

Roots are where complex numbers stop resembling real ones. Over $\mathbb{R}$ the equation $x^4 = 1$ has the two solutions $\pm 1$. Over $\mathbb{C}$ it has four: $1, -1, i, -i$. So a $\pm$ sign is no longer enough to write down all the roots, and the extra solutions come from the periodicity of the argument.

The trick is to remember that $\varphi$ and $\varphi + 2\pi k$ describe the same number but divide differently. Writing $\sqrt[n]{\,\cdot\,}$ as the power $\tfrac{1}{n}$ and carrying the periodicity through gives the $n$ distinct roots

$$
z_k = \sqrt[n]{r}\;\mathrm{cis}\!\left(\frac{\varphi}{n} + \frac{2\pi}{n}k\right), \qquad k = 0, 1, \ldots, n-1
$$

Beyond $k = n-1$ the values repeat, since the added angle has then completed a full turn. All $n$ roots have the same modulus $\sqrt[n]{r}$ and are spaced evenly by $\tfrac{2\pi}{n}$, so they sit at the vertices of a regular $n$-gon centered at the origin.

![All $n$ roots share one modulus, so they lie on one circle, and their arguments differ by $\tfrac{2\pi}{n}$, so they are evenly spaced: taking roots turns one number into the corners of a regular $n$-gon.|420](../../../assets/complex-numbers/nth-roots.webp)

:::example
Solve $z^2 = i$.

First write the right-hand side in polar form: $i = 0 + 1i = 1\,\mathrm{cis}\!\left(\tfrac{\pi}{2}\right)$. With $n = 2$, $r = 1$ and $\varphi = \tfrac{\pi}{2}$:

$$
\begin{align*}
z_0 &= 1\,\mathrm{cis}\!\left(\tfrac{\pi}{4}\right) \\
z_1 &= 1\,\mathrm{cis}\!\left(\tfrac{\pi}{4} + \pi\right) = 1\,\mathrm{cis}\!\left(\tfrac{5\pi}{4}\right)
\end{align*}
$$

The two roots are opposite each other on the unit circle, which is the two-vertex case of the regular polygon.
:::

## Exponential form

The polar form suggests that something exponential is going on, since multiplying numbers adds their angles, and that is exactly the behavior of an exponent. Making it precise needs the power series of the three functions involved:

$$
e^{x} = \sum_{n=0}^{\infty}\frac{x^n}{n!}
\qquad
\cos x = \sum_{n=0}^{\infty}\frac{(-1)^n x^{2n}}{(2n)!}
\qquad
\sin x = \sum_{n=0}^{\infty}\frac{(-1)^n x^{2n+1}}{(2n+1)!}
$$

Substituting $ix$ into the first series makes the powers of $i$ cycle through $1, i, -1, -i$, which alternates the signs and splits the terms into those with even exponents and those with odd ones. The even ones are real and reassemble into $\cos x$, the odd ones carry a factor of $i$ and reassemble into $\sin x$. The result is **Euler's formula**:

$$
e^{ix} = \cos x + i\sin x = \mathrm{cis}(x)
$$

so the shorthand $\mathrm{cis}$ was an exponential all along, and every complex number can be written in **exponential form**:

$$
z = re^{i\varphi}
$$

Read geometrically, $e^{i\varphi}$ traces the unit circle as $\varphi$ runs over the reals, which answers what the circle has to do with complex numbers. Multiplying by it moves a point around that circle, and every rule above becomes an exponent rule: $e^{i\varphi_1}e^{i\varphi_2} = e^{i(\varphi_1+\varphi_2)}$ is the statement that arguments add, and $(e^{i\varphi})^n = e^{in\varphi}$ is de Moivre's theorem.

![Euler's formula read off a moving point: as $\varphi$ grows, $e^{i\varphi}$ travels the unit circle with real part $\cos\varphi$ and imaginary part $\sin\varphi$, and after $2\pi$ it is back where it started.|420](../../../assets/complex-numbers/euler-circle.webp)

### Logarithms

With an exponential form available, logarithms follow. Taking the logarithm of $z = re^{i\varphi}$ splits the product into a sum:

$$
\ln(z) = \ln\!\big(re^{i\varphi}\big) = \ln(r) + i\varphi
$$

so the real part of the answer is the logarithm of the modulus and the imaginary part is the argument.

:::warning
Because the argument is only defined up to $2\pi$, so is the logarithm: $\ln(z) = \ln(r) + i(\varphi + 2\pi k)$ for every integer $k$. The complex logarithm is therefore multi-valued, and fixing a range for the argument selects a principal branch. Identities such as $\ln(z_1 z_2) = \ln(z_1) + \ln(z_2)$ hold only up to a multiple of $2\pi i$.
:::

:::example
Take $z = -5 + 5i$. Its modulus is $\sqrt{50} = 5\sqrt{2}$ and its argument is $\tfrac{3\pi}{4}$, so $z = 5\sqrt{2}\,e^{i\frac{3\pi}{4}}$ and

$$
\begin{align*}
\ln(z) &= \ln\!\big(5\sqrt{2}\,e^{i\frac{3\pi}{4}}\big) \\
&= \ln\!\big(5\sqrt{2}\big) + \ln\!\big(e^{i\frac{3\pi}{4}}\big) \\
&= \ln\!\big(5\sqrt{2}\big) + i\tfrac{3\pi}{4}
\end{align*}
$$

Another base needs the usual change of base. For $\log_2\!\big(\sqrt{2} - \sqrt{2}i\big)$, convert first: the modulus is $\sqrt{2 + 2} = 2$ and the argument is $\tfrac{7\pi}{4}$, so the number is $2e^{i\frac{7\pi}{4}}$ and

$$
\log_2\!\big(2e^{i\frac{7\pi}{4}}\big) = \frac{\ln\!\big(2e^{i\frac{7\pi}{4}}\big)}{\ln 2} = \frac{\ln 2 + i\frac{7\pi}{4}}{\ln 2} = 1 + i\,\frac{7\pi}{4\ln 2}
$$

Negative numbers finally acquire logarithms too. Writing $-1 = e^{i\pi}$ gives

$$
\ln(-1) = \ln\!\big(e^{i\pi}\big) = i\pi
$$

which is impossible over the reals and routine here. Setting $\varphi = \pi$ in Euler's formula is also where $e^{i\pi} + 1 = 0$ comes from.
:::

### Complex exponents

The exponential form also gives meaning to a complex exponent. Splitting the exponent into its parts:

$$
e^{z} = e^{a + bi} = e^{a}e^{bi} = e^{a}\,\mathrm{cis}(b)
$$

so the real part sets the modulus and the imaginary part sets the argument.

:::example
$$
e^{1 + i\pi} = e\,\mathrm{cis}(\pi) = -e
$$

An arbitrary base is handled by rewriting it as an exponential first:

$$
2^{i} = e^{\ln(2^{i})} = e^{i\ln 2} = \mathrm{cis}(\ln 2)
$$

which is a point on the unit circle, at an angle of $\ln 2$ radians.
:::

## Why the extension stops here

Each earlier extension was forced by an operation escaping the set, and $\mathbb{C}$ is where that stops. The **fundamental theorem of algebra** says every non-constant polynomial with complex coefficients has a complex root, so $\mathbb{C}$ is algebraically closed and no polynomial equation can push beyond it. Solving $x^2 = -1$ turned out to solve every equation of that kind at once.

The price is order. The chain $\mathbb{N} \subset \mathbb{Z} \subset \mathbb{Q} \subset \mathbb{R}$ carried the ordering $\leq$ along at every step, and $\mathbb{C}$ cannot be ordered in any way compatible with its arithmetic. Asking whether $i < 0$ has no answer, which is why inequalities and the bounds of [[supremum-and-infimum]] are statements about real numbers, and why $|z|$ rather than $z$ is what gets compared.

What carries over instead is linear algebra, where allowing complex entries is what makes eigenvalues always exist. Conjugation replaces the transpose, and the resulting Hermitian and unitary matrices take over the roles that symmetric and orthogonal matrices play over $\mathbb{R}$, as [[complex-linear-algebra]] describes.
