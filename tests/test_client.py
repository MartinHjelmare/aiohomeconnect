"""Test the client."""

from contextlib import aclosing
import json
import logging
from typing import Any
from unittest.mock import PropertyMock, patch

from httpx2 import AsyncClient, ReadTimeout, RequestError, Response, codes
from mashumaro.exceptions import InvalidFieldValue, MissingField
import pytest
from pytest_httpx import HTTPXMock, IteratorStream

from aiohomeconnect.client import ERROR_TEXT_MAX_LENGTH, AbstractAuth, Client
from aiohomeconnect.model import (
    ArrayOfEvents,
    ArrayOfOptions,
    Event,
    EventKey,
    EventMessage,
    EventType,
    Language,
    Option,
    OptionKey,
    ProgramKey,
)
from aiohomeconnect.model.error import (
    EventStreamInterruptedError,
    ForbiddenError,
    HomeConnectApiError,
    HomeConnectRequestError,
    HomeConnectResponseError,
    InternalServerError,
    NotAcceptableError,
    RequestTimeoutError,
    TooManyRequestsError,
    UnauthorizedError,
    UnsupportedMediaTypeError,
)

TEST_ACCESS_TOKEN = "1234"
TEST_HA_ID = "SIEMENS-HCS02DWH1-6BE58C26DCC1"
TEST_EVENT_TYPE = EventType.NOTIFY
TEST_OPTION = Option(
    key=OptionKey.BSH_COMMON_DURATION,
    value=300,
    display_value="5 min",
    unit="seconds",
)
TEST_OPTION_DATA = {
    "key": "BSH.Common.Option.Duration",
    "value": 300,
    "displayvalue": "5 min",
    "unit": "seconds",
}
TEST_OPTION_KWARGS = {
    "option_key": OptionKey.BSH_COMMON_DURATION,
    "value": 300,
    "display_value": "5 min",
    "unit": "seconds",
}

STREAM_EVENT_CASES = [
    (
        json.dumps(
            {
                "items": [
                    {
                        "handling": "none",
                        "key": EventKey.DISHCARE_DISHWASHER_OPTION_HALF_LOAD.value,
                        "level": "hint",
                        "timestamp": 1733611453,
                        "uri": "/a/random/relative/uri",
                        "value": True,
                    },
                    {
                        "handling": "none",
                        "key": EventKey.BSH_COMMON_OPTION_REMAINING_PROGRAM_TIME.value,
                        "level": "hint",
                        "timestamp": 1733611453,
                        "unit": "seconds",
                        "uri": "/a/random/relative/uri",
                        "value": 13800,
                    },
                ]
            }
        ),
        EventMessage(
            TEST_HA_ID,
            TEST_EVENT_TYPE,
            ArrayOfEvents(
                [
                    Event(
                        handling="none",
                        key=EventKey.DISHCARE_DISHWASHER_OPTION_HALF_LOAD,
                        raw_key=EventKey.DISHCARE_DISHWASHER_OPTION_HALF_LOAD.value,
                        level="hint",
                        timestamp=1733611453,
                        uri="/a/random/relative/uri",
                        value=True,
                    ),
                    Event(
                        handling="none",
                        key=EventKey.BSH_COMMON_OPTION_REMAINING_PROGRAM_TIME,
                        raw_key=EventKey.BSH_COMMON_OPTION_REMAINING_PROGRAM_TIME.value,
                        level="hint",
                        timestamp=1733611453,
                        unit="seconds",
                        uri="/a/random/relative/uri",
                        value=13800,
                    ),
                ]
            ),
        ),
    ),
    (
        json.dumps(
            {
                "items": [
                    {
                        "handling": "acknowledge",
                        "key": EventKey.BSH_COMMON_EVENT_PROGRAM_ABORTED.value,
                        "level": "hint",
                        "timestamp": 1733616930,
                        "value": "BSH.Common.EnumType.EventPresentState.Present",
                    }
                ],
            }
        ),
        EventMessage(
            TEST_HA_ID,
            TEST_EVENT_TYPE,
            ArrayOfEvents(
                [
                    Event(
                        handling="acknowledge",
                        key=EventKey.BSH_COMMON_EVENT_PROGRAM_ABORTED,
                        raw_key=EventKey.BSH_COMMON_EVENT_PROGRAM_ABORTED.value,
                        level="hint",
                        timestamp=1733616930,
                        value="BSH.Common.EnumType.EventPresentState.Present",
                    )
                ]
            ),
        ),
    ),
    (
        json.dumps(
            {
                "handling": "none",
                "key": "BSH.Common.Appliance.Disconnected",
                "level": "hint",
                "timestamp": 1733611817,
                "value": True,
            }
        ),
        EventMessage(
            TEST_HA_ID,
            TEST_EVENT_TYPE,
            ArrayOfEvents(
                [
                    Event(
                        handling="none",
                        key=EventKey.BSH_COMMON_APPLIANCE_DISCONNECTED,
                        raw_key=EventKey.BSH_COMMON_APPLIANCE_DISCONNECTED.value,
                        level="hint",
                        timestamp=1733611817,
                        value=True,
                    )
                ]
            ),
        ),
    ),
    (
        "",
        EventMessage(TEST_HA_ID, TEST_EVENT_TYPE, ArrayOfEvents([])),
    ),
]

