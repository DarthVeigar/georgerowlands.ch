---
title: C# Concurrency and Parallelism
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:d9e7e82e4c", "src:690332ecf7"]
---

# C# Concurrency and Parallelism

> Threads, then a thread pool, then tasks, then `async`/`await`. Each layer exists because the one below it is too expensive to use directly.

Three words that are not synonyms, and the distinction is the same one [[concurrent-programming|made elsewhere]] in this vault:

- **multithreading** is the use of multiple threads;
- **concurrency** means the order in which tasks execute is not determined;
- **parallelism** means simultaneous execution, on multiple cores.

## Threads

```csharp
class Printer {
    char ch;
    int sleepTime;

    public Printer(char c, int t) {
        ch = c;
        sleepTime = t;
    }

    public void Print() {
        for (var i = 0; i < 100; i++) {
            Console.Write(ch);
            Thread.Sleep(sleepTime);
        }
    }
}

class Test {
    static void Main() {
        var a = new Printer('.', 60);
        var b = new Printer('*', 70);
        new Thread(() => a.Print()).Start();
        new Thread(() => b.Print()).Start();
    }
}
```

![The .NET thread state machine: Unstarted to Running on Start, Running to WaitSleepJoin on Wait, Sleep or Join and back on Interrupt, Pulse or the sleep expiring, Running to Suspended on Suspend and back on Resume, and to Stopped on Abort or normal termination.](../../../../assets/csharp-concurrency/thread-states.png)

