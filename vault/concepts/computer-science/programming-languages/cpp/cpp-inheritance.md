---
title: C++ Inheritance
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:8cc7aaa8a7"]
---

# C++ Inheritance

> Like Java's, until it isn't: nothing is virtual by default, base classes can be inherited more than once, and assignment slices.

```cpp
class Person {
    string m_name;
    int m_age;
public:
    Person(const string& name, int age) : m_name(name), m_age(age) {}
    virtual string getName() const { return m_name; }
    void setName(const string& name) { m_name = name; }
    int getAge() const { return m_age; }
    void setAge(int age) { m_age = age; }
    void print() const {
        cout << "Name: " << m_name << endl;
        cout << "Age: " << m_age << endl;
    }
};

class Student : public Person {
    int m_number;
public:
    Student(const string& name, int age, int nr)
        : Person(name, age), m_number(nr) {}   // call the base constructor
    int getNumber() const { return m_number; }
    void setNumber(int nr) { m_number = nr; }
    void printNumber() const {
        cout << "Student number: " << m_number << endl;
    }
};
```

The base constructor is called from the derived class's **initializer list**. If it is not named there, the base's default constructor is called, and if there isn't one, the code does not compile.

:::warning Assigning a derived object to a base variable slices it
```cpp
Student student("Anna", 21, 50101);
Person pers2 = student;   // slicing
pers2.print();
// pers2.printNumber();   // gone
```

`pers2` is a `Person`, so it has room for a `Person` and nothing more. The `Student` part is not converted or hidden, it is **discarded**, and what remains is a `Person` with the student's name and age. Virtual dispatch on `pers2` will also find `Person`'s overrides, not `Student`'s, because the object genuinely is a `Person` now.

This is why polymorphism in C++ requires a **pointer or reference**: only those can refer to an object of a different type than they are declared with. It is also why a base class with virtual functions is often given a deleted or protected copy assignment.
:::

## Inheriting constructors

`using Base::Base;` makes the base class's constructors available in the derived class:

```cpp
class A
{
    int m_val;
public:
    A(int x) : m_val(x) {}
};

class B : public A
{
public:
    using A::A;
};
```

Without it, `B` has only its implicitly declared default constructor, which would call `A`'s default constructor, which does not exist.

## Destructors

A derived destructor runs its own body first, then the base's, so cleanup happens from the most-derived part inwards: dynamically allocated members are released before the base they may depend on.

A destructor should be written only when there is something to release. If there is not, the compiler-generated one is correct and free.

:::note When the destructor runs
The source says "the destructor will also be called at the end of the block in which a **static** object was used". It is an **automatic** object, an ordinary local, whose destructor runs at the end of its block. A `static` object's destructor runs at program exit, which is the distinction that matters when a static holds a resource.
:::

## Name hiding in overload resolution

A derived class declaring a function with the same **name** as one in the base hides **every** base overload of that name, whatever the signatures.

```cpp
void Person::foo(char c);
void Student::foo(int i);
```

```cpp
Student s;
s.foo(10);    // Student::foo(int)
s.foo('A');   // Student::foo(int), with char converted to int
```

The second call is the surprise. Two ways to get the base version back:

- **re-expose it**, with `using Person::foo;` in `Student`, which brings the base overloads into the same overload set so ordinary resolution picks the `char` one;
- **name it**, `s.Person::foo('A');`.

:::note What the compiler is actually doing
The source describes it as "the compiler looks first in the child... only after it has checked all functions in the child will it scan the parent". That is not the rule, and the difference matters.

Name lookup stops at the **first scope that contains the name at all**. Having found `foo` in `Student`, the compiler never looks at `Person`, even if `Student`'s only `foo` is a poor match and `Person` has a perfect one. Overload resolution then runs on that one candidate. So it is not "child first, then parent"; it is "child only".
:::

## Casting between related types

A pointer or reference need not have the same type as the object it refers to.

```cpp
Student* stud2 = new Student("Bob", 20, 50111);
Person* pers2 = new Student("Anna", 21, 50101);
pers2->print();
Person* pers3 = stud2;                              // implicit up-cast
Student* stud3 = static_cast<Student*>(pers2);      // down-cast, unchecked
stud3->printNumber();
```

Up-casting is implicit and always safe. Down-casting with `static_cast` compiles whether or not the object really is a `Student`, and unlike slicing, nothing is lost in either direction: only the type of the *handle* changes.

