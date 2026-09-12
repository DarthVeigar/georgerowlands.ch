---
title: SQL Queries
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:fd248f0d0b"]
---

# SQL Queries

> `SELECT` is written in one order and evaluated in another, and most of the surprises come from that.

The tables used here and in [[sql-joins]]:

```sql
CREATE TABLE professor (
    prof_nr INT PRIMARY KEY, name VARCHAR(30), level CHAR(2) DEFAULT 'AP', room INT);
CREATE TABLE student (
    pers_nr INT PRIMARY KEY, name VARCHAR(100), semester INT);
CREATE TABLE lecture (
    lecture_id INT PRIMARY KEY, title VARCHAR(100), cp INT, prof_nr INT);
CREATE TABLE requires (
    prerequisite INT, followup INT, PRIMARY KEY (prerequisite, followup));
CREATE TABLE attends (
    pers_nr INT, lecture_id INT, PRIMARY KEY (pers_nr, lecture_id));
CREATE TABLE tests (
    pers_nr INT, lecture_id INT, grade FLOAT, PRIMARY KEY (pers_nr, lecture_id));

INSERT INTO professor VALUES (2125, 'John', 'AP', 226),
                             (2126, 'David', 'FP', 232),
                             (2127, 'Anna', 'FP', 310);

INSERT INTO student VALUES (24002, 'Peter', 8),
                           (25403, 'Mary', 8),
                           (26120, 'Anna', 8);

INSERT INTO lecture VALUES (1, 'Databases', 4, NULL),
                           (2, 'Networks', 4, 2126),
                           (3, 'Algebra', NULL, 2127),
                           (4, 'Cloud', 4, 2126),
                           (5, 'Art', 4, 2126),
                           (6, 'History', 5, 2127);
```

## Order of evaluation

A query is written `SELECT ... FROM ... WHERE ...` and evaluated almost in reverse:

1. `FROM` and `JOIN`
2. `WHERE`
3. `GROUP BY`
4. `HAVING`
5. `SELECT`
6. `DISTINCT`
7. `ORDER BY`
8. `LIMIT` / `OFFSET`

This one list explains most of SQL's apparent inconsistencies: why `WHERE` cannot use an aggregate (the grouping has not happened), why `HAVING` can, why `WHERE` cannot use a `SELECT` alias while `ORDER BY` can, and why a `WHERE` condition on the right-hand table of a [[sql-joins#left-outer-join|left join]] quietly turns it into an inner join.

## `SELECT` and projection

```sql
SELECT * FROM professor;

SELECT prof_nr, name FROM professor;    -- projection
```

`SELECT *` is convenient at a prompt and a liability in application code: adding a column changes the result set under the application, and the shape it depends on is no longer written down anywhere.

## `WHERE` and selection

```sql
SELECT prof_nr, name FROM professor WHERE level = 'FP';

SELECT prof_nr, name FROM professor WHERE level = 'FP' AND room = 310;
```

Any logical expression works. The vocabulary is deliberate: **projection** chooses columns, **selection** chooses rows, and both come from relational algebra.

## Expressions and aliases

A `SELECT` list may contain arithmetic, string operations and constants, not only columns:

```sql
SELECT prof_nr, level || ' ' || name, room + 100, 'fixed text'
FROM professor
WHERE level = 'FP';
```

`AS` names the results, which is otherwise left to the engine:

```sql
SELECT prof_nr,
       level || ' ' || name AS new_name,
       room + 100 AS changed_room,
       'fixed text' AS useless_column
FROM professor
WHERE level = 'FP';
```

Tables take aliases too, which is what makes multi-table queries readable and self-joins possible at all:

```sql
SELECT p.prof_nr, p.level
FROM professor p
WHERE p.level = 'FP';
```

## `NULL` and three-valued logic

`NULL` means *unknown*, and it propagates. Any arithmetic involving it is `NULL`:

```
NULL + 1  ->  NULL
NULL * 0  ->  NULL
```

and any **comparison** against it is `Unknown`, including against itself:

```
NULL =  NULL  ->  Unknown
NULL <  13    ->  Unknown
NULL >  NULL  ->  Unknown
```

which is why there is a third truth value and a truth table for each connective:

