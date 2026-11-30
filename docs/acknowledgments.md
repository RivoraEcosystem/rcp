# Acknowledgments

Rivora Contract Protocol (RCP) is an independent specification distributed under
the [MIT License](license.md).

To make RCP familiar and easier to integrate with the existing Python web
ecosystem, its application interface draws on conventions established by the
[Asynchronous Server Gateway Interface (ASGI)](https://asgi.readthedocs.io/),
including the `scope` / `receive` / `send` application signature, HTTP and
lifespan event structures, and connection lifecycle concepts. Planned
WebSocket support also follows the broader event-driven model used by ASGI.

RCP builds on those familiar conventions with an HTTP/3-first design, strict
header validation, and native abstractions for multiplexed
protocols such as WebTransport, including datagrams and independent
unidirectional and bidirectional streams, with each endpoint managing its own
stream directions.

RCP is a separate project. It is not affiliated with, sponsored by, or endorsed
by the Django Software Foundation, the ASGI maintainers, or the ASGI project.
The ASGI name is used only to identify the specification that informed some
RCP design conventions. Implementations that also support ASGI should consult
the [official ASGI specification](https://asgi.readthedocs.io/) and comply with
the applicable version and its license terms.
