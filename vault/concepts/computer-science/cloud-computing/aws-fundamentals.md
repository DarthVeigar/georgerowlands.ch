---
title: AWS Fundamentals
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [reference]
status: draft
hidden: true
sources: ["src:b174fc6692"]
---

# AWS Fundamentals

> What a cloud is, where AWS physically is, and who is responsible when something goes wrong.

These four pages follow the AWS Certified Cloud Practitioner syllabus, which is the vocabulary exam rather than the engineering one: what each service is for, and what distinguishes it from the one next to it.

## What cloud computing is

The starting point is a client and a server talking over a network: IP addresses as postboxes, a server made of CPU, RAM and storage, a network made of cables, routers, switches and DNS.

Running that yourself means a data centre: rent, power, cooling, hardware refreshes, staff, and a capacity ceiling you have to guess at years in advance. The cloud is the alternative, and the trade is **capital expense for operational expense** — no up-front purchase, a bill that tracks usage, and no capacity guess, because capacity is added when it is needed.

The five criteria are the NIST ones:

- **on demand**: provisioned without human interaction;
- **broad network access**: reachable over the network by standard clients;
- **resource pooling**: multi-tenancy, one physical estate shared between customers;
- **rapid elasticity**: capacity appears and disappears with demand;
- **measured service**: metered, and paid for per unit used.

Three deployment models: **private** (your own hardware, run as a cloud), **public** (AWS, Azure, Google Cloud), and **hybrid**, some of each — usually because some data is not allowed to leave the premises.

### Service models

The three models differ in where the line is drawn between what the provider manages and what you do:

| | You manage | The provider manages | Example |
| --- | --- | --- | --- |
| **On premise** | everything | nothing | your own rack |
| **IaaS** | OS, runtime, application, data | virtualization, servers, storage, networking | EC2, DigitalOcean |
| **PaaS** | application, data | everything below it | Elastic Beanstalk, Heroku |
| **SaaS** | nothing but your data | everything | Gmail, Rekognition |

(The source marks this spot "Show different levels the 3 + on premise of what has to be managed".)

Each step up trades flexibility for less to operate. IaaS gives the most control and the most work; SaaS gives neither.

## Global infrastructure

AWS publishes its estate at `infrastructure.aws`, in four layers:

- a **region** is a geographic area, `eu-central-1` and the like, and is the unit almost everything is scoped to;
- an **availability zone** is one or more data centres within a region, with its own power, cooling and networking. A region has three to six;
- a **data centre** is the building;
- an **edge location**, or point of presence, is a much smaller site — hundreds of them, in far more cities than there are regions.

Availability zones are isolated from each other so that a fire, flood or power failure takes down one and not the region, and connected to each other by high-bandwidth, low-latency links so that synchronous replication between them is practical. That combination is what "run in at least two AZs" rests on.

**Edge locations** are what the source leaves as "a bit unclear of meaning". They hold no general compute: they are CloudFront's caches and the entry points for Route 53 and AWS Global Accelerator. A request from a user enters the network at the nearest edge location and travels to the region over AWS's own backbone rather than the public internet, which is where the latency saving comes from, and content that can be cached never reaches the region at all.

### Choosing a region

- **compliance**: data governance and legal requirements may forbid a region outright, and this constraint overrides the others;
- **proximity** to users, for latency;
- **availability**: not every service exists in every region, and new ones appear in the large regions first;
- **pricing**, which differs per region for the same service.

Most services are regional, and a few — IAM, Route 53, CloudFront, S3's namespace — are **global**, with one view no matter which region is selected in the console.

## The shared responsibility model

The line is drawn as security **of** the cloud against security **in** the cloud.

| AWS is responsible for | You are responsible for |
| --- | --- |
| hardware, the global infrastructure | your data, and its classification |
| the hypervisor and managed-service software | identity and access management |
| physical security of the data centres | OS and application patching on instances you run |
| network infrastructure | firewall and security-group configuration |
| | encryption choices, client and server side |

