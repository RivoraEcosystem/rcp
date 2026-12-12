# Changelog

## Unreleased

### Changed

- Split WebTransport documentation into separate session and stream pages, with each WebTransport event documented individually.
- Documented that each stream, whether client- or server-initiated, runs in a new application task using the ordinary RCP `receive()` and `send()` callables with a stream scope.
- Documented stream-to-session linking through the matching `session_id`, stream scope validation for `client_initiated` and `token_id`, and the default bidirectional behavior when `unidirectional` is omitted.
- Documented `WebTransportCreateServerStream` token correlation and server-initiated stream scope requirements; removed descriptions of nonexistent per-direction client/server stream events and returned stream callables.
- Retained and moved the WebTransport stream closure rules to the dedicated stream page.
- Expanded the session scope field reference and clarified application-owned `token_id` uniqueness, disconnect signaling, and session versus stream task failure behavior.
- Added a shared error handling page for sends after closure and linked it from application, server, and WebTransport guidance.
- Clarified that WebTransport stream application tasks run only after their parent WebTransport session is accepted, and that rejecting a session terminates its pending streams without starting their tasks.
- Clarified that datagram receive holds incoming datagrams until WebTransport session acceptance, and WebTransport session and datagram sends wait for acceptance or fail as closed-session operations if the session is rejected.
- Clarified that session and datagram receive callables do not return ordinary events before acceptance, and a waiting session `receive()` gets a `webtransport.disconnect` with the rejection termination code when the handshake is rejected.
- Added a dedicated WebTransport session termination and shutdown section covering HTTP/3 CONNECT stream termination, callable errors, stream termination, disconnect delivery, and application cleanup.

### Removed

- Removed documentation for the former separate client and server unidirectional/bidirectional stream-start events, including `webtransport.unidirectional.client`, `webtransport.bidirectional.client`, `webtransport.unidirectional.server`, and `webtransport.bidirectional.server`. Server stream creation is now documented through the single `WebTransportCreateServerStream` event (`webtransport.stream`).
- Removed the former model in which the WebTransport session task handled all stream activity and received or returned stream receiver/sender callables. Each WebTransport stream now has its own application task and `WebTransportStreamScope`, with stream events handled by that task's `receive()` and `send()`.

## 2.0.10

### Added

- Added a WebTransport callable layout documenting the stream and datagram receive/send callable signatures and their event types.
- Added an acknowledgments page describing ASGI's influence on RCP's application interface and the projects' independent status.

### Changed

- Bumped the package metadata and internal package version to `2.0.10`.
- Clarified that the WebTransport `:protocol` token depends on the draft version implemented (for example, `webtransport` or `webtransport-h3`), since the RCP WebTransport interface is not tied to a specific draft version.
- Documented when each direction of a WebTransport stream closes, when the stream as a whole is considered closed, and the recommended `OSError` behavior when its `send` is called afterward.
- Clarified that applications should handle WebTransport stream errors at the stream handler boundary to prevent them from ending the session.
- Clarified the allowed receive and send events by stream direction.
- Removed the stale comment marking the WebTransport scope type as reserved for a future version.

## 2.0.8

### Added

- Added `WebTransportStreamTerminationEventType` values for stream stop-receive and sending-stopped events.
- Added typed WebTransport stream events for `webtransport.stream.close`, `webtransport.stream.disconnect`, `webtransport.stream.stop_receive`, and `webtransport.stream.sending_stopped`, each with an `error_code` field.
- Added `WebTransportStreamReceiveCallable` and `WebTransportStreamSendCallable` aliases with direction-specific stream event unions.

### Changed