INVALID_EVENT_DATA_CASES = [
    pytest.param("<html></html>", json.JSONDecodeError, id="not_json"),
    pytest.param("null", TypeError, id="null"),
    pytest.param("1", TypeError, id="number"),
    pytest.param("[]", ValueError, id="list"),
    pytest.param('"text"', ValueError, id="string"),
    pytest.param("{}", MissingField, id="missing_field"),
    pytest.param('{"items": null}', InvalidFieldValue, id="items_null"),
    pytest.param('{"items": "text"}', InvalidFieldValue, id="items_string"),
    pytest.param('{"items": [{}]}', InvalidFieldValue, id="items_invalid_item"),
    pytest.param(
        json.dumps(
            {
                "handling": "none",
                "key": EventKey.BSH_COMMON_APPLIANCE_DISCONNECTED.value,
                "level": "hint",
                "timestamp": "text",
                "value": True,
            }
        ),
        InvalidFieldValue,
        id="wrong_field_type",
    ),
]


class ClosableIteratorStream(IteratorStream):
    """Represent a response stream that records when it is closed."""

    closed = False

    async def aclose(self) -> None:
        """Close the stream."""
        self.closed = True


class AuthClient(AbstractAuth):
    """Use the abstract auth."""

    async def async_get_access_token(self) -> str:
        """Return a valid access token."""
        return TEST_ACCESS_TOKEN


async def test_abstract_auth_request(
    httpx_client: AsyncClient, httpx_mock: HTTPXMock
) -> None:
    """Test the abstract auth request."""
    url_query = "key1=value1&key2=value2"
    httpx_mock.add_response(
        url=f"https://example.com/api/test?{url_query}",
        json={"test": "test_result"},
    )

    params = {"key1": "value1", "key2": "value2"}
    client = AuthClient(httpx_client, "https://example.com")
    response = await client.request("GET", "/test", params=params)

    assert response.status_code == 200
    assert response.json() == {"test": "test_result"}
    request = httpx_mock.get_request()
    assert request
    assert request.headers["authorization"] == f"Bearer {TEST_ACCESS_TOKEN}"
    assert request.url.query.decode(encoding="utf-8") == "key1=value1&key2=value2"


@pytest.mark.parametrize(
    ("content", "content_type", "logged_body"),
    [
        (b'{"data": {}}', "application/vnd.bsh.sdk.v1+json", '{"data": {}}'),
        (b"\xff\xd8\xff\xe0", "image/jpeg", "<4 bytes of image/jpeg>"),
    ],
)
async def test_abstract_auth_request_debug_log(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    caplog: pytest.LogCaptureFixture,
    *,
    content: bytes,
    content_type: str,
    logged_body: str,
) -> None:
    """Test the debug log of the response body."""
    caplog.set_level(logging.DEBUG, logger="aiohomeconnect")
    httpx_mock.add_response(content=content, headers={"Content-Type": content_type})

    client = AuthClient(httpx_client, "https://example.com")
    await client.request("GET", "/test")

    assert f"Response: \n{logged_body}" in caplog.messages


