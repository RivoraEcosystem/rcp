# Error Handling

## Send after closure

If the application calls `send()` on a closed HTTP stream, WebTransport session, or WebTransport stream, the server should raise a server-specific subclass of `OSError`. The same guidance applies when the application calls a WebTransport datagram send callable after its WebTransport session closes. RCP does not guarantee this behavior, but recommends it.

Applications may catch this exception to perform cleanup, then re-raise it or return without an exception.

Servers must be prepared to catch this exception if they raise it. They should not log it as an error.