| `NOT` | |
| --- | --- |
| `NOT True` | `False` |
| `NOT Unknown` | `Unknown` |
| `NOT False` | `True` |

| `AND` | `True` | `Unknown` | `False` |
| --- | --- | --- | --- |
| `True` | `True` | `Unknown` | `False` |
| `Unknown` | `Unknown` | `Unknown` | `False` |
| `False` | `False` | `False` | `False` |

| `OR` | `True` | `Unknown` | `False` |
| --- | --- | --- | --- |
| `True` | `True` | `True` | `True` |
| `Unknown` | `True` | `Unknown` | `Unknown` |
| `False` | `True` | `Unknown` | `False` |

The pattern is that `False` absorbs an `AND` and `True` absorbs an `OR`, so `Unknown` only survives where the answer genuinely depends on the missing value.

A `WHERE` clause keeps a row only when its condition is **`True`**, so `Unknown` behaves like `False` there — and that is where the law of the excluded middle stops holding:

```sql
-- Algebra is missing, because for it cp >= 4 OR cp < 4 is Unknown
SELECT * FROM lecture WHERE cp >= 4 OR cp < 4;

-- and the arithmetic propagates too: Algebra's new_cp is NULL
SELECT title, cp + 100 AS new_cp FROM lecture;

-- IS NULL is the only way to ask
SELECT * FROM lecture WHERE cp IS NULL AND prof_nr IS NOT NULL;
```

`= NULL` is never true, not even for a `NULL`. `IS NULL` and `IS NOT NULL` are separate operators for exactly this reason, and `IS DISTINCT FROM` is the comparison that treats two `NULL`s as equal.

## Type conversion

Implicit conversion is done by the engine, explicit conversion is written down:

```sql
SELECT prof_nr, name,
       room + '100' AS room1,              -- '100' resolved as an integer
       room || '100' AS room2,             -- room rendered as text
       CAST(room AS VARCHAR(3)) AS room3   -- explicit
FROM professor;
```

The operator decides: `+` is arithmetic so the literal becomes a number, `||` is concatenation so the column becomes text. `CAST` is the standard spelling and `room::VARCHAR(3)` the PostgreSQL shorthand.

## `UNION`, `INTERSECT`, `EXCEPT`

Set operations over two result sets, which must have compatible column types. All three **remove duplicates** by default:

```sql
-- 5 names: Peter, Mary, Anna, John, David — one Anna
(SELECT name FROM student)
UNION
(SELECT name FROM professor);

-- 6 names: both Annas
(SELECT name FROM student)
UNION ALL
(SELECT name FROM professor);

-- only Anna
(SELECT name FROM student)
INTERSECT
(SELECT name FROM professor);

-- Peter and Mary
(SELECT name FROM student)
EXCEPT
(SELECT name FROM professor);
```

`ALL` is available on all three and is worth using when duplicates are impossible or wanted: the deduplication costs a sort or a hash over the whole result.

## `DISTINCT`

```sql
SELECT level FROM professor;            -- 3 rows: AP, FP, FP

SELECT DISTINCT level FROM professor;   -- 2 rows

SELECT DISTINCT level, name FROM professor;   -- 3 rows again
```

`DISTINCT` applies to the **whole row** of the result, not to the column it stands next to, which is why adding `name` brings the third row back.

## `ORDER BY`

A table has no order. If the result needs one, the query must say so:

```sql
SELECT prof_nr, name, level, room
FROM professor
ORDER BY level ASC, name DESC;
```

Sorting is ascending by default, and several keys are applied left to right.

## `LIMIT` and `OFFSET`

```sql
SELECT prof_nr, name, level, room
FROM professor
ORDER BY level ASC, name DESC
LIMIT 2;

-- rows 3 and 4 by name; with only 3 students, just one row comes back
SELECT s.name FROM student s ORDER BY s.name LIMIT 2 OFFSET 2;
```

`LIMIT` without `ORDER BY` samples arbitrary rows: the order is not guaranteed and the same query may return different rows on a later run. And `ORDER BY` must be a **total** order for pagination to be correct — ordering by a column with ties lets a row appear on two pages or on none, which is why a tiebreaker on the primary key belongs in every paginated query.

## `GROUP BY` and aggregation

`GROUP BY` collapses rows sharing a value into one, and the aggregate functions — `COUNT`, `SUM`, `AVG`, `MIN`, `MAX` — summarize each group:

```sql
SELECT level, COUNT(*) AS count
FROM professor
GROUP BY level;

SELECT COUNT(*) FROM professor;   -- no GROUP BY: the whole table is one group
```

Every non-aggregated column in the `SELECT` list must appear in the `GROUP BY`, since a group has one row and the engine has no way to choose which value to show.

### `NULL` in aggregates

```sql
CREATE TABLE employee (
    empl_id    SERIAL PRIMARY KEY,
    name       VARCHAR(20),
    department VARCHAR(10),
    salary     INT
);

INSERT INTO employee (name, department, salary)
VALUES ('John Smith',  'IT',       2000),
       ('Mary Popins', 'FINANCES', 2000),
       ('Joan Piquet', 'IT',       2500),
       ('Jose Gomez',  'IT',       NULL);

SELECT department, count(*)      FROM employee GROUP BY department;  -- IT: 3
SELECT department, count(salary) FROM employee GROUP BY department;  -- IT: 2
SELECT department, sum(salary)   FROM employee GROUP BY department;  -- IT: 4500
```

The rule is one line: **every aggregate except `COUNT(*)` ignores `NULL`s.** `COUNT(*)` counts rows; `COUNT(column)` counts non-null values; `SUM` and `AVG` skip them, so the average of `2000`, `2500` and `NULL` is $2250$ and not $1500$.

`COUNT(1)` and `COUNT(*)` are the same thing — both count rows, `NULL`s included — and the choice between them is a style preference with no performance difference in any current engine. The source says they are "semantically equivalent, the only difference is that `COUNT(*)` also counts the NULL values", which contradicts itself; it is `COUNT(column)` that is the different one, as its own example above shows.

A group of no rows still aggregates: `SUM` over nothing is `NULL`, not $0$, while `COUNT` over nothing is $0$.

## `HAVING`

`WHERE` filters rows before grouping and cannot see an aggregate; `HAVING` filters groups after:

```sql
SELECT department, count(*)
FROM employee
GROUP BY department
HAVING COUNT(*) > 1;      -- only IT
```

Both may appear in one query, and when a condition could go in either it belongs in `WHERE`, which eliminates rows before the grouping work is done.

## Worked aggregations

```sql
CREATE TABLE sales (
    sale_date DATE,
    item_name TEXT,
    quantity  INT,
    price     NUMERIC(10, 2)
);

INSERT INTO sales VALUES
    ('2022-02-01', 'Apple',  5, 1.25), ('2022-02-01', 'Orange', 3, 0.75),
    ('2022-02-01', 'Banana', 2, 0.50), ('2022-02-02', 'Apple', 10, 1.25),
    ('2022-02-02', 'Orange', 6, 0.75), ('2022-02-02', 'Banana', 4, 0.50),
    ('2022-02-03', 'Apple',  3, 1.25), ('2022-02-03', 'Orange', 2, 0.75),
    ('2022-02-03', 'Banana', 1, 0.50);
```

Revenue per item, aggregating an expression rather than a column:

```sql
SELECT item_name, SUM(quantity * price) AS total_revenue
FROM sales
GROUP BY item_name;
```

which gives $22.50$ for Apple, $8.25$ for Orange and $3.50$ for Banana.

Grouping by a derived value, with `DATE_TRUNC` rounding a timestamp down to a unit:

```sql
SELECT DATE_TRUNC('week', sale_date) AS week_start_date,
       DATE_TRUNC('day',  sale_date) AS sale_date,
       COUNT(1) AS total_sales
FROM sales
GROUP BY 1, 2
ORDER BY 1, 2;
```

`GROUP BY 1, 2` refers to the first and second items of the `SELECT` list by position, which avoids repeating two long expressions. It is also fragile — reordering the `SELECT` list silently changes the grouping — so it is best kept to short interactive queries.

Several aggregates at once, ordered by one of them:

```sql
SELECT item_name,
       AVG(price)    AS avg_price,
       AVG(quantity) AS avg_quantity,
       COUNT(*)      AS num_sales
FROM sales
GROUP BY item_name
ORDER BY num_sales DESC;
```

`ORDER BY` can use the alias because it runs after `SELECT`; `WHERE` and `GROUP BY` cannot, because they run before it.
