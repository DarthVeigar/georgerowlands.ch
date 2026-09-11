---
title: Sockets
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [theory, reference]
status: draft
sources: ["src:0bf296f27c"]
---

# Sockets

> The same [[interprocess-communication|IPC]] interface, whether the other process is on this machine or the other side of the world.

A socket is an endpoint for communication between two processes. What makes it different from a pipe is that the two processes need not be on the same host, and that the *same* system calls serve both cases.

## Domains and types

The **communication domain** fixes what an address looks like and whether communication is local or networked:

- `AF_UNIX`, equivalently `AF_LOCAL`, for IPC on the same host;
- `AF_INET` for IPv4 and `AF_INET6` for IPv6.

The **type** fixes the delivery semantics, and this is the choice that matters:

- **stream sockets**, `SOCK_STREAM`: reliable, bidirectional, connection-oriented byte streams. Bytes arrive in the order sent, and either arrive or produce an error. Message boundaries do not survive.
- **datagram sockets**, `SOCK_DGRAM`: message-based and connectionless. Each message is delivered whole or not at all, and may be lost, duplicated, or arrive out of order.

The two choices are nearly independent, which is the design's virtue: the same code shape serves a local stream and a remote one.

## The system calls

```c
int socket(int domain, int type, int protocol);
int bind(int sockfd, const struct sockaddr *addr, socklen_t addrlen);
int listen(int sockfd, int backlog);
int accept(int sockfd, struct sockaddr *restrict addr, socklen_t *restrict addrlen);
int connect(int sockfd, const struct sockaddr *addr, socklen_t addrlen);
int close(int fd);
```

`socket` creates an endpoint and returns a [[posix-file-io|file descriptor]] for it; `protocol` is normally $0$, letting the domain and type pick. `bind` assigns an address to the socket. `listen` marks it as accepting incoming connections, with `backlog` the queue depth. `accept` takes the first pending connection off that queue and returns a **new** descriptor for it, leaving the listening socket untouched, which is what lets a server keep accepting while it serves. `connect` attaches a socket to a remote address.

Once connected, `read` and `write` work exactly as on any other descriptor.

![The sequence of calls for a stream server and client: socket, bind, listen, accept on one side and socket, connect on the other, then read and write in both directions until close.](../../../assets/sockets/stream-socket-calls.png)

Datagram sockets skip `listen`, `accept` and `connect`, since there is no connection, and use their own transfer calls, which carry the peer address with every message:

```c
ssize_t recvfrom(int socket, void *restrict buffer, size_t length, int flags,
                 struct sockaddr *restrict address, socklen_t *restrict address_len);
ssize_t sendto(int socket, const void *message, size_t length, int flags,
               const struct sockaddr *dest_addr, socklen_t dest_len);
```

![Two datagram sockets exchanging messages directly with sendto and recvfrom, with no connection setup.](../../../assets/sockets/datagram-socket-calls.png)

## Addresses

Every address-taking call takes `struct sockaddr`, a generic type whose `sa_family` field says how to interpret the rest:

```c
struct sockaddr {
   unsigned short   sa_family;
   char             sa_data[14];
};
```

Real code fills in a domain-specific struct and casts it to `struct sockaddr *`. That cast is why the length has to be passed separately, and it is the closest C gets to a tagged union.

## Unix domain sockets

Unix domain sockets connect processes on one host efficiently. Their address is a **path in the filesystem**:

```c
struct sockaddr_un {
       unsigned short int sun_family; /* AF_UNIX */
       char sun_path[UNIX_PATH_MAX];  /* pathname */
};
```

Binding creates a socket file at that path, with permissions: connecting and writing needs write and execute access on it. The file is **not** removed when the socket closes, so it must be deleted manually; binding again to an existing path fails with `EADDRINUSE`.

:::warning Unix domain sockets do not use TCP or UDP
The source says they "support both stream-oriented sockets with the TCP protocol and datagram sockets with the UDP protocol", and labels its two examples "Example using UDP" and "Example using TCP".

