"""Provide a model for the Home Connect API."""

from enum import StrEnum

from .appliance import (
    ApplianceType,
    ArrayOfHomeAppliances,
    HomeAppliance,
)
from .command import (
    ArrayOfCommands,
    Command,
    CommandKey,
    PutCommand,
    PutCommands,
)
from .error import (
    ActiveProgramNotSetError,
    ConflictError,
    EventStreamInterruptedError,
    ForbiddenError,
    HomeConnectApiError,
    HomeConnectError,
    HomeConnectRequestError,
    HomeConnectResponseError,
    InternalServerError,
    NoProgramActiveError,
    NoProgramSelectedError,
    NotAcceptableError,
    NotFoundError,
    ProgramNotAvailableError,
    RequestTimeoutError,
    SelectedProgramNotSetError,
    TooManyRequestsError,
    UnauthorizedError,
    UnsupportedMediaTypeError,
    WrongOperationStateError,
)
from .event import (
    ArrayOfEvents,
    Event,
    EventKey,
    EventMessage,
    EventType,
)
from .image import (
    ArrayOfImages,
    Image,
)
from .program import (
    ArrayOfAvailablePrograms,
    ArrayOfOptions,
    ArrayOfPrograms,
    EnumerateAvailableProgram,
    EnumerateAvailableProgramConstraints,
    EnumerateProgram,
    EnumerateProgramConstraints,
    Execution,
    Option,
    OptionKey,
    Program,
    ProgramConstraints,
    ProgramDefinition,
    ProgramDefinitionConstraints,
    ProgramDefinitionOption,
    ProgramKey,
)
from .setting import (
    ArrayOfSettings,
    GetSetting,
    PutSetting,
    PutSettings,
    SettingConstraints,
    SettingKey,
)
from .status import (
    ArrayOfStatus,
    Status,
    StatusConstraints,
    StatusKey,
)

__all__ = [
    "ActiveProgramNotSetError",
    "ApplianceType",
    "ArrayOfAvailablePrograms",
    "ArrayOfCommands",
    "ArrayOfEvents",
    "ArrayOfHomeAppliances",
    "ArrayOfImages",
    "ArrayOfOptions",
    "ArrayOfPrograms",
    "ArrayOfSettings",
    "ArrayOfStatus",
    "Command",
    "CommandKey",
    "ConflictError",
    "EnumerateAvailableProgram",
    "EnumerateAvailableProgramConstraints",
    "EnumerateProgram",
    "EnumerateProgramConstraints",
    "Event",
    "EventKey",
    "EventMessage",
    "EventStreamInterruptedError",
    "EventType",
    "Execution",
    "ForbiddenError",
    "GetSetting",
    "HomeAppliance",
    "HomeConnectApiError",
    "HomeConnectError",
    "HomeConnectRequestError",
    "HomeConnectResponseError",
    "Image",
    "InternalServerError",
    "Language",
    "NoProgramActiveError",
    "NoProgramSelectedError",
    "NotAcceptableError",
    "NotFoundError",
    "Option",
    "OptionKey",
    "Program",
    "ProgramConstraints",
    "ProgramDefinition",
    "ProgramDefinitionConstraints",
    "ProgramDefinitionOption",
    "ProgramKey",
    "ProgramNotAvailableError",
    "PutCommand",
    "PutCommands",
    "PutSetting",
    "PutSettings",
    "RequestTimeoutError",
    "SelectedProgramNotSetError",
    "SettingConstraints",
    "SettingKey",
    "Status",
    "StatusConstraints",
    "StatusKey",
    "TooManyRequestsError",
    "UnauthorizedError",
    "UnsupportedMediaTypeError",
    "WrongOperationStateError",
]


class Language(StrEnum):
    """Represent the language for the response."""

    DE = "de-DE"
    EN = "en-US"
    EN_GB = "en-GB"
