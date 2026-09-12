---
title: SQL Tables and Constraints
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:fd248f0d0b"]
---

# SQL Tables and Constraints

> Everything that describes the shape of the data, rather than reading it back.

SQL splits into sublanguages, and two of them appear here:

- **DDL**, data definition: `CREATE`, `ALTER`, `DROP`, which change the schema;
- **DML**, data manipulation: `INSERT`, `UPDATE`, `DELETE` and `SELECT`, which change or read the rows.

The examples throughout this track are PostgreSQL. Statements beginning with a backslash are `psql`'s own meta-commands, not SQL.

## Creating a database and a table

```sql
CREATE DATABASE mydb;
```

```
\l              -- list databases
\connect mydb   -- switch to it
\dt             -- list tables: "Did not find any relations."
```

```sql
CREATE TABLE firsttable (
    id   INT,
    text VARCHAR(14)
);
```

`\dt` now shows it:

| Schema | Name | Type | Owner |
| --- | --- | --- | --- |
| public | firsttable | table | postgres |

The schema itself is queryable, through `information_schema`:

```sql
SELECT table_schema, table_name, column_name, data_type,
       character_maximum_length, numeric_precision, numeric_scale, is_nullable
FROM information_schema.columns
WHERE table_name = 'firsttable'
ORDER BY ordinal_position;
```

which returns one row per column: its name, type, the maximum length for character types, the precision and scale for numeric ones, and whether it accepts `NULL`.

## Inserting, updating and deleting

```sql
INSERT INTO firsttable (id, text) VALUES (1, 'anything');
```

Postgres replies `INSERT 0 1`: one row inserted. The leading zero is a vestigial OID count and is always `0` now.

```sql
UPDATE firsttable
SET text = 'somethingelse'
WHERE id = 1;

DELETE FROM firsttable;    -- empties the table
DROP TABLE firsttable;     -- removes the table itself
```

`DELETE` is DML and removes rows; `DROP` is DDL and removes the relation. The distinction matters because they are undone differently and permitted differently.

:::warning
`DELETE` and `UPDATE` without a `WHERE` clause apply to **every** row. There is no confirmation.

```sql
DELETE FROM professor WHERE pers_nr = 7;
DELETE FROM professor WHERE department = 'CM' AND level = 'AP';

UPDATE professor SET department = 'CS' WHERE level = 'AP';
UPDATE professor SET level = 'AP' WHERE level IS NULL;
```
:::

