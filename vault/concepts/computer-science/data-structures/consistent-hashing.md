---
title: Consistent Hashing
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, math, reference]
status: draft
sources: ["src:6948a178ab"]
---

# Consistent Hashing

> A [[hash-tables|hash table]] whose buckets are machines, and machines come and go.

A **distributed hash table** offers the same interface as a hash table, `put` and `get` on key-value pairs, with the pairs spread across the nodes of a network and any node able to answer a lookup. Two questions have to be answered that a single-machine hash table never faces:

- which node is responsible for which key?
- what happens when the set of nodes changes, since nodes join and leave at any time?

The second is what rules out the obvious answer. Assigning keys by $h(k) \bmod m$ for $m$ nodes works perfectly until $m$ changes, at which point almost **every** key maps somewhere new and the entire dataset moves. A table that has to be rebuilt whenever a machine reboots is not a distributed system.

## The ring

**Consistent hashing** is the fix, and its goal is stated as a bound: adding or removing a node should remap only $\frac{n}{m}$ keys on average, for $n$ keys and $m$ nodes, which is the least any scheme could hope for since that is one node's share.

The mechanism is to hash **keys and nodes into the same ID space**. Nodes are hashed by IP address, keys by their content, into an integer space fixed by the hash function:

| Hash | Width | ID space |
| --- | --- | --- |
| SHA-1 | 160 bit | $2^{160}$ |
| Java `hashCode` | 32 bit | $2^{32}$ |

Treat that space as a **circle**, with the largest ID adjacent to $0$. For a $6$-bit example the circle runs $0 \ldots 2^6 - 1 = 63$ and then wraps.

Then the rule is one line: **each key is stored at its successor**, the node with the next ID greater than or equal to the key's, wrapping around the top of the circle.

Two properties follow, and they are the whole point:

- **balance.** If the hash is uniform, the nodes divide the circle evenly in expectation, so each holds roughly the same number of keys.
- **locality of change.** A node joining takes over exactly the arc between itself and its predecessor, so only its **successor** gives up keys, and only that arc's worth. A node leaving hands its arc to its successor. Every other node is untouched, and no key that did not belong to the affected arc moves at all.

Compare that to modular hashing, where the destination of every key is a function of $m$. On the ring, a key's destination depends only on which node happens to sit next to it.

:::note Where the $2^{160}$ came from
The source writes these as `$2^160$` and `$2^32$`, which renders as $2^1 60$ rather than the intended exponent. The values are as in the table.
:::

## What each node has to know

Consistent hashing says where a key lives. Actually *finding* it is a routing problem, and there is a spectrum of answers trading routing table size against lookup cost.

### Every node knows every node

With a complete graph, each node holds the full map from ID to node, so it can compute a key's successor directly and forward in one hop.

- **lookup**: $O(1)$
- **routing table**: $O(n)$

```java
record Put(Object key, Object value) {} // used to initate a put
record Put2(Object key, Object value) {} // used to store at dest node
record Get(Object key) {} // used to initate a get
record Get2(Object key) {} // used to get at dest node
record Result(int id, Object value) {} // used to return result
record AddNode(int id, ActorRef actor) {} // initiates an add node
record Partition(int id) {} // used to partition a node
record PartitionAnswer(Map<Object, Object> map) {}
// answer to a partition request
record Print() {} // debugging, i.e. print node info on console
public class HashNode extends AbstractActor {
    private final int id; // id of this node
    // references to all actors
    private final TreeMap<Integer, ActorRef> actors = new TreeMap<>();
    // data stored in this node
    private final Map<Object, Object> values = new HashMap<>();
    public HashNode(int id) {
        this.id = id;
    }
    public Receive createReceive() {
        return receiveBuilder()
            .match(Map.class, actors -> {
                this.actors.putAll(actors);
            })
            .match(Get.class, msg -> {
                var keys = actors.navigableKeySet();
                var key = keys.ceiling(msg.key().hashCode());
                // ceiling returns the least element in this set
                // greater than or equal to the given element,
                // or null if there is no such element.
                if (key == null) key = keys.first();
                actors.get(key).tell(new Get2(msg.key()), getSender());
            })
            .match(Get2.class, msg -> {
                getSender().tell(new Result(id, values.get(msg.key())),
                    getSelf());
            })
            .matchAny(msg -> {
                unhandled(msg);
            })
            .build();
    }
}
```

The ring is the two lines in the `Get` handler. `ceiling` returns the least ID greater than or equal to the key's hash, which is the successor; `null` means the key sits past the last node, so it wraps to `first()`. That fallback *is* the circle.

