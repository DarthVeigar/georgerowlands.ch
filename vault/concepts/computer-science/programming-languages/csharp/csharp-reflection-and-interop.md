---
title: C# Reflection and Interoperability
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:22f91808ed", "src:0b6a610697"]
---

# C# Reflection and Interoperability

> Asking the program about itself, and calling code the CLR does not run.

## Reflection

**Reflection** inspects and manipulates assemblies, types and code at runtime. It is what plugin loading, serializers, object-relational mappers, dependency injection containers and test runners are built on.

The containment is: assemblies contain modules, modules contain types, types contain members. [[csharp-language#assemblies|Metadata]] is what makes all of it readable.

![The reflection API: Assembly at the top, yielding Module, then Type, then the MemberInfo family of MethodInfo, FieldInfo, PropertyInfo, EventInfo and ConstructorInfo.](../../../../assets/csharp-reflection-and-interop/reflection-api.png)

```csharp
var a = Assembly.LoadFrom("MyAssembly.dll");
var b = Assembly.GetExecutingAssembly();

// every type in the assembly
foreach (var t in a.GetTypes())
    Console.WriteLine(t.FullName);

Type t = a.GetType("Namespace.SomeClass");
foreach (MethodInfo m in t.GetMethods())
    Console.WriteLine(m.Name);

// create an instance and call a method on it
object o = a.CreateInstance("MyPlugin.HelloWorld");
Type hwClass = a.GetType("MyPlugin.HelloWorld");
MethodInfo mi = hwClass.GetMethod("ToString");     // public by default
MethodInfo priv = hwClass.GetMethod("SayItPrivate",
    BindingFlags.Instance | BindingFlags.NonPublic);
object retVal = mi.Invoke(o, null);
```

The plugin pattern in full: find the one class implementing an interface, instantiate it, and from then on use it through the interface with no reflection at all.

```csharp
Type type = a.GetTypes()
    .Where(t => t.IsClass)
    .Single(t => t.GetInterface("IMyInterface") != null);

IMyInterface myObj = (IMyInterface) a.CreateInstance(type.FullName);
double res = myObj.DoSomething("input", 20);
```

(The source's version misplaces a parenthesis, writing `t.GetInterface("IMyInterface" != null)`.)

Reflection is slow, since every call goes through metadata lookup and a dynamic invoke, and it defeats every compile-time check. Cross the boundary once, get an interface, and stay on the typed side.

### `System.Type`

`Type` represents any type declaration: classes, interfaces, arrays, value types, enums, type parameters. Its predicates answer the usual questions:

| Question | Property |
| --- | --- |
| value type, interface or class? | `IsValueType`, `IsInterface`, `IsClass` |
| public or sealed? | `IsNotPublic`, `IsSealed` |
| abstract? | `IsAbstract` |

### Attributes

An **attribute** is metadata attached to a program element, readable at runtime. `[Serializable]` marks a class as serializable; `[Obsolete]` makes the compiler emit a warning or an error at every use.

```csharp
[Serializable]
class C { /* ... */ }

public class ObsoleteAttribute : Attribute
{
    public string Message { get; }
    public bool IsError { get; set; }
    public ObsoleteAttribute() { }
    public ObsoleteAttribute(string msg) { }
    public ObsoleteAttribute(string msg, bool error) { }
}

[Obsolete("Use class C1 instead", true)]
public class COld { /* ... */ }
```

An attribute is an ordinary class deriving from `Attribute`, and the `Attribute` suffix is dropped at the use site. Reading them back:

```csharp
Type t = typeof(C);
object[] attrs = t.GetCustomAttributes(typeof(CommentAttribute), true);
CommentAttribute ca = (CommentAttribute) attrs[0];
Console.WriteLine(ca.Text + ", " + ca.Author);
```

The `true` asks whether to search base classes as well.

#### `AttributeUsage`

An attribute on an attribute, constraining where it may be applied:

```csharp
public class AttributeUsageAttribute : Attribute
{
    public AttributeUsageAttribute(AttributeTargets validOn) { }
    public bool AllowMultiple { get; set; }     // default false
    public bool Inherited { get; set; }         // default true
    public AttributeTargets ValidOn { get; set; }
}

[AttributeUsage(AttributeTargets.Class | AttributeTargets.Interface, AllowMultiple = false)]
public class MyAttribute : Attribute { /* ... */ }
```

- **`validOn`**: which program elements it may be applied to;
- **`AllowMultiple`**: whether it may appear more than once on the same element;
- **`Inherited`**: whether subclasses inherit it;
- **`TypeId`**: a unique identifier, needed when `AllowMultiple` is true.

## The `dynamic` type

`dynamic` defers all member resolution to **runtime**. The variable's static type is `dynamic`; its runtime type can be anything and can change:

```csharp
dynamic d = "Test";
Console.WriteLine(d);      // Test
d = d.ToUpper();
Console.WriteLine(d);      // TEST
d = 3;                     // now an int
Console.WriteLine(d);      // 3
d += 7;
Console.WriteLine(d);      // 10
```

The cost is the whole of the type system: no compile-time checking, no IntelliSense, and every mistake becomes a runtime exception.

```csharp
dynamic speaker = new NonSenseTalker();
speaker.HelloWorld();
speaker.Im().Just().Demonstrating().This().Feature();
speaker.GoodBye();
```

All of that compiles. `dynamic` is for interoperating with things that have no static type to check against: dynamic languages, COM, JSON, and the pattern below.

### Running Python

```csharp
static dynamic Calculate(string expression)
{
    var engine = Python.CreateEngine();       // IronPython
    return engine.Execute(expression);
}

static void Main(string[] args)
{
    dynamic result = Calculate("2 * 3");
    Console.WriteLine("result : {0}", result);   // 6
}
```

### `ExpandoObject`

An object whose members are added at runtime, closer to a JavaScript object than a C# one:

```csharp
dynamic o = new ExpandoObject();
o.Test = 123;
o.Foo = "hallo";
o.Bar = new object();
o.F = (Action)(() => Console.WriteLine("Action done"));
o.F();
Console.WriteLine(o.Foo);
```

It is a dictionary underneath, and implements `IDictionary<string, object>`, so the members can also be enumerated.

### Custom dynamic types

Deriving from `DynamicObject` and overriding its hooks lets a type decide for itself what a member access means:

```csharp
public class World : DynamicObject
{
    private Cities _cities;

    public World(Cities cities) => _cities = cities;

    public override bool TryGetMember(GetMemberBinder binder, out object result)
    {
        result = _cities.CityList.FirstOrDefault(city => city.Name == binder.Name)
                 ?? (object) $"The city \"{binder.Name}\" does not exist!";
        return true;
    }

    public override bool TrySetMember(SetMemberBinder binder, object value)
    {
        City city;
        try
        {
            city = _cities[binder.Name];
        }
        catch (Exception)
        {
            throw new InvalidOperationException($"The city \"{binder.Name}\" does not exist!");
        }

        var inputs = ((string) value).Split(':');
        switch (inputs[0])
        {
            case "Population": city.Population = Convert.ToInt32(inputs[1]); break;
            case "Latitude":   city.Location.Latitude = Convert.ToDouble(inputs[1]); break;
            case "Longitude":  city.Location.Longitude = Convert.ToDouble(inputs[1]); break;
            default: throw new ArgumentException("Invalid property assigned");
        }

        return true;
    }
}
```

`world.Zurich` then looks up a city by the **name written in the source**, which `binder.Name` supplies. `TryInvokeMember(InvokeBinder binder, object[] args, out object result)` does the same for method calls, which is what makes `duck.Quack()` possible on a type that has no `Quack`.

Returning `false` from any of these makes the runtime throw a binding exception, which is how "no such member" is reported.

## P/Invoke

**Platform Invoke** calls unmanaged native code, a C or C++ DLL. The runtime:

1. locates the DLL containing the function;
2. loads it into memory;
3. finds the function's address, pushes its arguments onto the stack and **marshals** the data as required;
4. transfers control.

```csharp
class Test
{
    [DllImport("user32.dll")]
    static extern int MessageBox(uint hWnd, string text, string caption, uint type);

    static void Main()
    {
        MessageBox(0, "Calling native code", "", 1);
    }
}
```

`extern` says there is no body here, and `[DllImport]` says where to find one. Step 3 is where the difficulty lives: **marshalling** converts between the CLR's representation and the native one, and a mismatched signature is not a compile error but memory corruption. It is also where the garbage collector's compaction matters, since a managed object handed to native code has to be pinned so it cannot move.

(The source writes the attribute as `[DllImport("user32.dll)"]`, with the quote and parenthesis transposed, and leaves the call unterminated.)

## COM interoperability

**COM**, the Component Object Model, is the older Windows object system, and most Microsoft applications expose their automation interfaces through it:

```csharp
using Word = Microsoft.Office.Interop.Word;

var word = new Word.Application();
word.Documents.Add();
word.ActiveDocument.SaveAs("test.doc");
```

The interop assemblies are what make this look like ordinary C#. `dynamic` was added to the language partly for this: COM's own interfaces are late-bound, and before `dynamic` every call needed a cast.
