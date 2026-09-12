---
title: Behavioural Patterns
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:c952c08849", "src:7ea266169e", "src:964b98c81b", "src:82c16f0792", "src:df5c6223b3"]
---

# Behavioural Patterns

> How objects decide what to do, and how they tell each other about it.

## Strategy

The **strategy** pattern defines a family of interchangeable algorithms so that new ones can be added without touching the code that uses them. Encryption schemes, compression formats, sorting orders.

One boundary is worth stating: if the algorithm varies only in its **parameters**, this is not the strategy pattern, it is a function with arguments.

```plantuml
@startuml
class Context{
}
interface StrategyInterface{
    algorithm()
}
class VariantA{
    algorithm()
}
class VariantB{
    algorithm()
}

StrategyInterface <--o Context
StrategyInterface <|-- VariantA
StrategyInterface <|-- VariantB
@enduml
```

The hard part is the interface, and it has to be **powerful enough for every algorithm the family will ever hold**, including the ones not yet written. Too narrow and a future variant cannot be expressed; too wide and every variant implements methods it does not need.

```java
public class SecureChannel {
    public interface Algorithm {
        public int[] encrypt(byte[] key, int[] plain);
        public int[] decrypt(byte[] key, int[] encrypted);
    }

    private Algorithm algorithm;

    public void setAlgorithm(Algorithm algorithm) {
        if (algorithm == null) throw new IllegalArgumentException();
        this.algorithm = algorithm;
    }

    public void send(byte[] key, int[] plain) {
        write(algorithm.encrypt(key, plain));
    }

    public int[] receive(byte[] key) {
        return algorithm.decrypt(key, read());
    }
}
```

