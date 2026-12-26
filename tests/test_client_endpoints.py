"""Test the endpoint methods of the client."""

from __future__ import annotations

from dataclasses import dataclass, field
import inspect
import json
from typing import Any

from httpx import AsyncClient, codes
import pytest
from pytest_httpx import HTTPXMock

from aiohomeconnect.client import Client
from aiohomeconnect.model import (
    ArrayOfAvailablePrograms,
    ArrayOfCommands,
    ArrayOfHomeAppliances,
    ArrayOfImages,
    ArrayOfOptions,
    ArrayOfPrograms,
    ArrayOfSettings,
    ArrayOfStatus,
    CommandKey,
    GetSetting,
    HomeAppliance,
    Language,
    Option,
    OptionKey,
    Program,
    ProgramDefinition,
    ProgramKey,
    PutCommand,
    PutCommands,
    PutSetting,
    PutSettings,
    SettingKey,
    Status,
    StatusKey,
)
from aiohomeconnect.model.appliance import ApplianceType
from aiohomeconnect.model.command import Command
from aiohomeconnect.model.error import (
    ActiveProgramNotSetError,
    Conflict,
    ConflictError,
    HomeConnectApiError,
    HomeConnectError,
    HomeConnectResponseError,
    NoProgramActiveError,
    NoProgramSelectedError,
    NotFoundError,
    ProgramNotAvailableError,
    SelectedProgramNotSetError,
    WrongOperationStateError,
)
from aiohomeconnect.model.image import Image
from aiohomeconnect.model.program import (
    EnumerateAvailableProgram,
    EnumerateAvailableProgramConstraints,
    EnumerateProgram,
    EnumerateProgramConstraints,
    Execution,
    ProgramDefinitionConstraints,
    ProgramDefinitionOption,
)
from aiohomeconnect.model.setting import SettingConstraints

from .test_client import TEST_HA_ID, AuthClient

HOST = "https://example.com"
APPLIANCE_URL = f"{HOST}/api/homeappliances/{TEST_HA_ID}"
CONTENT_TYPE = "application/vnd.bsh.sdk.v1+json"
ERROR_BODY = {"error": {"key": "some_error_key", "description": "some_description"}}

PROGRAM_KEY = ProgramKey.DISHCARE_DISHWASHER_ECO_50
OPTION_KEY = OptionKey.BSH_COMMON_DURATION
SETTING_KEY = SettingKey.BSH_COMMON_POWER_STATE
STATUS_KEY = StatusKey.BSH_COMMON_DOOR_STATE
COMMAND_KEY = CommandKey.BSH_COMMON_PAUSE_PROGRAM
POWER_ON = "BSH.Common.EnumType.PowerState.On"
DOOR_CLOSED = "BSH.Common.EnumType.DoorState.Closed"

APPLIANCE_DATA = {
    "haId": TEST_HA_ID,
    "name": "Dishwasher",
    "type": "Dishwasher",
    "brand": "Siemens",
    "vib": "HCS02DWH1",
    "enumber": "HCS02DWH1/03",
    "connected": True,
}
APPLIANCE = HomeAppliance(
    ha_id=TEST_HA_ID,
    name="Dishwasher",
    type=ApplianceType.DISHWASHER,
    brand="Siemens",
    vib="HCS02DWH1",
    e_number="HCS02DWH1/03",
    connected=True,
)
OPTION_DATA = {"key": OPTION_KEY.value, "value": 3600, "unit": "seconds"}
OPTION = Option(key=OPTION_KEY, value=3600, unit="seconds", raw_key=OPTION_KEY.value)
PROGRAM_DATA = {"key": PROGRAM_KEY.value, "name": "Eco", "options": [OPTION_DATA]}
PROGRAM = Program(
    key=PROGRAM_KEY, name="Eco", options=[OPTION], raw_key=PROGRAM_KEY.value
)
SETTING_DATA = {
    "key": SETTING_KEY.value,
    "value": POWER_ON,
    "type": "BSH.Common.EnumType.PowerState",
    "constraints": {"allowedvalues": [POWER_ON], "access": "readWrite"},
}
SETTING = GetSetting(
    key=SETTING_KEY,
    raw_key=SETTING_KEY.value,
    value=POWER_ON,
    type="BSH.Common.EnumType.PowerState",
    constraints=SettingConstraints(allowed_values=[POWER_ON], access="readWrite"),
)
STATUS_DATA = {"key": STATUS_KEY.value, "value": DOOR_CLOSED, "name": "Door"}
STATUS = Status(
    key=STATUS_KEY, raw_key=STATUS_KEY.value, value=DOOR_CLOSED, name="Door"
)