The practical reading: a misconfigured security group, a public S3 bucket, or a leaked access key are yours. Where the line sits **moves with the service** — for EC2 you patch the OS, for RDS AWS does, for Lambda there is no OS in the picture at all.

## IAM

**Identity and Access Management** controls who may do what, and since it governs access to everything else it is a **global** service.

Creating an AWS account creates a **root account**, which can do anything, including running up an unbounded bill. The recommendation is to use it once — to create an administrative IAM user, enable MFA and set up billing — and then not again.

The **principle of least privilege** is the rule underneath: grant the permissions a task needs and no more.

### Policies

Permissions are granted by **policies**, JSON documents with a version and a list of statements. `AdministratorAccess`, which grants everything:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "*",
            "Resource": "*"
        }
    ]
}
```

- **`Effect`** is `Allow` or `Deny`;
- **`Action`** is an API call, such as `s3:GetObject`;
- **`Resource`** is what it applies to, named by its ARN;
- `*` is a wildcard.

The evaluation rule is worth knowing and the source does not state it: access is denied by default, an `Allow` anywhere grants it, and an explicit `Deny` anywhere overrides every `Allow`. That is what makes a `Deny` in an organization-wide policy an absolute boundary.

Policies attach to **identities** — users, groups and roles. A **group** is a collection of users that policies attach to, which is how permissions stay manageable as people arrive and leave; groups cannot contain other groups.

The sign-in URL can be given an **alias**, which helps when several accounts are in play for different projects.

### The three kinds of policy

| | Written by | Attachable to | Lifetime |
| --- | --- | --- | --- |
| **AWS managed** | AWS | many identities | permanent, updated by AWS |
| **Customer managed** | you | many identities | until you delete it |
| **Inline** | you | exactly one identity | deleted with that identity |

This answers the source's own question, "Directly vs inline? Is it the same?" — the distinction is whether the policy is a **standalone object** with its own ARN, which a managed policy is and an inline policy is not. An inline policy has no independent existence: it cannot be reused, cannot be versioned, and disappears with its identity. Its one virtue is that strict one-to-one binding, which is occasionally exactly what is wanted.

### Roles

A **role** is an identity with policies but **no credentials**, which something assumes temporarily. It is how a service is given permissions: an EC2 instance that needs to read an S3 bucket is given a role, not an access key.

Never put IAM credentials on an instance. A role's credentials are delivered through the instance metadata service, rotate automatically, and cannot be copied off the machine and reused.

### Keeping users secure

Under *Account settings → Password policy*:

- minimum password length;
- required character types;
- whether users may change their own password;
- a forced change on first login;
- expiry, and prevention of reuse.

**Multi-factor authentication** is the substantial control: something you **know**, the password, plus something you **have**, a device. The supported kinds are virtual MFA apps (Google Authenticator, Authy), U2F security keys (a YubiKey), and hardware key fobs. It is enabled under *Security Credentials*, and should be on the root account before anything else.

### Accessing AWS

- the **Management Console**, the web interface;
- the **CLI**, which is what scripting uses;
- the **SDKs**, one per language.

The latter two authenticate with **access keys** — an access key ID and a secret access key — which are per-user, must never be shared or committed, and should be rotated. `aws configure` stores the key, the default region and the output format; `aws iam list-users` is the first command worth running.

**CloudShell** is a browser terminal with the CLI already configured as the signed-in user, and files can be uploaded to and downloaded from it. It avoids a local installation and a local copy of the keys, which is the reason to prefer it. It is not available in every region.

### Security tools

- the **credentials report**, account-level: every user, with the state of their passwords, keys and MFA;
- **IAM Access Advisor**, user-level: which services a user has actually used and when, which is what turns least privilege from a principle into an edit.

## Billing and cost management

The **Billing and Cost Management** dashboard shows usage and charges, and *charges by service* is the view that answers "what is this bill". **Budgets** raise an alert at a threshold — a zero-cost budget, which fires the moment anything leaves the free tier, is the one to set up on a learning account.

Hands-on practice is cheap rather than free: most services are pay-as-you-go, per use or per hour, and the free tier covers a working amount of it.
