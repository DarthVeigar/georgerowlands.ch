---
title: SQL Joins
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:fd248f0d0b"]
---

# SQL Joins

> A join is a cross product with a condition. Every variant is about which unmatched rows survive it.

The tables are the ones set up in [[sql-queries]], with the attendance and grade data filled in:

```sql
INSERT INTO attends (pers_nr, lecture_id)
VALUES (24002, 1), (24002, 2), (24002, 3),
       (25403, 1), (25403, 2),
       (26120, 2), (26120, 3);

INSERT INTO tests (pers_nr, lecture_id, grade)
VALUES (24002, 1, 5.0), (24002, 2, 4.75), (24002, 3, 5.5),
       (25403, 1, 5.25), (25403, 2, 6.0),
       (26120, 2, 4.5),  (26120, 3, 4.0);

INSERT INTO requires (prerequisite, followup)
VALUES (2, 1), (2, 4), (5, 6);
```

Three professors — John (2125), David (2126), Anna (2127) — and six lectures, of which Databases has **no** professor, David has three and Anna two. John teaches nothing. Those two unmatched rows are what distinguish the join types below.

| | Keeps |
| --- | --- |
| `CROSS JOIN` | every pair |
| `[INNER] JOIN` | pairs that match |
| `LEFT [OUTER] JOIN` | every left row, matched or not |
| `RIGHT [OUTER] JOIN` | every right row, matched or not |
| `FULL [OUTER] JOIN` | every row from both sides |

The `INNER` and `OUTER` keywords are optional noise; `JOIN` means inner and `LEFT JOIN` means left outer.

## Cross product

```sql
-- 18 rows: three professors times six lectures
SELECT name, title FROM professor p, lecture l;

-- the same thing, said explicitly
SELECT name, title FROM professor p CROSS JOIN lecture l;

-- with a condition, which is what an inner join is
SELECT name, title
FROM professor p, lecture l
WHERE p.prof_nr = l.prof_nr;
```

A cross product alone is rarely what anyone wants, and an accidental one — a comma-separated `FROM` whose `WHERE` forgot a table — is a classic way to produce a query that never finishes. The explicit `JOIN ... ON` syntax makes the omission a syntax error instead.

## Inner join

```sql
-- 5 rows. The condition moves from WHERE to ON
SELECT name, title
FROM professor p
INNER JOIN lecture l ON p.prof_nr = l.prof_nr;
```

Five, not two: David matches Networks, Cloud and Art, Anna matches Algebra and History, John matches nothing and Databases matches nobody. The source says two, which was the answer before the lecture table grew from three rows to six — all four of its join counts are from the smaller data set.

Joining and then aggregating is the common shape:

```sql
-- the average grade for each lecture
SELECT l.title AS lecture_title, AVG(t.grade) AS average_grade
FROM lecture l
INNER JOIN tests t ON l.lecture_id = t.lecture_id
GROUP BY l.title;

-- the average grade for each student
SELECT s.name, AVG(t.grade) AS average_grade
FROM student s
INNER JOIN tests t ON s.pers_nr = t.pers_nr
GROUP BY s.pers_nr, s.name;
```

The second groups by `pers_nr` **and** `name`: every non-aggregated column in the `SELECT` list has to appear in the `GROUP BY`, and grouping by the key rather than the name is what keeps two students called Anna apart.

## Left outer join

```sql
-- 6 rows: the 5 matches, plus John with a NULL title
SELECT name, title
FROM professor p
LEFT JOIN lecture l ON p.prof_nr = l.prof_nr;
```

Every row of the left table appears at least once; where nothing matched, the right table's columns are `NULL`. This is how "all X, with their Y if any" is expressed, and the `NULL`s are how "if any" is answered.

## Right outer join

```sql
-- 6 rows: the 5 matches, plus Databases with a NULL name
SELECT name, title
FROM professor p
RIGHT JOIN lecture l ON p.prof_nr = l.prof_nr;
```

Exactly the mirror image, and `A RIGHT JOIN B` is `B LEFT JOIN A` with the columns in a different order. Writing every outer join as a `LEFT` one, and reordering the tables instead, is a habit worth having: a query mixing both directions is very hard to read.

## Full outer join

```sql
-- 7 rows: the 5 matches, plus John and plus Databases
SELECT name, title
FROM professor p
FULL JOIN lecture l ON p.prof_nr = l.prof_nr;
```

Unmatched rows from both sides, padded with `NULL` on the other. It is the join to reach for when comparing two sources that should agree — the `NULL`s on either side are exactly the discrepancies.

## `NATURAL JOIN` and `USING`

`NATURAL JOIN` builds the condition itself, by equating **every** pair of columns that share a name:

```sql
SELECT name, title
FROM professor p
NATURAL INNER JOIN lecture l;
```

