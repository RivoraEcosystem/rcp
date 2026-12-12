# WebTransport Session

> **Development status:** RCP is currently in Alpha and is not considered stable while WebTransport is under development. HTTP/3 events are stable; WebTransport events may change during development.

WebTransport support is defined by **RCP version 2.0** and is designed for WebTransport over HTTP/3. It is not suitable for WebTransport over HTTP/2. A WebTransport session is established with an HTTP/3 Extended CONNECT request. The `:protocol` token depends on the WebTransport draft implemented by the server (for example, `webtransport` or `webtransport-h3`); the server processes it using `H3_EXTENSION_PSEUDO_HEADERS`.

Each new WebTransport session starts a new application task with a `WebTransportScope`. The WebTransport session scope contains a `session_id: int` identifying that WebTransport session. The server must isolate WebTransport session events, datagrams, streams, and state: activity or termination in one WebTransport session must not affect another WebTransport session or unrelated HTTP streams on the same QUIC connection.

Each new WebTransport stream also starts its own application task with a `WebTransportStreamScope`. See [WebTransport Stream](webtransport_stream.md) for WebTransport stream task and scope rules. In particular, a WebTransport stream scope carries the same `session_id` as its parent WebTransport session scope. The copied `session_id` in the WebTransport stream scope links that WebTransport stream's application task to its parent WebTransport session.

WebTransport session and WebTransport stream scopes and events must only be used with RCP 2.0. A server implementing only RCP 1.0 must not create them. RCP 2.0 includes everything defined by RCP 1.0.

## WebTransport session scope

```python
class WebTransportScope(TypedDict):
    type: Literal[ScopeType.WEBTRANSPORT]
    rcp: RCP
    http_version: Literal[HTTPVersions.HTTP3]
    method: RequestMethod
    scheme: HTTPScheme
    authority: str | None
    path: str
    raw_path: bytes
    query_string: bytes
    root_path: str
    headers: Headers
    client: tuple[str, int] | None
    server: tuple[str, int | None] | None
    session_id: int
    state: NotRequired[dict[str, Any]]
    extensions: NotRequired[dict[str, dict[object, object]]]
    datagram_callables: NotRequired[
        tuple[WebTransportDatagramReceiveCallable, WebTransportDatagramSendCallable]
    ]
```

The WebTransport session scope follows the HTTP request scope shape and adds WebTransport session-specific fields:

| Field | Type | Description |
| --- | --- | --- |
| `type` | `Literal[ScopeType.WEBTRANSPORT]` | Identifies a WebTransport session scope (`"webtransport-session"`). |
| `rcp` | `RCP` | RCP version metadata; must specify version 2.0. |
| `http_version` | `Literal[HTTPVersions.HTTP3]` | Always HTTP/3 (`"3"`). |
| `method` | `RequestMethod` | HTTP request method for the Extended CONNECT request. |
| `scheme` | `HTTPScheme` | Request URI scheme. |
| `authority` | `str \| None` | Request authority, if available. |
| `path` | `str` | Decoded request path. |
| `raw_path` | `bytes` | Raw request path bytes. |
| `query_string` | `bytes` | Raw query string, excluding the leading `?`. |
| `root_path` | `str` | Root path at which the application is mounted. |
| `headers` | `Headers` | Request headers as byte name/value pairs. The consumed `:protocol` pseudo-header is excluded. |
| `client` | `tuple[str, int] \| None` | Client address, if available. |
| `server` | `tuple[str, int \| None] \| None` | Server address, if available. |
| `session_id` | `int` | Identifier for this WebTransport session. It is copied to every WebTransport stream scope belonging to this WebTransport session. |
| `state` | optional `dict[str, Any]` | Application state for this WebTransport session. |
| `extensions` | optional `dict[str, dict[object, object]]` | Server extension data. |
| `datagram_callables` | optional tuple | `(receive, send)` datagram callables, present only when datagrams are supported. |

