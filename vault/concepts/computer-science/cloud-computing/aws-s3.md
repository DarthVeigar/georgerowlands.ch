---
title: AWS S3
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [reference]
status: draft
hidden: true
sources: ["src:b174fc6692"]
---

# AWS S3

> Objects in buckets, addressed by key over HTTP. No file system anywhere.

**Simple Storage Service** is the oldest AWS service and the one most of the others read from and write to: backups, disaster recovery, archives, hybrid storage, data lakes, static websites.

## Buckets and objects

A **bucket** holds objects. Its name must be **globally unique** across every account and every region, because it appears in a DNS name — which is why `mybucket` has been taken since 2007.

The namespace is global; the bucket itself is **created in a region** and its data stays there. The source's "buckets is a global service but are stored in a region" is that split, said compactly.

An **object** is a file, identified by a **key**, which is its full path:

```
s3://my-bucket/images/2024/photo.jpg
                └─ prefix ─┘└─ name ─┘
```

The slashes are part of the key and nothing more. **There are no directories** — the console renders them, and `images/2024/` does not exist as an entity. That is worth knowing before writing anything that expects to list or rename one.

The rest of an object:

- **the value**, its content, up to $5$ TB. Anything above $5$ GB must be uploaded with **multipart upload**, which splits it into parts, sends them in parallel and lets a failed part be retried on its own;
- **metadata**, key-value text pairs, some system-set such as the content type, some yours;
- **tags**, Unicode key-value pairs, at most ten, used for organizing, cost allocation and access rules;
- **a version id**, when versioning is enabled on the bucket, which is what makes an earlier version — or a deletion — recoverable.

## Security

Four mechanisms, two of which are current:

- **user-based**: [[aws-fundamentals#policies|IAM policies]], saying which API calls a user may make;
- **resource-based**: **bucket policies**, bucket-wide rules attached to the bucket itself. These are the ones that grant public access or cross-account access;
- **object ACLs**, fine-grained per object, and **bucket ACLs**, less common. Both predate IAM, and AWS now recommends disabling ACLs entirely and expressing everything in policies.

Objects can also be **encrypted**, with keys managed by S3, by KMS, or by you.

A bucket policy granting public read:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicRead",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::mybucketname/*"
        }
    ]
}
```

The **`Principal`** is the addition over an identity policy: it says *who* the statement applies to, and `*` is everyone, authenticated or not. The `/*` on the resource is also load-bearing — the bucket ARN names the bucket, and `bucket/*` names the objects in it, which are different resources with different actions.

**Block Public Access** is the setting above all of this. Turned on, it refuses public access even when a bucket policy grants it, and it is on by default at the account level. It exists because public buckets have been the single most common cause of data exposure on AWS, and the right posture is to leave it on and exempt the one bucket that genuinely serves a website.

:::note
The source ends here, part-way through the S3 section. Storage classes, lifecycle policies, replication, and the services beyond S3 in the syllabus — RDS, Lambda, CloudFront, VPC, Route 53 — are not covered.
:::
