---
title: Cryptography
type: concept
created: 2026-09-27
updated: 2026-09-27
tags: [security]
status: draft
sources: ["src:19d2a47f59"]
---

# Cryptography

**Cryptography** is the study of communicating safely in the presence of someone who is listening, or worse, interfering. The cast is always the same. **Alice** wants to send a message to **Bob**, and **Eve** sits on the wire between them. Depending on the setting, Eve can only read what passes (an eavesdropper), or she controls the network and can drop, change and inject messages (an active attacker).

Three separate guarantees are wanted, and it helps to keep them apart because different tools provide each:

- **confidentiality.** Eve learns nothing about the message's content,
- **integrity.** If Eve changes the message in transit, Bob notices,
- **authenticity.** Bob can be sure the message came from Alice and not from someone pretending to be her.

Encryption on its own only gives the first. A lot of what follows is about the other two.

## Symmetric encryption

The oldest idea is to transform the readable message, the **plaintext** $m$, into something that looks like random noise, the **ciphertext** $c$, using a secret **key** $k$ that both ends know. An encryption function $E$ and a decryption function $D$ undo each other whenever the same key is used:

$$
c = E_k(m), \qquad D_k(c) = D_k(E_k(m)) = m .
$$

Because one key does both jobs, this is **symmetric encryption**, also called **secret-key** or **private-key cryptography**. Eve sees $c$ but, without $k$, cannot get from it back to $m$.

![Alice encrypts HELLO with the key k into the ciphertext KHOOR, Bob decrypts it with the same k back into HELLO, and Eve on the wire sees only KHOOR.|600](../../../assets/cryptography/symmetric-encryption.webp)

### The Caesar cipher

The **Caesar cipher** is the version everyone meets as a child. The key is a number $k$ between $1$ and $25$, and each letter is shifted $k$ places along the alphabet, wrapping round from Z back to A. Numbering the letters A $= 0$ to Z $= 25$,

$$
E_k(x) = (x + k) \bmod 26, \qquad D_k(y) = (y - k) \bmod 26 .
$$

:::example Shifting by three
With $k = 3$, H moves to K, E to H, L to O and O to R, so HELLO becomes KHOOR. Bob, knowing $k = 3$, shifts every letter back by three.

Eve does not know $k$, but she does not need to. There are only $25$ possible keys, so she tries them all and reads off the one shift that produces English. The same weakness sinks any cipher whose **key space**, the set of possible keys, is small enough to search.
:::

The Caesar cipher fails on key space, but a large key space alone is not enough. A cipher that maps each letter to an arbitrary other letter has $26! \approx 4 \times 10^{26}$ keys and still falls quickly to letter frequencies, since E is the most common letter in English whatever it has been mapped to. A modern cipher such as **AES** (the Advanced Encryption Standard) uses keys of $128$ or $256$ bits and is designed so that the ciphertext leaks nothing that beats trying keys, and $2^{128}$ tries is out of reach. It is also fast, which is why AES, not anything on the rest of this page, is what actually encrypts the bulk of internet traffic.

## The key distribution problem

Symmetric encryption has a chicken-and-egg problem built in. Alice and Bob need a shared key before they can talk securely, but they need a secure channel to agree on the key. Sending it in the clear hands it to Eve. The historical answer was to meet in person and swap envelopes, which is inconvenient between friends and impossible between a browser and a server it has never seen before.

It also scales badly. Every pair of people who want to talk privately needs its own key, so $n$ people need

$$
\binom{n}{2} = \frac{n(n-1)}{2}
$$

keys, which for a million users is about $5 \times 10^{11}$ secrets that each had to be delivered somehow.

## Public-key cryptography

**Public-key cryptography**, or **asymmetric encryption**, breaks the deadlock by splitting the key in two. Each person generates a **key pair**: a **public key** $\mathit{pk}$ and a **private key** $\mathit{sk}$ (s for secret). The pair is chosen cleverly so that two things hold together:

- whatever one key encrypts, only the other key decrypts,
- knowing one key does not let you work out the other.

