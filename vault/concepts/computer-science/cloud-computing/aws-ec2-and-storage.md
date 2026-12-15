---
title: AWS EC2 and Storage
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [reference]
status: draft
hidden: true
sources: ["src:b174fc6692"]
---

# AWS EC2 and Storage

> Rented machines, and the four different things AWS means by a disk.

## EC2

**Elastic Compute Cloud** is AWS's [[aws-fundamentals#service-models|IaaS]] offering, and the service most of the others were built around. Four things travel together:

- **EC2**, renting virtual machines;
- **EBS**, network-attached block storage for them;
- **ELB**, load balancing across them;
- **ASG**, [[aws-load-balancing-and-scaling|scaling their number automatically]].

Launching an instance is a set of choices:

- **the OS**: Linux, Windows or macOS;
- **CPU and RAM**;
- **storage**: network-attached through EBS or EFS, or a physically attached instance store;
- **networking**: the network card and so the bandwidth, a security group as the firewall, a public IP, a private IP, a DNS name;
- **user data**, a bootstrap script run at first boot.

### User data

The *user data* field at the bottom of the advanced section takes a shell script, run **as root** on startup, and is where updates, packages and configuration go.

The name is the source's question, and the answer is that it is one half of a pair. The instance metadata service at `169.254.169.254` serves both **instance metadata**, which AWS supplies — the instance id, its IPs, its IAM role's credentials — and **user data**, which you supply. It is named from the point of view of the service handing it out.

It runs **once**, on the first boot, and not on a restart. `cloud-init` records that it has run and skips it afterwards, which is the behaviour to want, since the script usually installs things. A script that must run on every boot belongs in a systemd unit, or in user data guarded by `cloud-init`'s `--once` directives.

### Connecting

A **key pair** is created at launch and downloaded once:

```
ssh -i key.pem ec2-user@<public-ip>
```

with port $22$ open in the security group, and port $80$ as well if the instance is to serve HTTP.

**EC2 Instance Connect** does the same from the console — *Connect → EC2 Instance Connect* — by pushing a temporary key to the instance for sixty seconds. It still needs port $22$ open, and it avoids keeping a private key on your laptop.

### Addresses and instance types

Stopping and starting an instance gives it a **new public IP**. An **elastic IP** is a static address that can be held and reattached, and is billed while it is *not* attached to a running instance, which is deliberate: the scarce resource is the IPv4 address.

Instance names read as `m5.2xlarge`:

- **`m`**, the instance class — general purpose (balanced), compute optimized, memory optimized, storage optimized;
- **`5`**, the generation, where a newer one is usually both faster and cheaper;
- **`2xlarge`**, the size within the class, each step roughly doubling CPU, memory and price.

`ec2instances.info` compares them across all the dimensions at once, which the AWS console does not.

## Security groups

A security group is the instance firewall, controlling **inbound** (ingress) and **outbound** (egress) traffic by port, protocol and source. The source may be an IP range, in IPv4 or IPv6, or **another security group** — which is how "the web tier may reach the database tier" is expressed without any address appearing in the rule.

The defaults are the important part: **all inbound traffic is blocked, all outbound traffic is allowed.**

The relation between groups and instances is many to many: one group may cover many instances, one instance may be in many groups.

Security groups are **stateful** — the reply to an allowed inbound request is allowed out regardless of the outbound rules — and they contain **only allow rules**, so there is no way to write an exception. Network ACLs, which are stateless and do have deny rules, are the subnet-level counterpart.

The diagnostic worth memorizing:

- a connection that **times out** is almost always a security group, because a blocked packet is dropped silently;
- a connection **refused** reached the machine, so the group is fine and the service is not listening.

The ports:

| Port | |
| --- | --- |
| 21 | FTP, unencrypted |
| 22 | SSH, and SFTP, which is file transfer over it |
| 80 | HTTP, unencrypted |
| 443 | HTTPS |
| 3389 | RDP, for Windows instances |

`0.0.0.0/0` means every address, and belongs on port $443$ far more often than on port $22$.

## Purchasing options

Seven of them, and the exam question is always which fits a described workload:

- **on demand**: pay per second or hour, no commitment. The baseline, and the most expensive per unit;
- **reserved instances**: commit to a specific instance type for one or three years, up to about $70\%$ cheaper, paid all up front, partly up front or not at all. For steady, predictable load — a database that runs permanently;
- **convertible reserved instances**: the same, but the instance type may be changed, for a smaller discount;
- **savings plans**: commit to an amount of **spend** per hour rather than to an instance type, for one or three years; usage beyond it is billed on demand. More flexible than a reservation and usually the better default;
- **spot instances**: bid on unused capacity, up to $90\%$ cheaper, and **reclaimed with two minutes' notice** when AWS wants the capacity back. For batch work that can be interrupted and resumed, and never for anything that must finish;
- **dedicated hosts**: an entire physical server, with visibility of its sockets and cores. The most expensive option, and the one that per-core software licences and some compliance regimes require;
- **dedicated instances**: no other customer's instances on the same hardware, but no control over placement;
- **capacity reservations**: capacity held in a specific AZ for a specific instance type, billed at the on-demand rate whether or not it is used. Not a discount — an availability guarantee.

The source notes "there is a table for between dedicated host vs dedicated instance":

| | Dedicated host | Dedicated instance |
| --- | --- | --- |
| Isolation | a whole physical server, yours | hardware not shared with others |
| Visibility | sockets, cores, host id | none |
| Placement control | yes, and instances stay put | no, may move after a stop and start |
| Bring-your-own licence | yes, per-socket or per-core | no |
| Billing | per host | per instance |

## EBS

**Elastic Block Store** is a network drive attached to an instance — the source's "network USB stick", which is the right image for it.

**Block storage** is the distinction the source asks about twice. A block device exposes fixed-size numbered blocks and nothing else; the file system on top is the instance's business, which is why an EBS volume can hold ext4 or NTFS or a raw database file. **Object storage** ([[aws-s3|S3]]) exposes whole objects by key, with no partial writes and no file system, reached over HTTP. Block storage is what an OS boots from; object storage is what an application stores files in.

Properties:

- it **persists** when the instance is terminated, if configured to;
- it lives in **one availability zone** and can be attached to **one instance at a time**;
- it has more latency than a physically attached disk, being a network drive;
- it has a fixed size, which can be increased later but not reduced.

**Delete on termination** defaults differently for the two cases, and the default is right in both: the **root** volume is deleted with the instance, additional volumes are kept.

### Snapshots

A **snapshot** is a point-in-time backup of a volume, stored in S3. Detaching the volume first is recommended, so that the file system is quiescent and the snapshot is consistent.

Snapshots are how the single-AZ restriction is worked around: create a snapshot, create a volume from it in another AZ. They can be **copied to another region** for disaster recovery, and shared with other accounts.

- the **archive** tier is cheaper and takes $24$ to $72$ hours to restore;
- **recycle bin retention rules** hold deleted snapshots for a configured period — seven days, say — before they are gone.

## AMI

An **Amazon Machine Image** is what an instance is launched from: an OS, plus whatever software and configuration was baked in. The right analogy is a Docker image, and the gain is the same — faster boots and identical instances, because nothing is installed at launch.

Three sources: AWS's public AMIs (Amazon Linux 2023 and so on), the Marketplace, and your own. A Marketplace AMI can save a great deal of setup and brings a cost and a trust question with it.

An AMI is built **from an instance**: configure one, stop it so the file system is consistent, and create the image, which also snapshots its EBS volumes.

### EC2 Image Builder

Automates that loop. A builder instance is launched, the configuration applied, an image created, a test instance launched from it, your tests run, and the image published only if they pass. On a schedule, it keeps a fleet's base image patched without anyone rebuilding it by hand.

## Instance store

Some instance types come with physically attached disks. They are much faster than EBS, with no network in the path, and **ephemeral**: the data is gone when the instance stops or terminates, and it cannot be detached or snapshotted.

For caches, buffers, scratch space and temporary processing. Never for anything that has to survive.

## EFS

**Elastic File System** is a managed NFS file system that **many instances mount at once**, across availability zones. That is the difference from EBS, which is one volume attached to one instance in one AZ — the same difference as between a network share and an external drive.

It is highly available, grows and shrinks with the data with no capacity planning, and costs considerably more per gigabyte than EBS.

**EFS-IA**, the infrequent access class, is cheaper to store and charges a retrieval fee. A lifecycle policy moves files there when they have not been read for a while, and reading one moves it back.

## FSx

Managed third-party file systems, for when EFS is the wrong protocol:

- **FSx for Windows File Server**: SMB, integrated with Active Directory for authentication, for Windows workloads;
- **FSx for Lustre**: the Linux cluster file system used in HPC, for machine learning and analytics over very large data sets, and able to present an S3 bucket as a file system.