async def test_abstract_auth_request_no_debug_log(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test that the response body is not decoded when debug logging is off."""
    caplog.set_level(logging.INFO, logger="aiohomeconnect")
    httpx_mock.add_response(json={"data": {}})

    client = AuthClient(httpx_client, "https://example.com")
    with patch.object(Response, "text", new_callable=PropertyMock) as mock_text:
        await client.request("GET", "/test")

    mock_text.assert_not_called()
    assert not caplog.messages


async def test_abstract_auth_sse(
    httpx_client: AsyncClient, httpx_mock: HTTPXMock
) -> None:
    """Test the abstract auth sse."""
    url_query = "key1=value1&key2=value2"

    httpx_mock.add_response(
        url=f"https://example.com/api/test?{url_query}",
        stream=IteratorStream(
            [
                b'data: {"test": "test_result"}\n\n',
                b'data: {"test": "test_result"}\n\n',
            ]
        ),
        headers={"Content-Type": "text/event-stream"},
    )

    params = {"key1": "value1", "key2": "value2"}
    client = AuthClient(httpx_client, "https://example.com")
    async with client.connect_sse("GET", "/test", params=params) as event_source:
        assert event_source.response.status_code == 200
        num_events = 0
        async for event in event_source:
            assert event.data == '{"test": "test_result"}'
            num_events += 1
        assert num_events == 2

    request = httpx_mock.get_request()
    assert request
    assert request.headers["authorization"] == f"Bearer {TEST_ACCESS_TOKEN}"
    assert request.url.query.decode(encoding="utf-8") == "key1=value1&key2=value2"


@pytest.mark.parametrize(
    ("status_code", "exception"),
    [
        (codes.UNAUTHORIZED, UnauthorizedError),
        (codes.FORBIDDEN, ForbiddenError),
        (codes.NOT_ACCEPTABLE, NotAcceptableError),
        (codes.REQUEST_TIMEOUT, RequestTimeoutError),
        (codes.UNSUPPORTED_MEDIA_TYPE, UnsupportedMediaTypeError),
        (codes.IM_A_TEAPOT, HomeConnectApiError),
        (codes.INTERNAL_SERVER_ERROR, InternalServerError),
    ],
)
async def test_generic_http_error(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    status_code: int,
    exception: type[HomeConnectApiError],
) -> None:
    """Test stream all events http error."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances",
        status_code=status_code,
        json={
            "error": {"key": "some_error_key", "description": "some_error_description"}
        },
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(exception) as exc_info:
        await client.get_home_appliances()

    assert exc_info.value.status_code == status_code


async def test_generic_http_error_no_content(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test stream all events http error with no content."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances",
        status_code=codes.IM_A_TEAPOT,
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(HomeConnectApiError) as exc_info:
        await client.get_home_appliances()

    assert exc_info.value.status_code == codes.IM_A_TEAPOT


@pytest.mark.parametrize(
    ("status_code", "exception"),
    [
        (codes.UNAUTHORIZED, UnauthorizedError),
        (codes.FORBIDDEN, ForbiddenError),
        (codes.INTERNAL_SERVER_ERROR, InternalServerError),
        (codes.BAD_GATEWAY, HomeConnectApiError),
    ],
)
@pytest.mark.parametrize(
    "body",
    [
        "<html><body>Bad Gateway</body></html>",
        '["not", "an", "object"]',
        '{"error": "not an object"}',
    ],
)
async def test_http_error_non_json_body(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    status_code: int,
    exception: type[HomeConnectApiError],
    body: str,
) -> None:
    """Test http error with a body that has no error object."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances",
        status_code=status_code,
        text=body,
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(exception) as exc_info:
        await client.get_home_appliances()
    assert exc_info.value.key == "unknown"
    assert exc_info.value.description == (
        f"Unknown HTTP error (Status code: {status_code}): {body}"
    )
    assert exc_info.value.status_code == status_code


async def test_http_error_body_status_code_ignored(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test that a status code in the error body does not replace the real one."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances",
        status_code=codes.SERVICE_UNAVAILABLE,
        json={"error": {"key": "some_error_key", "status_code": "invalid"}},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(HomeConnectApiError) as exc_info:
        await client.get_home_appliances()

    assert exc_info.value.key == "some_error_key"
    assert exc_info.value.status_code == codes.SERVICE_UNAVAILABLE


async def test_http_error_body_text_truncated(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test that a long error body is collapsed and truncated in the description."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances",
        status_code=codes.BAD_GATEWAY,
        text="<html>\n  <body>" + "x" * 500 + "</body>\n</html>",
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(HomeConnectApiError) as exc_info:
        await client.get_home_appliances()
    assert exc_info.value.description == (
        "Unknown HTTP error (Status code: 502): " + ("<html> <body>" + "x" * 500)[:200]
    )


async def test_rate_limit_error(
    httpx_client: AsyncClient, httpx_mock: HTTPXMock
) -> None:
    """Test the abstract auth request."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances",
        status_code=codes.TOO_MANY_REQUESTS,
        json={
            "error": {"key": "some_error_key", "description": "some_error_description"}
        },
        headers={"Retry-After": "1"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(TooManyRequestsError) as exc_info:
        await client.get_home_appliances()

    assert exc_info.value.key == "some_error_key"
    assert exc_info.value.description == "some_error_description"
    assert exc_info.value.retry_after == 1
    assert exc_info.value.status_code == codes.TOO_MANY_REQUESTS


async def test_request_error(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test stream events from a specific home appliance http error."""
    httpx_mock.add_exception(
        exception=RequestError("some error"),
        url="https://example.com/api/homeappliances",
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(HomeConnectRequestError):
        await client.get_home_appliances()


@pytest.mark.parametrize(
    ("event_data", "event_message"),
    STREAM_EVENT_CASES,
)
async def test_stream_all_events(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    event_data: str,
    event_message: EventMessage,
) -> None:
    """Test stream all events."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        stream=IteratorStream(
            [
                "\n".join(
                    [
                        f"id: {TEST_HA_ID}",
                        f"data: {event_data}",
                        f"event: {TEST_EVENT_TYPE}",
                        "\n",
                    ]
                ).encode()
            ]
        ),
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    assert [event async for event in client.stream_all_events()] == [
        None,  # Successfully connected yield signal from the generator
        event_message,
    ]


@pytest.mark.parametrize(("event_data", "cause"), INVALID_EVENT_DATA_CASES)
async def test_stream_all_events_invalid_event_data(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    event_data: str,
    cause: type[Exception],
) -> None:
    """Test stream all events with invalid event data."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        text=f"id: {TEST_HA_ID}\ndata: {event_data}\nevent: {TEST_EVENT_TYPE}\n\n",
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))
    event_stream = client.stream_all_events()

    assert await anext(event_stream) is None
    with pytest.raises(
        HomeConnectResponseError, match=r"^Invalid event data \(Event: NOTIFY\): "
    ) as exc_info:
        await anext(event_stream)

    assert isinstance(exc_info.value.__cause__, cause)


async def test_stream_all_events_invalid_event_data_text_truncated(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test that the error text of invalid event data is truncated."""
    event_data = json.dumps({"items": "a" * 1000})
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        text=f"id: {TEST_HA_ID}\ndata: {event_data}\nevent: {TEST_EVENT_TYPE}\n\n",
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))
    event_stream = client.stream_all_events()

    assert await anext(event_stream) is None
    with pytest.raises(HomeConnectResponseError) as exc_info:
        await anext(event_stream)

    error_text = str(exc_info.value.__cause__)
    assert len(error_text) > ERROR_TEXT_MAX_LENGTH
    assert str(exc_info.value) == (
        "Invalid event data (Event: NOTIFY): InvalidFieldValue: "
        f"{error_text[:ERROR_TEXT_MAX_LENGTH]}"
    )


@pytest.mark.parametrize(
    ("status_code", "exception"),
    [
        (codes.UNAUTHORIZED, UnauthorizedError),
        (codes.FORBIDDEN, ForbiddenError),
        (codes.NOT_ACCEPTABLE, NotAcceptableError),
        (codes.REQUEST_TIMEOUT, RequestTimeoutError),
        (codes.UNSUPPORTED_MEDIA_TYPE, UnsupportedMediaTypeError),
        (codes.IM_A_TEAPOT, HomeConnectApiError),
        (codes.TOO_MANY_REQUESTS, TooManyRequestsError),
        (codes.INTERNAL_SERVER_ERROR, InternalServerError),
    ],
)
async def test_stream_all_events_http_error(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    status_code: int,
    exception: type[HomeConnectApiError],
) -> None:
    """Test stream all events http error."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        status_code=status_code,
        json={
            "error": {"key": "some_error_key", "description": "some_error_description"}
        },
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(exception) as exc_info:
        await anext(client.stream_all_events())

    assert exc_info.value.status_code == status_code


@pytest.mark.parametrize(
    ("status_code", "exception"),
    [
        (codes.UNAUTHORIZED, UnauthorizedError),
        (codes.TOO_MANY_REQUESTS, TooManyRequestsError),
        (codes.INTERNAL_SERVER_ERROR, InternalServerError),
        (codes.BAD_GATEWAY, HomeConnectApiError),
        (codes.SERVICE_UNAVAILABLE, HomeConnectApiError),
    ],
)
async def test_stream_all_events_http_error_non_json_body(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    status_code: int,
    exception: type[HomeConnectApiError],
) -> None:
    """Test stream all events http error with a body that is not JSON."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        status_code=status_code,
        text="<html><body>Service Unavailable</body></html>",
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(exception) as exc_info:
        await anext(client.stream_all_events())
    assert exc_info.value.key == "unknown"
    assert exc_info.value.description == (
        f"Unknown HTTP error (Status code: {status_code}): "
        "<html><body>Service Unavailable</body></html>"
    )
    assert exc_info.value.status_code == status_code


@pytest.mark.parametrize(
    ("event_data", "event_message"),
    STREAM_EVENT_CASES,
)
async def test_stream_events(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    event_data: str,
    event_message: EventMessage,
) -> None:
    """Test stream events from a specific home appliance."""
    httpx_mock.add_response(
        url=f"https://example.com/api/homeappliances/{TEST_HA_ID}/events",
        stream=IteratorStream(
            [
                "\n".join(
                    [
                        f"id: {TEST_HA_ID}",
                        f"data: {event_data}",
                        f"event: {TEST_EVENT_TYPE}",
                        "\n",
                    ]
                ).encode()
            ]
        ),
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    assert [event async for event in client.stream_events(TEST_HA_ID)] == [
        None,  # Successfully connected yield signal from the generator
        event_message,
    ]


@pytest.mark.parametrize(("event_data", "cause"), INVALID_EVENT_DATA_CASES)
async def test_stream_events_invalid_event_data(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    event_data: str,
    cause: type[Exception],
) -> None:
    """Test stream events for one appliance with invalid event data."""
    httpx_mock.add_response(
        url=f"https://example.com/api/homeappliances/{TEST_HA_ID}/events",
        text=f"id: {TEST_HA_ID}\ndata: {event_data}\nevent: {TEST_EVENT_TYPE}\n\n",
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))
    event_stream = client.stream_events(TEST_HA_ID)

    assert await anext(event_stream) is None
    with pytest.raises(
        HomeConnectResponseError, match=r"^Invalid event data \(Event: NOTIFY\): "
    ) as exc_info:
        await anext(event_stream)

    assert isinstance(exc_info.value.__cause__, cause)


@pytest.mark.parametrize("event_type", [EventType.KEEP_ALIVE, "UNKNOWN"])
async def test_stream_all_events_ignore_event_type(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    event_type: str,
) -> None:
    """Test stream all events with ignored event types."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        stream=IteratorStream(
            [
                "\n".join(
                    [
                        f"id: {TEST_HA_ID}",
                        "data:",
                        f"event: {event_type}",
                        "\n",
                    ]
                ).encode(),
                "\n".join(
                    [
                        f"id: {TEST_HA_ID}",
                        "data:",
                        f"event: {TEST_EVENT_TYPE}",
                        "\n",
                    ]
                ).encode(),
            ]
        ),
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    assert [event async for event in client.stream_all_events()] == [
        None,
        EventMessage(
            TEST_HA_ID,
            TEST_EVENT_TYPE,
            ArrayOfEvents([]),
        ),
    ]


@pytest.mark.parametrize("event_type", [EventType.KEEP_ALIVE, "UNKNOWN"])
async def test_stream_events_ignore_event_type(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    event_type: str,
) -> None:
    """Test stream events from a home appliance with ignored event types."""
    httpx_mock.add_response(
        url=f"https://example.com/api/homeappliances/{TEST_HA_ID}/events",
        stream=IteratorStream(
            [
                "\n".join(
                    [
                        f"id: {TEST_HA_ID}",
                        "data:",
                        f"event: {event_type}",
                        "\n",
                    ]
                ).encode(),
                "\n".join(
                    [
                        f"id: {TEST_HA_ID}",
                        "data:",
                        f"event: {TEST_EVENT_TYPE}",
                        "\n",
                    ]
                ).encode(),
            ]
        ),
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    assert [event async for event in client.stream_events(TEST_HA_ID)] == [
        None,
        EventMessage(
            TEST_HA_ID,
            TEST_EVENT_TYPE,
            ArrayOfEvents([]),
        ),
    ]


async def test_stream_all_events_close(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test closing the stream of all events closes the connection."""
    stream = ClosableIteratorStream(
        [f"id: {TEST_HA_ID}\ndata:\nevent: {TEST_EVENT_TYPE}\n\n".encode()]
    )
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        stream=stream,
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    async with aclosing(client.stream_all_events()) as events:
        assert await anext(events) is None
        assert not stream.closed

    assert stream.closed


async def test_stream_events_close(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test closing the stream of events from an appliance closes the connection."""
    stream = ClosableIteratorStream(
        [f"id: {TEST_HA_ID}\ndata:\nevent: {TEST_EVENT_TYPE}\n\n".encode()]
    )
    httpx_mock.add_response(
        url=f"https://example.com/api/homeappliances/{TEST_HA_ID}/events",
        stream=stream,
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    async with aclosing(client.stream_events(TEST_HA_ID)) as events:
        assert await anext(events) is None
        assert not stream.closed

    assert stream.closed


@pytest.mark.parametrize(
    ("status_code", "exception"),
    [
        (401, UnauthorizedError),
        (403, ForbiddenError),
        (406, NotAcceptableError),
        (418, HomeConnectApiError),
        (429, TooManyRequestsError),
        (500, InternalServerError),
    ],
)
async def test_stream_events_http_error(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    status_code: int,
    exception: type[HomeConnectApiError],
) -> None:
    """Test stream events from a specific home appliance http error."""
    httpx_mock.add_response(
        url=f"https://example.com/api/homeappliances/{TEST_HA_ID}/events",
        status_code=status_code,
        json={
            "error": {"key": "some_error_key", "description": "some_error_description"}
        },
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(exception) as exc_info:
        await anext(client.stream_events(TEST_HA_ID))

    assert exc_info.value.status_code == status_code


@pytest.mark.parametrize(
    ("exception", "expected_exception"),
    [
        (ReadTimeout, EventStreamInterruptedError),
        (RequestError, HomeConnectRequestError),
    ],
)
async def test_stream_events_request_error(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    exception: type[Exception],
    expected_exception: type[Exception],
) -> None:
    """Test stream events from a specific home appliance http error."""
    httpx_mock.add_exception(
        exception=exception("some error"),
        url="https://example.com/api/homeappliances/events",
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(expected_exception):
        await anext(client.stream_all_events())


async def test_stream_events_too_large_event(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test that an event above the size limit of httpx2 raises a request error."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        stream=IteratorStream([b"data: " + b"x" * 1024 * 1024 + b"\n\n"]),
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    events = client.stream_all_events()
    assert await anext(events) is None

    with pytest.raises(HomeConnectRequestError, match="SSEError"):
        await anext(events)


@pytest.mark.parametrize(
    ("method_name", "kwargs", "expected_data"),
    [
        (
            "start_program",
            {
                "program_key": ProgramKey.DISHCARE_DISHWASHER_ECO_50,
                "options": [TEST_OPTION],
            },
            {
                "key": "Dishcare.Dishwasher.Program.Eco50",
                "options": [TEST_OPTION_DATA],
            },
        ),
        (
            "set_selected_program",
            {
                "program_key": ProgramKey.DISHCARE_DISHWASHER_ECO_50,
                "options": [TEST_OPTION],
            },
            {
                "key": "Dishcare.Dishwasher.Program.Eco50",
                "options": [TEST_OPTION_DATA],
            },
        ),
        (
            "set_active_program_options",
            {"array_of_options": ArrayOfOptions([TEST_OPTION])},
            {"options": [TEST_OPTION_DATA]},
        ),
        (
            "set_selected_program_options",
            {"array_of_options": ArrayOfOptions([TEST_OPTION])},
            {"options": [TEST_OPTION_DATA]},
        ),
        (
            "set_active_program_option",
            TEST_OPTION_KWARGS,
            TEST_OPTION_DATA,
        ),
        (
            "set_selected_program_option",
            TEST_OPTION_KWARGS,
            TEST_OPTION_DATA,
        ),
    ],
)
async def test_option_display_value_request_key(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    method_name: str,
    kwargs: dict[str, Any],
    expected_data: dict[str, Any],
) -> None:
    """Test that options in requests use the displayvalue key of the API."""
    httpx_mock.add_response(method="PUT", status_code=codes.NO_CONTENT)

    client = Client(AuthClient(httpx_client, "https://example.com"))
    await getattr(client, method_name)(TEST_HA_ID, **kwargs)

    request = httpx_mock.get_request()
    assert request
    assert json.loads(request.content) == {"data": expected_data}


RETRY_AFTER_CASES = [
    ({"Retry-After": "120"}, 120),
    ({"Retry-After": " 1.5 "}, 1.5),
    ({"Retry-After": "0"}, 0),
    ({"Retry-After": "Wed, 21 Oct 2015 07:28:00 GMT"}, None),
    ({"Retry-After": "soon"}, None),
    ({"Retry-After": "-5"}, None),
    ({"Retry-After": "nan"}, None),
    ({"Retry-After": "inf"}, None),
    ({"Retry-After": ""}, None),
    ({}, None),
]


@pytest.mark.parametrize(("headers", "expected"), RETRY_AFTER_CASES)
async def test_rate_limit_error_retry_after(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    headers: dict[str, str],
    expected: float | None,
) -> None:
    """Test the Retry-After header of a request rate limit error."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances",
        status_code=codes.TOO_MANY_REQUESTS,
        json={
            "error": {"key": "some_error_key", "description": "some_error_description"}
        },
        headers=headers,
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(TooManyRequestsError) as exc_info:
        await client.get_home_appliances()

    assert exc_info.value.retry_after == expected


@pytest.mark.parametrize(("headers", "expected"), RETRY_AFTER_CASES)
async def test_stream_all_events_rate_limit_retry_after(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    headers: dict[str, str],
    expected: float | None,
) -> None:
    """Test the Retry-After header of an event stream rate limit error."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        status_code=codes.TOO_MANY_REQUESTS,
        json={
            "error": {"key": "some_error_key", "description": "some_error_description"}
        },
        headers=headers,
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))

    with pytest.raises(TooManyRequestsError) as exc_info:
        await anext(client.stream_all_events())

    assert exc_info.value.key == "some_error_key"
    assert exc_info.value.retry_after == expected


STREAM_LANGUAGE_CASES = [(Language.DE, "de-DE"), (None, None)]


@pytest.mark.parametrize(("accept_language", "expected_header"), STREAM_LANGUAGE_CASES)
async def test_stream_all_events_accept_language(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    accept_language: Language | None,
    expected_header: str | None,
) -> None:
    """Test the Accept-Language header of the event stream of all appliances."""
    httpx_mock.add_response(
        url="https://example.com/api/homeappliances/events",
        stream=IteratorStream([]),
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))
    stream = client.stream_all_events(accept_language=accept_language)

    assert [event async for event in stream] == [None]
    request = httpx_mock.get_request()
    assert request
    assert request.headers.get("accept-language") == expected_header


@pytest.mark.parametrize(("accept_language", "expected_header"), STREAM_LANGUAGE_CASES)
async def test_stream_events_accept_language(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    accept_language: Language | None,
    expected_header: str | None,
) -> None:
    """Test the Accept-Language header of the event stream of one appliance."""
    httpx_mock.add_response(
        url=f"https://example.com/api/homeappliances/{TEST_HA_ID}/events",
        stream=IteratorStream([]),
        headers={"Content-Type": "text/event-stream"},
    )

    client = Client(AuthClient(httpx_client, "https://example.com"))
    stream = client.stream_events(TEST_HA_ID, accept_language=accept_language)

    assert [event async for event in stream] == [None]
    request = httpx_mock.get_request()
    assert request
    assert request.headers.get("accept-language") == expected_header