The public key is then published as widely as possible: on a website, at the end of emails, on a **key server** that exists to store people's public keys. The private key is kept secret and never leaves its owner. With $n$ people there are now $n$ key pairs rather than $n(n-1)/2$ shared secrets, and nothing secret ever has to be sent anywhere.

The two keys can be used in either order, and the two orders give different guarantees.

![Top: HELLO encrypted with Bob's public key can only be decrypted with Bob's private key, so only Bob can read it. Bottom: HELLO encrypted with Alice's private key decrypts with her public key, which anyone has, so it proves only Alice could have written it.|600](../../../assets/cryptography/public-key-directions.webp)

- **Encrypt with the recipient's public key.** Anyone can encrypt a message to Bob with $\mathit{pk}_B$, and only Bob, holding $\mathit{sk}_B$, can decrypt it. This is confidentiality with no prior meeting.
- **Encrypt with your own private key.** This looks pointless at first, since everyone has $\mathit{pk}_A$ and can decrypt it. The point is that the decryption *works*: a message that $\mathit{pk}_A$ opens must have been made with $\mathit{sk}_A$, and only Alice has that. This is authenticity. It is also integrity, because a message altered in transit no longer decrypts to anything sensible, and Eve cannot redo the encryption without Alice's private key.

Doing both, first with $\mathit{sk}_A$ and then with $\mathit{pk}_B$, gives all three guarantees at once. Only Bob can read it, only Alice can have written it, and nobody has changed it.

### What the simple picture leaves out

The two-direction picture is the right intuition, and the Computerphile video presents it as a deliberate simplification. Four things change in practice, and each is taken up on another page.

- **Public-key operations are slow**, orders of magnitude slower than AES, so they are never used to encrypt bulk data. They are used once, at the start, to set up a symmetric key, and AES does the rest. This split is **hybrid encryption**, and [[diffie-hellman]] is the standard way to do the setup.
- **"Encrypting with the private key" is really a digital signature**, and it is only literally encryption for RSA. Other signature schemes (DSA, ECDSA) do not work by running encryption backwards at all. Signatures are also applied to a short [[cryptographic-hash-functions|hash]] of the message, not the message itself. Both points are covered in the signature section of [[diffie-hellman]].
- **A public key has to be tied to a person.** If Eve can publish her own key under Bob's name, encrypting "to Bob" encrypts to Eve. Certificates, public keys signed by an authority everyone already trusts, are the fix.
- **Long-lived keys are a liability.** A private key used for years is a single point of failure for every message it ever protected, which is why real protocols use it only to prove identity and derive fresh keys for each session.

## How the pieces fit together

Every HTTPS connection uses all of this at once, and its **cipher suite**, the list of algorithms the browser and server agreed on, spells out which piece does which job. A typical TLS 1.2 suite reads `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256`:

| Part | Job | Where it is explained |
| --- | --- | --- |
| `ECDHE` | agree on a fresh shared secret for this session | [[diffie-hellman]], [[elliptic-curve-cryptography]] |
| `RSA` | the server signs its half of the exchange, proving who it is | the signature and authenticated key exchange sections of [[diffie-hellman]] |
| `AES_128_GCM` | encrypt and integrity-protect the actual traffic | symmetric encryption, above |
| `SHA256` | the hash used to derive keys and check the handshake | [[cryptographic-hash-functions]] |

TLS 1.3 names its suites more briefly (`TLS_AES_128_GCM_SHA256`) because the key exchange is always an ephemeral Diffie-Hellman (unless a previous session is being resumed) and the signature algorithm is negotiated separately, but the same four jobs are still being done.

:::note Sources used
| Type | Author | Resource |
|------|--------|----------|
| Video | Computerphile (Robert Miles) | [Public Key Cryptography](https://youtu.be/GSIDS_lvRv4) |
| Video | Computerphile (Mike Pound) | [Key Exchange Problems](https://youtu.be/vsXMMT2CqqE) |
:::
