"""Test the error models."""

import pytest

from aiohomeconnect.model.error import HomeConnectApiError, TooManyRequestsError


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
