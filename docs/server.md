# Server Responsibilities

An RCP server is responsible for translating between HTTP/3 (and WebTransport) and the RCP application interface.

An RCP server must:

1. Accept HTTP/3 requests over QUIC.
2. Validate HTTP/3 request fields.
3. Validate pseudo-headers according to the applicable HTTP/3 request form.
4. Extract pseudo-headers before creating the RCP scope.
5. Keep pseudo-headers out of `scope["headers"]`.
6. Store `:authority` in `scope["authority"]`.
7. Provide a `Host` header with the same authority value when the application does not support the `authority` scope value.
8. Ensure all ordinary header names are lowercase.
9. Reject or prevent forbidden HTTP/3 headers.
10. Validate `TE` according to HTTP/3 requirements.
11. Create a separate HTTP scope for each HTTP/3 request stream.
12. Keep events and state belonging to each HTTP stream independent from other HTTP streams.
13. Invoke the RCP application using the asynchronous application contract.
14. Deliver request body data through `http.request` events.
15. Deliver `http.disconnect` when an HTTP stream closes, including returning it to a pending `receive()` call.
16. See [Errors after closure](errors.md#send-after-closure) for the recommended behavior when the application calls `send()` after the HTTP stream closes.
17. Validate application response events.
18. Translate response events into HTTP/3 operations.
19. Prevent invalid pseudo-headers from being transmitted as ordinary headers.
20. Manage the lifespan lifecycle when lifespan support is enabled.
21. Provide lifespan state to HTTP scopes as a copy.
22. Avoid arbitrary application-task cancellation as a normal stream termination mechanism.

## WebTransport Server Responsibilities (RCP 2.0)

A server that implements RCP 2.0 WebTransport must additionally:

1. Only create `webtransport` scopes when operating as RCP version 2.0.
2. Recognize HTTP/3 Extended CONNECT requests with the `:protocol` token defined by the implemented WebTransport draft version (for example, `webtransport` or `webtransport-h3`), and process `:protocol` using the HTTP/3 extension rules. The RCP WebTransport interface is not tied to a specific draft version; implementations must consult their draft version for the token.
3. Keep `:protocol` out of `scope["headers"]`.
4. Create a separate WebTransport scope for each WebTransport session and provide lifespan state as a copy.
5. Keep events, datagrams, streams, and state of each session independent from other sessions.
6. Wait for `webtransport.accept` or `webtransport.reject` before completing or refusing the handshake.
7. Before acceptance, do not return normal WebTransport session receive events or datagrams; hold them until the WebTransport session is accepted. If the WebTransport session is rejected while its `receive()` is waiting, return `webtransport.disconnect` with the appropriate rejection termination code in its `code` field.
8. Handle `webtransport.accept` and `webtransport.reject` immediately. Keep every other WebTransport session send event and datagram send operation pending until acceptance; do not process them before acceptance. If the WebTransport session is rejected, fail those pending send operations as sends on a closed WebTransport session. A second accept is an error.
9. Hold WebTransport streams pending before their parent WebTransport session is accepted; do not run their application tasks until acceptance. If the WebTransport session is rejected, terminate its pending WebTransport streams without starting their tasks. After acceptance, start a separate WebTransport stream application task for every client- or server-initiated WebTransport stream, with a `WebTransportStreamScope` and stream events through that task's ordinary `receive()` and `send()` callables.
10. Provide `scope["datagram_callables"]` only when datagrams are supported. When `WEBTRANSPORT_EXTENSION` is used, include the tuple exactly when `features["datagrams"]` is `True`; if the feature is `False` or missing, omit it. Raise an error if the field and advertised feature disagree.
11. After WebTransport session acceptance, deliver queued datagrams through the datagram receive callable when awaited. Return only `webtransport.datagram.received` from that callable.
12. Accept only `webtransport.datagram.send` on the datagram send callable. Hold sends made before acceptance until acceptance; if the WebTransport session is rejected, fail them as sends on a closed WebTransport session.
13. For each WebTransport stream, set `session_id` to the parent WebTransport session's value, set `client_initiated` to reflect who initiated it, and treat an absent `unidirectional` field as false.
14. For a server-initiated WebTransport stream, require `token_id` in its scope and copy the exact value from the `webtransport.stream` event that requested it. The application owns token uniqueness.
15. Start a server-initiated WebTransport stream when the session application sends `webtransport.stream`; set the stream scope's `unidirectional` field to true when requested. The event send returns `None`.
16. Return WebTransport stream data and termination events through the stream task's `receive()` and accept stream data and control events through its `send()`, enforcing the allowed events for its direction.
17. On WebTransport stream disconnect, deliver `webtransport.stream.disconnect` through that WebTransport stream task's `receive()` as the normal disconnect signal.
18. When the WebTransport session closes, close all associated WebTransport streams and deliver the corresponding disconnect event to each stream task instead of arbitrarily cancelling those tasks.
19. Translate `webtransport.close` into session closure and deliver client-side termination through `webtransport.disconnect`.
20. See [Errors after closure](errors.md#send-after-closure) for the recommended behavior when the application sends after a WebTransport session disconnects or a WebTransport stream closes.
21. Avoid arbitrary application-task cancellation as a normal session termination mechanism.
22. Validate all WebTransport events sent by the application and reject events that are invalid for the session state.

A non-RCP server that supports RCP WebTransport must additionally advertise `WEBTRANSPORT_EXTENSION` in the scope `extensions`.

