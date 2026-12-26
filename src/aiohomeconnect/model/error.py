"""Provide error models for the Home Connect API."""

from __future__ import annotations

from dataclasses import dataclass, field

from mashumaro.mixins.json import DataClassJSONMixin


class HomeConnectError(Exception):
    """Base class for Home Connect exceptions."""


@dataclass(eq=False)
class HomeConnectApiError(HomeConnectError, DataClassJSONMixin):
    """Base class for Home Connect API exceptions.

    status_code is the HTTP status code of the error response,
    or None if the error was not created from a response.

    The errors are hashable and compare by identity, like other exceptions.
    A subclass that is a dataclass must also set eq=False to keep this.
    """

    key: str
    description: str | None = None
    status_code: int | None = field(default=None, kw_only=True)

    def __str__(self) -> str:
        """Return the string representation of the error."""
        return f"{self.description} ({self.key})"

    def __repr__(self) -> str:
        """Return the representation of the error."""
        return f"{self.description} ({self.key})"


@dataclass(eq=False)
class UnauthorizedError(HomeConnectApiError):
    """Represent UnauthorizedError."""


@dataclass(eq=False)
class ForbiddenError(HomeConnectApiError):
    """Represent ForbiddenError."""


@dataclass(eq=False)
class NotFoundError(HomeConnectApiError):
    """Represent NotFoundError."""


@dataclass(eq=False)
class NoProgramSelectedError(HomeConnectApiError):
    """Represent NoProgramSelectedError."""


@dataclass(eq=False)
class NoProgramActiveError(HomeConnectApiError):
    """Represent NoProgramActiveError."""


@dataclass(eq=False)
class NotAcceptableError(HomeConnectApiError):
    """Represent NotAcceptableError."""


@dataclass(eq=False)
class RequestTimeoutError(HomeConnectApiError):
    """Represent RequestTimeoutError."""


@dataclass(eq=False)
class ConflictError(HomeConnectApiError):
    """Represent ConflictError."""


@dataclass(eq=False)
class SelectedProgramNotSetError(HomeConnectApiError):
    """Represent SelectedProgramNotSetError."""


@dataclass(eq=False)
class ActiveProgramNotSetError(HomeConnectApiError):
    """Represent ActiveProgramNotSetError."""


@dataclass(eq=False)
class WrongOperationStateError(HomeConnectApiError):
    """Represent WrongOperationStateError."""


@dataclass(eq=False)
class ProgramNotAvailableError(HomeConnectApiError):
    """Represent ProgramNotAvailableError."""


@dataclass(eq=False)
class UnsupportedMediaTypeError(HomeConnectApiError):
    """Represent UnsupportedMediaTypeError."""


@dataclass(eq=False)
class TooManyRequestsError(HomeConnectApiError):
    """Represent TooManyRequestsError."""

    retry_after: float | None = None


@dataclass(eq=False)
class InternalServerError(HomeConnectApiError):
    """Represent InternalServerError."""


# Deprecated alias of ConflictError, kept for backward compatibility.
Conflict = ConflictError


class HomeConnectRequestError(HomeConnectError):
    """Represent the error cause when a request or the event stream fails.

    This includes a connection error and a timeout,
    but not an error response from the API.
    A read timeout or a protocol error by the server in the event stream
    raises EventStreamInterruptedError and not this error.
    """


class HomeConnectResponseError(HomeConnectError):
    """Represent the error cause when a success response has an invalid body.

    This includes an event with invalid data in the event stream.
    """


class EventStreamInterruptedError(HomeConnectError):
    """Represent the error cause when the event stream ends abruptly."""
