---
title: SQL Subqueries and Views
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:fd248f0d0b"]
---

# SQL Subqueries and Views

> A query is a relation, so a query can go wherever a relation can.

## Subqueries

A subquery is a query inside another, and it can appear in the `FROM`, `SELECT` or `WHERE` clause. The tables are the ones from [[sql-queries]] and [[sql-joins]].

### In `FROM`

Also called an inline view: the subquery stands where a table name would, and takes an alias:

```sql
-- the inner query is the Networks lecture alone, aliased l
SELECT p.name, l.title
FROM professor p
LEFT JOIN (SELECT * FROM lecture WHERE title = 'Networks') l
  ON p.prof_nr = l.prof_nr;

SELECT * FROM (SELECT name AS p2_name FROM professor) AS p2;
```

The alias is required in PostgreSQL even when nothing refers to it.

### In `SELECT`

One value per row of the outer query, which is what an aggregate over a related table gives:

```sql
-- each professor and how many lectures they hold
SELECT p.name,
       (SELECT count(title) FROM lecture l WHERE p.prof_nr = l.prof_nr) AS num_of_lectures
FROM professor p;
```

This one is **correlated**: it mentions `p.prof_nr`, so it cannot be evaluated once — conceptually it runs per outer row, though planners usually rewrite it into a join. A subquery in the `SELECT` list must return **one row and one column**, and more than one row is a runtime error.

The same result as a left join, which is usually the better form:

```sql
SELECT p.name, COUNT(l.title) AS num_of_lectures
FROM professor p
LEFT JOIN lecture l ON p.prof_nr = l.prof_nr
GROUP BY p.prof_nr, p.name;
```

