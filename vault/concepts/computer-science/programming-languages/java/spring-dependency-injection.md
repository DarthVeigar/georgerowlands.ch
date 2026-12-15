---
title: Spring Dependency Injection and Beans
type: concept
created: 2026-09-12
updated: 2026-12-07
tags: [theory, reference]
status: draft
sources: ["src:93fe144a32"]
---

# Spring Dependency Injection and Beans

> The framework creates your objects and hands them their dependencies. Everything else in Spring follows from that.

## Dependency injection and inversion of control

**Dependency injection** means an object is given its dependencies rather than creating them. The gain is loose coupling: a class that constructs its own collaborators is welded to their concrete types, and one that receives them can be handed a different implementation, or a fake in a test, without being changed. It is the [[oop-design-principles|dependency inversion principle]] put into practice: classes depend on abstractions, and the container supplies the concrete implementations.

**Inversion of control** is the wider principle. In ordinary code a component creates and controls what it depends on; under IoC that responsibility is moved to a container or framework — in Spring's case the **Spring Container**. Dependency injection is the most common way of implementing it.

![Business classes (POJOs) and configuration metadata both go into the Spring Container, which produces a fully configured system ready for use.](../../../../assets/spring-dependency-injection/inversion-of-control.png)

The two inputs are the picture's point: your plain classes, and metadata saying how they fit together. The container combines them.

The managed objects are **beans**, tracked in the **application context**, which can be inspected:

```java
@SpringBootApplication
public class MyApplication {
   public static void main(String[] args) {
      ApplicationContext context = SpringApplication.run(MyApplication.class, args);
      for (String beanName : context.getBeanDefinitionNames()) {
         System.out.println(beanName);
      }
   }
}
```

## Declaring beans

Beans were once declared in XML, and now by annotation. There are two mechanisms, and the source collapses them into one:

- **`@Component`** on a class says "instantiate this". `@Controller`, `@Service` and `@Repository` are **meta-annotated with `@Component`** and are the specializations of it;
- **`@Bean`** on a **method** inside an `@Configuration` class says "call this, and the object it returns is a bean". It is the way to register a type you do not own and cannot annotate, such as a library's client object.

`@Bean` is therefore **not** the parent annotation that the others inherit from — that role belongs to `@Component`, and the two mechanisms are alternatives. `@Entity` is not a Spring annotation at all: it is JPA, marking a class as a persistent entity, and an entity is not a bean.

Beans are found by a **component scan**: packages are scanned for annotated classes, starting at the package of the `@SpringBootApplication` class and working **down** the tree. Anything above that package is never seen, which is the usual cause of a bean that mysteriously does not exist. `@ComponentScan(basePackages = ...)` overrides the starting point.

```java
@Component("fooFormatter")
public class FooFormatter {
    public String format() {
        return "foo";
    }
}
```

The string names the bean; without it the name is the class name with a lowercase first letter.

## The three injection styles

Injection is also called **autowiring**, hence `@Autowired`:

```java
@Component
public class FooServiceField {
    @Autowired
    private FooFormatter fooFormatter;
}

@Component
public class FooServiceSetter {
    private FooFormatter fooFormatter;

    @Autowired
    public void setFormatter(FooFormatter fooFormatter) {
        this.fooFormatter = fooFormatter;
    }
}

@Component
public class FooServiceConstructor {
    private final FooFormatter fooFormatter;

    @Autowired   // optional since Spring 4.3 with a single constructor
    public FooServiceConstructor(FooFormatter fooFormatter) {
        this.fooFormatter = fooFormatter;
    }
}
```

**Constructor injection is the practice to follow**, and the reasons are concrete rather than stylistic:

- the field can be `final`, so the object is immutable and fully initialized the moment it exists;
- a missing dependency fails at **startup**, not at the first null dereference;
- the class can be constructed in a test with `new`, with no Spring at all;
- a constructor with six parameters is uncomfortable to write, which is honest feedback about the class.

Field injection has the opposite properties — it needs reflection to set in a test, it hides how many dependencies there are, and it cannot be `final`. Setter injection is for genuinely optional dependencies.

## Qualifiers and primary beans

When a bean is injected **by interface** and two implementations exist, the container cannot choose and startup fails. Two ways out:

```java
@Component
@Primary                      // the default when nothing says otherwise
public class PostgresRepo implements Repo { }

@Component("h2Repo")
public class H2Repo implements Repo { }

@Service
public class Thing {
    public Thing(@Qualifier("h2Repo") Repo repo) { }   // this one specifically
}
```

`@Primary` on the implementation, `@Qualifier` at the injection point, and the qualifier wins.

## Profiles

A **profile** is a named set of beans, active or not:

```java
@Repository
@Profile("dev")
public class H2Repo implements Repo { }

@Repository
@Profile("prod")
public class PostgresRepo implements Repo { }
```

with `spring.profiles.active=dev` in `application.properties`, or on the command line, or from an environment variable — which is what makes the same artifact deployable to both environments. A bean with no `@Profile` is always active; several profiles may be active at once.

The development-against-production split — H2 locally, PostgreSQL in production — is the standard use.

## Bean lifecycle

The container creates and wires every singleton bean **before** the application is considered ready, which is why a wiring mistake is a startup failure rather than a runtime one.

Hooks exist at each stage and are rarely needed. `@PostConstruct` runs after injection completes; `@PreDestroy` runs at shutdown and is the one that gets used, for closing a pool or flushing a buffer.

## Stereotypes

A **stereotype annotation** marks a class's role: `@Component` generally, `@Controller` for a web endpoint, `@Service` for business logic, `@Repository` for data access. All of them make the class a bean.

Some carry behaviour — `@Repository` translates persistence exceptions into Spring's own hierarchy, `@Controller` makes the class eligible for request mapping — and some are documentation. Using the specific one costs nothing and says what the class is for.

## Scopes

The default scope is **singleton**: one instance in the container, shared by everyone who is injected with it. Which means a singleton bean must be **stateless**, or thread-safe, since requests hit it concurrently.

The others:

- **prototype**: a new instance on every injection or lookup. Note that the container does not manage its lifecycle afterwards, and `@PreDestroy` is never called on one;
- **request**: one per HTTP request;
- **session**: one per HTTP session;
- **application**: one per servlet context;
- **websocket**: one per WebSocket session.

The last four exist only in a web-aware context. Custom scopes are possible and almost never warranted.

```java
@Component
@Scope("prototype")
public class Thing { }
```

Singleton is nearly always right. The trap to know about is injecting a prototype into a singleton: the prototype is resolved **once**, when the singleton is built, so every later use gets the same instance — `ObjectProvider` or a lookup method is what actually gives a fresh one.
