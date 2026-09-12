---
title: C# Lambdas and LINQ
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:27f08bbaf7"]
---

# C# Lambdas and LINQ

> Queries as a language feature, over anything that can be enumerated.

## Lambdas

A lambda is a shorter way to write a method, and all three forms below produce the same [[csharp-delegates-and-events|delegate]]:

```csharp
static bool SomePredicate(Point p)
{
    return p.X * p.Y > 100000;
}
Predicate<Point> d = SomePredicate;                       // a named method

Predicate<Point> d = delegate(Point p)                    // an anonymous method, C# 2
{
    return p.X * p.Y > 100000;
};

Predicate<Point> d = p => p.X * p.Y > 100000;             // a lambda, C# 3
```

### Closures

A lambda may use variables from the enclosing scope, which it **captures**:

```csharp
void DoSomething()
{
    var factor = 2;
    Func<int, int> multiplier = n => n * factor;
    Console.WriteLine(multiplier(3));   // 6
}
```

The capture is **by reference to the variable**, not by value of it, which produces the classic surprise:

```csharp
var actions = new List<Action>();
for (var i = 0; i < 10; i++)
    actions.Add(() => Console.WriteLine(i));

foreach (var action in actions)
    action();      // 10 10 10 10 10 10 10 10 10 10
```

There is exactly **one** `i`, shared by all ten lambdas, and by the time any of them runs the loop has finished and it holds $10$. The fix is to give each iteration its own variable:

```csharp
for (var i = 0; i < 10; i++)
{
    var j = i;                                // a new variable each iteration
    actions.Add(() => Console.WriteLine(j));  // 0 1 2 3 4 5 6 7 8 9
}
```

Worth knowing: a **`foreach`** variable has been per-iteration since C# 5, so the same code with `foreach` behaves the way people expect. The `for` loop variable has not changed, which is why the trap survives.

## LINQ

**Language Integrated Query**, in `System.Linq`, is a query language over anything implementing `IEnumerable<T>`, much as streams are in Java.

Two properties govern how it behaves:

**Deferred execution.** Building a query does nothing. It runs when the results are **accessed**, either by iterating them or by calling an immediate method such as `ToList`, `Count` or `First`. So a query defined and then used twice is evaluated twice, against whatever the source contains at that moment.

