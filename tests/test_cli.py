"""Tests for the CLI."""

import json
from pathlib import Path
import time

from httpx import ConnectError, ReadTimeout, codes
import pytest
from pytest_httpx import HTTPXMock
from typer.testing import CliRunner

from aiohomeconnect.cli import cli
from aiohomeconnect.cli.client import TOKEN_FILE

CREDENTIALS = ["client-id", "client-secret"]
TEST_HA_ID = "SIEMENS-HCS02DWH1-6BE58C26DCC1"
GET_APPLIANCES = ["get-appliances", *CREDENTIALS]
GET_OPERATION_STATE = ["get-operation-state", *CREDENTIALS, TEST_HA_ID]
SET_SELECTED_PROGRAM_OPTION = [
    "set-selected-program-option",
    *CREDENTIALS,
    TEST_HA_ID,
    "BSH.Common.Option.Duration",
    "--float-value",
    "300",
]
SUBSCRIBE_ALL_APPLIANCES_EVENTS = ["subscribe-all-appliances-events", *CREDENTIALS]
SUBSCRIBE_APPLIANCE_EVENTS = ["subscribe-appliance-events", *CREDENTIALS, TEST_HA_ID]
GET_COMMANDS = [GET_APPLIANCES, GET_OPERATION_STATE]
STREAM_COMMANDS = [SUBSCRIBE_ALL_APPLIANCES_EVENTS, SUBSCRIBE_APPLIANCE_EVENTS]
API_COMMANDS = [*GET_COMMANDS, SET_SELECTED_PROGRAM_OPTION, *STREAM_COMMANDS]

runner = CliRunner()


@pytest.fixture
def token_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Provide a file with a valid token in the working directory."""
    monkeypatch.chdir(tmp_path)
    token = {
        "access_token": "1234",
        "refresh_token": "5678",
        "expires_at": time.time() + 3600,
    }
    (tmp_path / TOKEN_FILE).write_text(json.dumps(token), encoding="utf-8")


def test_help() -> None:
    """The help message includes the CLI name."""
    result = runner.invoke(cli, ["authorize", "--help"])
    assert result.exit_code == 0
    assert "Authorize the client" in result.stdout


@pytest.mark.usefixtures("token_file")
@pytest.mark.parametrize("args", API_COMMANDS)
def test_api_error(httpx_mock: HTTPXMock, args: list[str]) -> None:
    """An error response from the API is printed."""
    httpx_mock.add_response(
        status_code=codes.FORBIDDEN,
        json={"error": {"key": "insufficient_scope", "description": "No scope"}},
    )

    result = runner.invoke(cli, args)

    assert result.exception is None
    assert result.exit_code == 0
    assert "ForbiddenError: " in result.stderr


@pytest.mark.usefixtures("token_file")
@pytest.mark.parametrize("args", API_COMMANDS)
def test_request_error(httpx_mock: HTTPXMock, args: list[str]) -> None:
    """A failed request is printed."""
    httpx_mock.add_exception(ConnectError("Connection failed"))

    result = runner.invoke(cli, args)

    assert result.exception is None
    assert result.exit_code == 0
    assert "HomeConnectRequestError: " in result.stderr


@pytest.mark.usefixtures("token_file")
@pytest.mark.parametrize("args", GET_COMMANDS)
def test_invalid_response_body(httpx_mock: HTTPXMock, args: list[str]) -> None:
    """A success response with an invalid body is printed as an error."""
    httpx_mock.add_response(text="<html></html>")

    result = runner.invoke(cli, args)

    assert result.exception is None
    assert result.exit_code == 0
    assert "HomeConnectResponseError: " in result.stderr


@pytest.mark.usefixtures("token_file")
@pytest.mark.parametrize("args", STREAM_COMMANDS)
def test_invalid_event_data(httpx_mock: HTTPXMock, args: list[str]) -> None:
    """An event with invalid data is printed as an error and ends the command."""
    httpx_mock.add_response(
        text="event: NOTIFY\ndata: invalid\n\n",
        headers={"Content-Type": "text/event-stream"},
    )

    result = runner.invoke(cli, args)

    assert result.exception is None
    assert result.exit_code == 0
    assert "HomeConnectResponseError: " in result.stderr


@pytest.mark.usefixtures("token_file")
@pytest.mark.parametrize("args", STREAM_COMMANDS)
def test_event_stream_interrupted(httpx_mock: HTTPXMock, args: list[str]) -> None:
    """An interrupted event stream is printed as a warning and started again."""
    httpx_mock.add_exception(ReadTimeout("Read timed out"))
    httpx_mock.add_response(status_code=codes.FORBIDDEN)

    result = runner.invoke(cli, args)

    assert result.exception is None
    assert result.exit_code == 0
    assert "EventStreamInterruptedError: " in result.stdout
    assert "ForbiddenError: " in result.stderr
    assert len(httpx_mock.get_requests()) == 2


@pytest.mark.usefixtures("token_file")
@pytest.mark.parametrize("args", API_COMMANDS)
def test_error_with_markup(httpx_mock: HTTPXMock, args: list[str]) -> None:
    """An error text that looks like console markup is printed as it is."""
    httpx_mock.add_response(
        status_code=codes.FORBIDDEN,
        json={"error": {"key": "some_key", "description": "[/tag]:x:"}},
    )

    result = runner.invoke(cli, args)

    assert result.exception is None
    assert result.exit_code == 0
    assert "[/tag]:x:" in result.stderr


@pytest.mark.usefixtures("token_file")
@pytest.mark.parametrize("args", STREAM_COMMANDS)
def test_warning_with_markup(httpx_mock: HTTPXMock, args: list[str]) -> None:
    """A warning text that looks like console markup is printed as it is."""
    httpx_mock.add_exception(ReadTimeout("[/tag]:x:"))
    httpx_mock.add_response(status_code=codes.FORBIDDEN)

    result = runner.invoke(cli, args)

    assert result.exception is None
    assert result.exit_code == 0
    assert "[/tag]:x:" in result.stdout
