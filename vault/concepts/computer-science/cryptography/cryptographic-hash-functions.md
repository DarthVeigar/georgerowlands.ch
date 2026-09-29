---
title: Cryptographic Hash Functions
type: concept
created: 2026-09-27
updated: 2026-09-27
tags: [security, theory]
status: draft
sources: ["src:19d2a47f59"]
---

# Cryptographic Hash Functions

A **hash function** $h$ takes an input of any length, a password, a contract, a whole film, and returns a short output of fixed length, the **digest** or simply the hash. SHA-1 returns $160$ bits, SHA-256 returns $256$, however long the input.

The everyday analogy is the check digit at the end of a barcode or a credit card number. It is computed from all the other digits, so mistyping any one of them almost always produces the wrong check digit, and the mistake is caught instantly. A hash is a check digit for an entire file. Send the file and its hash separately, recompute the hash on arrival, and if the two agree the file almost certainly arrived intact.

A **cryptographic** hash function has to survive more than accidents. It has to hold up against someone actively trying to make two inputs agree, and it has to be **one-way**: given a digest, there should be no way to work back to an input that produces it.

## What a cryptographic hash has to do

The simplest hash imaginable adds up the digits: $12345$ hashes to $1 + 2 + 3 + 4 + 5 = 15$. It fails in every way that matters. Reordering the digits leaves the sum unchanged, so $54321$ collides with $12345$ (the same anagram problem that ruins summing characters on [[hash-tables]]). Changing one digit changes the sum by exactly that much, so the hash leaks what changed. And producing an input with any chosen hash is trivial, since you just write down digits that add up to it.

A useful hash therefore has three practical requirements:

- **speed.** It must process a large file in a second or two, or nobody will use it,
- **the avalanche effect.** Changing a single bit anywhere in the input, at the start, the middle or the end, should change the digest completely, with each output bit flipping with probability one half,
- **collision resistance.** Nobody should be able to find two inputs with the same digest.

Collisions certainly exist. Infinitely many possible inputs map to $2^{160}$ possible digests, so by the [[combinatorics|pigeonhole principle]] some digests are shared by many inputs. The requirement is only that they cannot be *found*. Cryptographers split this into three properties, from weakest to strongest demand on the attacker:

- **preimage resistance.** Given a digest $d$, it is infeasible to find any $x$ with $h(x) = d$. This is the one-way property,
- **second-preimage resistance.** Given an input $x$, it is infeasible to find a different $x'$ with $h(x') = h(x)$,
- **collision resistance.** It is infeasible to find any pair $x \neq x'$ with $h(x) = h(x')$, both chosen freely.

The last is the easiest to attack, because the attacker gets to choose both inputs, and this is what sets a hash's security level. Hash $k$ random inputs and there are $k(k-1)/2 \approx k^2/2$ pairs among them. Each pair collides with probability $2^{-n}$ for an $n$-bit digest, so the expected number of collisions is about

$$
\frac{k^2}{2} \cdot 2^{-n} ,
$$

which reaches one when $k \approx 2^{n/2}$. This is the **birthday bound**, named after the fact that $23$ people are enough for a shared birthday to be more likely than not. An $n$-bit hash therefore offers at most $n/2$ bits of collision resistance: $2^{80}$ work for SHA-1, $2^{128}$ for SHA-256. A hash counts as **broken** when someone finds collisions with less work than that.

### The avalanche effect

SHA-1 of `abc` and of `abd` shows what the avalanche effect looks like. The inputs differ in three bits of their last byte (`c` is `0x63` and `d` is `0x64`), and the digests differ in 93 of their 160 bits, close to the 80 a random pair would.

![The 160 bits of SHA-1 of abc and of abd drawn as two 16 by 10 grids, and a third grid marking the 93 positions where they differ, scattered with no pattern.|640](../../../assets/cryptographic-hash-functions/avalanche.webp)

```notebook cryptography/explore.ipynb
cells: avalanche
```

The digest *looks* random, but it is a deterministic function of the input: hash `abc` again and the same 160 bits come back. That combination, pseudo-random output from a fixed rule, is what lets a hash act as a fingerprint.

### How fast is too fast

The Computerphile video puts speed as a two-sided requirement: fast enough to use, but not so fast that it is easy to break. That second half needs care, because it is true for passwords and misleading for everything else.