The `Get2` message exists because the node that receives the request is not usually the node that holds the key: `Get` means "route this", `Get2` means "you are the destination, answer it".

:::warning `hashCode()` can be negative
Java's `hashCode` returns a signed `int`, so roughly half of all keys hash below zero and fall outside the $0 \ldots 2^{32}-1$ ID space the ring is defined over. `ceiling` will still find *a* node for them, and it will not be the same node every implementation picks. Production code masks the sign off, or uses an unsigned hash such as SHA-1 as in the table above.
:::

### Every node knows only its successor

At the other extreme, each node stores one pointer, to the next node on the circle, and a request is passed hand to hand until it reaches the responsible node.

- **lookup**: $O(n)$
- **routing table**: $O(1)$

```java
record Put(Object key, Object value) {} // used to initate a put
record Put2(Object key, Object value, int previousId) {}
// used to distrbibute put in the ring
record Get(Object key) {} // used to initate a get
record Get2(Object key, int previousId, int counter) {}
// used to distribute get in the ring
record Result(int id, Object value, int counter) {}
record SetNext(int nextId, ActorRef next) {}
record AddNode(int newId, ActorRef newActor) {}
record Partition(int id) {} // used to partition a node, i.e. return
// all elements <= id
record PartitionAnswer(Map<Object, Object> map) {}
record Print(ActorRef start) {} // print node info on console
public class HashNode extends AbstractActor {
    private final int id; // id of this node
    private ActorRef next; // next node in the ring
    private int nextId; // id of next node in ring
    private Map<Object, Object> values = new HashMap<>(); // data
    public HashNode(int id) {
        this.id = id;
    }
    public Receive createReceive() {
        return receiveBuilder()
            .match(SetNext.class, msg -> {
                next = msg.next(); nextId = msg.nextId();
            })
            .match(Put.class, msg -> {
                next.tell(new Put2(msg.key(), msg.value(), this.id), null);
            })
            .match(Get.class, msg -> {
                next.tell(new Get2(msg.key(), this.id, 1), getSender());
            })
            .match(Put2.class, msg -> {
                int hash = msg.key().hashCode();
                if (between(hash, msg.previousId(), this.id)) {
                    values.put(msg.key(), msg.value());
                } else {
                    next.tell(new Put2(msg.key(), msg.value(), this.id), null);
                }
            })
            .match(Get2.class, msg -> {
                int hash = msg.key().hashCode();
                if (between(hash, msg.previousId(), this.id)) {
                    getSender().tell(new Result(id, values.get(msg.key()),
                        msg.counter()), getSelf());
                } else {
                    next.tell(new Get2(msg.key(), id, msg.counter() + 1),
                        getSender());
                }
            })
            .matchAny(msg -> unhandled(msg))
            .build();
    }
}
```

The decision at every hop is `between(hash, previousId, this.id)`: does the key fall in the arc this node is responsible for, the half-open interval from its predecessor to itself, taken around the circle? If so, answer; if not, pass it on. The `counter` rides along so the reply can report how many hops it took.

:::note Two things completed here
The source's second and third listings end mid-chain, with no `.matchAny`, no `.build()` and no closing brace, so they do not compile. The terminators are added above.

`between(hash, from, to)` is used and never defined. It is the circular interval test, true when `from < hash <= to` in the ordinary case and when `hash > from || hash <= to` in the wrapped case where `from > to`. The wrapped case is the entire reason it cannot just be two comparisons.
:::

## Chord

Neither extreme is what anyone deploys: $O(n)$ routing state does not scale and $O(n)$ hops is far too slow. **Chord** sits between them at $O(\log n)$ for both.

Each node keeps a **finger table** of up to $m$ entries, where $m$ is the bit width of the hash, and the distances to the nodes it knows grow **exponentially**. Entry $i$, for $i = 0 \ldots m-1$, in node $n$'s table points at the successor of

$$
(n + 2^i) \bmod 2^m
$$

So entry $0$ is the immediate successor, entry $1$ is a quarter-turn further than entry $0$ would suggest, and the last entry is halfway round the circle. Each hop can therefore at least halve the remaining distance to the target, which is where the $\log n$ comes from: it is [[searching|binary search]] performed by message passing.

### Lookup

A lookup walks the finger table to find the **predecessor** of the node holding the key, whose successor is then the answer.

The source's worked example, on a network with node IDs including $1$, $10$ and $43$:

1. node $10$ is asked to look up key $5$; its finger table refers it to node $43$;
2. node $43$ is asked to look up key $5$; its finger table refers it to node $1$;
3. node $1$ is asked to look up key $5$; the key lies in $(1, 10]$, so node $10$ holds it.

Each step jumps as far as it can without overshooting the key, which is exactly `closest_preceding_node`:

```c
n.find_successor(id)
    if id in (n, successor] then     // n < id && id <= successor
        return successor             // this is the node which contains key id
    else
        // forward the query around the circle
        n0 = closest_preceding_node(id)
        return n0.find_successor(id)

// search the local table for the highest predecessor of id
n.closest_preceding_node(id)
    for (int i = m - 1; i >= 0; i--)
        if (finger[i] in (n, id)) then
            return finger[i]
    return n
```

The loop runs **downward** from the furthest finger, so it takes the largest jump that still lands before the target. Taking the largest safe jump each time is what makes the number of hops logarithmic rather than linear.

:::note The example does not belong to the network it is introduced with
The source labels the example "16 node Chord network (m = 4)", which has IDs $0 \ldots 15$, and then uses node $43$. The walk needs at least $m = 6$. The figure it refers to is not in the archive, and the text also says the key lies "between 2 and 10" while its own parenthetical gives $1 < 5 \leq 10$; $1$ is the value consistent with the preceding step.
:::

### Join

A node joining must restore three invariants, and the source is careful to separate what they are for:

- **each node refers to its immediate successor.** This is what makes lookups *correct*: the successor chain alone can always find any key, however stale the finger tables are;
- **each pair is stored at `successor(hash(key))`.** Also correctness;
- **each finger table is right.** This is only about *speed*. A wrong finger table costs hops, not answers.

That split is the design's best idea. Correctness rests on one pointer per node, which is cheap to repair, and everything expensive to maintain is an optimization that may lag behind without breaking anything.

```java
record Put(Object key, Object value) {} // used to distribute in ring
record Put2(Object key, Object value) {} // put in destination node
record Get(Object key, int counter) {} // used to distribute in ring
record Get2(Object key, int counter) {} // get in destination node
record Result(int id, Object value, int counter) {}
record Partition(int id) {} // used to partition a node, i.e. return
// all elements <= id
record PartitionAnswer(Map<Object, Object> map) {}
record Print() {} // debugging, i.e. print node info on console

public class HashNode extends AbstractActor {
    private final int id; // id of this node
    private int next; // id of next node
    private TreeMap<Integer, ActorRef> fingerTable;
    private Map<Object, Object> values = new HashMap<>();
    public HashNode(int id) {
        this.id = id;
    }
    public Receive createReceive() {
        return receiveBuilder()
            .match(TreeMap.class, fingerTable -> {
                this.fingerTable = fingerTable;
            })
            .match(Integer.class, next -> this.next = next)
            .match(Get.class, msg -> {
                int hash = msg.key().hashCode();
                if (between(hash, id, next)) {
                    fingerTable.get(next).tell(
                        new Get2(msg.key(), msg.counter() + 1), getSender());
                } else {
                    var set = fingerTable.navigableKeySet();
                    var prev = set.lower(hash);
                    if (prev == null) prev = set.last();
                    fingerTable.get(prev).tell(
                        new Get(msg.key(), msg.counter() + 1), getSender());
                }
            })
            .match(Get2.class, msg -> {
                getSender().tell(new Result(this.id,
                    values.get(msg.key()), msg.counter()), getSelf());
            })
            .matchAny(msg -> unhandled(msg))
            .build();
    }
}
```

`set.lower(hash)` is `closest_preceding_node` done with a sorted map, and the `if (prev == null) prev = set.last()` is the wrap around the top of the circle again, the same fallback as in the complete-graph version.

## Why this is worth knowing outside distributed systems

Consistent hashing is not confined to peer-to-peer lookup. It is how sharded caches decide which server holds a key, how load balancers pin a session to a backend, and how distributed stores place replicas, in each case for the same reason: the set of machines changes and the data should not have to move.

One refinement is universal in practice and absent from the source. Hashing each node to a single point leaves the arcs uneven for small $m$, since a uniform hash does not produce a uniform *partition*. Real implementations hash each node to many points, called **virtual nodes**, so that each physical node owns many small arcs. That evens out the load, and it also lets a node's share be tuned by giving it more or fewer points, which is how heterogeneous hardware is handled.

:::note Not ingested from this source
The same file opens with distributed Euclidean, echo and election algorithms, skipped by agreement as not relevant to this vault's purpose.
:::
