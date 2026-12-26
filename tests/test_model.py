"""Tests for the model module."""

import inspect
from typing import Any

import pytest

from aiohomeconnect import model as model_package
from aiohomeconnect.model import (
    ApplianceType,
    ArrayOfOptions,
    EventKey,
    Option,
    OptionKey,
    Program,
    ProgramDefinition,
    ProgramKey,
    SettingKey,
    StatusKey,
    appliance,
    command,
    error,
    event,
    image,
    program,
    setting,
    status,
)
from aiohomeconnect.model.appliance import HomeAppliance
from aiohomeconnect.model.program import (
    ProgramDefinitionConstraints,
    ProgramDefinitionOption,
)
from aiohomeconnect.model.setting import SettingConstraints
from aiohomeconnect.model.status import StatusConstraints

# The classes that the submodules define. Imported classes are left out,
# and so is the deprecated alias Conflict, which has the name ConflictError.
PUBLIC_CLASSES = sorted(
    {
        member
        for module in (
            appliance,
            command,
            error,
            event,
            image,
            program,
            setting,
            status,
        )
        for _, member in inspect.getmembers(module, inspect.isclass)
        if member.__module__ == module.__name__
    },
    key=lambda member: member.__name__,
)


def test_unknown_enum_values() -> None:
    """Test that the _missing_ method returns the UNKNOWN value."""
    value = "a not known value"
    assert EventKey(value) is EventKey.UNKNOWN
    assert OptionKey(value) is OptionKey.UNKNOWN
    assert ProgramKey(value) is ProgramKey.UNKNOWN
    assert SettingKey(value) is SettingKey.UNKNOWN
    assert StatusKey(value) is StatusKey.UNKNOWN


@pytest.mark.parametrize(
    ("model", "data", "unknown_key"),
    [
        (Option, {"value": 1}, OptionKey.UNKNOWN),
        (Program, {}, ProgramKey.UNKNOWN),
        (ProgramDefinition, {}, ProgramKey.UNKNOWN),
        (ProgramDefinitionOption, {"type": "Int"}, OptionKey.UNKNOWN),
    ],
)
def test_raw_key_of_unknown_key(
    model: type[Option | Program | ProgramDefinition | ProgramDefinitionOption],
    data: dict[str, Any],
    unknown_key: OptionKey | ProgramKey,
) -> None:
    """Test that the key from the API is kept when the key is unknown."""
    instance = model.from_dict({"key": "a not known value", **data})

    assert instance.key is unknown_key
    assert instance.raw_key == "a not known value"


@pytest.mark.parametrize(
    "instance",
    [
        Option(OptionKey.BSH_COMMON_DURATION, 300),
        Program(ProgramKey.DISHCARE_DISHWASHER_ECO_50),
        ProgramDefinition(ProgramKey.DISHCARE_DISHWASHER_ECO_50),
        ProgramDefinitionOption(OptionKey.BSH_COMMON_DURATION, "Int"),
    ],
    ids=lambda instance: type(instance).__name__,
)
def test_raw_key_defaults_to_none(
    instance: Option | Program | ProgramDefinition | ProgramDefinitionOption,
) -> None:
    """Test that a model can be created without the raw key."""
    assert instance.raw_key is None


async def test_options_settings_status_references_at_events() -> None:
    """Test that options, settings and status enum keys are referenced in events.

    Check that all OptionKey, SettingKey and StatusKey are referenced in EventKey also.
    """
    for option_key in OptionKey.__members__.values():
        assert option_key in EventKey.__members__.values(), (
            f"OptionKey.{option_key.name} not in EventKey enumeration"
        )
    for setting_key in SettingKey.__members__.values():
        assert setting_key in EventKey.__members__.values(), (
            f"SettingKey.{setting_key.name} not in EventKey enumeration"
        )
    for status_key in StatusKey.__members__.values():
        assert status_key in EventKey.__members__.values(), (
            f"StatusKey.{status_key.name} not in EventKey enumeration"
        )
    for event_key in EventKey.__members__.values():
        if ".Option." in event_key.value:
            assert event_key in OptionKey.__members__.values(), (
                f"EventKey.{event_key.name} not in OptionKey enumeration"
            )
        if ".Setting." in event_key.value:
            assert event_key in SettingKey.__members__.values(), (
                f"EventKey.{event_key.name} not in SettingKey enumeration"
            )
        if ".Status." in event_key.value:
            assert event_key in StatusKey.__members__.values(), (
                f"EventKey.{event_key.name} not in StatusKey enumeration"
            )