def json_response(data: dict[str, Any]) -> dict[str, Any]:
    """Return the mock response arguments for a JSON body with data."""
    return {"json": {"data": data}}


@dataclass(frozen=True, kw_only=True)
class EndpointCase:
    """Describe one endpoint method of the client.

    response holds the arguments of the mock response for a success.
    accept_language is the expected Accept-Language header of a call
    with the default language, or None if the method sends no header.
    errors maps the status codes that the method handles itself
    to the error class that the method raises.
    """

    method: str
    args: tuple[str, ...] = (TEST_HA_ID,)
    kwargs: dict[str, Any] = field(default_factory=dict)
    http_method: str
    url: str
    request_body: dict[str, Any] | None = None
    accept_language: str | None = Language.EN
    response: dict[str, Any] = field(
        default_factory=lambda: {"status_code": codes.NO_CONTENT}
    )
    expected: Any = None
    errors: dict[int, type[HomeConnectApiError]] = field(default_factory=dict)


ENDPOINT_CASES = [
    EndpointCase(
        method="get_home_appliances",
        args=(),
        http_method="GET",
        url=f"{HOST}/api/homeappliances",
        accept_language=None,
        response=json_response({"homeappliances": [APPLIANCE_DATA]}),
        expected=ArrayOfHomeAppliances(homeappliances=[APPLIANCE]),
    ),
    EndpointCase(
        method="get_specific_appliance",
        http_method="GET",
        url=APPLIANCE_URL,
        accept_language=None,
        response=json_response(APPLIANCE_DATA),
        expected=APPLIANCE,
    ),
    EndpointCase(
        method="get_all_programs",
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs",
        response=json_response(
            {
                "programs": [
                    {
                        "key": PROGRAM_KEY.value,
                        "constraints": {
                            "available": True,
                            "execution": "selectandstart",
                        },
                    }
                ],
                "active": {"key": PROGRAM_KEY.value},
            }
        ),
        expected=ArrayOfPrograms(
            programs=[
                EnumerateProgram(
                    key=PROGRAM_KEY,
                    raw_key=PROGRAM_KEY.value,
                    constraints=EnumerateProgramConstraints(
                        available=True, execution=Execution.SELECT_AND_START
                    ),
                )
            ],
            active=Program(key=PROGRAM_KEY, raw_key=PROGRAM_KEY.value),
        ),
        errors={codes.CONFLICT: Conflict},
    ),
    EndpointCase(
        method="get_available_programs",
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/available",
        response=json_response(
            {
                "programs": [
                    {
                        "key": PROGRAM_KEY.value,
                        "name": "Eco",
                        "constraints": {"execution": "selectonly"},
                    }
                ]
            }
        ),
        expected=ArrayOfAvailablePrograms(
            programs=[
                EnumerateAvailableProgram(
                    key=PROGRAM_KEY,
                    raw_key=PROGRAM_KEY.value,
                    name="Eco",
                    constraints=EnumerateAvailableProgramConstraints(
                        execution=Execution.SELECT_ONLY
                    ),
                )
            ]
        ),
        errors={codes.CONFLICT: WrongOperationStateError},
    ),
    EndpointCase(
        method="get_available_program",
        kwargs={"program_key": PROGRAM_KEY},
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/available/{PROGRAM_KEY}",
        response=json_response(
            {
                "key": PROGRAM_KEY.value,
                "options": [
                    {
                        "key": OPTION_KEY.value,
                        "type": "Int",
                        "unit": "seconds",
                        "constraints": {"min": 60, "max": 86340, "stepsize": 60},
                    }
                ],
            }
        ),
        expected=ProgramDefinition(
            key=PROGRAM_KEY,
            options=[
                ProgramDefinitionOption(
                    key=OPTION_KEY,
                    type="Int",
                    unit="seconds",
                    constraints=ProgramDefinitionConstraints(
                        min=60, max=86340, step_size=60
                    ),
                    raw_key=OPTION_KEY.value,
                )
            ],
            raw_key=PROGRAM_KEY.value,
        ),
        errors={codes.CONFLICT: ProgramNotAvailableError},
    ),
    EndpointCase(
        method="get_active_program",
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/active",
        response=json_response(PROGRAM_DATA),
        expected=PROGRAM,
        errors={codes.NOT_FOUND: NoProgramActiveError, codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="start_program",
        kwargs={"program_key": PROGRAM_KEY, "options": [OPTION]},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/active",
        request_body={"data": {"key": PROGRAM_KEY.value, "options": [OPTION_DATA]}},
        errors={codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="stop_program",
        http_method="DELETE",
        url=f"{APPLIANCE_URL}/programs/active",
        errors={codes.CONFLICT: WrongOperationStateError},
    ),
    EndpointCase(
        method="get_active_program_options",
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/active/options",
        response=json_response({"options": [OPTION_DATA]}),
        expected=ArrayOfOptions(options=[OPTION]),
        errors={codes.NOT_FOUND: NoProgramActiveError},
    ),
    EndpointCase(
        method="set_active_program_options",
        kwargs={"array_of_options": ArrayOfOptions(options=[OPTION])},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/active/options",
        request_body={"data": {"options": [OPTION_DATA]}},
        errors={codes.CONFLICT: ActiveProgramNotSetError},
    ),
    EndpointCase(
        method="get_active_program_option",
        kwargs={"option_key": OPTION_KEY},
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/active/options/{OPTION_KEY}",
        response=json_response(OPTION_DATA),
        expected=OPTION,
        errors={codes.NOT_FOUND: NoProgramActiveError},
    ),
    EndpointCase(
        method="set_active_program_option",
        kwargs={"option_key": OPTION_KEY, "value": 3600, "unit": "seconds"},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/active/options/{OPTION_KEY}",
        request_body={"data": OPTION_DATA},
        errors={codes.CONFLICT: ActiveProgramNotSetError},
    ),
    EndpointCase(
        method="get_selected_program",
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/selected",
        response=json_response(PROGRAM_DATA),
        expected=PROGRAM,
        errors={codes.NOT_FOUND: NoProgramSelectedError},
    ),
    EndpointCase(
        method="set_selected_program",
        kwargs={"program_key": PROGRAM_KEY, "name": "Eco"},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/selected",
        request_body={"data": {"key": PROGRAM_KEY.value, "name": "Eco"}},
        errors={codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="get_selected_program_options",
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/selected/options",
        response=json_response({"options": [OPTION_DATA]}),
        expected=ArrayOfOptions(options=[OPTION]),
        errors={codes.NOT_FOUND: NoProgramSelectedError},
    ),
    EndpointCase(
        method="set_selected_program_options",
        kwargs={"array_of_options": ArrayOfOptions(options=[OPTION])},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/selected/options",
        request_body={"data": {"options": [OPTION_DATA]}},
        errors={codes.CONFLICT: SelectedProgramNotSetError},
    ),
    EndpointCase(
        method="get_selected_program_option",
        kwargs={"option_key": OPTION_KEY},
        http_method="GET",
        url=f"{APPLIANCE_URL}/programs/selected/options/{OPTION_KEY}",
        response=json_response(OPTION_DATA),
        expected=OPTION,
        errors={codes.NOT_FOUND: NoProgramSelectedError},
    ),
    EndpointCase(
        method="set_selected_program_option",
        kwargs={"option_key": OPTION_KEY, "value": 3600, "unit": "seconds"},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/selected/options/{OPTION_KEY}",
        request_body={"data": OPTION_DATA},
        errors={codes.CONFLICT: SelectedProgramNotSetError},
    ),
    EndpointCase(
        method="get_images",
        http_method="GET",
        url=f"{APPLIANCE_URL}/images",
        response=json_response(
            {
                "images": [
                    {
                        "key": "Dishcare.Dishwasher.Image.Inside",
                        "imagekey": "abc123",
                        "timestamp": 1733611453,
                        "quality": "high",
                    }
                ]
            }
        ),
        expected=ArrayOfImages(
            images=[
                Image(
                    key="Dishcare.Dishwasher.Image.Inside",
                    image_key="abc123",
                    timestamp=1733611453,
                    quality="high",
                )
            ]
        ),
    ),
    EndpointCase(
        method="get_image",
        kwargs={"image_key": "abc123"},
        http_method="GET",
        url=f"{APPLIANCE_URL}/images/abc123",
        accept_language=None,
        response={
            "content": b"\xff\xd8\xff\xe0image",
            "headers": {"Content-Type": "image/jpeg"},
        },
        expected=b"\xff\xd8\xff\xe0image",
        errors={codes.NOT_FOUND: NotFoundError},
    ),
    EndpointCase(
        method="get_settings",
        http_method="GET",
        url=f"{APPLIANCE_URL}/settings",
        response=json_response({"settings": [SETTING_DATA]}),
        expected=ArrayOfSettings(settings=[SETTING]),
    ),
    EndpointCase(
        method="set_settings",
        kwargs={
            "put_settings": PutSettings(
                data=[
                    PutSetting(key=SettingKey.BSH_COMMON_CHILD_LOCK, value=True),
                    PutSetting(key=SETTING_KEY, value=POWER_ON),
                ]
            )
        },
        http_method="PUT",
        url=f"{APPLIANCE_URL}/settings",
        request_body={
            "data": [
                {"key": SettingKey.BSH_COMMON_CHILD_LOCK.value, "value": True},
                {"key": SETTING_KEY.value, "value": POWER_ON},
            ]
        },
        errors={codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="get_setting",
        kwargs={"setting_key": SETTING_KEY},
        http_method="GET",
        url=f"{APPLIANCE_URL}/settings/{SETTING_KEY}",
        response=json_response(SETTING_DATA),
        expected=SETTING,
        errors={codes.NOT_FOUND: NotFoundError, codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="set_setting",
        kwargs={"setting_key": SETTING_KEY, "value": POWER_ON},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/settings/{SETTING_KEY}",
        request_body={"data": {"key": SETTING_KEY.value, "value": POWER_ON}},
        errors={codes.NOT_FOUND: NotFoundError, codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="get_status",
        http_method="GET",
        url=f"{APPLIANCE_URL}/status",
        response=json_response({"status": [STATUS_DATA]}),
        expected=ArrayOfStatus(status=[STATUS]),
        errors={codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="get_status_value",
        kwargs={"status_key": STATUS_KEY},
        http_method="GET",
        url=f"{APPLIANCE_URL}/status/{STATUS_KEY}",
        response=json_response(STATUS_DATA),
        expected=STATUS,
        errors={codes.NOT_FOUND: NotFoundError, codes.CONFLICT: ConflictError},
    ),
    EndpointCase(
        method="get_available_commands",
        http_method="GET",
        url=f"{APPLIANCE_URL}/commands",
        response=json_response(
            {"commands": [{"key": COMMAND_KEY.value, "name": "Pause"}]}
        ),
        expected=ArrayOfCommands(commands=[Command(key=COMMAND_KEY, name="Pause")]),
    ),
    EndpointCase(
        method="put_commands",
        kwargs={
            "put_commands": PutCommands(
                data=[
                    PutCommand(key=COMMAND_KEY, value=True),
                    PutCommand(key=CommandKey.BSH_COMMON_OPEN_DOOR, value=True),
                ]
            )
        },
        http_method="PUT",
        url=f"{APPLIANCE_URL}/commands",
        request_body={
            "data": [
                {"key": COMMAND_KEY.value, "value": True},
                {"key": CommandKey.BSH_COMMON_OPEN_DOOR.value, "value": True},
            ]
        },
    ),
    EndpointCase(
        method="put_command",
        kwargs={"command_key": COMMAND_KEY, "value": True},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/commands/{COMMAND_KEY}",
        request_body={"data": {"key": COMMAND_KEY.value, "value": True}},
    ),
]

ENDPOINT_CASE_IDS = [case.method for case in ENDPOINT_CASES]

FULL_OPTION_BODY = {
    "key": OPTION_KEY.value,
    "value": 3600,
    "name": "Duration",
    "displayvalue": "1 h",
    "unit": "seconds",
}
FULL_OPTION_KWARGS = {
    "option_key": OPTION_KEY,
    "value": 3600,
    "name": "Duration",
    "display_value": "1 h",
    "unit": "seconds",
}

# Calls with all optional arguments. Only the request test uses these cases.
FULL_ARGUMENT_CASES = [
    EndpointCase(
        method="start_program",
        kwargs={"program_key": PROGRAM_KEY, "name": "Eco", "options": [OPTION]},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/active",
        request_body={
            "data": {"key": PROGRAM_KEY.value, "name": "Eco", "options": [OPTION_DATA]}
        },
    ),
    EndpointCase(
        method="set_selected_program",
        kwargs={"program_key": PROGRAM_KEY, "name": "Eco", "options": [OPTION]},
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/selected",
        request_body={
            "data": {"key": PROGRAM_KEY.value, "name": "Eco", "options": [OPTION_DATA]}
        },
    ),
    EndpointCase(
        method="set_active_program_option",
        kwargs=FULL_OPTION_KWARGS,
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/active/options/{OPTION_KEY}",
        request_body={"data": FULL_OPTION_BODY},
    ),
    EndpointCase(
        method="set_selected_program_option",
        kwargs=FULL_OPTION_KWARGS,
        http_method="PUT",
        url=f"{APPLIANCE_URL}/programs/selected/options/{OPTION_KEY}",
        request_body={"data": FULL_OPTION_BODY},
    ),
]


ALL_REQUEST_CASES = ENDPOINT_CASES + FULL_ARGUMENT_CASES
ALL_REQUEST_CASE_IDS = ENDPOINT_CASE_IDS + [
    f"{case.method}-all_arguments" for case in FULL_ARGUMENT_CASES
]
ALL_REQUEST_PARAMS = [
    pytest.param(case, id=case_id)
    for case, case_id in zip(ALL_REQUEST_CASES, ALL_REQUEST_CASE_IDS, strict=True)
]
BODY_PARAMS = [
    pytest.param(case, id=case_id)
    for case, case_id in zip(ALL_REQUEST_CASES, ALL_REQUEST_CASE_IDS, strict=True)
    if case.request_body is not None
]
NO_BODY_PARAMS = [
    pytest.param(case, id=case_id)
    for case, case_id in zip(ALL_REQUEST_CASES, ALL_REQUEST_CASE_IDS, strict=True)
    if case.request_body is None
]
ACCEPT_LANGUAGE_CASES = [
    case for case in ENDPOINT_CASES if case.accept_language is not None
]
MODEL_CASES = [case for case in ENDPOINT_CASES if "json" in case.response]
INVALID_BODY_PARAMS = [
    pytest.param({"html": "<html>Bad gateway</html>"}, id="html"),
    pytest.param({"content": b""}, id="empty"),
    pytest.param({"content": b"\xff\xfe"}, id="not_utf8"),
    pytest.param({"content": b"null"}, id="json_null"),
    pytest.param({"json": []}, id="json_list"),
    pytest.param({"json": {}}, id="no_data"),
    pytest.param({"json": {"data": None}}, id="data_null"),
    pytest.param({"json": {"data": []}}, id="data_list"),
]
SPECIFIC_ERROR_CASES = [
    (case, status_code, exception)
    for case in ENDPOINT_CASES
    for status_code, exception in case.errors.items()
]
GENERIC_ERROR_CASES = [
    (case, status_code)
    for case in ENDPOINT_CASES
    for status_code in sorted(
        {codes.NOT_FOUND, codes.CONFLICT, codes.IM_A_TEAPOT} - case.errors.keys()
    )
]


def _case_ids(cases: list[EndpointCase]) -> list[str]:
    """Return the test ids of the cases."""
    return [case.method for case in cases]


async def _call(httpx_client: AsyncClient, case: EndpointCase, **kwargs: Any) -> Any:
    """Call the endpoint method of the case."""
    client = Client(AuthClient(httpx_client, HOST))
    method = getattr(client, case.method)
    return await method(*case.args, **case.kwargs, **kwargs)


def test_all_endpoint_methods_have_a_case() -> None:
    """Test that each endpoint method of the client has a case.

    The endpoint methods are the coroutine functions of the client,
    except the private request helpers.
    The stream methods are async generator functions.
    """
    coroutine_methods = {
        name for name, _ in inspect.getmembers(Client, inspect.iscoroutinefunction)
    }
    assert coroutine_methods - {"_get", "_request"} == set(ENDPOINT_CASE_IDS)


@pytest.mark.parametrize("case", ALL_REQUEST_PARAMS)
async def test_endpoint_request(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    case: EndpointCase,
) -> None:
    """Test the request headers and the parsed response of an endpoint method."""
    httpx_mock.add_response(method=case.http_method, url=case.url, **case.response)

    result = await _call(httpx_client, case)

    assert result == case.expected
    request = httpx_mock.get_request()
    assert request
    assert request.headers["authorization"] == "Bearer 1234"
    assert request.headers["accept"] == CONTENT_TYPE
    assert request.headers.get("accept-language") == case.accept_language


@pytest.mark.parametrize("response", INVALID_BODY_PARAMS)
@pytest.mark.parametrize("case", MODEL_CASES, ids=_case_ids(MODEL_CASES))
async def test_endpoint_invalid_response_body(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    case: EndpointCase,
    response: dict[str, Any],
) -> None:
    """Test that a success response with an invalid body gives a library error."""
    httpx_mock.add_response(method=case.http_method, url=case.url, **response)

    with pytest.raises(
        HomeConnectResponseError,
        match=r"^Invalid response body \(Status code: 200\): \w+: ",
    ) as exc_info:
        await _call(httpx_client, case)

    assert isinstance(exc_info.value, HomeConnectError)
    assert exc_info.value.__cause__ is not None


@pytest.mark.parametrize(
    "data",
    [
        pytest.param({}, id="missing_field"),
        pytest.param({"status": "invalid"}, id="wrong_field_type"),
        pytest.param({"status": [{"key": STATUS_KEY.value}]}, id="invalid_item"),
    ],
)
async def test_invalid_response_model_data(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    data: dict[str, Any],
) -> None:
    """Test that response data that does not fit the model gives a library error."""
    httpx_mock.add_response(url=f"{APPLIANCE_URL}/status", json={"data": data})
    client = Client(AuthClient(httpx_client, HOST))

    with pytest.raises(HomeConnectResponseError, match='Field "status"'):
        await client.get_status(TEST_HA_ID)


async def test_invalid_response_error_text_truncated(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
) -> None:
    """Test that a long parse error is truncated in the library error."""
    httpx_mock.add_response(
        url=f"{APPLIANCE_URL}/status", json={"data": {"status": "x" * 500}}
    )
    client = Client(AuthClient(httpx_client, HOST))

    with pytest.raises(HomeConnectResponseError) as exc_info:
        await client.get_status(TEST_HA_ID)

    cause = str(exc_info.value.__cause__)
    assert len(cause) > 500
    assert str(exc_info.value) == (
        "Invalid response body (Status code: 200): InvalidFieldValue: " + cause[:200]
    )


@pytest.mark.parametrize("case", BODY_PARAMS)
async def test_endpoint_request_body(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    case: EndpointCase,
) -> None:
    """Test the body of an endpoint method that sends one."""
    httpx_mock.add_response(method=case.http_method, url=case.url, **case.response)

    await _call(httpx_client, case)

    request = httpx_mock.get_request()
    assert request
    assert json.loads(request.content) == case.request_body
    assert request.headers["content-type"] == CONTENT_TYPE


@pytest.mark.parametrize("case", NO_BODY_PARAMS)
async def test_endpoint_request_no_body(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    case: EndpointCase,
) -> None:
    """Test that an endpoint method that sends no body sends no body."""
    httpx_mock.add_response(method=case.http_method, url=case.url, **case.response)

    await _call(httpx_client, case)

    request = httpx_mock.get_request()
    assert request
    assert request.content == b""
    assert "content-type" not in request.headers


@pytest.mark.parametrize(
    ("accept_language", "expected_header"),
    [(Language.DE, "de-DE"), (Language.EN_GB, "en-GB"), (None, None)],
)
@pytest.mark.parametrize(
    "case", ACCEPT_LANGUAGE_CASES, ids=_case_ids(ACCEPT_LANGUAGE_CASES)
)
async def test_endpoint_accept_language(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    case: EndpointCase,
    accept_language: Language | None,
    expected_header: str | None,
) -> None:
    """Test the Accept-Language header of an endpoint method."""
    httpx_mock.add_response(method=case.http_method, url=case.url, **case.response)

    await _call(httpx_client, case, accept_language=accept_language)

    request = httpx_mock.get_request()
    assert request
    assert request.headers.get("accept-language") == expected_header


@pytest.mark.parametrize(
    ("case", "status_code", "exception"),
    SPECIFIC_ERROR_CASES,
    ids=[
        f"{case.method}-{status_code}" for case, status_code, _ in SPECIFIC_ERROR_CASES
    ],
)
async def test_endpoint_specific_error(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    case: EndpointCase,
    status_code: int,
    exception: type[HomeConnectApiError],
) -> None:
    """Test the errors that an endpoint method maps itself."""
    httpx_mock.add_response(
        method=case.http_method,
        url=case.url,
        status_code=status_code,
        json=ERROR_BODY,
    )

    with pytest.raises(exception) as exc_info:
        await _call(httpx_client, case)

    assert type(exc_info.value) is exception
    assert exc_info.value.key == "some_error_key"
    assert exc_info.value.description == "some_description"
    assert exc_info.value.status_code == status_code


@pytest.mark.parametrize(
    ("case", "status_code"),
    GENERIC_ERROR_CASES,
    ids=[f"{case.method}-{status_code}" for case, status_code in GENERIC_ERROR_CASES],
)
async def test_endpoint_generic_error(
    httpx_client: AsyncClient,
    httpx_mock: HTTPXMock,
    case: EndpointCase,
    status_code: int,
) -> None:
    """Test that an error status the method does not map gives a generic error."""
    httpx_mock.add_response(
        method=case.http_method,
        url=case.url,
        status_code=status_code,
        json=ERROR_BODY,
    )

    with pytest.raises(HomeConnectApiError) as exc_info:
        await _call(httpx_client, case)

    assert type(exc_info.value) is HomeConnectApiError
    assert exc_info.value.key == "some_error_key"
    assert exc_info.value.description == "some_description"
    assert exc_info.value.status_code == status_code