For a sound $n$-bit hash, finding a preimage takes about $2^n$ evaluations and a collision about $2^{n/2}$, whatever the hash costs. Making the hash ten times faster makes the attack ten times cheaper, which moves $2^{80}$ to about $2^{77}$ and changes nothing. What breaks a hash is structure, a shortcut that beats the generic bound, not raw speed. So the hashes used for signatures and file checks are made as fast as possible.

Passwords are the exception, because there the inputs are not random. People choose from a few billion likely passwords, so an attacker who steals a table of password hashes simply hashes every candidate and looks for matches. Now speed is the whole game, and a fast hash is a gift to the attacker. That is why the video insists these hashes must never be used to store passwords. The famous MD5 failure is exactly this: so many sites stored unsalted MD5 hashes of passwords that typing a hash into a search engine often returns the word it came from. Nothing about MD5's collisions is involved, just a lookup table of common words. Passwords belong in deliberately slow, salted schemes such as bcrypt, scrypt or Argon2, where the **salt**, a random value stored beside each hash, makes every user's hash different and precomputed tables useless.

## Why collisions matter

If an attacker can manufacture collisions, the hash stops vouching for anything. The classic attack runs through [[diffie-hellman|digital signatures]], which sign a document's hash rather than the document. The attacker prepares two documents with the same hash, a harmless one and a harmful one, gets the victim to sign the harmless one, and then attaches the same signature to the harmful one, where it verifies perfectly.

That has happened for real, which is why the standard hashes keep being replaced:

| Hash | Digest | Published | Status |
| --- | --- | --- | --- |
| MD5 | 128 bits | 1992 | collisions found in 2004 (Wang et al.). In 2012 the Flame malware used an MD5 collision to forge a Microsoft code-signing certificate |
| SHA-1 | 160 bits | 1995 | theoretical attack in 2005, first real collision in 2017 (SHAttered, about $2^{63}$ work instead of $2^{80}$), chosen-prefix collisions in 2020 |
| SHA-2 | 224 to 512 bits | 2001 | no practical attack, the current standard |
| SHA-3 | 224 to 512 bits | 2015 | a different design, standardised as a hedge |

### Download checksums

Download pages often print a hash next to the file, as if checking it proved the software safe. It proves only that the download was not corrupted on the way. An attacker who can replace the file on the website can replace the hash printed next to it just as easily. The hash protects against accidents, not adversaries. To protect against an adversary, the hash has to come from somewhere the attacker cannot reach, or it has to be signed with a key the attacker does not have.

## Inside SHA-1

The **Secure Hash Algorithm** family comes from the US National Security Agency and is published by NIST as a federal standard. SHA-1 appeared in 1995. It follows the same design ideas as MD4 and MD5, and it replaced its short-lived predecessor SHA-0 (1993) after a weakness was found, the fix being a one-bit rotation added to the message expansion. It is broken for collisions today, but it is worth studying: MD5, SHA-1 and SHA-2 share one design, and SHA-1 shows it with the least clutter.

### The Merkle-Damgard construction

SHA-1 cannot swallow a whole file at once. It keeps a small **internal state** of $160$ bits, five $32$-bit words $H_0, \ldots, H_4$, initialised to constants fixed in the standard. The message is cut into $512$-bit blocks $M_1, \ldots, M_k$, and a **compression function** $f$ folds one block at a time into the state:

$$
H_i = f(H_{i-1}, M_i), \qquad h(M) = H_k .
$$

When the blocks run out, whatever state is left is the digest.

![The Merkle-Damgard chain: the initial state H0 enters the compression function f together with block M1, the result H1 enters the next f with M2, and so on until the last block, carrying the padding, produces the hash h(M).|620](../../../assets/cryptographic-hash-functions/merkle-damgard.webp)

This iterated shape is the **Merkle-Damgard construction**, proposed independently by Ralph Merkle and Ivan Damgard in 1989. Its selling point is a proof. If the compression function is collision-resistant, so is the whole hash, since a collision in $h$ can be traced back through the chain to a collision in some single call of $f$. All the security therefore lives in one small, fixed-size function.

### Padding

A message is rarely a whole number of blocks, so it is padded first: append a single $1$ bit, then $0$ bits until the length is $64$ bits short of a multiple of $512$, then the original message length in bits as a $64$-bit number. The three bytes of `abc` pad to one block, `61 62 63` for the letters, `80` for the $1$ bit followed by seven zeros, then zeros, then `18` in the last byte, which is $24$, the message length in bits.

```notebook cryptography/explore.ipynb
cells: sha1-padding
```

