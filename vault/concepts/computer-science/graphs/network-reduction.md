---
title: Network Reduction
type: concept
created: 2026-09-10
updated: 2026-09-10
tags: [theory, math]
status: draft
sources: ["src:3ed5fa8e3a"]
---

# Network Reduction

Real [[graphs|networks]] are usually too large to draw or to reason about whole. The response is the same one databases take: rather than looking at everything, construct a **view**, a smaller graph that answers one question and discards whatever the question does not need.

Take a company where the vertices are people, the edges are who communicates with whom, and each person belongs to a department.

![A nine-person company network with the five IT staff in blue, two managers in green and two HR staff in red, densely connected inside departments and sparsely between them.](../../../assets/network-reduction/department-network.webp)

## Views

### Local view

The **local view** keeps a chosen subset of vertices and the edges among them, discarding everything else. It is exactly the [[walks-paths-cycles|induced subgraph]] on that subset.

Restricting to one department answers questions about how that team works internally, at the cost of hiding every connection it has to the rest of the company.

![The five IT staff alone with the edges between them, every connection to other departments removed.](../../../assets/network-reduction/local-view.webp)

### Global view

The **global view** goes the other way, **contracting** each group to a single vertex and keeping only the traffic between groups. It answers questions about the organization rather than about people.

![The three departments each contracted to one vertex, showing that IT communicates with both management and HR while those two never communicate directly.](../../../assets/network-reduction/global-view.webp)

The reduction can make a structural fact obvious that the full network buries. Here management and HR have no direct link at all, and every message between them must route through IT.

### Context view

The **context view** combines the two: contract everything to the global view, then expand one vertex back to its members. The chosen group is seen in full detail while the rest of the organization stays summarized, so the question becomes how this team sits in its surroundings.

Expanding IT this way shows Alice as the only member with a link to management, which is the kind of observation that suggests she leads the team.

### Ego view

The **ego view** centres on a single vertex, the **ego**, and keeps only it and its immediate neighbours, together with the edges among them. It is the local view of a neighbourhood rather than of a group, and it is the natural unit for questions about an individual's position.

![Bob and his immediate neighbours alone, with Bob accented, showing the part of the network he is directly attached to.](../../../assets/network-reduction/ego-view.webp)

## Filtering edges

A view can also be built by dropping **edges** rather than vertices. On a weighted graph, discarding everything below a threshold keeps only substantial relationships and often turns an unreadable hairball into something with visible structure.

A particularly useful split is by whether an edge crosses a group boundary:

- **intra-edges** join vertices in the **same** group,
- **inter-edges** join vertices in **different** groups.

Keeping only intra-edges gives one local view per group at once, and shows how cohesive each group is internally. Keeping only inter-edges gives the wiring between groups, which is what the global view then contracts. Grouping a company by gender and keeping the inter-edges, for instance, isolates exactly the cross-gender communication, which is what a [[network-statistics|mixed test]] would go on to correlate against something else.

:::note Not yet written up
The source opens a section on **sampling**, taking a random subset of a network rather than a constructed view, and leaves it at a note that the topic is probably more general than this page. It also marks the inter- and intra-edge section as wanting a worked example. Both are left open here.
:::