The request metadata fields have the same meanings as their counterparts in an [HTTP scope](scopes.md#http-scope). The server consumes the Extended CONNECT `:protocol` pseudo-header to select the WebTransport scope; it must not appear in `scope["headers"]`.

`session_id` values should be unique among active WebTransport sessions. Applications should not use the same value as the transport's session identifier: the two identifier spaces may collide with other WebTransport sessions. The copied `session_id` in a WebTransport stream scope links that WebTransport stream's application task to its parent WebTransport session.

## WebTransport session events

The WebTransport session application's `receive()` and `send()` callables carry the events below. Datagram events use the dedicated datagram callables instead.

### `WebTransportSessionAccept`

The application sends this event once to accept the WebTransport session and complete its handshake.

```python
{"type": "webtransport.accept", "headers": [(b"x-example", b"value")]}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.accept`. |
| `headers` | headers | No | Optional response headers, subject to [Response Header Validation](http3.md#response-header-validation). |

Before acceptance, `webtransport.accept` and `webtransport.reject` are handled immediately. Any other event passed to the WebTransport session application's `send()` must remain pending until the WebTransport session is accepted; the server must not process it before acceptance. If the WebTransport session is rejected instead, the pending send must fail as an operation on a closed session. See [Errors after closure](errors.md#send-after-closure) for the recommended exception behavior. A second accept is an error.

### `WebTransportSessionReject`

The application sends this event to reject the WebTransport session before it is accepted.

```python
{"type": "webtransport.reject", "status": 403}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.reject`. |
| `status` | `int` | Yes | HTTP status returned for the rejected request. |

After rejection, the WebTransport session application must return. No WebTransport session is established. Any pending or subsequent non-rejection send operation must fail as an operation on a closed session; see [Errors after closure](errors.md#send-after-closure). The server must not process those events.

### `WebTransportSessionClose`

The application sends this event to close an established WebTransport session.

```python
{"type": "webtransport.close", "error_code": 0, "reason": "Done"}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.close`. |
| `error_code` | `int` | No | Application WebTransport session error code; omitted means `0`. It is not a WebTransport stream reset code. |
| `reason` | `str \| None` | No | Optional human-readable close reason. |

The server closes the WebTransport session and all its WebTransport streams. It must use `error_code` as the WebTransport session error code when closing the WebTransport session.

### `WebTransportCreateServerStream`

The WebTransport session application sends this event to request a new server-initiated WebTransport stream. The server starts a new application task for the WebTransport stream and places the event's `token_id` in that WebTransport stream task's scope. The event is used for both unidirectional and bidirectional WebTransport streams.

```python
{"type": "webtransport.stream", "token_id": 42, "unidirectional": True}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.stream`. |
| `token_id` | `int` | Yes | Application-generated identifier copied to the new WebTransport stream scope. |
| `unidirectional` | `bool` | No | Set true to request a unidirectional WebTransport stream. If omitted, it is treated as false and the WebTransport stream is bidirectional. |

Applications generate a unique `token_id` for each request so they can associate the request with the resulting WebTransport stream task. The server must copy the exact value into the server-initiated WebTransport stream's `token_id` scope field. The application is responsible for token uniqueness and collision avoidance; the server does not manage or guarantee `token_id` uniqueness. See [WebTransport Stream](webtransport_stream.md#client_initiated-and-token_id-validation) for the resulting WebTransport stream scope rules.

### `WebTransportSessionDisconnect`

The server returns this event through the WebTransport session application's `receive()` when the client disconnects or the WebTransport session otherwise terminates, including when the application rejects the handshake while a `receive()` call is waiting.

```python
{"type": "webtransport.disconnect", "code": 0, "reason": "Client closed the session"}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.disconnect`. |
| `code` | `int` | Yes | Error or close code associated with the disconnect. When the handshake is rejected, this carries the server's appropriate rejection termination code. |
| `reason` | `str \| None` | No | Optional disconnect reason. |

Whenever a WebTransport session closes, the server must deliver this event. If the WebTransport session application is waiting in `receive()`, that call must return it. The application must perform any required cleanup and then return. See [Errors after closure](errors.md#send-after-closure) for the recommended behavior when sending after disconnect.

## Datagrams

Datagrams are unreliable and unordered. They are exchanged only through the optional `datagram_callables` field, not through the WebTransport session or WebTransport stream `receive()` and `send()` callables.

```python
datagram_receive, datagram_send = scope["datagram_callables"]
event = await datagram_receive()
await datagram_send({"type": "webtransport.datagram.send", "data": b"reply"})
```

### `WebTransportDatagramReceived`

The datagram receive callable returns this event when a datagram arrives from the client.

```python
{"type": "webtransport.datagram.received", "data": b"..."}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.datagram.received`. |
| `data` | `bytes` | Yes | Datagram payload. |

### `WebTransportDatagramSend`

The application passes this event to the datagram send callable to send a datagram to the client.

```python
{"type": "webtransport.datagram.send", "data": b"..."}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.datagram.send`. |
| `data` | `bytes` | Yes | Datagram payload. |

The receive callable takes no arguments and returns only `WebTransportDatagramReceived`. Before the WebTransport session is accepted, it must hold received datagrams and must not return them to the application. Once the WebTransport session is accepted, it returns queued datagrams as they become available. The send callable accepts only `WebTransportDatagramSend` and returns `None`; datagram send operations made before acceptance must remain pending until acceptance and must not be processed earlier. If the WebTransport session is rejected, pending datagram sends must fail as operations on a closed session; see [Errors after closure](errors.md#send-after-closure) for the recommended exception behavior. After disconnect or rejection, datagram operations must stop.

The server includes `datagram_callables` only when it supports datagrams. When using `WEBTRANSPORT_EXTENSION`, the pair must be present exactly when `features["datagrams"]` is true; it must be absent when false or missing. Missing extension feature flags mean false. An application must not use unadvertised features. If an unsupported datagram send is attempted, the server must raise an error, close the session, and close its streams.

## WebTransport session lifecycle

The WebTransport session application may call `receive()` and datagram receive before acceptance, but neither callable may return normal receive events or datagrams before acceptance. The server must hold available WebTransport session receive events and incoming datagrams until the WebTransport session is accepted. If the application rejects the handshake while the WebTransport session `receive()` is waiting, the server must wake that call by returning `webtransport.disconnect` with the appropriate rejection termination code in its `code` field. Before acceptance, `"webtransport.accept"` and `"webtransport.reject"` are handled immediately; all other WebTransport session send events and datagram send operations remain pending until acceptance and must not be processed earlier. If the WebTransport session is rejected, those pending send operations must fail as operations on a closed session; see [Errors after closure](errors.md#send-after-closure). The server must not run any WebTransport stream application task for the WebTransport session until the session is accepted; it must hold pending WebTransport streams until acceptance. If the WebTransport session is rejected, the server must terminate all pending WebTransport streams and must not start their application tasks. After rejection, the WebTransport session application must perform cleanup and return when it receives `webtransport.disconnect`.

## WebTransport session termination and shutdown

When the HTTP/3 Extended CONNECT stream for an accepted WebTransport session is terminated by any defined HTTP/3 or WebTransport stream termination, the server must close that WebTransport session and terminate all WebTransport streams associated with it.

An error occurring in the WebTransport session's `receive()` or `send()` callable, or in either datagram callable, must also cause the server to terminate the entire WebTransport session and all its associated WebTransport streams. A WebTransport stream task error, by contrast, terminates only that WebTransport stream and does not by itself terminate the WebTransport session or its sibling WebTransport streams.

To signal session shutdown, the server must deliver `webtransport.disconnect` through the WebTransport session application's `receive()`. It must terminate each associated WebTransport stream and deliver `webtransport.stream.disconnect` through that WebTransport stream task's `receive()`. The server must not cancel or otherwise terminate the WebTransport session or WebTransport stream application tasks as the shutdown mechanism. This lets each application task perform its cleanup. After completing session shutdown, the WebTransport session application must return; after completing stream cleanup, each WebTransport stream application must return.

## WebTransport extension

`WEBTRANSPORT_EXTENSION` advertises RCP WebTransport support to applications running on non-RCP servers that implement the same interface. Native RCP 2.0 servers expose WebTransport through the scope and do not need this extension.

```python
from rcp import WEBTRANSPORT_EXTENSION

scope["extensions"] = {**scope.get("extensions", {}), **WEBTRANSPORT_EXTENSION}
```

The extension's `features` mapping advertises datagrams, unidirectional WebTransport streams, and bidirectional WebTransport streams. A server must set a feature to true only if it implements the corresponding RCP behavior. An application must not use unadvertised features. Unsupported WebTransport stream use must raise an error, close the WebTransport session and its WebTransport streams, and be handled at the WebTransport stream task boundary. See [WebTransportCreateServerStream](webtransport.md#webtransportcreateserverstream).

## Error codes

The WebTransport draft implemented by a server may define the wire-level code handling. Applications define their own mapping from application errors to WebTransport error codes. If the application omits an error code, the server uses `0` to mean no error. If a peer omits a code reported by a receive-side stream event, the server reports `0`.