`USING` names the columns but leaves the equality implied, and the three spellings below are the same query here, because `prof_nr` happens to be the only shared name:

```sql
SELECT name, title FROM professor p NATURAL INNER JOIN lecture l;
SELECT name, title FROM professor p INNER JOIN lecture l USING (prof_nr);
SELECT name, title FROM professor p INNER JOIN lecture l ON p.prof_nr = l.prof_nr;
```

`USING` also **merges** the joined column, so it appears once in the result rather than twice.

The danger of `NATURAL` is that the condition is decided by the column names, which means a schema change silently changes the query:

```sql
CREATE TABLE company (
    company_id INT PRIMARY KEY,
    name       VARCHAR(30),
    tax_code   VARCHAR(10)
);

CREATE TABLE employee (
    employee_id INT PRIMARY KEY,
    name        VARCHAR(30),
    tax_code    VARCHAR(30),
    permanent   INT,        -- 0 temporary, 1 permanent
    company_id  INT
);

INSERT INTO company VALUES (1, '2 Permanent', '100'),
                           (2, '1 Permanent, 1 Temp', '200'),
                           (3, '2 Temp', '300');

INSERT INTO employee VALUES (1, 'E1', '001', 1, 1), (2, 'E2', '002', 1, 1),
                            (3, 'E3', '003', 1, 2), (4, 'E4', '004', 0, 2),
                            (5, 'E5', '005', 0, 3), (6, 'E6', '006', 0, 3);
```

The task is every company name with its count of permanent employees.

```sql
-- wrong: the natural join matches on company_id, name AND tax_code,
-- so nothing matches at all
SELECT c.name, count(e.employee_id)
FROM company c
NATURAL LEFT JOIN employee e
WHERE e.permanent = 1
GROUP BY c.name;
```

`name` and `tax_code` exist in both tables and mean unrelated things, and `NATURAL` cannot know that. Naming the column fixes the join:

```sql
-- still wrong: "2 Temp" has disappeared
SELECT c.name, count(e.employee_id)
FROM company c
LEFT JOIN employee e USING (company_id)
WHERE e.permanent = 1
GROUP BY c.name;
```

and exposes the second problem, which is the [[sql-queries#order-of-evaluation|order of evaluation]]. The left join does produce a row for "2 Temp", with every employee column `NULL` — and then `WHERE e.permanent = 1` is evaluated on it, is `Unknown`, and the row is dropped. **A `WHERE` condition on the right-hand table of a left join turns it into an inner join.**

The fix is to filter in the `ON` clause, which is applied while the join is built rather than after:

```sql
SELECT c.name, count(e.employee_id)
FROM company c
LEFT JOIN employee e ON c.company_id = e.company_id AND e.permanent = 1
GROUP BY c.name;
```

giving $2$, $1$ and $0$. `ON` restricts what counts as a match; `WHERE` discards finished rows. For an inner join the two are interchangeable, and for an outer join they are not.

`COUNT(e.employee_id)` rather than `COUNT(*)` is the other half: `COUNT(*)` would count the padding row and report $1$ for "2 Temp".

## Self-joins

A table joined to itself, which is what makes table aliases necessary:

```sql
SELECT p1.name AS professor1, p2.name AS professor2, p1.room
FROM professor p1
INNER JOIN professor p2 ON p1.room = p2.room AND p1.prof_nr < p2.prof_nr;
```

The second condition does two jobs: without it every professor pairs with themselves, and with `<>` instead of `<` every pair appears twice, once in each order. `<` keeps one of the two.

On this data the result is empty — all three rooms differ — which is the correct answer and worth checking against, since an empty result is otherwise hard to distinguish from a broken query.

## Window functions

An aggregate collapses a group into one row. A **window function** computes across a set of rows and returns a value **for each row**, leaving the row count alone:

```sql
-- rank students by their average grade
SELECT s.name,
       AVG(t.grade) AS avg_grade,
       RANK() OVER (ORDER BY AVG(t.grade) DESC) AS rank
FROM student s
INNER JOIN tests t ON s.pers_nr = t.pers_nr
GROUP BY s.pers_nr, s.name;
```

`OVER` is what makes it a window function, and it says how the rows are ordered and, optionally with `PARTITION BY`, how they are divided. Window functions run **after** grouping, which is why `AVG(t.grade)` can appear inside the `OVER` clause of the same query.

`RANK` gives tied rows the same rank and then skips — $1, 2, 2, 4$ — where `DENSE_RANK` does not skip and `ROW_NUMBER` breaks ties arbitrarily. That arbitrariness is worth removing:

```sql
ROW_NUMBER() OVER (ORDER BY student_cp.total_cp DESC, s.name ASC)
```

Adding the name makes the order total, so the numbering is reproducible rather than whatever the engine happened to produce.
