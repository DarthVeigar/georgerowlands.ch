---
title: Actor Model
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [theory, reference]
status: draft
sources: ["src:d71c7ee3b8"]
---

# Actor Model

> Every other page in this track manages shared mutable state. This one abolishes it.

An **actor** is the primitive unit of computation: an autonomous concurrent object that runs asynchronously of every other actor and consists of three things.

- **private state**, which no other actor can reach;
- an **inbox**, or mailbox, holding received messages in FIFO order;
- **behaviour**, executed when a message is taken from the inbox.

![Several actors, each a circle with an arrow, one shown with its own mailbox and an isolated state box, connected by envelope-labelled arrows representing messages sent between them.](../../../assets/actor-model/actors.png)

The rule that makes the model work is total isolation: **actors never share memory**. The only way state reaches another actor is as a message, and a message is a value, not a reference into someone's heap.

So there is nothing to lock. No [[locking|mutual exclusion]], no [[java-memory-model|visibility]] reasoning at the level of individual fields, no [[safe-object-sharing|publication]] hazards, because the conditions that create them are gone. An actor processes one message at a time, so its own state is touched by one thread at a time by construction.

The price is that everything becomes asynchronous and every interaction becomes a protocol.

## Akka

Actors on the JVM are usually Akka. Akka's own figures are 50 million messages per second on one machine and roughly 2.5 million actors per gigabyte of heap, which are vendor numbers but do convey the intended scale: actors are meant to be cheap enough to create one per entity, not per thread.

### Creating an actor

An **actor system** is the container all actors live in. An actor is defined by extending `Actor` and implementing `receive`, and is created through the system's `actorOf`, which returns an immutable `ActorRef` rather than the actor itself. Constructing one with `new` throws `akka.actor.ActorInitializationException`; the reference is the only handle anyone gets, which is what enforces the isolation. Messages are sent with `!`.

```scala
import scala.language.postfixOps // required for `a ! msg`
import akka.actor.{ActorSystem, Actor, ActorRef, Props}

val as = ActorSystem("as") // Actor infrastructure
class PrintActor extends Actor { // Actor definition
    var nthRequest = 0 // Mutable state
    def receive = { case msg => // Behavior
        nthRequest += 1
        println(s"$nthRequest:$msg")
    }
}
val printActor: ActorRef = as.actorOf(Props[PrintActor]) // Creates and starts actor

printActor ! "Hello"
printActor ! "Bye"
```

`nthRequest` is a plain mutable `var`, with no synchronization, and it is safe. That is the model paying for itself.

For a constructor with arguments:

```scala
class HelloActor(myName: String) extends Actor {
    def receive = {
        case "hello" => println(s"hello from $myName")
        case _       => println(s"'huh?', said $myName")
    }
}

object Main extends App {
    val as = ActorSystem("HelloSystem")
    val helloActor = as.actorOf(Props(new HelloActor("Fred")), name = "helloActor")
}
```

or as an anonymous subclass:

```scala
val print: ActorRef = as.actorOf(Props(
    new Actor {
        def receive = { case msg => println(msg) }
    }
))
```

Actors form **hierarchies**. An actor creates children through its own `context`, which makes it their supervisor:

```scala
val as = ActorSystem("as")

class ChildActor() extends Actor {
    def receive = {
        case msg => println("I'm " + self + " : " + msg) // self is like this in actor
    }
}

class ParentActor extends Actor {
    val child = context.actorOf(Props[ChildActor], "child")
    def receive = {
        case msg: String =>
        child ! "Greets from dad"
        println(msg)
    }
}

val p = as.actorOf(Props[ParentActor], "parent")
p ! "Hi Kid"
p ! "Bye Kid"
```

### Sending

`!`, **tell**, is asynchronous: it puts the message in the receiver's mailbox and returns immediately. A message can be anything, since the parameter type is `Any`.

Delivery is **at-most-once**, with no guarantee, which the documentation cheerfully calls send-and-pray. Within a local actor system it is as reliable as a method call; across a network it is not, and the application has to decide what to do about it. The weak guarantee is deliberate: stronger delivery semantics cost acknowledgements and retries, and the application often knows a cheaper way to be idempotent.

### Receiving

`receive` defines the actor's **initial** behaviour, and its type is the interesting part:

$$
\texttt{def receive: PartialFunction[Any, Unit]}
$$

A **partial function** is defined only for some arguments, which is exactly the right shape for "the messages I understand". `isDefinedAt` asks whether a given argument is covered:

```scala
val pf: PartialFunction[Any,Unit] = {
    case i: Int if i > 42 => println("huge")
    case s: String => println(s.reverse)
}
pf.isDefinedAt(42) // false
pf.isDefinedAt(43) // true
```

Messages with no matching case are **unhandled**, and are published to the actor system's **EventStream**, a dead-letter office that listeners can subscribe to in order to see what is falling through.

:::note Not a `MatchError`
The source says an unmatched message produces a `MatchError` *and* is published to the EventStream. Akka checks `isDefinedAt` before applying `receive` precisely so this does not throw: the message goes to `unhandled`, which publishes it. A `MatchError` does appear if a partial function is applied directly somewhere in the actor's own code.
:::