:::note The source marks a legal cast as not working
It comments out `Student* stud4 = dynamic_cast<Student*>(pers2);` with "does not work". `pers2` points at an actual `Student`, and `Person` has a virtual function so it is polymorphic, which is exactly the case `dynamic_cast` is for. It succeeds.
:::

Smart pointers have their own casts, with the same rules:

```cpp
shared_ptr<Person> spPers = make_shared<Person>("Bob", 21);
shared_ptr<Person> spStud = make_shared<Student>("Anna", 20, 50010);
auto sp1 = static_pointer_cast<Student>(spStud);
auto sp2 = dynamic_pointer_cast<Student>(spStud);
auto sp3 = dynamic_pointer_cast<Student>(spPers);   // nullptr
```

## RTTI

The danger of an unchecked down-cast is that it produces a pointer that compiles, does not crash immediately, and reads the wrong memory later:

```cpp
Person* pers = new Person("Anna", 21);
Student* stud = (Student*)pers;                     // no check
Student* stud2 = static_cast<Student*>(pers);       // no check
stud->printNumber();                                // reads memory that is not there
```

**Run-time type information** records each object's dynamic type, and `dynamic_cast` uses it. On an invalid down-cast it returns `nullptr` for a pointer, or throws `std::bad_cast` for a reference, instead of producing something broken:

```cpp
Person* pers = new Person("Anna", 21);
Student* stud = dynamic_cast<Student*>(pers);
cout << boolalpha << (stud == nullptr) << endl;   // true
```

RTTI can be disabled by a compiler flag, which is common in embedded and game code where its space cost is unwelcome.

`typeid` reads the same information, roughly as Java's `instanceof` does:

```cpp
Person* pers = new Person("Bob", 21);
Person* stud = new Student("Anna", 20, 50010);
const type_info& typePers = typeid(*pers);
const type_info& typeStud = typeid(*stud);
cout << boolalpha << (typePers == typeStud) << endl;   // false
```

:::warning `type_info::before` is not an inheritance test
The source adds

```cpp
cout << "Is Person a parent of Student: " << typePers.before(typeStud) << endl; // true
```

`before` reports an **implementation-defined collation order** over type names, provided so that `type_info` can be used as a key in an ordered container. It says nothing about inheritance, it is not required to be stable between runs, and its answer for two unrelated types is equally meaningful.

There is no standard way to ask "is A a base of B" from a `type_info`. At compile time, `std::is_base_of<A, B>::value` answers it; at runtime, a successful `dynamic_cast` is the test.
:::

## Overriding, shadowing and binding

**Binding** is the association of a call with a function body:

- **static**, or early, binding happens at compile time and is the **default** in C++;
- **dynamic**, or late, binding happens at runtime and requires `virtual`.

This is the largest difference from Java, where every method is virtual unless marked otherwise. In C++ a function is non-virtual unless you say so, so a derived class "overriding" a non-virtual function does not override anything: it hides it, and a call through a base pointer runs the base version.

```cpp
class Person {
public:
    virtual void print() const {
        cout << "Some printing" << endl;
    }
};

class Student : public Person {
public:
    void print() const override {
        Person::print();                      // call the base version
        cout << "Some more printing" << endl;
    }
};
```

Once a function is virtual, every override of it is implicitly virtual too. `override` is not required and should always be written: it makes the compiler check that something is actually being overridden, which catches a mistyped name or a mismatched `const` at compile time instead of at three in the morning.

**Shadowing** a data member, declaring one in the derived class with the same name as one in the base, is legal and should be avoided. Both exist, and reaching the base one requires `Person::x` or `static_cast<Person*>(this)->x`.

### `final`

`final` stops a virtual function being overridden further, or a class being inherited from at all:

```cpp
class A { public: virtual void foo(int i) {} };
class B final : public A { public: void foo(int i) final override {} };
// class C : public B { };   // error: B is final
```

It applies only to virtual functions, because a non-virtual function is effectively final already.

## Access specifiers under inheritance

The inheritance specifier caps the accessibility of everything inherited:

| Member declared as | Inherited as | Access in the derived class |
| --- | --- | --- |
| public | public | public |
| protected | public | protected |
| private | public | none |
| public | protected | protected |
| protected | protected | protected |
| private | protected | none |
| public | private | private |
| protected | private | private |
| private | private | none |

Two things fall out. A base's **private** members are never accessible in a derived class regardless of the specifier, which is what `protected` exists for. And `public` inheritance is the only one that models "is a", because the other two hide the base's interface from users of the derived class, which makes them a form of composition rather than subtyping.