`COUNT(l.title)` rather than `COUNT(*)` for the reason in [[sql-joins#natural-join-and-using|the left-join section]]: `COUNT(*)` would count John's padding row and report $1$ where the answer is $0$. Grouping by `prof_nr` as well as `name` is the same precaution as before — the source groups by name alone, which merges two professors who share one.

### In `WHERE`

The most common position, also called a nested subquery:

```sql
-- professors holding a lecture worth 4 or more credit points
SELECT p.name
FROM professor p
WHERE p.prof_nr IN (SELECT prof_nr FROM lecture WHERE cp >= 4);

-- the same, as a join
SELECT DISTINCT p.name
FROM professor p
JOIN lecture l ON p.prof_nr = l.prof_nr
WHERE l.cp >= 4;
```

The `DISTINCT` is necessary in the second and not the first, and that is the real difference between them: `IN` asks a yes-or-no question and returns each professor once, while the join produces a row per matching lecture. Reaching for `DISTINCT` to repair a join is usually a sign that a semi-join — `IN` or `EXISTS` — was what the question meant.

`EXISTS` and `NOT EXISTS` are the correlated form of the same thing, and `ANY`, `ALL` and `SOME` compare a value against every row of a subquery.

:::note `NOT IN` and `NULL`
`x NOT IN (subquery)` is `False` or `Unknown` for **every** `x` as soon as the subquery returns a single `NULL`, so the whole query returns nothing. `NOT EXISTS` does not have this behaviour, and is the safer default.
:::

## `WITH`

A **common table expression** names a subquery before the query that uses it. The name is visible only within that statement:

```sql
WITH lecture_attends AS (
    SELECT l.lecture_id, l.prof_nr, count(a.pers_nr) AS attends_count
    FROM lecture l
    LEFT JOIN attends a ON a.lecture_id = l.lecture_id
    GROUP BY l.lecture_id, l.prof_nr
)
SELECT p.name, SUM(l.attends_count)
FROM professor p
LEFT JOIN lecture_attends l ON l.prof_nr = p.prof_nr
GROUP BY p.prof_nr, p.name;
```

The gain is readability: the query reads top to bottom, each step is named, and a step used twice is written once.

```sql
-- total credit points per student
WITH student_cp AS (
    SELECT s.pers_nr, SUM(l.cp) AS total_cp
    FROM student s
    INNER JOIN attends a ON s.pers_nr = a.pers_nr
    INNER JOIN lecture l ON a.lecture_id = l.lecture_id
    GROUP BY s.pers_nr
)
SELECT s.name, student_cp.total_cp
FROM student s
INNER JOIN student_cp ON s.pers_nr = student_cp.pers_nr;
```

Peter attends Databases, Networks and Algebra, and Algebra's `cp` is `NULL`, so his total is $8$ rather than `NULL` — `SUM` skips nulls rather than propagating them, unlike the `+` operator.

Several CTEs are separated by commas, and a later one may use an earlier one:

```sql
WITH student_avg_grade AS (
    SELECT s.pers_nr, s.name, AVG(t.grade) AS avg_grade
    FROM student s
    INNER JOIN tests t ON s.pers_nr = t.pers_nr
    GROUP BY s.pers_nr, s.name
),
student_lecture_count AS (
    SELECT s.pers_nr, COUNT(a.lecture_id) AS lecture_count
    FROM student s
    INNER JOIN attends a ON s.pers_nr = a.pers_nr
    GROUP BY s.pers_nr
)
SELECT sag.name, sag.avg_grade, slc.lecture_count
FROM student_avg_grade sag
INNER JOIN student_lecture_count slc ON sag.pers_nr = slc.pers_nr
ORDER BY sag.avg_grade DESC
LIMIT 5;
```

A CTE may also be `RECURSIVE`, which is how a hierarchy is walked — following `requires` transitively to find everything a lecture eventually depends on, for instance.

Combining a CTE with a [[sql-joins#window-functions|window function]] numbers the rows without collapsing them:

```sql
WITH student_cp AS (
    SELECT s.pers_nr, SUM(l.cp) AS total_cp
    FROM student s
    INNER JOIN attends a ON s.pers_nr = a.pers_nr
    INNER JOIN lecture l ON a.lecture_id = l.lecture_id
    GROUP BY s.pers_nr
)
SELECT s.name, student_cp.total_cp,
       ROW_NUMBER() OVER (ORDER BY student_cp.total_cp DESC, s.name ASC) AS row_number
FROM student s
INNER JOIN student_cp ON s.pers_nr = student_cp.pers_nr;
```

## Views

A **view** is a stored query that is used as though it were a table:

```sql
-- which lectures depend on which
SELECT l1.title AS prerequisite, l2.title AS followup
FROM lecture l1
INNER JOIN requires r ON l1.lecture_id = r.prerequisite
LEFT JOIN lecture l2 ON l2.lecture_id = r.followup;

CREATE VIEW dependencies_view AS
SELECT l1.title AS prerequisite, l2.title AS followup
FROM lecture l1
INNER JOIN requires r ON l1.lecture_id = r.prerequisite
LEFT JOIN lecture l2 ON l2.lecture_id = r.followup;

SELECT * FROM dependencies_view WHERE prerequisite = 'Networks';
```

A view stores no data. The query is substituted into whatever selects from it, so the outer `WHERE` is pushed down and the result always reflects the current rows.

### Views against tables

`CREATE TABLE ... AS` runs the same query and keeps its **output**:

```sql
CREATE TABLE dependencies_table AS
SELECT l1.title AS prerequisite, l2.title AS followup
FROM lecture l1
INNER JOIN requires r ON l1.lecture_id = r.prerequisite
LEFT JOIN lecture l2 ON l2.lecture_id = r.followup;
```

The two look identical until the underlying data changes:

```sql
SELECT * FROM dependencies_view;    -- the same
SELECT * FROM dependencies_table;   -- the same

INSERT INTO requires (prerequisite, followup) VALUES (3, 1);

SELECT * FROM dependencies_view;    -- the new row is there
SELECT * FROM dependencies_table;   -- unchanged: it was a snapshot
```

One stores a **query**, the other a **result**. The view costs its query on every read and is never stale; the table costs nothing to read and is stale immediately.

A `MATERIALIZED VIEW` is the third point: a stored result that remembers the query it came from, refreshed on demand with `REFRESH MATERIALIZED VIEW`. It is the right answer when the query is expensive and the data may lag.

Views are also the usual way to restrict access — granting a view and not its tables exposes exactly the rows and columns it selects. Simple views are updatable, and anything with a join, a `GROUP BY` or a `DISTINCT` is not, without an `INSTEAD OF` trigger.

## Bulk loading

`\copy` is a `psql` command that moves a whole table to or from a file. `COPY` without the backslash is the server-side SQL statement, which reads and writes paths on the **database server** and needs superuser rights; `\copy` runs as the client and uses local paths.

```sql
SELECT * FROM student;

\copy student TO '/tmp/students';

DELETE FROM student;
SELECT * FROM student;          -- empty

\copy student FROM '/tmp/students';
SELECT * FROM student;          -- back again

\copy student TO '/tmp/students.csv' DELIMITER ',' CSV HEADER;
```

An `INSERT` can also take its rows from a query instead of a `VALUES` list:

```sql
-- enrol every student in Databases
INSERT INTO attends (pers_nr, lecture_id)
SELECT pers_nr, lecture_id
FROM student, lecture
WHERE title = 'Databases';
```

The cross product is deliberate here: every student paired with the one matching lecture.

As written this fails, because `attends` has `(pers_nr, lecture_id)` as its primary key and Peter and Mary already attend Databases. `ON CONFLICT DO NOTHING` is what makes the statement mean "make sure everyone attends", which is what the source intends:

```sql
INSERT INTO attends (pers_nr, lecture_id)
SELECT pers_nr, lecture_id
FROM student, lecture
WHERE title = 'Databases'
ON CONFLICT DO NOTHING;
```