`Suspend`, `Resume` and `Abort` are on that diagram and are all **obsolete**: suspending a thread at an arbitrary point can stop it holding a lock, and `Abort` injects an exception wherever the thread happens to be, which is the same unsafety as [[coordination-primitives#interruption|`Thread.stop()` in Java]]. Cancellation in modern .NET goes through a `CancellationToken` the thread checks.

### Foreground and background

A **foreground** thread keeps the process alive; the program does not terminate while one is running. A **background** thread does not:

```csharp
var bgThread = new Thread(/* ... */);
bgThread.IsBackground = true;
bgThread.Start();
```

The consequence is that background threads are killed abruptly at exit with no chance to clean up, which is the reason a thread doing anything that must be finished should be a foreground thread or be waited for.

## The thread pool

Creating a thread is expensive: roughly a million clock cycles, about a megabyte of stack, and a trip into the kernel. For short work that cost dominates.

The **thread pool** keeps threads alive and hands them out:

```csharp
ThreadPool.QueueUserWorkItem(o => { /* ... */ });
```

with a fixed set of constraints that follow from the threads being shared. The count is limited and further requests queue. The threads are **background** threads. Their priority and state must not be changed, because they are given back afterwards. And the work should be **short**, since a long-running item occupies a pool thread that something else is waiting for.

```csharp
Environment.ProcessorCount            // how many cores

var t = new Thread(() => { /* ... */ });
t.Start();
t.Join();                             // wait for it

lock (someObject) { }                 // mutual exclusion

var sem = new Semaphore(0, 3);        // initial count, maximum
sem.WaitOne();
sem.Release();

var b = new Barrier(7);               // all seven meet here
b.SignalAndWait();
```

`lock (o) { ... }` is syntax for `Monitor.Enter`/`Monitor.Exit` in a `try`/`finally`, so it is the [[locking|`synchronized` block]] under another name, including the reentrancy.

## The Task Parallel Library

The **TPL** raises the abstraction from threads to **tasks**: units of work that the runtime schedules, usually onto the thread pool, with composition and results built in.

### Data against task parallelism

**Data parallelism** runs the same function over split data: processing $1000$ elements on two cores, each handling $500$.

**Task parallelism** runs different functions, over the same or different data: one task sharpening $100$ images while another resizes them.

(The source's example says "processing 100 elements, two cores work on 500 each".)

### `Parallel.For` and `Parallel.ForEach`

```csharp
// sequential
for (var i = 0; i < 10; i++)
    Console.WriteLine(i);

// parallel
Parallel.For(0, 10, i =>
{
    Console.WriteLine(i);   // order is unspecified
});
```

```csharp
string[] capitals = { "London", "Paris" /* ... */ };

foreach (var city in capitals)
    Console.WriteLine(city);

Parallel.ForEach(capitals, city =>
{
    Console.WriteLine(city);   // order is unspecified
});
```

Both block until every iteration has finished, and both require the body to be free of ordering assumptions and of unsynchronized shared state.

### `Parallel.Invoke`

```csharp
Parallel.Invoke(
    () => Function1(),
    () => Function2());
```

Returns when all the actions have finished, in unspecified order, and **may** run them in parallel: with more actions than cores, or under load, some will run sequentially. It is a request, not a guarantee.

### Tasks

```csharp
Task<double>[] tasks =
{
    Task.Run(() => DoComputation1()),
    Task.Run(() => DoComputation2())
};

var results = new double[tasks.Length];
for (var i = 0; i < tasks.Length; i++)
    results[i] = await tasks[i];
```

`Task.Run` queues work to the pool and returns a handle to its eventual result.

### PLINQ

`AsParallel()` parallelizes a [[csharp-lambdas-and-linq|LINQ]] query:

```csharp
var query = Enumerable.Range(3, 30)
    .Where(n => SomePredicate(n))
    .Sum(n => n * n);

var parallelQuery = Enumerable.Range(3, 30).AsParallel()
    .Where(n => SomePredicate(n))
    .Sum(n => n * n);
```

with the partitioning strategy following from how the source is produced: `AsParallel()` uses **chunk partitioning**, where threads take chunks as they finish, and `ParallelEnumerable.Range(3, 30)` uses **range partitioning**, where each thread's share is assigned up front. Chunking balances uneven work; ranges avoid the coordination.

Four knobs:

- `.WithDegreeOfParallelism(4)` caps the threads;
- `.WithExecutionMode(ParallelExecutionMode.ForceParallelism)` overrides PLINQ's judgement, since it only parallelizes when it estimates a benefit;
- `.AsOrdered()` preserves the input order, at a cost;
- `.AsUnordered()` gives that requirement up again after a stage that needed it.

And the standing requirement: **no side effects**, because the query runs on several threads at once and neither the order nor the interleaving is defined.

## `async` and `await`

`Task.Run` moves work to another thread. `async`/`await` does something different and more important: it releases the current thread while waiting for something that is not computing at all, such as a network response.

```csharp
private async void executeAsync_Click(object sender, RoutedEventArgs e)
{
    var watch = System.Diagnostics.Stopwatch.StartNew();

    await RunDownloadParallelAsync();       // without await, the timing below is meaningless

    watch.Stop();
    resultsWindow.Text += $"Total execution time: {watch.ElapsedMilliseconds}";
}
```

The comparison the source builds is the useful part. Downloading six sites synchronously blocks the UI thread for the whole run:

```csharp
private void RunDownloadSync()
{
    foreach (string site in PrepData())
    {
        WebsiteDataModel results = DownloadWebsite(site);
        ReportWebsiteInfo(results);
    }
}
```

Awaiting each one in turn frees the UI but still takes the sum of the six:

```csharp
private async Task RunDownloadAsync()
{
    foreach (string site in PrepData())
    {
        WebsiteDataModel results = await Task.Run(() => DownloadWebsite(site));
        ReportWebsiteInfo(results);
    }
}
```

Starting all six and awaiting them together takes as long as the slowest:

```csharp
private async Task RunDownloadParallelAsync()
{
    List<Task<WebsiteDataModel>> tasks = new List<Task<WebsiteDataModel>>();

    foreach (string site in PrepData())
        tasks.Add(Task.Run(() => DownloadWebsite(site)));

    var results = await Task.WhenAll(tasks);

    foreach (var item in results)
        ReportWebsiteInfo(item);
}
```

The distinction to hold on to: `await` **inside** the loop serializes, `await` **after** the loop parallelizes. It is the single most common `async` mistake.

```csharp
async Task<int> Delay1() { await Task.Delay(1000); return 1; }
async Task<int> Delay2() { await Task.Delay(2000); return 2; }
async Task<int> Delay3() { await Task.Delay(3000); return 3; }

var t1 = Delay1();    // all three start here
var t2 = Delay2();
var t3 = Delay3();

Console.WriteLine("{0} {1} {2}", await t1, await t2, await t3);   // 3 seconds total

// or, ignoring the results
await Task.WhenAll(t1, t2, t3);
Console.WriteLine("All done!");
```

Three seconds rather than six, because the tasks were **started** before anything was awaited. An `async` method begins running immediately and returns its `Task` at the first `await`.

:::note `async void`
`executeAsync_Click` above returns `void` rather than `Task`, which is correct here and almost nowhere else: an `async void` method cannot be awaited and an exception inside it cannot be caught by the caller, it goes straight to the process-level handler. Event handlers are the one sanctioned use, because the event signature requires `void`.
:::