- Replaced the WebTransport stream `Reader` and `Writer` interfaces with receiver and sender callables. Client-initiated stream events provide `(receiver, sender)` fields; sending a server-initiated stream event returns `(receiver, sender)` in that order.
- Defined which stream events each callable may receive or send for client-initiated unidirectional, server-initiated unidirectional, and bidirectional streams.
- Clarified that `receiving_ended` and `sending_ended` indicate FIN on the corresponding stream direction, and that stream `error_code` values are application error codes used for stream stop or reset operations. A value of `0` means no error.
- Made stream `error_code` optional for close, stop-receive, disconnect, and sending-stopped events; an omitted code means no error (`0`).
- Documented that applications must define their own mapping from application errors to WebTransport error codes; the server assumes `0` when no code is supplied.
- Updated package metadata and the internal package version to `2.0.8`.
- Clarified that stream receiver and sender callables follow the lifecycle of session `receive` and `send`: receivers deliver available events before acceptance, while senders reject use before acceptance and raise an `OSError` or subclass after client disconnect.
- Clarified that unhandled stream errors can propagate through the `RCPApplication` task and may be mistaken for session errors, so applications should catch them at the stream handler boundary.
- Documented datagram callable event and lifecycle rules: receive callables return only `webtransport.datagram.received` and remain usable before acceptance; send callables accept only `webtransport.datagram.send`, reject use before acceptance, and raise after client disconnect.
- Updated WebTransport documentation and examples for stream and datagram callable behavior.

## 2.0.7

### Added

- Exposed the `Headers` type alias from the top-level `rcp` package alongside the other public events and types.

### Changed

- Clarified WebTransport accept, reject, receive, and stream reader/writer lifecycle rules.
- Clarified disconnect delivery and behavior when applications send or write after an HTTP stream or WebTransport session closes.
- Updated documentation examples to use protocol event strings directly.
- Updated package metadata and the internal package version to `2.0.7`.

## 2.0.6

### Changed

- Clarified that RCP is not considered stable while WebTransport is under development. HTTP/3 events are stable, but WebTransport events may change during development.
- Clarified WebTransport session error-code handling, error-code mapping, and behavior when an application uses an unsupported feature.
- Simplified `WEBTRANSPORT_EXTENSION` to advertise supported WebTransport features.
- Updated package metadata and the internal package version to `2.0.6`.

## 2.0.5

### Changed

- Added the documentation site URL to package metadata so it appears on PyPI.
- Updated CI to build and inspect distributions on pull requests and pushes, validate package contents, and publish only on version tag pushes.
- Updated package metadata and the internal package version to `2.0.5`.

## 2.0.4

### Changed

- Replaced the root README with a concise landing page and moved the full in-repository protocol reference to `docs/documentation.md`.
- Updated package metadata and the internal package version to `2.0.4`.

## 2.0.3

### Added

- Added tag-triggered PyPI publishing with quality, package metadata, and artifact-content checks.

### Changed

- Clarified that WebTransport stream exceptions should be handled at the stream boundary to avoid failing the session application task.
- Updated package metadata and the internal package version to `2.0.3`.

## 2.0.2

### Changed

- Updated `Reader.read()` to take no arguments and return the next `WebTransportDataReceived` event.
- Extended `RCPSendCallable` to return a `Writer` for server-initiated unidirectional streams, while retaining `(Writer, Reader)` for bidirectional streams and `None` for other events.
- Updated package metadata and the internal package version to `2.0.2`.

## 2.0.0

RCP protocol version 2.0 adds WebTransport. This release is the first stable release of the package.

### Added

- Added RCP protocol version 2.0 (`RCPVersions.VERSION_2`). RCP 2.0 includes everything defined by RCP 1.0.
- Added WebTransport support, which must only be used with RCP version 2.0.
- Added `WebTransportScope` and the `ScopeType.WEBTRANSPORT` scope type. `WebTransportScope` is now part of the `Scope` union.
- Added WebTransport event type enums:
  - `WebTransportConnectionEventType`
  - `WebTransportUnidirectionalStreamEventType`
  - `WebTransportBidirectionalStreamEventType`
  - `WebTransportDatagramEventType`
  - `WebTransportDataEventType`
- Added WebTransport session events:
  - `WebTransportSessionAccept`
  - `WebTransportSessionReject`
  - `WebTransportSessionClose`
  - `WebTransportSessionDisconnect`
- Added WebTransport datagram events:
  - `WebTransportDatagramReceived`
  - `WebTransportDatagramSend`