Writing the length in makes the padding unambiguous. Without it, a message ending in a $0$ bit and the same message without that bit could pad to the same blocks, a free collision. With the length appended, two different messages always give different padded inputs, which the Merkle-Damgard proof needs.

### The compression function

The compression function is where the work happens, and it is short enough to write out in full.

![Inside one compression: the five state words H0 to H4 are copied into registers a to e, stirred by 80 rounds that take in the words W0 to W79 derived from the 512-bit block, and the stirred words are added back onto the original state words mod 2^32 to give the new state.|520](../../../assets/cryptographic-hash-functions/sha1-compression.webp)

1. **Expand the block.** The $512$-bit block is read as sixteen $32$-bit words $W_0, \ldots, W_{15}$ and stretched to eighty with

   $$
   W_t = \mathrm{ROTL}^1\left(W_{t-3} \oplus W_{t-8} \oplus W_{t-14} \oplus W_{t-16}\right), \qquad 16 \leq t < 80,
   $$

   where $\oplus$ is bitwise XOR and $\mathrm{ROTL}^r$ rotates a word left by $r$ bits. Every message bit now influences many of the round inputs.
2. **Copy the state** into five working registers, $a, b, c, d, e \leftarrow H_0, H_1, H_2, H_3, H_4$.
3. **Run 80 rounds.** Round $t$ computes

   $$
   T = \mathrm{ROTL}^5(a) + f_t(b, c, d) + e + K_t + W_t
   $$

   and shifts the registers along, $e \leftarrow d$, $d \leftarrow c$, $c \leftarrow \mathrm{ROTL}^{30}(b)$, $b \leftarrow a$, $a \leftarrow T$. The bitwise function $f_t$ and the constant $K_t$ change every twenty rounds. The first twenty use a **choose** function, where each bit of $b$ picks the matching bit of $c$ or of $d$. The middle forty alternate plain XOR (**parity**) with a **majority** vote of $b$, $c$ and $d$, and the last twenty use parity again.
4. **Feed forward.** Add the stirred registers back onto the state they started from, word by word: $H_0 \leftarrow H_0 + a$, and so on to $H_4 \leftarrow H_4 + e$.

Every $+$ here is addition modulo $2^{32}$, which is simply what a $32$-bit register does when a sum overflows (the same wrap-around as [[integer-representation|two's complement]]).

```notebook cryptography/explore.ipynb
cells: sha1-compression, sha1-hash
```

The from-scratch version agrees with Python's `hashlib` on the empty message, on `abc`, and on a $4300$-byte message that needs many blocks, so the description above is complete: nothing else is hiding in SHA-1.

:::note What actually makes it one-way
It is tempting to say SHA-1 cannot be run backwards because the additions overflow and lose information, and the video says roughly that. Modular addition loses nothing on its own, though. If you know $x + y \bmod 2^{32}$ and $y$, you get $x$ back exactly. In fact the 80 rounds are invertible as they stand: given the registers after a round and the word $W_t$, the registers before it can be recovered, and run with a chosen key in place of the message the rounds make a perfectly reversible block cipher (known as SHACAL-1).

The one-way property comes from the **feed-forward** in step 4. The output is the input state plus a scrambled copy of it, $H + E_M(H)$. To undo it you would need the input $H$, which appears on both sides of the sum. Knowing the output alone leaves you nowhere to start.
:::

### SHA-2 and SHA-3

**SHA-2** keeps the same Merkle-Damgard shape with a stronger compression function and a larger state. SHA-256 has eight $32$-bit state words and $64$ rounds. SHA-512 uses $64$-bit words and $80$ rounds. The extra rounds and more complex mixing are why the attacks that broke SHA-1 have not carried over.

**SHA-3** is the odd one out. It was chosen by an open competition (the winner, Keccak, was announced in 2012 and standardised in 2015) and deliberately uses a different design, a **sponge construction** that absorbs the input into a large internal state and then squeezes the digest out, rather than chaining a compression function. It exists as insurance, so that a future flaw in the Merkle-Damgard family does not leave the world without a standard hash.

:::note Sources used
| Type | Author | Resource |
|------|--------|----------|
| Video | Computerphile (Tom Scott) | [Hashing Algorithms and Security](https://youtu.be/b4b8ktEV4Bg) |
| Video | Computerphile (Mike Pound) | [SHA: Secure Hashing Algorithm](https://youtu.be/DMtFhACPnTY) |
| Standard | NIST | [FIPS 180-4, Secure Hash Standard](https://doi.org/10.6028/NIST.FIPS.180-4) |
:::
