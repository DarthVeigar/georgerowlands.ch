---
title: Measuring Time
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:441c3b5b7b"]
---

# Measuring Time

> Two different questions: *what time is it* and *how long did that take*. They need different clocks.

- **calendar time**, also real time, is a point on the calendar, for timestamps;
- **process time** is how much CPU a process has consumed, for measuring performance.

Benchmarking with the first is a standard mistake: wall-clock time includes every other process on the machine, and process time does not.

## Calendar time

Calendar time is always UTC, regardless of where the program runs, and is represented as a **signed integer count of seconds** since the Unix epoch, `1970-01-01 00:00:00`. A value of $60$ is one minute past that.

```c
time_t time(time_t *tloc);
```

returns that count, and also stores it through `tloc` if the pointer is non-null.

### Getting and setting

```c
int gettimeofday(struct timeval *restrict tv, struct timezone *restrict tz);
int settimeofday(const struct timeval *tv, const struct timezone *tz);
```

```c
struct timeval {
    time_t      tv_sec;     /* seconds */
    suseconds_t tv_usec;    /* microseconds */
};
struct timezone {
    int tz_minuteswest;     /* minutes west of Greenwich */
    int tz_dsttime;         /* type of DST correction */
};
```

`struct timezone` is obsolete and should be passed as `NULL`.

### Locale

A **locale** is the set of parameters defining the user's language and region and how numbers, dates and times are written.

```c
char *setlocale(int category, const char *locale);
```

with `category` one of `LC_ALL`, `LC_TIME`, `LC_NUMERIC` and others. Passing `LC_ALL` with `NULL` reads the current setting rather than changing it. Locale names look like `en_US`, `de_DE`, `de_CH`.

### Broken-down time

A seconds count is convenient to compute with and unreadable. **Broken-down time** is the same instant split into fields, useless for arithmetic and necessary for display, and it is always relative to a chosen time zone.

```c
struct tm {
    int tm_sec;    // seconds [0..60]
    int tm_min;    // minutes [0..59]
    int tm_hour;   // hours [0..23]
    int tm_mday;   // day of the month [1..31]
    int tm_mon;    // month [0..11]
    int tm_year;   // years since 1900
    int tm_wday;   // weekday [0..6], Sunday = 0
    int tm_yday;   // day of year [0..365]
    int tm_isdst;  // daylight saving flag
};
```

Three of these fields are traps and all three are famous: months are $0$-based while days are $1$-based, the year is an offset from $1900$, and seconds go to $60$ to accommodate a leap second.

```c
struct tm *gmtime(const time_t *t);      // to broken-down time in UTC
struct tm *localtime(const time_t *t);   // to broken-down time in local time
time_t mktime(struct tm *timeptr);       // back to seconds since the epoch
```

`mktime` ignores `tm_wday` and `tm_yday` on input and fills them in on output, so it doubles as a normalizer: setting `tm_mday` to $32$ and calling it gives the first of the next month.

### Formatting and parsing

```c
char *ctime(const time_t *timep);        // "Wed Jun  8 14:22:34 2011"
char *asctime(const struct tm *t);
size_t strftime(char *restrict s, size_t max, const char *restrict format,
                const struct tm *restrict tm);
char *strptime(const char *restrict s, const char *restrict format,
               struct tm *restrict tm);
```

`ctime` takes a `time_t` and converts through local time; `asctime` takes an already broken-down time and formats it without any further conversion. Both return a pointer to a **static buffer**, which the next call overwrites, and neither is thread-safe; the `_r` variants exist for that reason.

`strftime` formats and `strptime` parses, with the same specifier language. `"%Y-%m-%dT%H:%M:%SZ"` produces `2018-12-29T12:17:25Z`, where the trailing `Z` is literal and correct only if the time really is UTC.

| Specifier | Meaning |
| --- | --- |
| `%a` / `%A` | abbreviated / full weekday name |
| `%b` / `%B` | abbreviated / full month name |
| `%d` / `%m` / `%w` / `%W` / `%u` | day / month / weekday / week as decimal |
| `%Y` / `%y` | year with / without century |
| `%H` / `%M` / `%S` | hour / minute / second as decimal |

:::note The source's year specifiers
Its table lists "`%y` / `%y`" for year with and without century. The four-digit form is `%Y`; the two specifiers differ only in case, which is exactly why the typo is easy to make and hard to spot.
:::

### Time zones

The time zone lives in the `TZ` environment variable.

```c
void tzset(void);
```

reads it and sets three globals:

- `extern char *tzname[2];` the zone and DST zone names;
- `extern long timezone;` the offset from UTC in seconds;
- `extern int daylight;` non-zero if the zone has DST.