- Added WebTransport stream events:
  - `WebTransportClientUnidirectionalStreamStarted`
  - `WebTransportCreateServerUnidirectionalStream`
  - `WebTransportClientBidirectionalStreamStarted`
  - `WebTransportCreateServerBidirectionalStream`
- Added WebTransport stream data events:
  - `WebTransportDataReceived`
  - `WebTransportDataSend`
- Added `WebTransportStreamReadEvent` and `WebTransportStreamWriteEvent` type aliases.
- Added the abstract `Reader` and `Writer` classes for WebTransport streams. Servers must implement them on top of their own stream handling.
- Added the `is_closed` property on `Reader` and `Writer`. Servers must keep it accurate when a stream is closed, reset, or the client disconnects.
- Added `WebtransportReceiveEvent` and `WebtransportSendEvent` type aliases.
- Added `WEBTRANSPORT_EXTENSION` for non-RCP servers that support the RCP WebTransport implementation.
- Added server-initiated stream rules: sending `webtransport.unidirectional.server` starts a unidirectional stream and returns its `Writer`, and sending `webtransport.bidirectional.server` starts a bidirectional stream and returns its `(Writer, Reader)`.
- Added WebTransport session isolation requirements.
- Added WebTransport server and application responsibilities.
- Documented the full WebTransport protocol in the README, including examples.

### Changed

- `RCPReceiveEvent` and `RCPSendEvent` now include the WebTransport receive and send events.
- `RCPSendCallable` may now return `tuple[Writer, Reader]` in addition to `None`, so that server-initiated streams can be returned to the application.
- WebTransport is no longer reserved for a future protocol version. It is defined by RCP 2.0.
- Clarified that `HTTP/3 :protocol` is processed as an Extended CONNECT field and selects the WebTransport scope in RCP 2.0.
- Marked the package as `Development Status :: 5 - Production/Stable`.
- Added the `webtransport` package keyword.
- Updated package metadata and internal package version to `2.0.0`.

## 1.0.4

### Added

- Added HTTP/3 pseudo-header definitions:
  - `H3_REQUEST_PSEUDO_HEADERS`
  - `H3_RESPONSE_PSEUDO_HEADERS`
  - `H3_EXTENSION_PSEUDO_HEADERS`
- Added `H3_FORBIDDEN_HEADERS` for HTTP/3 connection-specific headers that must not be transmitted.
- Added explicit HTTP/3 pseudo-header processing rules.
- Added HTTP/3 stream isolation requirements.
- Added explicit `:authority` handling through `HTTPScope.authority`.
- Added HTTP/3 `TE` header handling requirements.
- Added response header validation requirements.

### Changed

- Clarified that HTTP/3 pseudo-headers must be extracted and processed separately from ordinary headers.
- Clarified that pseudo-headers must not be included in `scope["headers"]`.
- Clarified HTTP/3 lowercase header-name requirements.
- Clarified server responsibilities for HTTP/3 request and response validation.
- Removed `extensions` from `LifespanScope`.
- Updated package metadata and internal package version to `1.0.4`.

## 1.0.3

### Added

- Added `authority` to `HTTPScope` for exposing the HTTP/3 `:authority` pseudo-header.
- Added optional `reason` field to `HTTPDisconnectEvent`.
- Exported additional public protocol type aliases:
  - `HTTPReceiveEvents`
  - `HTTPSendEvents`
  - `LifespanReceiveEvents`
  - `LifespanSendEvents`
  - `RCP`
  - `RCPVersions`
  - `RequestMethod`
  - `HTTPScheme`

### Changed

- Expanded the public API to expose protocol definitions intended for framework and server authors.

## 1.0.2

### Fixed

- Removed accidental inclusion of development environment files from package distributions.
- Fixed version inconsistencies between package metadata and internal version information.

### Changed

- Improved package release verification workflow.
- Added cleaner distribution checks before publishing releases.

## 1.0.0

### Added

- Initial RCP release
- HTTP/3 support
- Lifespan protocol
- Typed scopes
- Typed events