**No side effects.** A query should not modify state. It may be evaluated lazily, partially, more than once, or in parallel by [[csharp-concurrency#plinq|PLINQ]], and any of those makes a side effect unpredictable.

`List<T>.ForEach` is **not** LINQ, and is the place side effects belong:

```csharp
persons.ForEach(p => Console.WriteLine(p.FirstName));
```

### Method and query syntax

Two spellings of the same thing. Method syntax is ordinary method calls; query syntax resembles SQL, must begin with `from` and end with `select` or `group`, and may carry `where`, `orderby`, `join`, `let`, further `from` and `into` in between.

```csharp
// method syntax
var custQuery2 = customers.Where(c => c.City == "London");
var orderedByLength = names.OrderBy(n => n.Length);

// query syntax
var custQuery =
    from c in customers
    where c.City == "London"
    select c;

// mixed: query syntax in parentheses, then a method
var results = (from c in comedians select c).Count();
```

The keywords are **lowercase**; the source writes them capitalized, `FROM c IN customers`, which does not compile. Query syntax is translated to method syntax by the compiler, so it can express only what has a query keyword; `Count` and the rest need the method form.

### The operators

**Aggregation**

```csharp
var count     = array.Count();
var condCount = data.Count(x => x.Condition);
var sumAges   = persons.Sum(p => p.Age);
var minAge    = persons.Min(p => p.Age);
var maxAge    = persons.Max(p => p.Age);
var avgAge    = persons.Average(p => p.Age);
```

**Projection**

```csharp
data.Select(x => x.Name);                                // one column
data.Select(x => new { Name = x.Name, Age = x.Age });    // an anonymous type
```

**Conversion**, all of which force execution

```csharp
data.ToArray();
data.ToList();
data.ToDictionary(x => x.Name);
```

**Elements**

```csharp
data.First();                          // throws if empty
data.First(x => x.Type == Types.A);
data.FirstOrDefault();                 // default(T) if empty
data.Last();
data.LastOrDefault();
data.ElementAt(0);
```

The `OrDefault` distinction matters: `First` on an empty sequence throws, which is often what you want, and `FirstOrDefault` returns `null` or `0`, which quietly becomes a `NullReferenceException` later. `Single` and `SingleOrDefault` additionally throw if there is **more** than one, which is the right choice when "exactly one" is the invariant.

**Filtering**

```csharp
var even = array.Where(x => x % 2 == 0);
data.Where((x, index) => index <= 4 && x.Type == Types.A);   // the index is available
```

**Generation**

```csharp
Enumerable.Range(1, 10);    // 1 through 10
Enumerable.Repeat(1, 10);   // ten 1s
```

**Ordering**

```csharp
data.OrderBy(x => x.Name);
data.OrderBy(x => x.Name).ThenBy(x => x.Age);
data.OrderBy(x => x.Name).ThenByDescending(x => x.Age);
data.OrderByDescending(x => x.Name);
data.OrderBy(x => x.Name).Reverse();
```

`ThenBy` rather than a second `OrderBy` is the point: a second `OrderBy` discards the first ordering entirely.

**Partitioning**

```csharp
data.Take(3);
data.Skip(3);
data.TakeWhile(x => x.Type == Types.A);   // stops at the first that fails
data.SkipWhile(x => x.Type == Types.A);
```

`TakeWhile` and `Where` differ in exactly that stopping: `Where` keeps testing to the end.

**Quantifiers**

```csharp
if (array.Any(i => i % 2 == 0)) { }
if (array.All(i => i % 2 == 0)) { }
```

**Set operations**

```csharp
data.Intersect(dataTwo);   // elements in both
data.Union(dataTwo);       // elements in either, deduplicated
data.Except(dataTwo);      // in data, not in dataTwo
data.Concat(dataTwo);      // appended, duplicates kept
```

The source annotates `Intersect` as "the union / intersection"; it is the intersection, and `Union` is separate. The difference between `Union` and `Concat` is the deduplication.

### Grouping

```csharp
var users = new List<User>
{
    new User { Name = "John Doe",  Age = 42, HomeCountry = "USA" },
    new User { Name = "Jane Doe",  Age = 38, HomeCountry = "USA" },
    new User { Name = "Joe Doe",   Age = 19, HomeCountry = "Germany" },
    new User { Name = "Jenna Doe", Age = 19, HomeCountry = "Germany" },
    new User { Name = "James Doe", Age = 8,  HomeCountry = "USA" },
};

var usersGroupedByCountry = users.GroupBy(user => user.HomeCountry);

foreach (var group in usersGroupedByCountry)
{
    Console.WriteLine("Users from " + group.Key + ":");
    foreach (var user in group)
        Console.WriteLine("* " + user.Name);
}
```

A group **is** a sequence, with a `Key` attached, which is why the inner loop iterates it directly.

### Distinct

```csharp
students.Distinct();
students.Distinct(new StudentComparer());
```

Without a comparer, `Distinct` uses the type's `Equals` and `GetHashCode`, which for a class means **reference** equality unless they are overridden. Supplying an `IEqualityComparer<T>` is the alternative:

```csharp
public class StudentComparer : IEqualityComparer<Student>
{
    public bool Equals(Student x, Student y)
    {
        if (object.ReferenceEquals(x, y)) return true;
        if (object.ReferenceEquals(x, null) || object.ReferenceEquals(y, null)) return false;
        return x.ID == y.ID && x.Name == y.Name;
    }

    public int GetHashCode(Student obj)
    {
        if (obj == null) return 0;
        int idHash = obj.ID.GetHashCode();
        int nameHash = obj.Name == null ? 0 : obj.Name.GetHashCode();
        return idHash ^ nameHash;
    }
}
```

`GetHashCode` is not optional: `Distinct` hashes first and only compares within a bucket, so a comparer whose hash disagrees with its equality silently keeps duplicates.

### Join

```csharp
var innerJoin = studentList.Join(
    standardList,                     // inner sequence
    student => student.StandardID,    // outer key
    standard => standard.StandardID,  // inner key
    (student, standard) => new        // result
    {
        StudentName = student.StudentName,
        StandardName = standard.StandardName
    });
```

```
John - Standard 1
Moin - Standard 1
Bill - Standard 2
Ram - Standard 2
```

This is an **inner** join: the student with no `StandardID` and the standard with no students both disappear. `GroupJoin` followed by `SelectMany` with `DefaultIfEmpty` is how a left outer join is written.

### SelectMany

`SelectMany` projects each element to a sequence and **flattens** the results into one:

```csharp
IEnumerable<string> allPets = petOwners.SelectMany(petOwner => petOwner.Pets);

foreach (string pet in allPets)
    Console.WriteLine(pet);           // one loop
```

where `Select` would have given a sequence of lists:

```csharp
IEnumerable<List<string>> petLists = petOwners.Select(petOwner => petOwner.Pets);

foreach (List<string> petList in petLists)   // two loops
    foreach (string pet in petList)
        Console.WriteLine(pet);
```

The one-loop against two-loop difference is the whole of it, and it is the same operation as `flatMap` elsewhere. It is also what a `from ... from ...` in query syntax compiles to.