Neither protocol is involved. A Unix domain socket never touches the network stack: the kernel copies bytes between two processes on the same machine. `SOCK_STREAM` and `SOCK_DGRAM` there select **delivery semantics only**, reliable ordered stream against message-based, and a Unix domain datagram socket is reliable and ordered, which UDP is not. That is why this is worth being precise about: the properties of `SOCK_DGRAM` locally and `SOCK_DGRAM` over IP are different.
:::

### A datagram pair

```c filename="unix_server.c"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/un.h>

#define SOCK_PATH "unix_sock_server"

int main(void)
{
    int server_sock, err;
    struct sockaddr_un server_sockaddr, client_sockaddr;
    memset(&server_sockaddr, 0, sizeof(struct sockaddr_un));
    char buf[256];
    memset(buf, 0, 256);

    server_sock = socket(AF_UNIX, SOCK_DGRAM, 0);
    if (server_sock == -1) { printf("Failed to create server socket"); exit(1); }

    server_sockaddr.sun_family = AF_UNIX;
    strcpy(server_sockaddr.sun_path, SOCK_PATH);
    unlink(SOCK_PATH); // remove a stale socket file from a previous run
    err = bind(server_sock, (struct sockaddr *)&server_sockaddr, sizeof(server_sockaddr));
    if (err == -1) { printf("Failed to bind server socket"); close(server_sock); exit(1); }

    printf("waiting to recvfrom...\n");
    socklen_t client_len = sizeof(client_sockaddr); // must be set before the call
    int bytes_read = recvfrom(server_sock, buf, sizeof(buf) - 1, 0,
                              (struct sockaddr *)&client_sockaddr, &client_len);
    if (bytes_read == -1) { printf("Failed to read from client"); close(server_sock); exit(1); }
    buf[bytes_read] = '\0';
    printf("DATA RECEIVED = %s\n", buf);

    close(server_sock);
    unlink(SOCK_PATH);
    return 0;
}
```

```c filename="unix_client.c"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/un.h>

#define SERVER_PATH "unix_sock_server"

int main(void)
{
    int client_sock, err;
    struct sockaddr_un server_sockaddr;
    memset(&server_sockaddr, 0, sizeof(struct sockaddr_un));
    char buf[256];

    client_sock = socket(AF_UNIX, SOCK_DGRAM, 0);
    if (client_sock == -1) { printf("Failed to create client socket"); exit(1); }

    server_sockaddr.sun_family = AF_UNIX;
    strcpy(server_sockaddr.sun_path, SERVER_PATH);

    strcpy(buf, "Hello from client");
    printf("Sending data...\n");
    err = sendto(client_sock, buf, strlen(buf), 0,
                 (struct sockaddr *)&server_sockaddr, sizeof(server_sockaddr));
    if (err == -1) { printf("Failed to write to server"); close(client_sock); exit(1); }
    printf("Data sent!\n");
    close(client_sock);

    return 0;
}
```

Note that the datagram **client never binds**. It has no address of its own, which is why the server can receive from it but could not reply: for a reply the client would have to bind a path too, which is what the stream pair below does.

### A stream pair

```c filename="unix_server.c"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/un.h>

#define SOCK_PATH "unix_sock_server"

int main(void)
{
    int server_sock, client_sock, err;
    struct sockaddr_un server_sockaddr;
    struct sockaddr_un client_sockaddr;
    memset(&server_sockaddr, 0, sizeof(struct sockaddr_un));
    memset(&client_sockaddr, 0, sizeof(struct sockaddr_un));
    char buf[256];

    server_sock = socket(AF_UNIX, SOCK_STREAM, 0);
    if (server_sock == -1) { printf("Failed to create server socket"); exit(1); }

    server_sockaddr.sun_family = AF_UNIX;
    strcpy(server_sockaddr.sun_path, SOCK_PATH);
    unlink(SOCK_PATH);
    err = bind(server_sock, (struct sockaddr *)&server_sockaddr, sizeof(server_sockaddr));
    if (err == -1) { printf("Failed to bind server socket"); close(server_sock); exit(1); }

    err = listen(server_sock, 1);
    if (err == -1) { printf("Failed to listen"); close(server_sock); exit(1); }
    printf("socket listening...\n");

    socklen_t client_len = sizeof(client_sockaddr);
    client_sock = accept(server_sock, (struct sockaddr *)&client_sockaddr, &client_len);
    if (client_sock == -1) { printf("Failed to accept"); close(server_sock); exit(1); }

    printf("waiting to read...\n");
    int bytes_read = read(client_sock, buf, sizeof(buf) - 1);
    if (bytes_read == -1) { printf("Failed to read"); close(server_sock); close(client_sock); exit(1); }
    buf[bytes_read] = '\0';
    printf("DATA RECEIVED = %s\n", buf);

    memset(buf, 0, 256);
    strcpy(buf, "Hello From Server");
    printf("Sending data...\n");
    err = write(client_sock, buf, strlen(buf));
    if (err == -1) { printf("Failed to write"); close(server_sock); close(client_sock); exit(1); }
    printf("Data sent!\n");

    close(client_sock);
    close(server_sock);
    unlink(SOCK_PATH);
    return 0;
}
```