@pytest.mark.parametrize(
    ("str_key", "expected_enum_key"),
    [
        (
            "LaundryCare.WasherDryer.Program.Cotton.Cotton.Cotton",
            ProgramKey.LAUNDRY_CARE_WASHER_DRYER_COTTON,
        ),
        (
            "LaundryCare.WasherDryer.Program.DelicatesSilk.DelicatesSilk.DelicatesSilk",
            ProgramKey.LAUNDRY_CARE_WASHER_DRYER_DELICATES_SILK,
        ),
        (
            "LaundryCare.WasherDryer.Program.DrumCleanDry.DrumCare.DrumCare",
            ProgramKey.LAUNDRY_CARE_WASHER_DRYER_DRUM_CLEAN_AND_DRY_DRUM_CARE,
        ),
        (
            "LaundryCare.WasherDryer.Program.Rinse.Rinse.Rinse",
            ProgramKey.LAUNDRY_CARE_WASHER_DRYER_RINSE,
        ),
        (
            "LaundryCare.WasherDryer.Program.Sensitive.Sensitive.Sensitive",
            ProgramKey.LAUNDRY_CARE_WASHER_DRYER_SENSITIVE,
        ),
        (
            "LaundryCare.WasherDryer.Program.Wool.Wool.Wool",
            ProgramKey.LAUNDRY_CARE_WASHER_DRYER_WOOL,
        ),
    ],
)
async def test_mapped_program_keys(str_key: str, expected_enum_key: ProgramKey) -> None:
    """Test that the string keys are correctly mapped to the enum keys."""
    assert ProgramKey(str_key) is expected_enum_key


@pytest.mark.parametrize(
    ("str_key", "expected_option_key", "expected_event_key"),
    [
        (
            "Cooking.Hob.Option.FryingSensorLevel",
            OptionKey.COOKING_HOB_FRYING_SENSOR_LEVEL,
            EventKey.COOKING_HOB_OPTION_FRYING_SENSOR_LEVEL,
        ),
        (
            "Cooking.Hob.Option.JoinZone",
            OptionKey.COOKING_HOB_JOIN_ZONE,
            EventKey.COOKING_HOB_OPTION_JOIN_ZONE,
        ),
        (
            "Cooking.Hob.Option.PowerLevel",
            OptionKey.COOKING_HOB_POWER_LEVEL,
            EventKey.COOKING_HOB_OPTION_POWER_LEVEL,
        ),
        (
            "Cooking.Hob.Option.ZoneSelector",
            OptionKey.COOKING_HOB_ZONE_SELECTOR,
            EventKey.COOKING_HOB_OPTION_ZONE_SELECTOR,
        ),
    ],
)
def test_mapped_cooktop_option_keys(
    str_key: str, expected_option_key: OptionKey, expected_event_key: EventKey
) -> None:
    """Test that cooktop option keys map to both enum keys."""
    assert OptionKey(str_key) is expected_option_key
    assert EventKey(str_key) is expected_event_key


def test_home_appliance_from_dict_parses_appliance_type() -> None:
    """Ensure API appliance type values deserialize to enum members."""
    payload = {
        "haId": "A-UNIQUE-ID",
        "name": "Oven",
        "type": "Oven",
        "brand": "Siemens",
        "vib": "VIB",
        "enumber": "EN123",
        "connected": True,
    }

    appliance = HomeAppliance.from_dict(payload)

    assert appliance.type is ApplianceType.OVEN


