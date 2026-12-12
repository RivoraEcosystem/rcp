# WebTransport Stream

Each WebTransport stream runs in its own application task with a `WebTransportStreamScope`. A WebTransport stream task is separate from the task handling its parent WebTransport session. The server must isolate WebTransport stream state and operations: closing or resetting one WebTransport stream does not affect sibling WebTransport streams or its parent WebTransport session.

The WebTransport stream scope's `session_id: int` must equal the `session_id` in the parent WebTransport session's `WebTransportScope`. The copied `session_id` in the WebTransport stream scope links that WebTransport stream's application task to its parent WebTransport session. WebTransport session IDs should be unique among active WebTransport sessions; applications should not reuse the transport's session identifier because it may collide with another WebTransport session. See [WebTransport Session](webtransport.md#webtransport-session-scope).

```python
class WebTransportStreamScope(TypedDict):
    type: Literal[ScopeType.WEBTRANSPORT_STREAM]
    rcp: RCP
    http_version: Literal[HTTPVersions.HTTP3]
    session_id: int
    unidirectional: NotRequired[bool]
    client_initiated: bool
    token_id: NotRequired[int]
    state: NotRequired[dict[str, Any]]
    extensions: NotRequired[dict[str, dict[object, object]]]
```

| Field | Type | Description |
| --- | --- | --- |
| `type` | literal | Always `webtransport-stream`. |
| `rcp` | `RCP` | RCP version metadata; WebTransport requires 2.0. |
| `http_version` | literal | Always HTTP/3. |
| `session_id` | `int` | The parent WebTransport session's `session_id`, copied exactly. |
| `unidirectional` | `bool` | Whether this WebTransport stream is unidirectional. If absent, treat it as false. |
| `client_initiated` | `bool` | True when the client initiated this WebTransport stream. |
| `token_id` | optional `int` | Required for server-initiated WebTransport streams; forbidden for client-initiated WebTransport streams. |
| `state` | optional mapping | Application state for the WebTransport stream task. |
| `extensions` | optional mapping | Server extension data. |

## `client_initiated` and `token_id` validation

When `client_initiated` is false, `token_id` must be present and contain an `int`. Its absence is an error. When `client_initiated` is true, `token_id` must be absent; its presence is an error.

For WebTransport streams requested by the application through `WebTransportCreateServerStream`, the application supplies `token_id` on the request event and the server copies that exact value into the resulting WebTransport stream scope. Since every WebTransport stream is handled by its own task, this token links the new WebTransport stream task back to the event that requested it. Applications must generate a unique `token_id` for each request and handle collision avoidance themselves; the server does not manage or guarantee token uniqueness. The server must include `token_id` in the scope of server-initiated WebTransport streams.

## Stream tasks and events

After its parent WebTransport session is accepted, the server starts a new application task for each WebTransport stream, whether the client or server initiated it. Until acceptance, the server must hold pending WebTransport streams without running their application tasks. If the WebTransport session is rejected, the server terminates those pending streams and does not start their tasks. Each started WebTransport stream task receives a `WebTransportStreamScope` and uses the ordinary RCP `receive()` and `send()` callables for that WebTransport stream. WebTransport stream receive events are returned by that task's `receive()`; WebTransport stream send events are passed to that task's `send()`. These events belong to the WebTransport stream task and are not delivered through the parent WebTransport session task's `receive()`.

A client-initiated WebTransport stream starts its own WebTransport stream task directly. To request a server-initiated WebTransport stream, the WebTransport session application sends `WebTransportCreateServerStream` (`webtransport.stream`). The server starts a WebTransport stream task and supplies its WebTransport stream scope.

If a WebTransport stream task returns or ends with an error, the server closes that WebTransport stream; the WebTransport session and sibling WebTransport streams continue. WebTransport stream tasks start only after the parent WebTransport session has been accepted. See [Errors after closure](errors.md#send-after-closure) for the recommended behavior when sending after a WebTransport session disconnect or WebTransport stream closure.

## Events

### `WebTransportDataReceived`

The WebTransport stream task's `receive()` returns this when data arrives from the peer on the application's receiving direction.

```python
{"type": "webtransport.data.received", "data": b"...", "receiving_ended": False}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.data.received`. |
| `data` | `bytes` | Yes | Received stream payload. |
| `receiving_ended` | `bool` | No | True when FIN arrived on the peer's sending direction. No more data will arrive in this direction. |

### `WebTransportDataSend`

The WebTransport stream task passes this to its `send()` callable to send data on the application's sending direction.

```python
{"type": "webtransport.data.send", "data": b"...", "sending_ended": False}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.data.send`. |
| `data` | `bytes` | Yes | Payload to send. |
| `sending_ended` | `bool` | No | True sets FIN; no more data will be sent in this direction. |

### `WebTransportStreamDisconnected`

The WebTransport stream task's `receive()` returns this when both WebTransport stream directions have terminated, or when the available direction of a unidirectional WebTransport stream has terminated.

```python
{"type": "webtransport.stream.disconnect", "error_code": 0}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.stream.disconnect`. |
| `error_code` | `int` | No | Application error code; omitted means `0` (no error). |

### `WebTransportStreamClose`

The WebTransport stream task passes this to its `send()` callable to close both directions, or the available direction for a unidirectional WebTransport stream.

```python
{"type": "webtransport.stream.close", "error_code": 0}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.stream.close`. |
| `error_code` | `int` | No | Error code used to terminate/reset the stream; omitted means `0`. |

### `WebTransportStreamStopReceive`

The WebTransport stream task passes this to its `send()` callable to ask the peer to stop sending on the application's receiving direction.

```python
{"type": "webtransport.stream.stop_receive", "error_code": 0}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.stream.stop_receive`. |
| `error_code` | `int` | No | Error code for stopping the peer's sending direction; omitted means `0`. |

### `WebTransportStreamSendingStopped`

The WebTransport stream task's `receive()` returns this when the peer asks that the application's sending direction stop.

```python
{"type": "webtransport.stream.sending_stopped", "error_code": 0}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `type` | literal | Yes | `webtransport.stream.sending_stopped`. |
| `error_code` | `int` | No | Peer-provided application error code; omitted by the peer means the server reports `0`. |

Applications define their mapping from application errors to WebTransport error codes. If a sender event omits `error_code`, the server uses `0`. If the peer omits a code reported in a receive-side event, the server reports `0`.

## Events allowed by WebTransport stream direction

| WebTransport stream kind | `receive()` may return | `send()` accepts |
| --- | --- | --- |
| Client unidirectional | `data.received`, `stream.disconnect` | `stream.close`, `stream.stop_receive` (equivalent for its only available direction) |
| Server unidirectional | `stream.disconnect`, `stream.sending_stopped` (equivalent for its only available direction) | `data.send`, `stream.close` |
| Bidirectional | `data.received`, `stream.disconnect`, `stream.sending_stopped` | `data.send`, `stream.close`, `stream.stop_receive` |

The `receive()` callable for a client-initiated unidirectional WebTransport stream must not return `stream.sending_stopped`; there is no application sending direction. The `send()` callable for a server-initiated unidirectional WebTransport stream must not accept `stream.stop_receive`; there is no application receiving direction. WebTransport stream tasks must reject events that are not valid for the WebTransport stream direction.

## When a WebTransport stream is closed

For a unidirectional WebTransport stream, the unavailable direction is closed from the start. The available direction closes as follows.

### Client-initiated unidirectional WebTransport stream

* The sending direction is unavailable and closed from the start.
* The receiving direction closes when `receive()` returns `webtransport.data.received` with `receiving_ended: True` or returns `webtransport.stream.disconnect`.
* The receiving direction also closes when `send()` accepts `webtransport.stream.close` or `webtransport.stream.stop_receive`. These events are equivalent on this stream.

### Server-initiated unidirectional WebTransport stream

* The receiving direction is unavailable and closed from the start.
* The sending direction closes when `receive()` returns `webtransport.stream.sending_stopped` or `webtransport.stream.disconnect`. These events are equivalent on this stream.
* The sending direction also closes when `send()` accepts `webtransport.data.send` with `sending_ended: True` or `webtransport.stream.close`.

On a bidirectional WebTransport stream the directions close independently:

* The receiving direction closes when `receive()` returns `webtransport.data.received` with `receiving_ended: True`, or when `send()` accepts `webtransport.stream.stop_receive`.
* The sending direction closes when `send()` accepts `webtransport.data.send` with `sending_ended: True`, or when `receive()` returns `webtransport.stream.sending_stopped`.
* `webtransport.stream.disconnect` returned by `receive()` and `webtransport.stream.close` accepted by `send()` close both directions.

After a direction closes, the WebTransport stream task's `receive()` or `send()` must reject further data events for that direction. It may continue handling allowed events for the other direction while it remains open. Passing or returning another data event after that direction has ended is an error.

The WebTransport stream is closed when both directions are closed. See [Errors after closure](errors.md#send-after-closure) for the recommended behavior when calling the WebTransport stream task's `send()` afterward.

When a WebTransport stream is disconnected, the server must return `webtransport.stream.disconnect` through that WebTransport stream task's `receive()` instead of cancelling the task as the normal disconnect mechanism. The application should perform any required cleanup and then return when it receives this event. A WebTransport stream task ending does not end its parent WebTransport session or sibling WebTransport streams. If the WebTransport session ends, the server closes all of its WebTransport streams and delivers the corresponding disconnect event to each WebTransport stream task.
