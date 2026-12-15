---
title: AWS Load Balancing and Scaling
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [reference]
status: draft
hidden: true
sources: ["src:b174fc6692"]
---

# AWS Load Balancing and Scaling

> ELB spreads the load across instances; ASG changes how many there are.

:::note A name collision in the source
The source heads this section "ELS and ASG" and then writes "EBS = managed load balancer". The load balancer is the **ELB**, the Elastic Load Balancer; **EBS** is the [[aws-ec2-and-storage#ebs|Elastic Block Store]], which is a disk. All three letters matter, and the two services appear a page apart.
:::

## Scalability, elasticity, agility

Four words that get used interchangeably and are not the same thing. The call-centre analogy the source uses carries all of them:

- **vertical scaling**: a bigger machine. Replacing a junior operator with a senior one. The usual answer for a database, and bounded by the largest instance that exists;
- **horizontal scaling**: more machines. Hiring more operators. Implies a distributed system, and is the usual answer for web servers;
- **elasticity**: capacity that follows demand **automatically**, up and down, so that the bill tracks use;
- **agility**: nothing to do with capacity. It is that a new resource takes a minute rather than a procurement cycle, so experiments are cheap.

Scalability is the *ability* to handle more load; elasticity is doing it without being asked.

**High availability** is a separate goal: staying up through a failure, by running in **at least two availability zones**. It shares the machinery — a load balancer and an auto scaling group — with horizontal scaling, and adds the requirement that both be configured across AZs. Capacity and availability use the same tools for different reasons.

## Load balancers

A load balancer forwards incoming traffic to several instances downstream, giving:

- a **single point of access**, one DNS name in front of a changing set of machines;
- **spread load**;
- **health checks**, so traffic stops going to an instance that fails one;
- **high availability** across zones;
- SSL termination, and stickiness where a session needs it.

It may be **internet-facing** or **internal**, the latter for traffic between tiers of an application.

An ELB is **managed**: AWS keeps it running, patched and scaled. Running HAProxy or nginx on your own instances is cheaper and is then your problem to keep alive — and a load balancer that is itself a single point of failure defeats the purpose.

### The four types

| | Layer | Protocols | Notable |
| --- | --- | --- | --- |
| **Application (ALB)** | 7 | HTTP, HTTPS, gRPC, WebSocket | routing on path, host and header; a static DNS name |
| **Network (NLB)** | 4 | TCP, UDP, TLS | very high throughput and low latency; a static IP per AZ |
| **Gateway (GWLB)** | 3 | IP, via GENEVE | routes traffic through firewall or intrusion-detection appliances |
| **Classic (CLB)** | 4 and 7 | | the original; previous generation, and not for new work |

The split between the first two is the usual decision: the ALB understands HTTP, so it can route `/api` to one set of instances and `/images` to another, and it gives you a DNS name. The NLB does not look inside the packets, which is why it is faster and why it can hand out a **static IP** — the thing to reach for when a client hard-codes addresses or a firewall rule needs one.

The GWLB is for inspection: traffic is transparently routed through a fleet of appliances and back, so a firewall can be inserted without changing any route the application knows about.

### Target groups

Traffic is routed to **target groups**, each a set of targets — instances, IP addresses, Lambda functions or another load balancer — with a protocol, a port and a health check. One load balancer may have several, which is what its routing rules choose between.

## Auto Scaling Groups

An **ASG** keeps the number of instances matched to demand — more during the day, fewer at night — and is defined by three numbers: **minimum**, **desired** and **maximum**. Adding instances is scaling **out**, removing them is scaling **in**.

It also **replaces unhealthy instances**, which is the part that is valuable even at a fixed size: an instance failing its health check is terminated and a new one launched from the same template. An ASG registered with a target group keeps that group's membership current as this happens.

A **launch template** is the instruction for what to launch: AMI, instance type, key pair, security groups, user data.

### Scaling policies

- **manual**: change the desired capacity yourself. Not a policy so much as its absence;
- **dynamic scaling**, driven by a CloudWatch alarm:
  - **simple**: one alarm, one adjustment — CPU above $70\%$ for five minutes, add an instance;
  - **step**: several thresholds with different adjustments, so a large breach gets a large response;
- **target tracking**: name a metric and a value — average CPU at $70\%$ — and AWS works out the adjustments. The simplest to configure and the usual right answer;
- **scheduled**: scale at a time known in advance, such as before a Saturday sports fixture;
- **predictive**: a model forecasts demand from historical data and provisions **ahead** of it. For load with a strong daily or weekly pattern, where reacting is already too late.

The distinction that matters between them is whether the trigger is a **measurement** (dynamic, target tracking), a **clock** (scheduled), or a **forecast** (predictive). Reactive scaling always lags, by the alarm period plus the time an instance takes to boot and pass a health check; scheduled and predictive scaling exist to cover that lag.