```c filename="unix_client.c"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/un.h>

#define SERVER_PATH "unix_sock_server"
#define CLIENT_PATH "unix_sock_client"

int main(void)
{
    int client_sock, err;
    struct sockaddr_un server_sockaddr;
    struct sockaddr_un client_sockaddr;
    memset(&server_sockaddr, 0, sizeof(struct sockaddr_un));
    memset(&client_sockaddr, 0, sizeof(struct sockaddr_un));
    char buf[256];

    client_sock = socket(AF_UNIX, SOCK_STREAM, 0);
    if (client_sock == -1) { printf("Failed to create client socket"); exit(1); }

    client_sockaddr.sun_family = AF_UNIX;
    strcpy(client_sockaddr.sun_path, CLIENT_PATH);
    unlink(CLIENT_PATH);
    err = bind(client_sock, (struct sockaddr *)&client_sockaddr, sizeof(client_sockaddr));
    if (err == -1) { printf("Failed to bind client socket"); close(client_sock); exit(1); }

    server_sockaddr.sun_family = AF_UNIX;
    strcpy(server_sockaddr.sun_path, SERVER_PATH);
    err = connect(client_sock, (struct sockaddr *)&server_sockaddr, sizeof(server_sockaddr));
    if (err == -1) { printf("Failed to connect"); close(client_sock); exit(1); }

    strcpy(buf, "Hello from client");
    err = write(client_sock, buf, strlen(buf));
    if (err == -1) { printf("Failed to write"); close(client_sock); exit(1); }
    printf("Data sent!\n");

    printf("Waiting to receive data...\n");
    memset(buf, 0, sizeof(buf));
    err = read(client_sock, buf, sizeof(buf) - 1);
    if (err == -1) { printf("Failed to read"); close(client_sock); exit(1); }
    printf("DATA RECEIVED = %s\n", buf);

    close(client_sock);
    unlink(CLIENT_PATH);
    return 0;
}
```

:::warning Three fixes to the source's listings
**`client_len` is used uninitialized** in both servers, declared `int client_len;` and passed straight to `recvfrom` and `accept`. That argument is value-result: the caller must set it to the size of the buffer **before** the call, and the kernel writes the actual address length back. Left uninitialized, the kernel is told the buffer is whatever garbage was on the stack. It should also be `socklen_t`, not `int`.

**The buffers are printed without a terminator.** `read` and `recvfrom` return a byte count and do not null-terminate. The listings above capture it and write `buf[bytes_read] = '\0'`, reading one byte less to leave room.

**Nothing unlinks the socket file**, so a second run fails with `EADDRINUSE`. The source states this in prose and then does not do it, so an `unlink` is added before each `bind` and after each close.
:::

### Socket pairs

For a parent and child, a connected pair can be made in one call, no address and no filesystem involved:

```c
int socketpair(int domain, int type, int protocol, int sv[2]);
```

```c
void child(int socket) {
    const char hello[] = "hello parent, I am child";
    write(socket, hello, sizeof(hello)); /* NB. this includes nul */
}

void parent(int socket) {
    char buf[1024];
    int n = read(socket, buf, sizeof(buf));
    printf("parent received '%.*s'\n", n, buf);
}

void socketfork() {
    int fd[2];
    static const int parentsocket = 0;
    static const int childsocket = 1;
    pid_t pid;

    socketpair(PF_LOCAL, SOCK_STREAM, 0, fd);

    pid = fork();
    if (pid == 0) { /* child */
        close(fd[parentsocket]);
        child(fd[childsocket]);
    } else {        /* parent */
        close(fd[childsocket]);
        parent(fd[parentsocket]);
    }
    exit(0);
}
```