This is [[oop-design-principles#favour-composition-over-inheritance|composition over inheritance]] in its purest form: the alternative, a `SecureChannel` subclass per algorithm, fixes the choice at compile time, where `setAlgorithm` changes it at runtime.

## State

The **state** pattern lets an object alter its behaviour when its internal state changes, by moving the state-dependent behaviour into objects of its own.

A ticket machine is the standard example: it is in `INIT`, `enterMoney` is called, and it becomes `MONEY_ENTERED`, with each state answering the same requests differently.

```plantuml
@startuml
class Context{
    request() = currentState.handle()
}
interface StateInterface{
    handle()
}
class ConcreteStateA{
    handle()
}
class ConcreteStateB{
    handle()
}

StateInterface <-- Context : uses
StateInterface <|-- ConcreteStateA
StateInterface <|-- ConcreteStateB
@enduml
```

:::info State and strategy have the same diagram
They do, and the difference is entirely in intent and in who chooses.

A **strategy** is chosen from **outside** and does not change itself; the variants do not know about each other. A **state** changes **itself**, or has the context change it, in response to what happens; the variants form a machine and typically do know their successors.

So the class diagram is a poor guide here, and the question to ask is whether the alternatives are a menu or a graph.
:::

The hardest part is defining the state interface, and there is a mechanical way to do it: **draw the state diagram first.** The actions on the transitions become the methods of the interface, and the states become the concrete classes.

### Transitions

Three ways to arrange who changes the state:

- **decentralized**: the state objects initiate it. Each state must know its successors and either call `context.setState(s)` or return the new state for the context to install.
- **parameterized**: the state signals which transition happened by returning a key, a string or an int, and the context holds the mapping from keys to states.
- **centralized**: the context initiates every transition, with the states informed when they are activated and deactivated.

Decentralized keeps each transition next to the logic that triggers it and scatters the machine; centralized puts the whole machine in one readable place and makes the context know everything.

### Creating the state objects

**On demand**, `c.setState(new StateB())`, when transitions are rare. **Ahead of time**, `c.setState(c.STATE_B)`, with the states stored in the context, when they are frequent. The second requires the state objects to be **stateless**, since they are shared.

```java
public class TicketMachine {
    private int destination;
    private boolean firstClass, dayTicket, halfPrice;
    private double price, enteredMoney;

    private interface State {
        void setDestination(int destination);
        void setFirstClass(boolean firstClass);
        void setDayTicket(boolean dayTicket);
        void setHalfPrice(boolean halfPrice);
        void enterMoney(double amount);
        void cancel();
    }

    private final State INIT = new StateInit();
    private final State DEST_SELECTED = new StateDestSelected();
    private final State MONEY_ENTERED = new StateMoneyEntered();
    private State state = INIT;

    public void enterMoney(double amount) {
        state.enterMoney(amount);
    }
    // etc...

    abstract class AbstractState implements State {
        public void setDestination(int destination) { throw new IllegalStateException(); }
        public void setFirstClass(boolean firstClass) { throw new IllegalStateException(); }
        public void setDayTicket(boolean dayTicket) { throw new IllegalStateException(); }
        public void setHalfPrice(boolean halfPrice) { throw new IllegalStateException(); }
        public void enterMoney(double amount) { throw new IllegalStateException(); }
        public void cancel() { state = INIT; }
    }

    class StateDestSelected extends AbstractState {
        public void setFirstClass(boolean fc) {
            firstClass = fc;
            price = calculatePrice(destination, firstClass);
        }
        public void enterMoney(double amount) {
            state = MONEY_ENTERED;
            state.enterMoney(amount);
        }
    }

    class StateMoneyEntered extends AbstractState {
        public void enterMoney(double amount) {
            enteredMoney += amount;
            if (enteredMoney >= price) {
                printTicketWithChange(destination, price, firstClass);
                state = INIT;
            }
        }
    }
}
```

The `AbstractState` base throwing on everything is the idiom to notice: each concrete state overrides only the actions that are legal in it, and every illegal action fails loudly rather than being silently ignored. Note also that `StateDestSelected.enterMoney` transitions **and then re-dispatches**, so the new state handles the call.

:::note The listing needed respacing
The source's version has the types and identifiers run together throughout, `intdestination`, `booleanfirstClass`, `firstClass= fc`, `enteredMoney>= price`, which are copy-and-paste artefacts and do not compile. The spacing is restored above and nothing else is changed.
:::

## Observer

The **observer** pattern lets dependent objects be notified of changes in another object without that object knowing anything about them. It is also called listener, or publish-subscribe.

```plantuml
@startuml
interface SubjectInterface{
    +registerObserver()
    +removeObserver()
    +notifyObservers()
}
class ConcreteSubject{
    -state
    +registerObserver()
    +removeObserver()
    +notifyObservers()
    +getState()
    +setState()
}
interface ObserverInterface{
    +update()
}
class ConcreteObserver{
    -observedObject
    +update()
}

SubjectInterface <|-- ConcreteSubject
SubjectInterface --> ObserverInterface
ObserverInterface <|-- ConcreteObserver
ConcreteObserver --> ConcreteSubject
@enduml
```

An abstract class is often used for the subject rather than an interface, because the three registration methods are always implemented identically and the base class can also hold the collection of observers.

### When to notify

Either **on every `setState`**, which is the usual choice and the easiest to get right, at the cost of a great many notifications; or **explicitly**, when the subject judges it worthwhile, at the cost of remembering to.

### What to send: push or pull

**Pull.** `update()` with no arguments: observers are told only that something changed and fetch what they need themselves.

**Push.** The subject sends the change, in one of three shapes:

- `update(Subject s, Color c)`, the sender and the exact datum. Simple, and awkward when several things changed at once;
- `update(Subject s, Object args)`, the sender and a bundle, as in C#;
- `update(Event e)`, one event object carrying everything, as in JavaFX and Swing.

Pull keeps the interface stable and costs an extra call; push saves the call and couples the interface to what is being observed.

### Things that go wrong

**Cascades.** One state change notifies observers that change state, which notifies more. A small edit can trigger a great deal of work.

**Infinite loops.** An observer that changes the subject's state inside `update` is notified again. Nothing prevents this.

**Redundant notifications.** Check that the state has **actually** changed before notifying, and refuse to register the same observer twice.

**Concurrent modification.** An observer that detaches itself inside `update` mutates the very collection `notifyObservers` is iterating. In Java a `CopyOnWriteArrayList` solves it, since the iteration runs over a snapshot.

Note that the coupling really is loose: the subject knows only the observer interface, and notification is a **broadcast** with each observer deciding what to do.

```java
public interface Observer {
    void update(Object o);
}

public class NewsAgency {
    private String news;
    private List<Observer> channels = new ArrayList<>();

    public void addObserver(Observer channel) {
        this.channels.add(channel);
    }

    public void removeObserver(Observer channel) {
        this.channels.remove(channel);
    }

    public void setNews(String news) {
        this.news = news;
        for (Observer channel : this.channels) {
            channel.update(this.news);
        }
    }
}

public class NewsChannel implements Observer {
    private String news;

    @Override
    public void update(Object news) {
        this.news = (String) news;
    }
}
```

This omits the subject interface, which is fine with one subject and should be added once there are several.

:::note Two things corrected
The source's `NewsChannel.update` calls `this.setNews(...)`, a method the class does not define. Assigning the field directly is what was meant.

It also suggests `java.util.Observable` and `java.util.Observer` while noting they are "often not recommended". They were **deprecated in Java 9**, for reasons worth knowing: `Observable` is a class rather than an interface, so it burns the single inheritance slot; it carries no type information, passing `Object`; and its notification order and thread-safety are unspecified. Use a listener interface of your own, or a reactive library.
:::

## Command

The **command** pattern turns a request into a stand-alone object, so the invoker need not know how it is carried out. Because the request is now an object, it can be **stored**, which is what buys queueing, delayed execution, logging and undo.

```plantuml
@startuml
Command <-- Invoker  : calls
Command <|-- CommandImpl
Receiver <-- CommandImpl : calls

class Invoker {
    void setCommand(Command c)
    void execute()
}

interface Command{
    void execute()
    void undo()
}

class Receiver{
    action()
}
@enduml
```

Three roles: the **invoker** holds commands and triggers them, the **command** knows what to do and to whom, and the **receiver** does the actual work.

```java
// Command interface
public interface Order {
    void execute();
}

// Receiver
public class Stock {
    private String name = "ABC";
    private int quantity = 10;

    public void buy() {
        System.out.println("Stock [ Name: " + name + ", Quantity: " + quantity + " ] bought");
    }

    public void sell() {
        System.out.println("Stock [ Name: " + name + ", Quantity: " + quantity + " ] sold");
    }
}

// Concrete commands
public class BuyStock implements Order {
    private Stock abcStock;

    public BuyStock(Stock abcStock) {
        this.abcStock = abcStock;
    }

    public void execute() {
        abcStock.buy();
    }
}

public class SellStock implements Order {
    private Stock abcStock;

    public SellStock(Stock abcStock) {
        this.abcStock = abcStock;
    }

    public void execute() {
        abcStock.sell();
    }
}

// Invoker
public class Broker {
    private List<Order> orderList = new ArrayList<Order>();

    public void takeOrder(Order order) {
        orderList.add(order);
    }

    public void placeOrders() {
        for (Order order : orderList) {
            order.execute();
        }
        orderList.clear();
    }
}

// Client
public class CommandPatternDemo {
    public static void main(String[] args) {
        Stock abcStock = new Stock();

        BuyStock buyStockOrder = new BuyStock(abcStock);
        SellStock sellStockOrder = new SellStock(abcStock);

        Broker broker = new Broker();
        broker.takeOrder(buyStockOrder);
        broker.takeOrder(sellStockOrder);

        broker.placeOrders();
    }
}
```

`Broker` never mentions `Stock`, `buy` or `sell`. That is the decoupling, and it is what lets the list of pending orders be held, reordered or persisted.

:::note Undo is promised and not delivered
The structure diagram declares `void undo()` on the interface and the opening paragraph sells undo as a benefit, but the `Order` interface in the example has only `execute()` and no command implements the inverse.

Undo is the part that takes real work: each command must capture enough state to reverse itself, which for `SellStock` means recording what was sold and at what price, and the invoker must keep a history stack rather than clearing the list.

The source's listing also breaks its `System.out.println` string literals across lines, which Java does not permit; they are joined above.
:::

## Template method

The **template method** defines the skeleton of an algorithm in a superclass and lets subclasses override individual steps without changing the structure.

```plantuml
@startuml
abstract class AbstractClass {
    +algorithm()
    +step1()
    +step2()
}

class ConcreteClass1 {
    +step1()
    +step2()
}

class ConcreteClass2 {
    +step1()
    +step2()
}

class ConcreteClass3 {
    +step2()
}

AbstractClass <|-- ConcreteClass1
AbstractClass <|-- ConcreteClass2
AbstractClass <|-- ConcreteClass3
@enduml
```

`algorithm()` is the template: it calls `step1()` and `step2()` in a fixed order and is not overridden. The subclasses supply the steps, and `ConcreteClass3` overriding only one shows the point, since the base class can give the rest a default.

It is worth comparing with [[behavioural-patterns#strategy|strategy]], which solves a related problem the other way. Template method uses **inheritance** and varies steps *within* one algorithm; strategy uses **composition** and swaps the algorithm whole. Template method therefore fixes the choice at compile time and inverts control, the base class calling down into the subclass, which is why it is sometimes called the Hollywood principle: don't call us, we'll call you.
