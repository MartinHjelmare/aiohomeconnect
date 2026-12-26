"""Test the error models."""

import pytest

from aiohomeconnect.model.error import (
    Conflict,
    ConflictError,
    HomeConnectApiError,
    TooManyRequestsError,
    UnauthorizedError,
)

API_ERROR_CLASSES = [HomeConnectApiError, *HomeConnectApiError.__subclasses__()]


@pytest.mark.parametrize("error_class", [HomeConnectApiError, TooManyRequestsError])
def test_status_code_default(error_class: type[HomeConnectApiError]) -> None:
    """Test that an error not created from a response has no status code."""
    error = error_class("some_error_key", "some_description")

    assert error.status_code is None


def test_status_code_keeps_positional_arguments() -> None:
    """Test that the status code does not move the positional arguments."""
    error = TooManyRequestsError("some_error_key", "some_description", 1.5)

    assert error.key == "some_error_key"
    assert error.description == "some_description"
    assert error.retry_after == 1.5
    assert error.status_code is None


@pytest.mark.parametrize("error_class", API_ERROR_CLASSES)
def test_api_error_is_hashable(error_class: type[HomeConnectApiError]) -> None:
    """Test that an API error can be put in a set."""
    error = error_class("some_error_key", "some_description")

    assert len({error, error}) == 1


@pytest.mark.parametrize("error_class", API_ERROR_CLASSES)
def test_api_error_equality_is_identity(
    error_class: type[HomeConnectApiError],
) -> None:
    """Test that an API error is equal only to itself."""
    error = error_class("some_error_key", "some_description")
    other_error = error_class("some_error_key", "some_description")

    assert error == error  # noqa: PLR0124
    assert error != other_error


def test_conflict_is_alias_of_conflict_error() -> None:
    """Test that the deprecated name is the same class as ConflictError."""
    assert Conflict is ConflictError


@pytest.mark.parametrize("error_class", [HomeConnectApiError, UnauthorizedError])
def test_api_error_repr(error_class: type[HomeConnectApiError]) -> None:
    """Test that the base class and a subclass have the same repr form."""
    error = error_class("some_error_key", "some_description", status_code=401)

    assert repr(error) == (
        f"{error_class.__name__}(key='some_error_key', "
        "description='some_description', status_code=401)"
    )
