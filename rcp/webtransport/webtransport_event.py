from __future__ import annotations

from collections.abc import Iterable
from typing import Literal, NotRequired, TypedDict

from ..types import (
    WebTransportConnectionEventType,
    WebTransportDataEventType,
    WebTransportDatagramEventType,
    WebTransportStreamEventType,
    WebTransportStreamTerminationEventType,
)

Headers = Iterable[tuple[bytes, bytes]]


# WebTransport session events


class WebTransportSessionAccept(TypedDict):
    """Indicates that the WebTransport session has been accepted."""

    type: Literal[WebTransportConnectionEventType.ACCEPT]
    headers: NotRequired[Headers]


class WebTransportSessionReject(TypedDict):
    """Indicates that the WebTransport session has been rejected."""

    type: Literal[WebTransportConnectionEventType.REJECT]
    status: int


class WebTransportSessionClose(TypedDict):
    """Requests that the WebTransport session be closed."""

    type: Literal[WebTransportConnectionEventType.CLOSE]
    error_code: NotRequired[int]
    reason: NotRequired[str | None]


class WebTransportSessionDisconnect(TypedDict):
    """Notifies the application that the client has disconnected."""

    type: Literal[WebTransportConnectionEventType.DISCONNECT]
    code: int
    reason: NotRequired[str | None]


# WebTransport stream events


class WebTransportCreateServerStream(TypedDict):
    """Requests the creation of a server-initiated unidirectional or bidirectional stream
    server starts a new stream and application task providing token_id in scope.

    set unidirectional to true when stream is unidirectional missing should be treated as false
    """

    type: Literal[WebTransportStreamEventType.STREAM]
    unidirectional: NotRequired[bool]
    token_id: int


# WebTransport datagram events


class WebTransportDatagramReceived(TypedDict):
    """Fires when a datagram is received from the client."""

    type: Literal[WebTransportDatagramEventType.RECEIVED]
    data: bytes


class WebTransportDatagramSend(TypedDict):
    """Fires when the application requests that a datagram
    be sent to the client.
    """

    type: Literal[WebTransportDatagramEventType.SEND]
    data: bytes


# WebTransport stream data events


class WebTransportDataReceived(TypedDict):
    """Fires when data is received from the client on a stream.

    Must be emitted only by stream receivers.
    """

    type: Literal[WebTransportDataEventType.RECEIVED]
    data: bytes
    receiving_ended: NotRequired[bool]


class WebTransportDataSend(TypedDict):
    """Fires when the application requests that data be sent
    to the client on a server-writable stream.

    Must be emitted only by stream senders.
    """

    type: Literal[WebTransportDataEventType.SEND]
    data: bytes
    sending_ended: NotRequired[bool]


# WebTransport stream termination and direction-control events


class WebTransportStreamDisconnected(TypedDict):
    """Fires when the stream has been terminated in both directions, or in its
    available direction for a unidirectional stream.

    The error code is 0 when termination had no error.
    """

    type: Literal[WebTransportStreamTerminationEventType.DISCONNECT]
    error_code: NotRequired[int]


class WebTransportStreamClose(TypedDict):
    """Requests termination of the stream in both directions, or in its
    available direction for a unidirectional stream.

    The error code is 0 when termination has no error.
    """

    type: Literal[WebTransportStreamTerminationEventType.CLOSE]
    error_code: NotRequired[int]


class WebTransportStreamStopReceive(TypedDict):
    """Requests sending to stop on the application's receiving side.

    The error code is 0 when stopping has no error.
    """

    type: Literal[WebTransportStreamTerminationEventType.STOP_RECEIVE]
    error_code: NotRequired[int]


class WebTransportStreamSendingStopped(TypedDict):
    """Fires when the client requested stopping on the application's sending side.

    The error code is 0 when stopping had no error.
    """

    type: Literal[WebTransportStreamTerminationEventType.SENDING_STOPPED]
    error_code: NotRequired[int]