`class` inherits privately by default and `struct` publicly, matching their member defaults, which is why `class B : A` and `class B : public A` mean different things.

## Compiler-generated functions

A class with none declared gets a default constructor, a destructor, a copy constructor and a copy assignment operator, plus a move constructor and move assignment under conditions covered on [[cpp-copy-and-move]]. All of them are **non-virtual**.

```cpp
virtual ~Vehicle() = default;
```

A base class intended for polymorphic use **must** declare its destructor virtual, or `delete` through a base pointer runs only the base destructor and leaks whatever the derived part owned.

:::warning Assignment operators should not be virtual
The source writes "destructors and assignment operators should be defined as virtual so that they can be overridden in the children" and gives

```cpp
virtual Vehicle& operator=(const Vehicle& v) = default;
```

The destructor half is right and important. The assignment half is a known anti-pattern. A virtual `operator=` taking `const Vehicle&` lets a `Car` be assigned from a `Boat`, since both are `Vehicle`s, and the override would have to check the dynamic type at runtime and decide what to do when it does not match. Every answer is bad. Assignment is not a polymorphic operation, and the standard advice is to make it non-virtual and, on a polymorphic base, protected or deleted so that slicing assignments do not compile.
:::

## Interfaces

C++ has no `interface` keyword and no `abstract` modifier. An **abstract class** is one with at least one **pure virtual** function, `= 0`, and it cannot be instantiated. A class with nothing but pure virtual functions is what other languages call an interface.

```cpp
struct IVehicle {
    virtual ~IVehicle() = default;
    virtual void drive() = 0;          // pure virtual
};

class Bicycle : public IVehicle {
public:
    void drive() override { cout << "broom" << endl; }
};

int main() {
    IVehicle* v = new Bicycle();
    v->drive();
    delete v;     // calls ~Bicycle because ~IVehicle is virtual
}
```

`struct` is idiomatic here precisely because everything in an interface is public.

## Multiple inheritance

A class may have more than one base. Base constructors run in **declaration order** and destructors in reverse:

```cpp
class A { public: A() { cout << "A's constructor called" << endl; } };
class B { public: B() { cout << "B's constructor called" << endl; } };
class C : public B, public A { public: C() { cout << "C's constructor called" << endl; } };
```

`C : public B, public A` constructs `B` first, then `A`, then `C`, regardless of the order the initializer list happens to name them.

Two bases with the same member name make an unqualified call ambiguous:

```cpp
class A { public: void someFunction() { cout << "A" << endl; } };
class B { public: void someFunction() { cout << "B" << endl; } };
class C : public A, public B {};

int main() {
    C obj;
    // obj.someFunction();      // error: ambiguous
    obj.A::someFunction();
    obj.B::someFunction();
}
```

### The diamond problem

The harder case is a class inheriting the same base along two paths:

![A diamond-shaped inheritance graph: one base class at the top, two classes deriving from it, and a fourth class deriving from both, so the base appears twice in the most-derived object.](../../../../assets/cpp-inheritance/diamond-problem.png)

The most-derived object then contains **two copies** of the shared base, so inherited members are ambiguous and even converting to a base pointer is:

```cpp
Rectangle r(0, 0, 20, 50);
RectangleWithText br(10, 5, 60, 60, "Text");
r.draw();                       // Rectangle::draw()
br.draw();                      // RectangleWithText::draw()
Position rPos = r.getPos();     // fine
Position brPos = br.getPos();   // error: which GraphObj::getPos?
GraphObj* pObj = &br;           // error: which GraphObj subobject?
```

**Virtual inheritance** is the fix. Declaring the shared base `virtual` in each intermediate class makes the most-derived object contain exactly **one** copy of it:

```cpp
class Rectangle : virtual public GraphObj { /* ... */ };
class ObjWithText : virtual public GraphObj { /* ... */ };
class RectangleWithText : public ObjWithText, public Rectangle {
public:
    RectangleWithText(int x, int y, int w, int h, string text)
        : ObjWithText(-2, -2, text), Rectangle(-1, -1, w, h), GraphObj(x, y) {}
};
```

The constructor is the part that surprises. A virtual base is initialized by the **most-derived class**, not by the intermediates, which is why `RectangleWithText` names `GraphObj(x, y)` directly and why the arguments the intermediates pass, the $-1$ and $-2$ above, are ignored. There can only be one such initialization, and only the most-derived class knows which it should be.
