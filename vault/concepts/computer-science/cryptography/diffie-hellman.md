---
title: Diffie-Hellman
type: concept
created: 2026-09-27
updated: 2026-09-27
tags: [security, math]
status: draft
sources: ["src:19d2a47f59"]
---

# Diffie-Hellman

> We stand today on the brink of a revolution in cryptography.
>
> — Whitfield Diffie and Martin Hellman, *New Directions in Cryptography*, 1976

**Diffie-Hellman key exchange** lets two people who have never met agree on a secret key while everything they send is read by an eavesdropper. It is the answer to the key distribution problem from [[cryptography]]: symmetric ciphers need a shared key, and until 1976 the only way to get one was to deliver it physically. Today some form of Diffie-Hellman runs at the start of practically every HTTPS connection.

The name is slightly misleading. No key is ever exchanged, since a key sent over the wire would be Eve's too. What Alice and Bob exchange are public values, which each of them combines with a private value they never reveal. Both end up computing the same number, and that number never travels anywhere. The key is created jointly rather than sent.

## Mixing paint

The idea is easiest to see with paint, where mixing two colours is easy and separating a mixture back into its ingredients is practically impossible.

![Diffie-Hellman as paint mixing: the shared yellow g is public, Alice mixes in her secret red a and Bob his secret blue b, the orange and green mixtures cross the public area, and each side adds its own secret to the other's mixture to reach the same brown g^ab, while mixing the two public mixtures gives a different olive colour.|560](../../../assets/diffie-hellman/paint-mixing.webp)

1. Alice and Bob agree in public on a starting colour, yellow. Everyone, Eve included, knows it.
2. Each picks a secret colour and never shows it to anyone: red for Alice, blue for Bob.
3. Each mixes their secret into the yellow: Alice gets orange, Bob gets green.
4. They swap the mixtures in public. Eve sees orange and green go past, but cannot unmix them to find red or blue.
5. Each adds their own secret to the mixture they received. Alice adds red to Bob's green, Bob adds blue to Alice's orange. Both now hold yellow plus red plus blue, the same brown, since the order paint is mixed in does not matter.

Eve has yellow, orange and green. The best she can do is pour orange and green together, which gives yellow plus red plus blue plus a second yellow. That is a different colour from the brown, and she has no way to take the extra yellow back out.

## The mathematics

The paint becomes arithmetic modulo a prime. The public parameters are a large prime $p$ and a small number $g$, the **generator** (the video writes $n$ for the prime). Both are either sent at the start of the exchange or, to save a message, fixed in advance by a standard that everyone uses.

1. Alice picks a random secret $a$ between $1$ and $p - 1$. Bob picks a random secret $b$.
2. Alice sends $A = g^a \bmod p$. Bob sends $B = g^b \bmod p$.
3. Alice computes $B^a \bmod p$. Bob computes $A^b \bmod p$.

Both get the same number, because raising a power to a power multiplies the exponents, and multiplication does not care about order:

$$
B^a = \left(g^b\right)^a = g^{ba} = g^{ab} = \left(g^a\right)^b = A^b \pmod p .
$$

Reducing modulo $p$ along the way does not disturb this, because [[equivalence-relations|congruence]] modulo $p$ is compatible with multiplication: the remainder of a product depends only on the remainders of its factors. The shared secret is $s = g^{ab} \bmod p$.

### The clock

Arithmetic modulo $p$ is arithmetic on a clock face with $p$ positions, numbered $0$ to $p - 1$. Counting past $p - 1$ wraps round to $0$. Raising $g$ to higher and higher powers walks round this clock, and the walk jumps about with no visible pattern.

![The powers of 5 modulo 23 on a 23-hour clock: each hop multiplies by 5 and wraps around, so successive powers land in scattered positions, and after 22 hops the walk returns to 1.|440](../../../assets/diffie-hellman/clock-exponentiation.webp)

That scatter is the whole point. Knowing where $g^a$ landed tells you nothing about how many times the walk went round the clock to get there, so it tells you nothing useful about $a$.

### Why Eve is stuck

Eve knows $p$, $g$, $A$ and $B$. The obvious thing to do with two public values is to combine them, but multiplying them adds the exponents instead of multiplying them:

$$
A \cdot B = g^a \cdot g^b = g^{a+b} \neq g^{ab} .
$$

With small numbers the difference is plain: $\left(2^2\right)^3 = 2^6 = 64$, while $2^2 \cdot 2^3 = 2^5 = 32$. On a clock, $g^{a+b}$ and $g^{ab}$ land at unrelated positions, and in cryptography an answer that is nearly right is as useless as one that is completely wrong.

So Eve has to recover $a$ from $A$ (or $b$ from $B$). Finding the exponent $a$ with $g^a \equiv A \pmod p$ is the **discrete logarithm problem**. Over the real numbers a logarithm is easy to compute, but on the clock the wrap-around destroys the order that makes it easy, and the obvious method is brute force: try $a = 1, 2, 3, \ldots$ until $g^a$ hits $A$.

:::example A small exchange
Take $p = 23$ and $g = 5$. Alice picks $a = 6$ and Bob picks $b = 15$.

$$
\begin{aligned}
A &= 5^{6} \bmod 23 = 15625 \bmod 23 = 8, \\
B &= 5^{15} \bmod 23 = 19, \\
\text{Alice: } B^a &= 19^{6} \bmod 23 = 2, \\
\text{Bob: } A^b &= 8^{15} \bmod 23 = 2 .
\end{aligned}
$$

They share $s = 2$. Eve, multiplying what she saw, gets $8 \cdot 19 = 152 \equiv 14 \pmod{23}$, which is $g^{a+b} = 5^{21}$, a different position on the clock.

Here the clock has only $23$ positions, so Eve can simply try all the exponents. The powers of $5$ repeat every $22$ steps (the clock figure above is exactly this cycle), so $a = 6$, $a = 28$ and $a = 50$ all give $A = 8$. Your notes ask whether these multiple solutions help. They do not hurt Eve, since any of them works: $B^{28} = 5^{15 \cdot 28} = 5^{15 \cdot 6} \cdot 5^{15 \cdot 22} \equiv 2 \cdot 1 = 2$. But they do not help her either. The hard part is finding even one, and on a clock with $2^{2048}$ positions there is nowhere to start.
:::

The asymmetry between the two directions is what makes the scheme work. Computing $g^a \bmod p$ is fast even for a $2048$-bit exponent, because repeated squaring reaches $g^{2}, g^{4}, g^{8}, \ldots$ in one step each, and about $2 \log_2 a$ multiplications suffice, around $4000$ for a $2048$-bit $a$. Undoing it by brute force takes up to $p - 1$ tries, about $2^{2048}$.

Better attacks than brute force do exist. The best, the number field sieve, runs in sub-exponential time, which is why $p$ has to be $2048$ to $4096$ bits long rather than the $128$ bits a symmetric key needs. A larger $p$ buys security but costs computation, so the size is a trade-off. No one has proved the discrete logarithm problem is hard at all. Its security, like that of factoring for RSA below, rests on decades of failed attempts, and neither problem is believed to be [[np-completeness|NP-complete]].

Finally, the shared number $s$ is not used as a key directly. It is passed through a [[cryptographic-hash-functions|hash]], usually together with values from the session, to derive keys of exactly the right length for a symmetric cipher such as AES.

## The man in the middle

Diffie-Hellman defeats an eavesdropper. It does nothing against an attacker who controls the network, because nothing in a number like $g^b$ says who produced it.

![Eve sits between Alice and Bob: she intercepts Alice's g^a and answers with her own g^s, then sends g^s on to Bob and receives his g^b, ending with the key g^as shared with Alice and the key g^sb shared with Bob.|600](../../../assets/diffie-hellman/man-in-the-middle.webp)

1. Alice sends $g^a$, meant for Bob. Eve intercepts it and does not pass it on.
2. Eve picks her own secret $s$ and replies with $g^s$. To Alice this looks exactly like Bob's answer, and she computes the key $g^{as}$.
3. Eve starts a second exchange with Bob, pretending to be Alice. She sends $g^s$, Bob replies with $g^b$, and both compute $g^{sb}$.

Eve now shares one key with Alice and another with Bob, and each of them believes they are talking to the other. Every message Alice sends, Eve decrypts with $g^{as}$, reads, changes if she likes, re-encrypts with $g^{sb}$ and forwards. Your notes ask how Bob could show a message is really from him, or whether that just follows from the shared secret. It does not follow. Diffie-Hellman gives Alice a secret shared with *whoever answered*, and on its own it cannot say who that was. Proving identity needs something Eve cannot fake, which is what signatures provide, and signatures need a scheme such as RSA.

## RSA

**RSA**, published in 1977 by Ron Rivest, Adi Shamir and Leonard Adleman, is the other founding public-key system, and it rests on a different hard problem. Multiplying two primes is easy: $7 \times 13 = 91$. Going back from $91$ to $7$ and $13$ is **factoring**, and although it is instant for $91$, nobody knows how to do it quickly when the number has hundreds of digits. The RSA key in a typical web server's certificate has a $2048$-bit modulus, a number of about $617$ decimal digits, which is the product of two secret primes of roughly half that length each.

(In this section $p$ and $q$ name RSA's two secret primes. They are unrelated to the Diffie-Hellman prime above.)

To make a key pair:

1. Pick two large primes $p$ and $q$ and multiply them to get the **modulus** $n = pq$.
2. Compute $\varphi = (p - 1)(q - 1)$.
3. Pick a public exponent $e$ that shares no factor with $\varphi$. In practice almost everyone uses $e = 65537$.
4. Compute the private exponent $d$, the number with $e d \equiv 1 \pmod{\varphi}$. The extended Euclidean algorithm finds it quickly.

The public key is $(n, e)$ and the private key is $d$. Encryption and decryption are both exponentiation on the clock with $n$ positions:

$$
c = m^{e} \bmod n, \qquad m = c^{d} \bmod n .
$$

:::example Encrypting 18 on a 91-hour clock
Take $p = 7$ and $q = 13$, so $n = 91$ and $\varphi = 6 \cdot 12 = 72$. Choose $e = 5$, which shares no factor with $72$. The private exponent is $d = 29$, because $5 \cdot 29 = 145 = 2 \cdot 72 + 1$, so $5 \cdot 29 \equiv 1 \pmod{72}$.

To encrypt the message $m = 18$, compute $18^{5} \bmod 91 = 44$. To decrypt, compute $44^{29} \bmod 91 = 18$, and the message is back. It is not a coincidence of $18$: every $m$ from $0$ to $90$ survives the round trip.
:::

The video phrases step 3 as picking a prime that does not divide $72$. That works, but the actual requirement is weaker: $e$ must share no factor with $\varphi$, prime or not, since that is exactly when the inverse $d$ exists.

**Why decryption undoes encryption.** Decrypting computes $(m^{e})^{d} = m^{ed}$, and $e d = 1 + k\varphi$ for some whole number $k$. So $ed - 1$ is a multiple of $p - 1$, and also a multiple of $q - 1$. Look at the prime $p$ first. If $p$ does not divide $m$, **Fermat's little theorem** says $m^{p-1} \equiv 1 \pmod p$, so

$$
m^{ed} = m \cdot \left(m^{p-1}\right)^{k(q-1)} \equiv m \cdot 1 = m \pmod p .
$$

If $p$ does divide $m$, both sides are $0$ modulo $p$, so the congruence holds anyway. The same argument works for $q$. A number congruent to $m$ modulo both $p$ and $q$ is congruent to $m$ modulo $pq = n$, because the difference is divisible by both primes and therefore by their product. So $m^{ed} \equiv m \pmod n$.

**Why it is secure.** The public key is $n$ and $e$. To find $d$, you need $\varphi = (p-1)(q-1)$, and computing $\varphi$ requires $p$ and $q$, which means factoring $n$. The owner generated $p$ and $q$ and multiplied them, which is the easy direction. Everyone else is left with the hard one.

RSA works in both directions, which is what the two-direction picture on [[cryptography]] was describing. Encrypting with $e$ can only be undone with $d$, and something made with $d$ can be checked by anyone holding $e$. Textbook RSA as written here is not safe to use directly, though. It is deterministic, so the same message always encrypts to the same ciphertext, and $0$ and $1$ encrypt to themselves under every key. Real systems pad the message first, with OAEP for encryption and PSS for signatures.

### RSA and Diffie-Hellman compared

Your notes ask how the two differ. They solve different problems, which is why real protocols use both.

| | Diffie-Hellman | RSA |
| --- | --- | --- |
| What it does | two parties jointly create a shared secret | encrypt to the key's owner, and sign messages anyone can check |
| Hard problem | the discrete logarithm | factoring $n = pq$ |
| Keys | usually fresh for every session | one long-lived key pair, typically kept for a year or two |
| Interaction | both parties must take part | anyone can encrypt to a published key without a reply |
| Proves identity | no | yes, through signatures |

## Digital signatures

A **digital signature** is the general form of "encrypt with the private key". The signer uses the private key to produce a signature $\sigma$ on a document, and a **verifier** uses the matching public key to check that $\sigma$ belongs to that document. Only the private key's owner can produce a signature that verifies, and changing the document by a single bit makes the signature fail.

Signing the raw document with RSA has three problems:

- **long documents are slow.** A gigabyte file would need millions of RSA operations,
- **short messages are weak.** The message $1$ encrypts to $1$ under every key, since $1^d = 1$, and small messages have similar algebraic shortcuts,
- **pieces can be rearranged.** A long document has to be split into blocks and each block signed, and then an attacker can reorder or drop signed blocks and every block still verifies.

The fix is to sign a [[cryptographic-hash-functions|hash]] of the document instead. SHA-256 turns any document, long or short, into exactly $256$ bits. The hash is padded out to the size RSA expects and then signed:

$$
\sigma = \mathrm{Sign}_{\mathit{sk}}\big(\mathrm{pad}(h(\text{document}))\big).
$$

The verifier recomputes $\mathrm{pad}(h(\text{document}))$ from the document it received and checks it against what the public key recovers from $\sigma$. For RSA that recovery is $\sigma^{e} \bmod n$.

![The signer hashes the document, pads the hash and signs it with the private key to get the signature. The verifier hashes and pads the received document the same way, runs the verification with the public key on the signature, and checks the two agree.|620](../../../assets/diffie-hellman/digital-signature.webp)

The padding follows a formal scheme, usually **RSA-PSS** (the probabilistic signature scheme), which mixes in a random **salt** so that signing the same document twice gives two different signatures. The salt is not a secret. It exists to close off algebraic attacks on the structure of the padded value.

Signing a hash makes the signature exactly as strong as the hash. Anyone who can find two documents with the same hash can move a signature from one to the other, which is why a broken hash is a broken signature scheme. Other signature schemes, DSA and its elliptic-curve version ECDSA, sign a hash the same way, but their verification is an equation check rather than a decryption, so the "encrypt with the private key" picture applies only to RSA.

### Certificates

A signature only proves something if the verifier has the right public key. If Eve can hand Alice a public key labelled "Bob", every signature Eve makes will verify as Bob's. A **certificate** solves this by binding a name to a public key: it contains a server's name, its public key and a validity period, all signed by a **certificate authority** (CA). A browser or operating system ships with the public keys of over a hundred trusted root CAs, and checks a server's certificate exactly as above: hash the certificate's contents, pad, and verify the CA's signature. The whole system of CAs, certificates and the chains of signatures between them is **public key infrastructure** (PKI).

## Authenticated key exchange

Signatures close the hole the man in the middle used. Bob, the server, has a long-term RSA key pair whose public half is in his certificate. He sends his Diffie-Hellman value together with his certificate and a signature made with his private key.

![Alice sends g^a. Bob replies with g^b, his certificate and a signature over g^a and g^b made with his private key. Alice verifies the signature with the public key from the certificate, and only then do both compute g^ab.|600](../../../assets/diffie-hellman/signed-exchange.webp)

Alice checks the certificate, then checks the signature with the public key it contains. If Eve swaps in her own $g^s$, she needs a signature on it that verifies under Bob's public key, and she cannot make one without Bob's private key. The substitution is caught before any key is used. Real protocols sign more than $g^b$ alone. TLS 1.3 signs a hash of the whole handshake so far, including Alice's $g^a$, which ties the signature to this one session so an old signed message cannot be replayed into a new one.

This combination runs the TLS handshake behind every HTTPS connection, and IKE, the key exchange behind many VPNs. A browser's connection details show it directly: TLS 1.2 with `ECDHE_RSA` means an elliptic-curve Diffie-Hellman exchange ([[elliptic-curve-cryptography]]) authenticated by an RSA signature.

### Forward secrecy

If Bob already has an RSA key pair, Diffie-Hellman might look redundant. Alice could pick a random session key, encrypt it with Bob's public key, and send it. Older versions of TLS did exactly that, and the problem is what happens years later.

An attacker who records encrypted traffic can wait. If Bob's private key ever leaks, whether stolen from the server, handed over under legal pressure, or broken by future computing, every session key that was ever encrypted with it can be decrypted, and with them every recorded conversation. One key protects all of history.

With **ephemeral** Diffie-Hellman, Alice and Bob pick fresh $a$ and $b$ for every session and delete them afterwards. The long-term RSA key is used only to sign, never to encrypt anything. If it leaks later, an attacker can impersonate Bob in future sessions but still cannot decrypt past ones, because the numbers that made those keys no longer exist anywhere. This property is **perfect forward secrecy**, and it is why TLS 1.3 removed RSA key transport entirely.

The division of labour is then:

- ephemeral Diffie-Hellman creates a fresh shared secret for each session,
- RSA (or ECDSA) signatures prove who is on the other end,
- a hash turns the shared secret into keys,
- AES, which is far faster than RSA, encrypts the actual traffic.

:::note Sources used
| Type | Author | Resource |
|------|--------|----------|
| Video | Computerphile (Mike Pound) | [Secret Key Exchange (Diffie-Hellman)](https://youtu.be/NmM9HA2MQGI) |
| Video | Computerphile (Mike Pound) | [Diffie Hellman, the Mathematics bit](https://youtu.be/Yjrfm_oRO0w) |
| Video | Computerphile (Mike Pound) | [Key Exchange Problems](https://youtu.be/vsXMMT2CqqE) |
| Video | Computerphile (Mike Pound) | [What are Digital Signatures?](https://youtu.be/s22eJ1eVLTU) |
| Video | Computerphile (Tim Muller) | [Prime Numbers & RSA Encryption Algorithm](https://youtu.be/JD72Ry60eP4) |
| Paper | Diffie & Hellman | [New Directions in Cryptography](https://ee.stanford.edu/~hellman/publications/24.pdf) |
| Paper | Rivest, Shamir & Adleman | [A Method for Obtaining Digital Signatures and Public-Key Cryptosystems](https://people.csail.mit.edu/rivest/Rsapaper.pdf) |
:::