This is a [[interprocess-communication|pipe]] that works in both directions, which is exactly what the two-pipe arrangement was working around. The `%.*s` in the parent avoids the terminator problem by printing exactly `n` bytes.

## Internet sockets

Internet sockets work the same way, with `SOCK_STREAM` running over TCP and `SOCK_DGRAM` over UDP, and the differences are all about addresses.

### Network byte order

Machines disagree about how to store a multi-byte value:

- **little-endian** puts the low-order byte at the lower address;
- **big-endian** puts the high-order byte there.

Network byte order is **big-endian**, so every port and address crossing the wire has to be converted, whichever way the host happens to store things:

```c
uint32_t ntohl(uint32_t netlong);    // network to host, long
uint16_t ntohs(uint16_t netshort);   // network to host, short
uint32_t htonl(uint32_t hostlong);   // host to network, long
uint16_t htons(uint16_t hostshort);  // host to network, short
```

On a big-endian host these are no-ops, which is why forgetting them produces code that works on one machine and not another. This is the same [[integer-representation#byte-ordering|byte ordering]] question that decides how integers sit in memory.

### Address structures

```c
// IPv4
struct in_addr {
    uint32_t s_addr;          // network byte order
};
struct sockaddr_in {
    sa_family_t sin_family;   // AF_INET
    in_port_t sin_port;       // network byte order
    struct in_addr sin_addr;
};

// IPv6
struct in6_addr {
    unsigned char s6_addr[16];
};
struct sockaddr_in6 {
    sa_family_t sin6_family;  // AF_INET6
    in_port_t sin6_port;
    uint32_t sin6_flowinfo;
    struct in6_addr sin6_addr;
    uint32_t sin6_scope_id;
};
```

```c
svaddr.sin6_port = htons(PORT_NUM);
inet_pton(AF_INET6, argv[1], &svaddr.sin6_addr);
```

### Loopback and wildcard

| | Loopback | Wildcard |
| --- | --- | --- |
| IPv4 | `127.0.0.1`, `INADDR_LOOPBACK` | `0.0.0.0`, `INADDR_ANY` |
| IPv6 | `::1`, `IN6ADDR_LOOPBACK_INIT` | `::`, `IN6ADDR_ANY_INIT` |

The wildcard is what a server binds to in order to accept on **every** interface; the loopback restricts it to this machine, which is the difference between a development server being reachable from the network or not.

### Converting addresses

```c
int inet_pton(int af, const char *restrict src, void *restrict dst);
const char *inet_ntop(int af, const void *restrict src, char *restrict dst, socklen_t size);
```

`inet_pton` parses dotted or colon notation into a binary address structure in network byte order, with `af` either `AF_INET` or `AF_INET6`. `inet_ntop` goes the other way into a caller-supplied buffer whose size must be passed, since the function will not allocate.

### Host lookup

Names, rather than addresses, go through `getaddrinfo`:

```c
struct addrinfo {
    int              ai_flags;
    int              ai_family;
    int              ai_socktype;
    int              ai_protocol;
    socklen_t        ai_addrlen;
    struct sockaddr *ai_addr;
    char            *ai_canonname;
    struct addrinfo *ai_next;
};

int getaddrinfo(const char *restrict node, const char *restrict service,
                const struct addrinfo *restrict hints,
                struct addrinfo **restrict res);
void freeaddrinfo(struct addrinfo *result);
```

Given a host and a service it returns a **linked list** of address structures, and the list is the point: one name may resolve to several addresses, IPv4 and IPv6 both, and the correct client walks the list trying each until one connects. The result is heap-allocated and must be released with `freeaddrinfo`.

:::note An unresolved cross-reference
The source opens by pointing at its own distributed-systems section for a deeper treatment of how sockets work. That file was not ingested, so the link has nowhere to go here.
:::
