from collections.abc import Awaitable, Callable

from .http.events import (
    HTTPDisconnectEvent,
    HTTPRequestEvent,
    HTTPResponseBodyEvent,
    HTTPResponseDebugEvent,
    HTTPResponseStartEvent,
    HTTPResponseTrailersEvent,
)
from .lifespan.events import (
    LifespanShutdownCompleteEvent,
    LifespanShutdownEvent,
    LifespanShutdownFailedEvent,
    LifespanStartupCompleteEvent,
    LifespanStartupEvent,
    LifespanStartupFailedEvent,
)
from .scopes import (
    HTTPScope,
    LifespanScope,
    WebTransportScope,
    WebTransportStreamScope,
)
from .webtransport.webtransport_event import (
    WebTransportCreateServerStream,
    WebTransportSessionAccept,
    WebTransportSessionClose,
    WebTransportSessionDisconnect,
    WebTransportSessionReject,
)
from .webtransport.webtransport_stream_utils import (
    WebTransportStreamReceiveEvents,
    WebTransportStreamSendEvents,
)

Scope = HTTPScope | LifespanScope | WebTransportScope | WebTransportStreamScope

LifespanReceiveEvents = LifespanStartupEvent | LifespanShutdownEvent

LifespanSendEvents = (
    LifespanStartupCompleteEvent
    | LifespanStartupFailedEvent
    | LifespanShutdownCompleteEvent
    | LifespanShutdownFailedEvent
)

HTTPReceiveEvents = HTTPRequestEvent | HTTPDisconnectEvent

HTTPSendEvents = (
    HTTPResponseStartEvent
    | HTTPResponseBodyEvent
    | HTTPResponseTrailersEvent
    | HTTPDisconnectEvent
    | HTTPResponseDebugEvent
)

WebtransportSessionReceiveEvent = WebTransportSessionDisconnect

WebtransportSessionSendEvent = (
    WebTransportSessionClose
    | WebTransportSessionReject
    | WebTransportSessionAccept
    | WebTransportCreateServerStream
)

RCPReceiveEvent = (
    HTTPReceiveEvents
    | LifespanReceiveEvents
    | WebtransportSessionReceiveEvent
    | WebTransportStreamReceiveEvents
)

RCPSendEvent = (
    HTTPSendEvents
    | LifespanSendEvents
    | WebtransportSessionSendEvent
    | WebTransportStreamSendEvents
)

RCPReceiveCallable = Callable[[], Awaitable[RCPReceiveEvent]]
RCPSendCallable = Callable[[RCPSendEvent], Awaitable[None]]

RCPApplication = Callable[[Scope, RCPReceiveCallable, RCPSendCallable], Awaitable[None]]
