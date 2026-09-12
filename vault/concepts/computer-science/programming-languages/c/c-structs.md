---
title: C Structs
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:2936c5a7d0"]
---

# C Structs

> A class with the methods taken out.

A `struct` groups several values under one name. It is the same idea as a class in an object-oriented language, minus the functions: data only.

```c
struct date {
    int day;
    int month;
    int year;
};

struct date today;
```

Declaring `struct date today;` allocates space for all three members at once, and they are reached with the dot operator, `today.year`.

There are several ways to give one values:

```c
struct date a = {7, 2, 2015};              // in declaration order
struct date b = {7, 2};                    // the rest are zeroed
struct date c = {.month = 12};             // designated initializers, by name
struct date d = (struct date){1, 2, 3};    // compound literal, assignable after declaration
```

The last two are the ones worth knowing. **Designated initializers** name the members, so the order does not matter and adding a member later does not silently shift everything. A **compound literal** builds an unnamed struct value on the spot, which is the only way to assign a whole struct after its declaration, since `d = {1, 2, 3};` on its own is not valid.

:::note This section was rewritten from notes
The source's opening paragraph is unedited shorthand: "For example a date, month, day, year. can then create variables as type struct date. memory is allocated 3 variables inside. can access member variables with. so `today.year` for example can also assign initialcompound literal can assign values after initilation like (struct date) `{1,2,3}` or specify the specific values with .month=9for only one time thing." Everything it names is written out above; nothing was dropped.
:::

## Anonymous structs

If exactly one instance is ever needed, the type need not be named:

```c
struct /* no name */ {
    float x;
    float y;
} point;

point.x = 42;
```

The declaration defines the layout and the variable in one go. Useful for a singleton bundle of configuration or constants, and impossible to declare a second one of.

## Arrays of structs

```c
struct Student
{
    int rollNumber;
    char studentName[10];
    float percentage;
};

struct Student studentRecord[5];
```

An ordinary [[c-arrays-and-strings|array]] whose element type is a struct, with all the usual operations and the usual absence of bounds checking.

## Nested structs

A struct member may itself be a struct:

```c
struct Date
{
    int day;
    int month;
    int year;
};

struct Time
{
    int hours;
    int minutes;
    int seconds;
};

struct DateTime
{
    struct Date date;
    struct Time time;
};
```

reached by chaining, `when.date.year`. Note that this **embeds** the members rather than referencing them: a `struct DateTime` contains six integers laid out contiguously, not two pointers.

:::note A missing semicolon
The source's `struct DateTime` declaration has no terminating semicolon. A struct definition is a declaration and needs one, which is the C wart everybody meets once.
:::

## Pointers to structs

```c
#include <stdio.h>
#include <string.h>

struct dog
{
    char name[10];
    char breed[10];
    int age;
    char color[10];
};

int main(void)
{
    struct dog my_dog = {"tyke", "Bulldog", 5, "white"};
    struct dog *ptr_dog = &my_dog;

    printf("Dog's name: %s\n", (*ptr_dog).name);  // instead of this
    printf("Dog's breed: %s\n", ptr_dog->breed);  // write this

    strcpy(ptr_dog->name, "jack");
    ptr_dog->age++;

    printf("Dog's new name is: %s\n", ptr_dog->name);
    printf("Dog's age is: %d\n", ptr_dog->age);

    return 0;
}
```

`ptr->member` is shorthand for `(*ptr).member`, and the parentheses in the long form are required, because `.` binds tighter than `*`.

This matters more than it looks. Structs are passed and returned **by value**, so handing a large one to a function copies every byte of it; passing a pointer copies one address. That is why nearly every C API takes `struct thing *` rather than `struct thing`.

:::note A missing include
The listing calls `strcpy` without `#include <string.h>`. Added above.
:::

## `typedef`

`typedef` gives an existing type another name. It is useful on its own and close to essential with structs, because it removes the obligation to write `struct` at every use.

```c
#include <stdio.h>

typedef struct Point
{
    double x;
    double y;
} Point;        // the alias may reuse the tag name

struct date
{
    unsigned short day;
    unsigned short month;
    unsigned int year;
};
typedef struct date Date;   // or declare the alias separately

typedef unsigned char byte;

int main(void)
{
    Point origin = {0, 0};
    struct date today = {1, 4, 2022};
    Date tomorrow = {2, 4, 2022};
    byte intSize = sizeof(int);

    printf("The origin is: (%f/%f)\n", origin.x, origin.y);
    printf("Today is %d/%d/%d\n", today.day, today.month, today.year);
    printf("Tomorrow is %d/%d/%d\n", tomorrow.day, tomorrow.month, tomorrow.year);
    printf("On my computer an int takes up %d bytes.\n", intSize);

    return 0;
}
```

```
The origin is: (0.000000/0.000000)
Today is 1/4/2022
Tomorrow is 2/4/2022
On my computer an int takes up 4 bytes.
```

Both forms are shown because they are equivalent: the alias can be declared with the struct or afterwards, and the tag and the alias occupy different namespaces, which is why `Point` can name both.

`typedef unsigned char byte;` is the other use, naming a primitive for intent. The standard library does this constantly, `size_t`, `time_t`, `FILE`, which is what lets the underlying type differ between platforms without any calling code changing.
