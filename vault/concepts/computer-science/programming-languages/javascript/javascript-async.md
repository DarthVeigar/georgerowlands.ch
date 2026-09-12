---
title: JavaScript Async and Promises
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:820a5a8d05"]
---

# JavaScript Async and Promises

> One thread, an event loop, and a value that stands in for a result that has not arrived yet.

## Synchronous and asynchronous

**Synchronous** code runs one statement after another: the next line does not start until the previous one has finished. The common case where that is unacceptable is a request from a browser to a server, where the response takes hundreds of milliseconds and the page must stay usable meanwhile.

![Two sequence diagrams. Synchronous: the client makes a request and is blocked, waiting for the response, for the whole time the server is working. Asynchronous: the client makes the request and continues working while the server runs, then handles the response when it arrives.](../../../../assets/javascript-async/sync-vs-async.png)

The distinction is often described as doing several things "simultaneously", but that is not what happens and not what the diagram shows. JavaScript runs on **one** thread. What overlaps is the **waiting**: the request is handed to the browser, the thread goes back to running other code, and the result is delivered later. Nothing in the program's own code runs in parallel.

:::note If JavaScript is single-threaded, how is any of this possible?
The asynchronous work is not done by the JavaScript thread. `fetch`, timers, file reads and the rest are handed to the **host** — the browser or Node — which has real threads of its own. When the work finishes, the host places the callback on a **queue**, and the **event loop** takes an item from that queue only when the call stack is empty.

That is why a long synchronous loop freezes a page: the callbacks are ready and the loop cannot reach them.
:::

`setTimeout` is the smallest example: it asks the host to wait and then queue the callback.

```javascript
console.log("Fetching users...");

setTimeout(() => {
  const users = [
    { id: 1, name: "Alice" },
    { id: 2, name: "Bob" },
    { id: 3, name: "Charlie" }
  ];
  console.log("Users:", users);
}, 2000);

console.log("Program continues to execute...");
```

```
Fetching users...
Program continues to execute...
Users: [ { id: 1, name: 'Alice' }, { id: 2, name: 'Bob' }, { id: 3, name: 'Charlie' } ]
```

Execution carried on past the timer. And with a delay of **0** the order would be exactly the same, because the delay is a *minimum*: the callback is queued, and the queue is not consulted until the current script has run to completion. The delay says "not before", never "after exactly".

### Tasks and microtasks

There are in fact two queues, and promises use the other one. After each task, the event loop drains the **microtask** queue completely before taking the next task. Promise callbacks are microtasks; timers and I/O callbacks are tasks:

```javascript
console.log("script start");
setTimeout(() => console.log("timeout"), 0);
Promise.resolve().then(() => console.log("promise"));
console.log("script end");
```

```
script start
script end
promise
timeout
```

The promise callback wins despite the timer's zero delay, and it would win against any number of timers.

## Callback hell

Before promises, an operation that depended on a previous one had to be nested inside its callback. Doing five file operations in order, with error handling, produces this:

```javascript
const fs = require("fs");

fs.readFile("file1.txt", (err, data) => {
  if (err) { console.error(err); return; }
  const file1Contents = data.toString();
  fs.readFile("file2.txt", (err, data) => {
    if (err) { console.error(err); return; }
    const file2Contents = data.toString();
    fs.writeFile("file3.txt", file1Contents + file2Contents, (err) => {
      if (err) { console.error(err); return; }
      console.log("File3 created with the contents of file1 and file2.");
      fs.readFile("file4.txt", (err, data) => {
        if (err) { console.error(err); return; }
        const file4Contents = data.toString();
        fs.writeFile("file5.txt", file4Contents.toUpperCase(), (err) => {
          if (err) { console.error(err); return; }
          console.log("File5 created with the uppercase contents of file4.");
        });
      });
    });
  });
});
```

Two separate problems, and it is worth separating them. The **indentation** is cosmetic. The **error handling** is not: every level repeats the same three lines, and forgetting one in the middle loses the failure silently.

## Promises

A **promise** is an object standing for the eventual result of an asynchronous operation. Wrapping `setTimeout` in one shows the whole construction:

```javascript
const setTimer = duration => {
  const promise = new Promise((resolve, reject) => {
    setTimeout(() => {
      resolve("Done!");
    }, duration);
  });
  return promise;
};

setTimer(2000).then(data => {
  console.log(data);
});
```

The constructor takes one function, the **executor**, which runs immediately and synchronously, and which receives two callbacks: `resolve` for success with a value, `reject` for failure with an error. A promise is therefore in one of three states:

- **pending**, the initial state, while the work is in progress;
- **fulfilled**, the operation succeeded and its value is available;
- **rejected**, the operation failed and its reason is available.

A promise that is no longer pending is **settled**. That is a name for the pair, not a fourth state, and it has nothing to do with how many `.then` calls follow — the source describes it as a state reached "once there are no more `then()` blocks left".

The state changes exactly once: the first `resolve` or `reject` wins and every later call is ignored.

### Chaining

`then` and `catch` handle the two outcomes, and each **returns a new promise**, which is what makes chaining work rather than nesting. The rules are short and explain everything else:

- returning a plain value from a handler **fulfils** the promise it returned with that value;
- returning a promise makes the outer one adopt it, waiting for it to settle;
- throwing **rejects** it;
- `then` with no rejection handler passes a rejection along untouched, which is why one `catch` at the end covers the whole chain;
- a `catch` that returns normally **fulfils** its promise, so the chain carries on afterwards.

That last rule is the one the example below turns on:

```javascript
setTimer(2000)
  .then(data => {
    console.log(data);
    throw new Error("Oh no, it's broken :(");
  })
  .catch(err => {
    console.error("Catch 1");
    console.log(err);
  })
  .then(data => {
    console.log("We continue with work");
  })
  .catch(err => {
    console.error("Catch 2");
    console.log(err);
  })
  .finally(() => {
    console.log("All done");
  });
```

```
Done!
Catch 1
Error: Oh no, it's broken :(
We continue with work
All done
```

`Catch 2` never runs, because `Catch 1` **handled** the error: it did not rethrow, so the error is gone and the following `then` receives `undefined`. Rethrowing from `Catch 1` is what would make `Catch 2` fire, and is the reason "propagate or handle" has to be a deliberate choice at each step.

`finally` runs on both paths and is for cleanup. It receives no argument — it cannot know which path it is on — and passes the outcome through unchanged, so it can be inserted anywhere in a chain without altering it. It attaches to the promise in front of it like any other handler, rather than waiting for the chain to end.

With the promise-based file API the nested version flattens:

```javascript
const fs = require("fs").promises;

fs.readFile("file1.txt")
  .then(file1Contents =>
    fs.readFile("file2.txt").then(file2Contents => file1Contents + file2Contents))
  .then(file3Contents => fs.writeFile("file3.txt", file3Contents))
  .then(() => fs.readFile("file4.txt"))
  .then(file4Contents => fs.writeFile("file5.txt", file4Contents.toString().toUpperCase()))
  .catch(err => console.error(err));
```

One `catch` for all five operations, which is the real gain. The remaining nesting in the first step is not stylistic: `file1Contents` has to stay in scope until `file2Contents` arrives, and a flat chain gives each handler only the previous step's value. The honest fix is to stop pretending the two reads are ordered:

```javascript
Promise.all([fs.readFile("file1.txt"), fs.readFile("file2.txt")])
  .then(([a, b]) => fs.writeFile("file3.txt", a + b))
  // ...
```

which also starts them together instead of one after the other.

### The combinators

| | Settles when | With |
| --- | --- | --- |
| `Promise.all` | all fulfil, or **any** rejects | an array of values, or the first error |
| `Promise.allSettled` | all settle, however | an array of `{status, value}` / `{status, reason}` |
| `Promise.race` | the first one settles, either way | that outcome |
| `Promise.any` | the first one **fulfils** | that value, or an `AggregateError` |

`all` is the default choice, and `allSettled` the one for when partial failure is acceptable and every result is wanted.

## `async` and `await`

`async`/`await` is syntax over promises. An `async` function always returns a promise; `await` suspends the function until the awaited promise settles, yielding its value or throwing its reason.

The gain is that ordinary `try`/`catch` starts working again, so failure is handled the same way in synchronous and asynchronous code:

```javascript
function getPromisesData() {
  return fetch("https://dummyjson.com/products")
    .then(response => response.json())
    .then(data => data)
    .catch(error => {
      console.error("Promise Error 1: " + error);
      throw error;   // propagate
    });
}

async function getAsyncData() {
  try {
    const response = await fetch("https://dummyjson.com/products");
    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Async Error 1: " + error);
    throw error;     // propagate
  }
}
```

The two are equivalent, and the differences are worth stating rather than leaving to the comparison — the source marks this spot "TODODODODODODODODO explain the difference".

- **Intermediate values stay in scope.** `response` is an ordinary local, usable by everything after it. In the chain, each value reaches only the next handler, which is what forced the nesting in the file example above.
- **Control flow is the language's.** `if`, `for`, `while`, `try`/`finally` and `break` all work on awaited values; the chain has to express each of those as a combinator or a nested chain.
- **The stack trace survives.** An `await` keeps the async stack, where a `then` handler starts a fresh one, so a chain's errors often point at the library rather than at the caller.
- **They interoperate completely.** `await` takes any *thenable*, and an `async` function's result can be `.then`ed, so there is nothing to convert.

The call sites are the same either way, since both return promises:

```javascript
getPromisesData()
  .then(data => console.log("Promise Data:", data))
  .catch(error => console.error("Promise Error 2: " + error));

getAsyncData()
  .then(data => console.log("Async Data:", data))
  .catch(error => console.error("Async Error 2: " + error));
```

(Passing `data` as a second argument rather than concatenating it matters here: `"Promise Data: " + data` on an object prints `[object Object]`.)

### Awaiting in sequence and together

The one mistake worth naming, and it is the same one as in [[csharp-concurrency#async-and-await|C#]]:

```javascript
// serial: each request waits for the previous one
for (const url of urls) {
  results.push(await fetch(url));
}

// concurrent: all requests start, then all are awaited
const results = await Promise.all(urls.map(url => fetch(url)));
```

The first takes the sum of the latencies, the second the maximum. `await` **inside** the loop serializes; starting everything first and awaiting after does not.

An `async` function also begins running **immediately** and only suspends at its first `await`, so calling three of them and awaiting the results afterwards runs all three concurrently — the call is what starts the work, not the `await`.