Messages are conventionally **case classes**, because they document the vocabulary an actor understands, which is its API, and because they destructure cleanly in a match. Cases can be refined with guards:

```scala
case class PrintMsg(msg: String)
case class ShoutMsg(msg: String)
class PrintActor extends Actor {
    def receive = {
        case PrintMsg(m) if m.contains("@") => println("mail: " + m)
        case PrintMsg(m) => println("text: " + m)
        case ShoutMsg(m) => println("RECEIVED: " + m.toUpperCase)
    }
}
```

Message processing runs on a thread pool, so successive messages to one actor are **not** necessarily handled by the same thread. Two guarantees make that safe, and they are the actor model's version of [[java-memory-model|happens-before]]:

- sending a message **happens-before** receiving it;
- processing one message **happens-before** processing the next message by the same actor.

The second is what makes an actor's own mutable state safe: consecutive message handlers are ordered even when they run on different threads.

### `self` and `sender`

Use `self` to refer to the current actor, which is an `ActorRef` and therefore safe to pass around, unlike `this`. The sender of the message being processed is available as `sender`.

Passing the reply address explicitly:

```scala
val as = ActorSystem("as")

case class Msg(msg: String, sender: ActorRef)

class EchoActor extends Actor {
    def receive = { case Msg(msg,client) => client ! msg}
}
val echoActor = as.actorOf(Props[EchoActor])

class Sender extends Actor {
    echoActor ! Msg("Hello", self)
    def receive = { case t => println(t) }
}
```

and letting the framework carry it:

```scala
val as = ActorSystem("as")

class EchoActor extends Actor {
    def receive = { case msg => sender ! msg }
}
val echoActor = as.actorOf(Props[EchoActor])

class Sender extends Actor {
    echoActor ! "Hello"
    def receive = { case t => println(t) }
}
```

`context.setReceiveTimeout` sets an inactivity timeout; when it is exceeded a `ReceiveTimeout` message is delivered like any other, which is how an actor detects that nothing is happening without stepping outside the message model.

```scala
class TimeOutActor extends Actor {
    context.setReceiveTimeout(3.second)
    def receive = {
        case "Tick" => println("Tick")
        case ReceiveTimeout => println("TIMEOUT")
    }
}
```

#### The ask pattern

Fire-and-forget is awkward when a reply is actually needed. `?`, **ask**, sends a message and returns a `Future` that completes with the reply.

```scala
class EchoActor extends Actor {
    def receive = { case msg => sender ! msg }
}
val as = ActorSystem("as")
val echoActor = as.actorOf(Props[EchoActor])
implicit val timeout = Timeout(3.seconds) // consumed by '?'
val futResult: Future[Any] = (echoActor ? "Hello") // completed with AskTimeoutException in case of timeout
// OR
val timeout = Timeout(3 seconds)
val futResultString: Future[String] = (echoActor ? ("Hello")(timeout)).mapTo[String] // cast to specific type

import as.dispatcher // ExecutionContext required by Future#map, Future#onComplete etc.
futResultString.map(s => s.toUpperCase)
```

The timeout is mandatory, and that is the honest part of the design: a request-response over an at-most-once channel can simply never be answered, so the failure case has to be named up front. The `Future[Any]` also has to be cast, since the message protocol is untyped.

## Actors as state machines

An actor is a natural finite state machine: the states are the actor's behaviour and the events are messages.

```plantuml
@startuml
[*] --> Off
Off --> On
On --> Off
@enduml
```

The direct encoding keeps the state in a field and branches on it:

```scala
case object On
case object Off
class Switch extends Actor {
    var on = false
    def receive = {
        case On if !on => println("turned on"); on = true
        case Off if on => println("turned off"); on = false
        case _ => println("ignore")
    }
}
```

**Hot swapping** does better by replacing the behaviour itself. `context.become` installs a new `receive`, so the state *is* which function is installed and the guards disappear:

```scala
class Switch extends Actor {
    val offBehavior: PartialFunction[Any,Unit] = {
        case On => println("turned on"); context.become(onBehavior)
        case _ => println("ignore")
    }
    val onBehavior: PartialFunction[Any,Unit] = {
        case Off => println("turned off"); context.become(offBehavior)
        case _ => println("ignore")
    }
    def receive = offBehavior // initial behavior
}
```

The behaviours can also be **stacked** rather than replaced. Passing `false` as the second argument to `become` pushes the new behaviour on top of the old, and `unbecome()` pops back to it, which is what a temporary mode wants:

```scala
class Switch extends Actor {
    val offBehavior: PartialFunction[Any,Unit] = {
        case On => println("turned on"); context.become(onBehavior, false)
        case _ => println("ignore")
    }
    val onBehavior: PartialFunction[Any,Unit] = {
        case Off => println("turned off"); context.unbecome()
        case _ => println("ignore")
    }
    def receive = offBehavior
}
```