def test_option_to_dict_uses_api_keys() -> None:
    """Test that an option is serialized with the keys of the API."""
    option = Option(
        key=OptionKey.BSH_COMMON_DURATION,
        value=300,
        name="Duration",
        display_value="5 min",
        unit="seconds",
        raw_key="BSH.Common.Option.Duration",
    )
    option_data = {
        "key": "BSH.Common.Option.Duration",
        "value": 300,
        "name": "Duration",
        "displayvalue": "5 min",
        "unit": "seconds",
    }

    assert option.to_dict() == option_data
    assert Option.from_dict(option.to_dict()) == option
    assert ArrayOfOptions([option]).to_dict() == {"options": [option_data]}
    assert Program(options=[option]).to_dict() == {"options": [option_data]}


@pytest.mark.parametrize(
    ("instance", "expected"),
    [
        (
            Option(OptionKey.BSH_COMMON_DURATION, 300, raw_key="raw"),
            {"key": "BSH.Common.Option.Duration", "value": 300},
        ),
        (
            Program(ProgramKey.DISHCARE_DISHWASHER_ECO_50, raw_key="raw"),
            {"key": "Dishcare.Dishwasher.Program.Eco50"},
        ),
        (
            ProgramDefinition(ProgramKey.DISHCARE_DISHWASHER_ECO_50, raw_key="raw"),
            {
                "key": "Dishcare.Dishwasher.Program.Eco50",
                "name": None,
                "options": None,
            },
        ),
        (
            ProgramDefinitionOption(
                OptionKey.BSH_COMMON_DURATION, "Int", raw_key="raw"
            ),
            {
                "key": "BSH.Common.Option.Duration",
                "type": "Int",
                "name": None,
                "unit": None,
                "constraints": None,
            },
        ),
    ],
)
def test_raw_key_is_not_serialized(
    instance: Option | Program | ProgramDefinition | ProgramDefinitionOption,
    expected: dict[str, Any],
) -> None:
    """Test that the raw key is not part of the serialized data."""
    assert instance.to_dict() == expected


@pytest.mark.parametrize(
    "constraints_class",
    [ProgramDefinitionConstraints, SettingConstraints, StatusConstraints],
)
@pytest.mark.parametrize(
    ("minimum", "maximum", "step_size", "value_type"),
    [
        pytest.param(0.5, 7.5, 0.5, float, id="decimals"),
        pytest.param(60, 86340, 60, int, id="integers"),
    ],
)
def test_constraints_keep_number_type(
    constraints_class: type[
        ProgramDefinitionConstraints | SettingConstraints | StatusConstraints
    ],
    minimum: float,
    maximum: float,
    step_size: float,
    value_type: type[int | float],
) -> None:
    """Test that decimals are not cut and that integers stay integers."""
    constraints = constraints_class.from_dict(
        {"min": minimum, "max": maximum, "stepsize": step_size}
    )

    assert constraints == constraints_class(
        min=minimum, max=maximum, step_size=step_size
    )
    assert type(constraints.min) is value_type
    assert type(constraints.max) is value_type
    assert type(constraints.step_size) is value_type


@pytest.mark.parametrize("public_class", PUBLIC_CLASSES)
def test_model_exports_class(public_class: type) -> None:
    """Test that the model package exports each class of the submodules."""
    assert public_class.__name__ in model_package.__all__
    assert getattr(model_package, public_class.__name__) is public_class


def test_model_exports_language() -> None:
    """Test that Language is a declared public name of the model package."""
    assert "Language" in model_package.__all__


@pytest.mark.parametrize("name", model_package.__all__)
def test_model_all_names_exist(name: str) -> None:
    """Test that each name in __all__ exists in the model package."""
    assert hasattr(model_package, name)