## Process time

**Process time** is the CPU time a process has used since it started, and it has two parts: **user CPU time**, spent executing the program's own instructions, and **system CPU time**, spent in the kernel on its behalf, for instance in [[system-programming|system calls]].

Splitting them is diagnostic. A program that is slow with high user time is computing; one with high system time is doing I/O or syscalls; one that is slow with neither is waiting.

```c
clock_t times(struct tms *t);
clock_t clock(void);
```

```c
struct tms {
    clock_t tms_utime;  /* user time */
    clock_t tms_stime;  /* system time */
    clock_t tms_cutime; /* user time of children */
    clock_t tms_cstime; /* system time of children */
};
```

`times` fills in the breakdown and returns elapsed clock ticks from an arbitrary origin, so only **differences** of its return value mean anything. `clock` gives a single approximation of processor time used. The `cutime` and `cstime` fields accumulate the time of children that have been **waited for**, which is how a shell reports the cost of a command it ran.

## Timers and sleeping

A **timer** notifies a process after a delay; **sleeping** suspends it for one.

### Interval timers

```c
int setitimer(int which, const struct itimerval *restrict new_value,
              struct itimerval *restrict old_value);
int getitimer(int which, struct itimerval *curr_value);
```

The `which` argument picks the clock the timer counts against, and each delivers a different signal:

- `ITIMER_REAL` counts **real** time and sends `SIGALRM`;
- `ITIMER_VIRTUAL` counts **user** CPU time and sends `SIGVTALRM`;
- `ITIMER_PROF` counts **user plus system** CPU time and sends `SIGPROF`.

Having three separate clocks is what makes a profiler possible: `ITIMER_PROF` samples only while the process is actually on the CPU, so its samples are proportional to CPU time rather than to wall time.

:::note What `ITIMER_PROF` counts
The source says it "counts down in system CPU time". It counts **both** user and system time, which is what distinguishes it from `ITIMER_VIRTUAL` and what makes the pair useful together: `VIRTUAL` alone gives user time, and the difference gives system time.
:::

```c
struct itimerval {
    struct timeval it_interval; /* interval for a periodic timer */
    struct timeval it_value;    /* time until the next notification */
};
```

The two fields are the whole interface: `it_value` is when it first fires and `it_interval` is the repeat period. Setting `it_interval` to zero gives a one-shot timer.

```c
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/time.h>

void timer_handler(int signum)
{
    static int count = 0;
    printf("timer expired %d times\n", ++count);
}

int main(void)
{
    struct itimerval timer;
    signal(SIGVTALRM, timer_handler);

    /* first expiry after 250 ms ... */
    timer.it_value.tv_sec = 0;
    timer.it_value.tv_usec = 250000;
    /* ... and every 250 ms thereafter */
    timer.it_interval.tv_sec = 0;
    timer.it_interval.tv_usec = 250000;
    /* a virtual timer: it counts down only while this process runs */
    setitimer(ITIMER_VIRTUAL, &timer, NULL);

    while (1)
        ;
}
```

The busy loop is there on purpose: a virtual timer counts only while the process is on the CPU, so a sleeping process would never reach the expiry.

:::warning `printf` in a signal handler
The handler calls `printf`, which is not async-signal-safe: the handler can interrupt the main flow anywhere, including in the middle of `printf`'s own buffer manipulation, which can corrupt the stream or deadlock on its internal lock.

It is fine for a demonstration and wrong in production, where a handler sets a `volatile sig_atomic_t` flag and the main loop prints. The same caution is on [[processes-and-signals]].
:::

### Alarms

```c
unsigned int alarm(unsigned int seconds);
```

is a one-shot timer sending `SIGALRM`; `alarm(0)` cancels a pending one. It returns the number of seconds left on any previous alarm, so there is only ever one per process.

### Precision

A timer's signal is delivered when the process is next scheduled, which may be some time after it expires. A periodic timer's **subsequent** expiries are not delayed by that, since they are measured from the timer, not from the delivery, so a slow handler does not make the interval drift.

### Sleeping

```c
unsigned int sleep(unsigned int seconds);
int nanosleep(const struct timespec *req, struct timespec *rem);
```

`sleep` is implemented on `nanosleep`, which takes nanosecond resolution and, if interrupted by a signal, writes the **remaining** time to `rem` so the call can be resumed. Both guarantee only a lower bound: the process becomes runnable after the interval and runs when the scheduler says so.

:::note An unfinished sentence
The source's time zone section reads "To find out urs you can type:" and then gives no command. It is `echo $TZ` for the variable, or `timedatectl` on systemd systems for the whole configuration.
:::