That last one is the reason `IS NULL` exists rather than `= NULL`, which is the subject of [[sql-queries#null-and-three-valued-logic|three-valued logic]].

## Data types

```sql
CREATE TABLE employees (
    emp_no     INT,
    birth_date DATE,
    name       VARCHAR(14),
    salary     NUMERIC(10,2),
    permanent  BOOLEAN,
    PRIMARY KEY (emp_no)
);
```

```sql
INSERT INTO employees VALUES (1, '1984-11-02', 'Max Maxim', 10000.00, true);

-- error: invalid input syntax for type integer
INSERT INTO employees VALUES ('A', '1983-02-21', 'Artem Nik', 2000.00, false);

-- fine: the string literal is resolved to an integer
INSERT INTO employees VALUES ('2', '1983-02-21', 'Artem Nik', 2000.00, false);

-- error: value too long for type character varying(14)
INSERT INTO employees VALUES (3, '1983-02-21', 'QWERTYUIOPASDFGHJKLL', 3000.00, false);
```

`NUMERIC(10,2)` is exact decimal — ten significant digits, two after the point — and is what money belongs in. `FLOAT` is binary floating point and is not, for the reasons in [[floating-point]].

The `VARCHAR(14)` overflow is an **error**, not a truncation, which is the behaviour to want.

## `NOT NULL` and `DEFAULT`

```sql
CREATE TABLE professor (
    pers_nr    INT,
    name       VARCHAR(30) NOT NULL,
    level      CHAR(2) DEFAULT 'AP',
    department CHAR(2) NULL,
    PRIMARY KEY (pers_nr)
);
```

```sql
INSERT INTO professor VALUES (1, 'Artem', 'AP', 'CS');

-- level omitted, so the DEFAULT 'AP' is used
INSERT INTO professor (pers_nr, name, department) VALUES (2, 'Olena', 'CS');

-- level defaults to 'AP', department has no default so it becomes NULL
INSERT INTO professor VALUES (3, 'Olaf');

-- an explicit NULL is not the default: level really is NULL here
INSERT INTO professor VALUES (4, 'Ge', NULL, 'CS');

-- error: null value in column "name" violates not-null constraint
INSERT INTO professor (pers_nr, level, department) VALUES (5, 'AP', 'CS');
```

The third and fourth statements are the pair worth comparing: **omitting** a column takes its default, **writing `NULL`** overrides it. A column with neither a default nor `NOT NULL` defaults to `NULL` implicitly, which is what `department CHAR(2) NULL` spells out.

`CHAR(n)` is blank-padded to exactly $n$ characters, so `'AP'` and `'CS'` fit and a one-letter code would be stored with a trailing space. `VARCHAR(n)` is not padded, and is almost always what is wanted.

## `PRIMARY KEY`

A primary key is `UNIQUE` and `NOT NULL` together, and a table has at most one:

```sql
INSERT INTO professor VALUES (7, 'Martin', NULL, 'CM');

-- error: duplicate key value violates unique constraint
INSERT INTO professor VALUES (7, 'Sam', NULL, 'CM');

-- error: null value in column "pers_nr" violates not-null constraint
INSERT INTO professor VALUES (NULL, 'Sam', NULL, 'CM');

-- the same error: omitting it gives NULL, and NULL is not allowed
INSERT INTO professor (name, level, department) VALUES ('Sam', NULL, 'CM');
```

Declaring it on a single column can be written inline instead:

```sql
CREATE TABLE professor (
    pers_nr    INT PRIMARY KEY,
    name       VARCHAR(30) NOT NULL,
    level      CHAR(2) DEFAULT 'AP',
    department CHAR(2) NULL
);
```

### Generated keys

`SERIAL` makes the database supply the value, from a sequence:

```sql
DROP TABLE professor;

CREATE TABLE professor (
    pers_nr    SERIAL,
    name       VARCHAR(30) NOT NULL,
    level      CHAR(2) DEFAULT 'AP',
    department CHAR(2) NULL,
    PRIMARY KEY (pers_nr)
);

INSERT INTO professor (name, level, department) VALUES ('Artem', 'AP', 'CS');
INSERT INTO professor (name, department)        VALUES ('Olena', 'CS');
INSERT INTO professor (name)                    VALUES ('Olaf');
INSERT INTO professor (name, level, department) VALUES ('Ge', NULL, 'CS');
INSERT INTO professor (name, level, department) VALUES ('Martin', NULL, 'CM');

SELECT * FROM professor;   -- pers_nr was generated: 1, 2, 3, 4, 5
```

**The column list is not optional here.** The source writes these as `INSERT INTO professor VALUES ('Artem', 'AP', 'CS')`, which fails: a bare `VALUES` is positional and must supply every column, so `'Artem'` is offered as the `pers_nr` and rejected as an integer. Naming the columns is what lets the generated one be skipped — and is worth doing everywhere, since a positional insert silently breaks the moment a column is added.

`SERIAL` is shorthand for an `INTEGER` column with its own sequence and a `DEFAULT nextval(...)`. The modern spelling is `GENERATED ALWAYS AS IDENTITY`, which is standard SQL and cannot be overridden by accident.

### Composite keys

A key may span several columns, in which case it is the **combination** that must be unique:

```sql
CREATE TABLE phone_book (
    country_code CHAR(3),
    phone        CHAR(10),
    name         VARCHAR(20),
    PRIMARY KEY (country_code, phone)
);

INSERT INTO phone_book VALUES ('41', '0791111111', 'A');
INSERT INTO phone_book VALUES ('42', '0791111111', 'B');   -- fine, different country
INSERT INTO phone_book VALUES ('41', '0791111111', 'D');   -- error, the pair repeats
```

## `ALTER TABLE`

Changing a table without recreating it, and so without losing its rows:

```sql
ALTER TABLE professor ADD COLUMN age INT;
ALTER TABLE professor DROP COLUMN age;

-- error on a non-empty table: the existing rows would have no value
ALTER TABLE professor ADD COLUMN age INT NOT NULL;

-- fine: the default supplies one
ALTER TABLE professor ADD COLUMN age INT NOT NULL DEFAULT 0;

ALTER TABLE professor ALTER COLUMN name TYPE VARCHAR(25);
```

The failing case is the general rule: a constraint can only be added if the data already satisfies it. Narrowing `VARCHAR(30)` to `VARCHAR(25)` fails the same way if any existing name is longer than $25$.
