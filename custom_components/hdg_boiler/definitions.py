"""Entity Definitions for the HDG Bavaria Boiler integration.

This module serves as the central repository for defining the structure and
properties of all entities (sensors, numbers, etc.) that the HDG Bavaria Boiler
integration can create. The core of this module is the `SENSOR_DEFINITIONS`
dictionary, which maps specific HDG API node IDs and their characteristics to
corresponding Home Assistant entity configurations.
"""

from __future__ import annotations


from collections.abc import Callable, Mapping
from typing import Any, Final, cast

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import (
    PERCENTAGE,
    UnitOfEnergy,
    UnitOfMass,
    UnitOfPower,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
    UnitOfVolume,
    UnitOfVolumeFlowRate,
)
from homeassistant.const import EntityCategory

from .const import (
    A18_MODBUS_GROUP_PREFIX,
    A18_NODE_PREFIX,
    COMPONENT_GROUP_OPTIONS,
    FEUERUNG_ENTITY_KEYS,
    POLLING_GROUP_DEFINITIONS,
    PUFFER_MITTE_NODE_MAP,
    UNIT_MASS_TONNES,
    component_group_enabled,
    puffer_node_id_is_set,
)
from .helpers.string_utils import normalize_hdg_node_id
from .models import SensorDefinition


def _with_group(definition: SensorDefinition, group: str) -> SensorDefinition:
    """Tag a definition with a component_group in-place and return it."""
    definition["component_group"] = group
    return definition


def _tag_component_group(
    defs: dict[str, SensorDefinition], group: str
) -> dict[str, SensorDefinition]:
    """Tag every definition of a generated family with its component_group."""
    for defn in defs.values():
        _with_group(defn, group)
    return defs


POLLING_GROUP_1_KEY: Final = POLLING_GROUP_DEFINITIONS[0]["key"]
POLLING_GROUP_2_KEY: Final = POLLING_GROUP_DEFINITIONS[1]["key"]
POLLING_GROUP_3_KEY: Final = POLLING_GROUP_DEFINITIONS[2]["key"]
POLLING_GROUP_4_KEY: Final = POLLING_GROUP_DEFINITIONS[3]["key"]
POLLING_GROUP_5_KEY: Final = POLLING_GROUP_DEFINITIONS[4]["key"]

HK_OPERATING_MODE_OPTIONS: Final = ["normal", "tag", "nacht", "party", "sommer"]
EXT_WQ_OPERATING_MODE_OPTIONS: Final = ["aus", "ein", "auto_ein", "auto_aus"]


def _create_sensor_definition(
    hdg_node_id: str,
    translation_key: str,
    polling_group: str,
    hdg_data_type: str,
    parse_as_type: str,
    ha_platform: str = "sensor",
    hdg_formatter: str | None = None,
    ha_device_class: SensorDeviceClass | None = None,
    ha_native_unit_of_measurement: str | None = None,
    ha_state_class: SensorStateClass | None = None,
    icon: str | None = None,
    writable: bool = False,  # Default to False
    entity_category: EntityCategory | None = None,
    setter_type: str | None = None,
    setter_min_val: float | None = None,
    setter_max_val: float | None = None,
    setter_step: float | None = None,
    options: list[str] | None = None,
    uppercase_value: bool | None = None,
    entity_registry_enabled_default: bool | None = None,
) -> SensorDefinition:
    """Create a SensorDefinition dictionary. Avoid using directly.

    The 'entity_registry_enabled_default' parameter controls if the entity is
    enabled by default when the integration is first set up. Defaults to True.
    Advanced or optional entities (like HK2 or secondary buffers) should set
    this to False to prevent cluttering the Home Assistant UI.
    """
    definition: dict[str, object | None] = {
        "hdg_node_id": hdg_node_id,
        "translation_key": translation_key,
        "polling_group": polling_group,
        "hdg_data_type": hdg_data_type,
        "parse_as_type": parse_as_type,
        "ha_platform": ha_platform,
        "writable": writable,
        "entity_registry_enabled_default": entity_registry_enabled_default
        if entity_registry_enabled_default is not None
        else True,
    }
    if hdg_formatter is not None:
        definition["hdg_formatter"] = hdg_formatter
    if ha_device_class is not None:
        definition["ha_device_class"] = ha_device_class
    if ha_native_unit_of_measurement is not None:
        definition["ha_native_unit_of_measurement"] = ha_native_unit_of_measurement
    if ha_state_class is not None:
        definition["ha_state_class"] = ha_state_class
    if icon is not None:
        definition["icon"] = icon
    if entity_category is not None:
        definition["entity_category"] = entity_category
    if setter_type is not None:
        definition["setter_type"] = setter_type
    if setter_min_val is not None:
        definition["setter_min_val"] = setter_min_val
    if setter_max_val is not None:
        definition["setter_max_val"] = setter_max_val
    if setter_step is not None:
        definition["setter_step"] = setter_step
    if options is not None:
        definition["options"] = options
    if uppercase_value is not None:
        definition["uppercase_value"] = uppercase_value
    return cast(SensorDefinition, definition)


def create_temp_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    entity_category: EntityCategory | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a standard temperature sensor in °C."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        hdg_formatter="iTEMP",
        parse_as_type="float",
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        ha_state_class=SensorStateClass.MEASUREMENT,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_enum_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    entity_category: EntityCategory | None = None,
    ha_state_class: SensorStateClass | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a sensor for text values based on an ENUM type."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="10",
        parse_as_type="enum_text",
        ha_device_class=SensorDeviceClass.ENUM,
        ha_state_class=ha_state_class,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_diagnostic_enum_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a diagnostic sensor for text values based on an ENUM type."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="10",
        parse_as_type="enum_text",
        ha_device_class=SensorDeviceClass.ENUM,
        ha_native_unit_of_measurement=None,
        ha_state_class=None,
        icon=icon,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_number_entity(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    setter_type: str,
    setter_min_val: float,
    setter_max_val: float,
    setter_step: float,
    ha_native_unit_of_measurement: str | None = None,
    ha_device_class: SensorDeviceClass | None = None,
    hdg_formatter: str | None = None,
    ha_state_class: SensorStateClass | None = SensorStateClass.MEASUREMENT,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a writable number entity."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="float",
        ha_platform="number",
        writable=True,
        entity_category=EntityCategory.CONFIG,
        icon=icon,
        setter_type=setter_type,
        setter_min_val=setter_min_val,
        setter_max_val=setter_max_val,
        setter_step=setter_step,
        ha_native_unit_of_measurement=ha_native_unit_of_measurement,
        ha_device_class=ha_device_class,
        hdg_formatter=hdg_formatter,
        ha_state_class=ha_state_class,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_percentage_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    ha_state_class: SensorStateClass | None = SensorStateClass.MEASUREMENT,
    entity_category: EntityCategory | None = None,
    ha_device_class: SensorDeviceClass | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a standard percentage sensor."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="float",
        hdg_formatter="iPERC",
        ha_native_unit_of_measurement=PERCENTAGE,
        ha_state_class=ha_state_class,
        icon=icon,
        entity_category=entity_category,
        ha_device_class=ha_device_class,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_duration_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    hdg_formatter: str,
    unit: str,
    ha_state_class: SensorStateClass | None = SensorStateClass.MEASUREMENT,
    entity_category: EntityCategory | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a sensor for time duration."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="float",
        hdg_formatter=hdg_formatter,
        ha_device_class=SensorDeviceClass.DURATION,
        ha_native_unit_of_measurement=unit,
        ha_state_class=ha_state_class,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_operating_hours_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    entity_category: EntityCategory | None = EntityCategory.DIAGNOSTIC,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a monotonically increasing operating-hours counter."""
    return create_duration_sensor(
        key=key,
        node_id=node_id,
        polling_group=polling_group,
        icon=icon,
        hdg_formatter="iSTD",
        unit=UnitOfTime.HOURS,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_energy_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    hdg_formatter: str,
    unit: str,
    ha_state_class: SensorStateClass | None = SensorStateClass.MEASUREMENT,
    entity_category: EntityCategory | None = None,
    ha_device_class: SensorDeviceClass | None = SensorDeviceClass.ENERGY,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a sensor for energy consumption."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="float",
        hdg_formatter=hdg_formatter,
        ha_device_class=ha_device_class,
        ha_native_unit_of_measurement=unit,
        ha_state_class=ha_state_class,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_text_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    parse_as_type: str = "text",
    entity_category: EntityCategory | None = None,
    ha_state_class: SensorStateClass | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a sensor for plain text values."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="4",
        parse_as_type=parse_as_type,
        icon=icon,
        entity_category=entity_category,
        ha_state_class=ha_state_class,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_diagnostic_text_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    parse_as_type: str = "text",
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a diagnostic sensor for plain text values."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="4",
        parse_as_type=parse_as_type,
        ha_device_class=None,
        ha_native_unit_of_measurement=None,
        icon=icon,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_pressure_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    entity_category: EntityCategory | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a pressure sensor in Pascals."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="float",
        hdg_formatter="iPASCAL",
        ha_device_class=SensorDeviceClass.PRESSURE,
        ha_native_unit_of_measurement=UnitOfPressure.PA,
        ha_state_class=SensorStateClass.MEASUREMENT,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_kelvin_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    entity_category: EntityCategory | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a sensor for temperature difference in Kelvin."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="float",
        hdg_formatter="iKELV",
        ha_native_unit_of_measurement=UnitOfTemperature.KELVIN,
        ha_state_class=SensorStateClass.MEASUREMENT,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_mass_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    hdg_formatter: str,
    unit: str,
    ha_state_class: SensorStateClass | None = SensorStateClass.MEASUREMENT,
    entity_category: EntityCategory | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a mass/weight sensor."""
    device_class = None if unit == UNIT_MASS_TONNES else SensorDeviceClass.WEIGHT
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="float",
        hdg_formatter=hdg_formatter,
        ha_device_class=device_class,
        ha_native_unit_of_measurement=unit,
        ha_state_class=ha_state_class,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_general_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    hdg_data_type: str,
    parse_as_type: str,
    icon: str,
    hdg_formatter: str | None = None,
    ha_device_class: SensorDeviceClass | None = None,
    ha_native_unit_of_measurement: str | None = None,
    ha_state_class: SensorStateClass | None = None,
    entity_category: EntityCategory | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a general-purpose sensor for cases not covered by other factories."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type=hdg_data_type,
        parse_as_type=parse_as_type,
        hdg_formatter=hdg_formatter,
        ha_device_class=ha_device_class,
        ha_native_unit_of_measurement=ha_native_unit_of_measurement,
        ha_state_class=ha_state_class,
        icon=icon,
        entity_category=entity_category,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_version_sensor(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a sensor for software/firmware version information."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="2",
        parse_as_type="text",
        hdg_formatter="iVERSION",
        ha_device_class=None,
        ha_native_unit_of_measurement=None,
        ha_state_class=None,
        icon=icon,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def create_select_entity(
    key: str,
    node_id: str,
    polling_group: str,
    icon: str,
    options: list[str],
    entity_category: EntityCategory | None = None,
    uppercase_value: bool | None = None,
    entity_registry_enabled_default: bool = True,
) -> SensorDefinition:
    """Create a writable select entity."""
    return _create_sensor_definition(
        hdg_node_id=node_id,
        translation_key=key,
        polling_group=polling_group,
        hdg_data_type="10",
        parse_as_type="text",  # Select values are raw strings; no enum-key mapping needed
        ha_platform="select",
        writable=True,
        entity_category=entity_category,
        icon=icon,
        options=options,
        uppercase_value=uppercase_value,
        ha_device_class=SensorDeviceClass.ENUM,
        entity_registry_enabled_default=entity_registry_enabled_default,
    )


def get_hk_definitions(
    idx: int, base_node_cfg: int, base_node_stat: int
) -> dict[str, SensorDefinition]:
    """Generate all 25 entities for a single heating circuit."""
    p = f"hk{idx}_"
    sys_key = f"heizkreis_{idx}_system"
    group = f"hk{idx}"

    defs = {
        f"{p}betriebsart": create_select_entity(
            key=f"{p}betriebsart",
            node_id=f"{base_node_cfg + 8}T",
            polling_group=POLLING_GROUP_2_KEY,
            icon="mdi:thermostat",
            options=HK_OPERATING_MODE_OPTIONS,
            uppercase_value=True,
        ),
        sys_key: create_enum_sensor(
            key=sys_key,
            node_id=f"{base_node_cfg + 20}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:radiator-disabled",
        ),
        f"{p}bezeichnung": create_diagnostic_text_sensor(
            key=f"{p}bezeichnung",
            node_id=f"{base_node_cfg + 21}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:label-outline",
        ),
        f"{p}soll_normal": create_number_entity(
            key=f"{p}soll_normal",
            node_id=f"{base_node_cfg + 22}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:home-thermometer",
            setter_type="int",
            setter_min_val=0.0,
            setter_max_val=90.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        f"{p}soll_absenk": create_number_entity(
            key=f"{p}soll_absenk",
            node_id=f"{base_node_cfg + 23}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:home-thermometer-outline",
            setter_type="int",
            setter_min_val=0.0,
            setter_max_val=90.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        f"{p}parallelverschiebung": create_number_entity(
            key=f"{p}parallelverschiebung",
            node_id=f"{base_node_cfg + 24}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:arrow-up-down",
            setter_type="int",
            setter_min_val=-20.0,
            setter_max_val=20.0,
            setter_step=1.0,
            ha_native_unit_of_measurement=UnitOfTemperature.KELVIN,
            hdg_formatter="iKELV",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        f"{p}raumeinflussfaktor": create_general_sensor(
            key=f"{p}raumeinflussfaktor",
            node_id=f"{base_node_cfg + 25}T",
            polling_group=POLLING_GROUP_4_KEY,
            hdg_data_type="2",
            parse_as_type="float",
            ha_state_class=SensorStateClass.MEASUREMENT,
            icon="mdi:home-import-outline",
        ),
        f"{p}steilheit": create_number_entity(
            key=f"{p}steilheit",
            node_id=f"{base_node_cfg + 26}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:chart-line-variant",
            setter_type="float1",
            setter_min_val=0.1,
            setter_max_val=3.5,
            setter_step=0.1,
            ha_native_unit_of_measurement=None,
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        f"{p}vorlauftemperatur_minimum": create_temp_sensor(
            key=f"{p}vorlauftemperatur_minimum",
            node_id=f"{base_node_cfg + 27}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-minus",
        ),
        f"{p}vorlauftemperatur_maximum": create_temp_sensor(
            key=f"{p}vorlauftemperatur_maximum",
            node_id=f"{base_node_cfg + 28}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-plus",
        ),
        f"{p}raumeinheit_status": create_enum_sensor(
            key=f"{p}raumeinheit_status",
            node_id=f"{base_node_cfg + 29}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:remote",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        f"{p}offset_raumfuhler": create_kelvin_sensor(
            key=f"{p}offset_raumfuhler",
            node_id=f"{base_node_cfg + 30}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-offset",
        ),
        f"{p}warmequelle": create_enum_sensor(
            key=f"{p}warmequelle",
            node_id=f"{base_node_cfg + 39}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:radiator-outline",
        ),
        f"{p}mischerlaufzeit_maximum": create_duration_sensor(
            key=f"{p}mischerlaufzeit_maximum",
            node_id=f"{base_node_cfg + 41}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:timer-settings-outline",
            hdg_formatter="iSEK",
            unit=UnitOfTime.SECONDS,
        ),
        f"{p}pumpe_ein_freigabetemperatur": create_temp_sensor(
            key=f"{p}pumpe_ein_freigabetemperatur",
            node_id=f"{base_node_cfg + 46}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:pump-outline",
        ),
        f"{p}pumpe_aus_aussentemperatur": create_number_entity(
            key=f"{p}pumpe_aus_aussentemperatur",
            node_id=f"{base_node_cfg + 47}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:pump-off-outline",
            setter_type="int",
            setter_min_val=0.0,
            setter_max_val=50.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        f"{p}frostschutz_temp": create_temp_sensor(
            key=f"{p}frostschutz_temp",
            node_id=f"{base_node_cfg + 48}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:snowflake-thermometer",
        ),
        f"{p}eco_absenken_aus_aussentemperatur": create_number_entity(
            key=f"{p}eco_absenken_aus_aussentemperatur",
            node_id=f"{base_node_cfg + 49}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:leaf-thermometer",
            setter_type="int",
            setter_min_val=0.0,
            setter_max_val=50.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        f"{p}restwarme_aufnehmen": create_enum_sensor(
            key=f"{p}restwarme_aufnehmen",
            node_id=f"{base_node_cfg + 67}T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:heat-wave",
        ),
        f"{p}vorlauftemperatur_ist": create_temp_sensor(
            key=f"{p}vorlauftemperatur_ist",
            node_id=f"{base_node_stat + 0}T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:radiator",
        ),
        f"{p}vorlauftemperatur_soll": create_temp_sensor(
            key=f"{p}vorlauftemperatur_soll",
            node_id=f"{base_node_stat + 99}T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:radiator",
        ),
        f"{p}aktuelle_betriebsart": create_diagnostic_enum_sensor(
            key=f"{p}aktuelle_betriebsart",
            node_id=f"{base_node_stat + 11}T",
            polling_group=POLLING_GROUP_2_KEY,
            icon="mdi:home-thermometer-outline",
        ),
        f"{p}mischer_status_text": create_enum_sensor(
            key=f"{p}mischer_status_text",
            node_id=f"{base_node_stat + 7}T",
            polling_group=POLLING_GROUP_2_KEY,
            icon="mdi:valve-settings",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        f"{p}pumpe_status_text": create_enum_sensor(
            key=f"{p}pumpe_status_text",
            node_id=f"{base_node_stat + 8}T",
            polling_group=POLLING_GROUP_2_KEY,
            icon="mdi:pump",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        f"{p}temp_quelle_status_wert": create_general_sensor(
            key=f"{p}temp_quelle_status_wert",
            node_id=f"{base_node_stat + 4}T",
            polling_group=POLLING_GROUP_5_KEY,
            hdg_data_type="2",
            parse_as_type="float",
            ha_state_class=SensorStateClass.MEASUREMENT,
            icon="mdi:thermometer-lines",
        ),
    }

    if idx == 1:
        defs |= {
            "heizgrenze_sommer": create_temp_sensor(
                key="heizgrenze_sommer",
                node_id="6050T",
                polling_group=POLLING_GROUP_4_KEY,
                icon="mdi:weather-sunny-alert",
            ),
            "heizgrenze_winter": create_temp_sensor(
                key="heizgrenze_winter",
                node_id="6051T",
                polling_group=POLLING_GROUP_4_KEY,
                icon="mdi:weather-snowy-heavy",
            ),
        }

    return _tag_component_group(defs, group)


def get_netzpumpe_definitions(idx: int, base_node: int) -> dict[str, SensorDefinition]:
    """Generate entities for a network pump (Netzpumpe)."""
    p = f"netzpumpe_{idx}_"

    defs = {
        f"{p}temperatur": create_temp_sensor(
            entity_registry_enabled_default=False,
            key=f"{p}temperatur",
            node_id=f"{base_node + 1}T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:thermometer",
        ),
        f"{p}status_text": create_enum_sensor(
            entity_registry_enabled_default=False,
            key=f"{p}status_text",
            node_id=f"{base_node + 2}T",
            polling_group=POLLING_GROUP_2_KEY,
            icon="mdi:pump",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        f"{p}betriebsart": create_diagnostic_enum_sensor(
            entity_registry_enabled_default=False,
            key=f"{p}betriebsart",
            node_id=f"{base_node + 3}T",
            polling_group=POLLING_GROUP_2_KEY,
            icon="mdi:pump-outline",
        ),
    }

    return _tag_component_group(defs, f"netzpumpe_{idx}")


def get_netzpumpe_param_definitions(
    idx: int, base_node: int
) -> dict[str, SensorDefinition]:
    """Generate parameter entities for a network pump."""
    p = f"netzpumpe_{idx}_"

    defs = {
        f"{p}freigabetemperatur": create_number_entity(
            entity_registry_enabled_default=False,
            key=f"{p}freigabetemperatur",
            node_id=f"{base_node + 23}T",
            polling_group=POLLING_GROUP_5_KEY,
            icon="mdi:thermometer-check",
            setter_type="int",
            setter_min_val=0.0,
            setter_max_val=95.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
        ),
    }

    return _tag_component_group(defs, f"netzpumpe_{idx}")


_WP_STAT_KINDS: Final[
    dict[str, tuple[Callable[..., SensorDefinition], str, dict[str, Any]]]
] = {
    "start": (
        create_general_sensor,
        "mdi:calendar-start",
        {
            "hdg_data_type": "2",
            "parse_as_type": "hdg_datetime_or_text",
            "ha_device_class": SensorDeviceClass.TIMESTAMP,
        },
    ),
    "jaz": (
        create_general_sensor,
        "mdi:speedometer",
        {
            "hdg_data_type": "2",
            "parse_as_type": "float",
            "ha_state_class": SensorStateClass.MEASUREMENT,
        },
    ),
    "schaltzyklen": (
        create_general_sensor,
        "mdi:counter",
        {
            "hdg_data_type": "2",
            "parse_as_type": "float",
            "ha_state_class": SensorStateClass.TOTAL_INCREASING,
        },
    ),
    "betriebsstunden": (
        create_duration_sensor,
        "mdi:timer-outline",
        {
            "hdg_formatter": "iSTD",
            "unit": UnitOfTime.HOURS,
            "ha_state_class": SensorStateClass.TOTAL_INCREASING,
        },
    ),
    "energieaufnahme": (
        create_energy_sensor,
        "mdi:lightning-bolt",
        {
            "hdg_formatter": "iMWH",
            "unit": UnitOfEnergy.MEGA_WATT_HOUR,
            "ha_state_class": SensorStateClass.TOTAL_INCREASING,
        },
    ),
    "energieabgabe": (
        create_energy_sensor,
        "mdi:heat-wave",
        {
            "hdg_formatter": "iMWH",
            "unit": UnitOfEnergy.MEGA_WATT_HOUR,
            "ha_state_class": SensorStateClass.TOTAL_INCREASING,
        },
    ),
}


def _create_wp_stat_entity(key: str, node_id: str, kind: str) -> SensorDefinition:
    """Create one diagnostic group-5 heat-pump statistic."""
    factory, icon, extra = _WP_STAT_KINDS[kind]
    return factory(
        key=key,
        node_id=node_id,
        polling_group=POLLING_GROUP_5_KEY,
        icon=icon,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        **extra,
    )


def _expand_wp_table(
    defs: dict[str, SensorDefinition],
    table: Mapping[str, tuple[str, str, str]],
    factory: Callable[..., SensorDefinition],
    **extra: Any,
) -> None:
    """Expand a {key: (node, group, icon)} table through one factory."""
    for key, (node_id, group, icon) in table.items():
        defs[key] = factory(
            key=key,
            node_id=node_id,
            polling_group=group,
            icon=icon,
            entity_registry_enabled_default=False,
            **extra,
        )


def get_waermepumpe_definitions() -> dict[str, SensorDefinition]:
    """Generate entities for HDG heat pumps (e.g. HDG A-series).

    Node IDs were verified on an HDG A18 via Web-Control. All entities
    start disabled and belong to the optional "waermepumpe" component
    group.
    """
    defs: dict[str, SensorDefinition] = {}

    _temps: Final[dict[str, tuple[str, str, str]]] = {
        "wp_mittlere_aussentemperatur": (
            "30010T",
            POLLING_GROUP_2_KEY,
            "mdi:thermometer",
        ),
        "wp_ventilator_eintritt_temperatur": (
            "30016T",
            POLLING_GROUP_1_KEY,
            "mdi:thermometer",
        ),
        "wp_verdampfer_temperatur": (
            "30017T",
            POLLING_GROUP_1_KEY,
            "mdi:snowflake-thermometer",
        ),
        "wp_sauggas_temperatur": ("30018T", POLLING_GROUP_1_KEY, "mdi:thermometer-low"),
        "wp_heissgas_temperatur": (
            "30019T",
            POLLING_GROUP_1_KEY,
            "mdi:thermometer-high",
        ),
        "wp_kondensator_temperatur": ("30020T", POLLING_GROUP_1_KEY, "mdi:thermometer"),
        "wp_unterkuehlung_temperatur": (
            "30021T",
            POLLING_GROUP_1_KEY,
            "mdi:thermometer-minus",
        ),
        "hydraulik_systemvorlauf": (
            "31008T",
            POLLING_GROUP_1_KEY,
            "mdi:thermometer-chevron-up",
        ),
        "hydraulik_systemvorlauf_2": (
            "31009T",
            POLLING_GROUP_1_KEY,
            "mdi:thermometer-chevron-up",
        ),
        "hydraulik_systemvorlauf_2_soll": (
            "31017T",
            POLLING_GROUP_1_KEY,
            "mdi:thermometer-chevron-up",
        ),
        "hydraulik_systemruecklauf": (
            "31010T",
            POLLING_GROUP_1_KEY,
            "mdi:thermometer-chevron-down",
        ),
        "hydraulik_anforderung_heizung": (
            "31005T",
            POLLING_GROUP_2_KEY,
            "mdi:radiator",
        ),
        "hydraulik_anforderung_brauchwasser": (
            "31006T",
            POLLING_GROUP_2_KEY,
            "mdi:water-boiler",
        ),
        "hydraulik_anforderung_kuehlung": (
            "31015T",
            POLLING_GROUP_2_KEY,
            "mdi:snowflake",
        ),
        "hydraulik_angeforderte_quelle": (
            "31016T",
            POLLING_GROUP_2_KEY,
            "mdi:thermometer-alert",
        ),
        "puffer_ladung_ein_aktiv": (
            "24004T",
            POLLING_GROUP_2_KEY,
            "mdi:thermometer-chevron-up",
        ),
        "puffer_ladung_aus_aktiv": (
            "24006T",
            POLLING_GROUP_2_KEY,
            "mdi:thermometer-chevron-down",
        ),
        "heizstab_aussentemperatur_freigabe": (
            "9462T",
            POLLING_GROUP_4_KEY,
            "mdi:thermometer-check",
        ),
    }
    _expand_wp_table(defs, _temps, create_temp_sensor)

    _percents: Final[dict[str, tuple[str, str, str]]] = {
        "wp_ventilatorleistung": ("30014T", POLLING_GROUP_1_KEY, "mdi:fan"),
        "wp_expansionsventil": ("30022T", POLLING_GROUP_1_KEY, "mdi:valve"),
        "hydraulik_pwm_systempumpe": ("31007T", POLLING_GROUP_1_KEY, "mdi:pump"),
    }
    _expand_wp_table(defs, _percents, create_percentage_sensor)

    _texts: Final[dict[str, tuple[str, str, str]]] = {
        "wp_betriebsphase": ("30006T", POLLING_GROUP_1_KEY, "mdi:heat-pump"),
        "wp_betriebsstatus": ("30007T", POLLING_GROUP_1_KEY, "mdi:information-outline"),
        "wp_anforderungsart": ("30008T", POLLING_GROUP_1_KEY, "mdi:call-received"),
        "hydraulik_heizstab_status": (
            "31004T",
            POLLING_GROUP_2_KEY,
            "mdi:heating-coil",
        ),
        "hydraulik_vorlaufumschaltung": (
            "31012T",
            POLLING_GROUP_2_KEY,
            "mdi:swap-horizontal",
        ),
        "hydraulik_ruecklaufumschaltung": (
            "31013T",
            POLLING_GROUP_2_KEY,
            "mdi:swap-horizontal",
        ),
        "hydraulik_umschaltung_kuehlung": (
            "31014T",
            POLLING_GROUP_2_KEY,
            "mdi:snowflake",
        ),
        "hydraulik_smart_grid_1": (
            "31018T",
            POLLING_GROUP_2_KEY,
            "mdi:transmission-tower",
        ),
        "hydraulik_smart_grid_2": (
            "31019T",
            POLLING_GROUP_2_KEY,
            "mdi:transmission-tower",
        ),
        "hydraulik_anforderung_kuehlung_extern": (
            "31026T",
            POLLING_GROUP_2_KEY,
            "mdi:snowflake-alert",
        ),
        "puffer_heizzone_anforderung_dynamisch": (
            "4214T",
            POLLING_GROUP_4_KEY,
            "mdi:auto-mode",
        ),
        "heizstab_betriebsart": ("9460T", POLLING_GROUP_4_KEY, "mdi:heating-coil"),
        "heizstab_freigabe_bei_fehler": (
            "9461T",
            POLLING_GROUP_4_KEY,
            "mdi:alert-circle-check",
        ),
        "heizstab_hoechste_stufe": ("9463T", POLLING_GROUP_4_KEY, "mdi:stairs"),
    }
    _expand_wp_table(
        defs, _texts, create_general_sensor, hdg_data_type="10", parse_as_type="text"
    )

    _floats: Final[dict[str, tuple[str, str, str, SensorDeviceClass, str]]] = {
        "hydraulik_druck_primaer": (
            "31001T",
            POLLING_GROUP_2_KEY,
            "mdi:gauge",
            SensorDeviceClass.PRESSURE,
            UnitOfPressure.BAR,
        ),
        "hydraulik_systemdruck": (
            "31002T",
            POLLING_GROUP_2_KEY,
            "mdi:gauge",
            SensorDeviceClass.PRESSURE,
            UnitOfPressure.BAR,
        ),
        "hydraulik_volumenstrom": (
            "31011T",
            POLLING_GROUP_1_KEY,
            "mdi:waves-arrow-right",
            SensorDeviceClass.VOLUME_FLOW_RATE,
            UnitOfVolumeFlowRate.LITERS_PER_HOUR,
        ),
    }
    for key, (node_id, group, icon, device_class, unit) in _floats.items():
        defs[key] = create_general_sensor(
            key=key,
            node_id=node_id,
            polling_group=group,
            hdg_data_type="2",
            parse_as_type="float",
            icon=icon,
            ha_device_class=device_class,
            ha_native_unit_of_measurement=unit,
            ha_state_class=SensorStateClass.MEASUREMENT,
            entity_registry_enabled_default=False,
        )

    # Elapsed time of the current operating phase; the boiler reports it
    # as an hours/minutes/seconds triple around 30024T.
    for suffix, node, unit in (
        ("stunden", 30023, UnitOfTime.HOURS),
        ("minuten", 30024, UnitOfTime.MINUTES),
        ("sekunden", 30025, UnitOfTime.SECONDS),
    ):
        key = f"wp_betriebsphase_laufzeit_{suffix}"
        defs[key] = create_general_sensor(
            key=key,
            node_id=f"{node}T",
            polling_group=POLLING_GROUP_1_KEY,
            hdg_data_type="2",
            parse_as_type="float",
            icon="mdi:timer-outline",
            ha_device_class=SensorDeviceClass.DURATION,
            ha_native_unit_of_measurement=unit,
            ha_state_class=SensorStateClass.MEASUREMENT,
            entity_registry_enabled_default=False,
        )

    # Base node of the *_ein_temperatur threshold; the boiler lays out
    # ein/aus fuehler + threshold pairs around it in steps of one node.
    _puffer_ladungen: Final[dict[str, int]] = {
        "puffer_heizzone": 4211,
        "puffer_minimalladung": 4026,
        "puffer_zwangsladung": 4030,
    }
    for base, node in _puffer_ladungen.items():
        for edge, (temp_node, fuehler_node) in (
            ("ein", (node, node - 1)),
            ("aus", (node + 2, node + 1)),
        ):
            defs[f"{base}_{edge}_fuehler"] = create_general_sensor(
                key=f"{base}_{edge}_fuehler",
                node_id=f"{fuehler_node}T",
                polling_group=POLLING_GROUP_4_KEY,
                hdg_data_type="10",
                parse_as_type="text",
                icon="mdi:thermometer-lines",
                entity_registry_enabled_default=False,
            )
            threshold_def = create_number_entity(
                key=f"{base}_{edge}_temperatur",
                node_id=f"{temp_node}T",
                polling_group=POLLING_GROUP_4_KEY,
                icon=(
                    "mdi:thermometer-chevron-up"
                    if edge == "ein"
                    else "mdi:thermometer-chevron-down"
                ),
                setter_type="int",
                setter_min_val=0.0,
                setter_max_val=60.0,
                setter_step=1.0,
                ha_device_class=SensorDeviceClass.TEMPERATURE,
                ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
                hdg_formatter="iTEMP",
                entity_registry_enabled_default=False,
            )
            # Ein/Aus are hardware-coupled: the WebControl expects 'Aus' to sit
            # at least 2 K above 'Ein'; enforce the same gap client-side.
            threshold_def["setter_partner_node_id"] = str(
                node + 2 if edge == "ein" else node
            )
            threshold_def["setter_partner_relation"] = (
                "below" if edge == "ein" else "above"
            )
            threshold_def["setter_partner_gap"] = 2.0
            defs[f"{base}_{edge}_temperatur"] = threshold_def

    for stage, node in enumerate((31023, 31024, 31025), start=1):
        defs[f"heizstab_stufe_{stage}_betriebsstunden"] = _create_wp_stat_entity(
            f"heizstab_stufe_{stage}_betriebsstunden", f"{node}T", "betriebsstunden"
        )

    # Base node -> resets sit at +0, commissioning totals at +1.
    _stat_pairs: Final[dict[str, tuple[int, str]]] = {
        "wp_stat_start": (31035, "start"),
        "wp_stat_jaz": (31037, "jaz"),
        "wp_stat_energieaufnahme": (31039, "energieaufnahme"),
        "wp_stat_energieabgabe": (31041, "energieabgabe"),
        "wp_stat_betriebsstunden": (31043, "betriebsstunden"),
        "wp_stat_schaltzyklen": (31045, "schaltzyklen"),
        "wp_stat_heizen_jaz": (31047, "jaz"),
        "wp_stat_heizen_energieaufnahme": (31049, "energieaufnahme"),
        "wp_stat_heizen_energieabgabe": (31051, "energieabgabe"),
        "wp_stat_heizen_betriebsstunden": (31053, "betriebsstunden"),
        "wp_stat_heizen_schaltzyklen": (31055, "schaltzyklen"),
    }
    for base, (node, kind) in _stat_pairs.items():
        for suffix, offset in (("_reset", 0), ("_inbetriebnahme", 1)):
            key = f"{base}{suffix}"
            defs[key] = _create_wp_stat_entity(key, f"{node + offset}T", kind)

    return _tag_component_group(defs, "waermepumpe")


def get_a18_modbus_definitions() -> dict[str, SensorDefinition]:
    """Generate the Modbus side-channel entities for the HDG A18 (Lambda OEM).

    hdg_node_id is a pseudo node ("a18:<decode key>"); the coordinator fills
    those nodes from the Modbus register map instead of the WebControl API.
    Everything starts disabled behind the optional "a18_modbus" component
    group, so existing installs see no change until the toggle is set.
    """
    fast = f"{A18_MODBUS_GROUP_PREFIX}fast"
    medium = f"{A18_MODBUS_GROUP_PREFIX}medium"
    slow = f"{A18_MODBUS_GROUP_PREFIX}slow"

    def node(key: str) -> str:
        return f"{A18_NODE_PREFIX}{key}"

    defs: dict[str, SensorDefinition] = {}

    _a18_temps: Final[dict[str, tuple[str, str, bool]]] = {
        "a18_vorlauf": (fast, "mdi:thermometer-chevron-up", True),
        "a18_ruecklauf": (fast, "mdi:thermometer-chevron-down", True),
        "a18_quelle_ein": (fast, "mdi:thermometer", True),
        "a18_quelle_aus": (fast, "mdi:thermometer", False),
        "a18_anf_vorlauf": (medium, "mdi:thermometer-chevron-up", True),
        "a18_anf_ruecklauf": (medium, "mdi:thermometer-chevron-down", True),
        "a18_aussentemperatur": (slow, "mdi:thermometer", True),
        "a18_aussentemperatur_1h": (slow, "mdi:thermometer-clock", False),
        "a18_aussentemperatur_berechnet": (slow, "mdi:thermometer-auto", False),
    }
    for key, (group, icon, enabled) in _a18_temps.items():
        defs[key] = create_temp_sensor(
            key=key,
            node_id=node(key.removeprefix("a18_")),
            polling_group=group,
            icon=icon,
            entity_registry_enabled_default=enabled,
        )

    for key, (group, icon) in {
        "a18_spreizung": (fast, "mdi:arrow-expand-vertical"),
        "a18_anf_spreizung": (medium, "mdi:arrow-expand-vertical"),
    }.items():
        defs[key] = create_kelvin_sensor(
            key=key,
            node_id=node(key.removeprefix("a18_")),
            polling_group=group,
            icon=icon,
        )

    defs["a18_verdichter"] = create_percentage_sensor(
        key="a18_verdichter",
        node_id=node("verdichter"),
        polling_group=fast,
        icon="mdi:gauge",
    )

    _a18_floats: Final[
        dict[
            str,
            tuple[
                str,
                str,
                str | None,
                SensorDeviceClass | None,
                EntityCategory | None,
                Any,
                bool,
            ],
        ]
    ] = {
        "a18_volumenstrom": (
            fast,
            "mdi:waves-arrow-right",
            UnitOfVolumeFlowRate.LITERS_PER_HOUR,
            SensorDeviceClass.VOLUME_FLOW_RATE,
            None,
            {"ha_state_class": SensorStateClass.MEASUREMENT},
            True,
        ),
        "a18_volumenstrom_quelle": (
            fast,
            "mdi:waves-arrow-right",
            UnitOfVolumeFlowRate.LITERS_PER_HOUR,
            SensorDeviceClass.VOLUME_FLOW_RATE,
            None,
            {"ha_state_class": SensorStateClass.MEASUREMENT},
            False,
        ),
        "a18_qp_heizen": (
            fast,
            "mdi:radiator",
            UnitOfPower.KILO_WATT,
            SensorDeviceClass.POWER,
            None,
            {"ha_state_class": SensorStateClass.MEASUREMENT},
            True,
        ),
        "a18_leistung_el": (
            fast,
            "mdi:lightning-bolt",
            UnitOfPower.WATT,
            SensorDeviceClass.POWER,
            None,
            {"ha_state_class": SensorStateClass.MEASUREMENT},
            True,
        ),
        "a18_cop_geraet": (
            fast,
            "mdi:heat-pump",
            None,
            None,
            None,
            {"ha_state_class": SensorStateClass.MEASUREMENT},
            True,
        ),
        "a18_cop_gesamt": (
            fast,
            "mdi:heat-pump",
            None,
            None,
            None,
            {"ha_state_class": SensorStateClass.MEASUREMENT},
            True,
        ),
        "a18_energie_el_kwh": (
            fast,
            "mdi:lightning-bolt",
            UnitOfEnergy.KILO_WATT_HOUR,
            SensorDeviceClass.ENERGY,
            None,
            {"ha_state_class": SensorStateClass.TOTAL_INCREASING},
            True,
        ),
        "a18_energie_th_kwh": (
            fast,
            "mdi:heat-wave",
            UnitOfEnergy.KILO_WATT_HOUR,
            SensorDeviceClass.ENERGY,
            None,
            {"ha_state_class": SensorStateClass.TOTAL_INCREASING},
            True,
        ),
        "a18_fehlernummer": (
            medium,
            "mdi:alert-circle-outline",
            None,
            None,
            EntityCategory.DIAGNOSTIC,
            {},
            True,
        ),
        "a18_fehlernummer_regler": (
            slow,
            "mdi:alert-circle-outline",
            None,
            None,
            EntityCategory.DIAGNOSTIC,
            {},
            False,
        ),
    }
    for key, (group, icon, unit, dc, category, extra, enabled) in _a18_floats.items():
        defs[key] = create_general_sensor(
            key=key,
            node_id=node(key.removeprefix("a18_")),
            polling_group=group,
            hdg_data_type="2",
            parse_as_type="float",
            icon=icon,
            ha_device_class=dc,
            ha_native_unit_of_measurement=unit,
            entity_category=category,
            entity_registry_enabled_default=enabled,
            **extra,
        )

    defs["a18_kompressorstarts"] = create_general_sensor(
        key="a18_kompressorstarts",
        node_id=node("kompressorstarts"),
        polling_group=medium,
        hdg_data_type="2",
        parse_as_type="int",
        icon="mdi:counter",
        # Utility meters inherit the source unit; shipping none now means a
        # repair prompt for every user the day a unit gets added later.
        ha_native_unit_of_measurement="Starts",
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
    )

    # Status texts arrive pre-decoded as display strings from the backend.
    _a18_texts: Final[dict[str, tuple[str, str, EntityCategory | None]]] = {
        "a18_wp_status": (medium, "mdi:heat-pump", None),
        "a18_betriebszustand": (medium, "mdi:information-outline", None),
        "a18_anf_typ": (medium, "mdi:call-received", None),
        "a18_fehlerzustand": (
            medium,
            "mdi:alert-circle-outline",
            EntityCategory.DIAGNOSTIC,
        ),
        "a18_betriebsmodus_regler": (slow, "mdi:tune", EntityCategory.DIAGNOSTIC),
    }
    for key, (group, icon, category) in _a18_texts.items():
        defs[key] = create_general_sensor(
            key=key,
            node_id=node(key.removeprefix("a18_")),
            polling_group=group,
            hdg_data_type="4",
            parse_as_type="text",
            icon=icon,
            entity_category=category,
        )

    def _a18_binary(
        key: str,
        group: str,
        icon: str,
        device_class: Any = None,
        entity_category: EntityCategory | None = None,
    ) -> SensorDefinition:
        definition: dict[str, object | None] = {
            "hdg_node_id": node(key.removeprefix("a18_")),
            "translation_key": key,
            "polling_group": group,
            "hdg_data_type": "3",
            "parse_as_type": "bool",
            "ha_platform": "binary_sensor",
            "writable": False,
            "entity_registry_enabled_default": True,
            "icon": icon,
            "ha_device_class": device_class,
            "entity_category": entity_category,
        }
        return cast(SensorDefinition, definition)

    defs["a18_verdichter_laeuft"] = _a18_binary(
        "a18_verdichter_laeuft", fast, "mdi:heat-pump", BinarySensorDeviceClass.RUNNING
    )
    defs["a18_abtauung"] = _a18_binary("a18_abtauung", medium, "mdi:snowflake-melt")
    defs["a18_heizstab_relais"] = _a18_binary(
        "a18_heizstab_relais", medium, "mdi:heating-coil"
    )
    defs["a18_stoerung"] = _a18_binary(
        "a18_stoerung",
        medium,
        "mdi:alert-circle",
        BinarySensorDeviceClass.PROBLEM,
        EntityCategory.DIAGNOSTIC,
    )

    return _tag_component_group(defs, "a18_modbus")


def get_sensor_definitions(
    options: Mapping[str, Any] | None = None,
) -> dict[str, SensorDefinition]:
    """Return sensor definitions for one config entry.

    Component-group entities are copied first, so SENSOR_DEFINITIONS keeps
    its defaults.
    """
    opts = options or {}
    defs: dict[str, SensorDefinition] = {}
    for key, definition in SENSOR_DEFINITIONS.items():
        group = definition.get("component_group")
        if isinstance(group, str) and group in COMPONENT_GROUP_OPTIONS:
            defs[key] = cast(
                SensorDefinition,
                {
                    **definition,
                    "entity_registry_enabled_default": component_group_enabled(
                        opts, group
                    ),
                },
            )
        else:
            defs[key] = definition
    for key, conf in PUFFER_MITTE_NODE_MAP.items():
        raw = opts.get(conf)
        if puffer_node_id_is_set(raw):
            if nid := normalize_hdg_node_id(cast(str, raw)):
                defs[key] = create_temp_sensor(
                    key=key,
                    node_id=nid,
                    polling_group=POLLING_GROUP_1_KEY,
                    icon="mdi:coolant-temperature",
                )
    return defs


SENSOR_DEFINITIONS: Final[dict[str, SensorDefinition]] = {
    **get_netzpumpe_definitions(1, 27000),
    **get_netzpumpe_definitions(2, 27100),
    **get_netzpumpe_definitions(3, 27200),
    **get_netzpumpe_param_definitions(1, 7000),
    **get_netzpumpe_param_definitions(2, 7100),
    **get_netzpumpe_param_definitions(3, 7200),
    **get_waermepumpe_definitions(),
    **get_a18_modbus_definitions(),
    "sprache": create_enum_sensor(
        key="sprache",
        node_id="1T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:translate",
    ),
    "bauart": create_enum_sensor(
        key="bauart",
        node_id="2T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:tools",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kesseltyp_kennung": create_enum_sensor(
        key="kesseltyp_kennung",
        node_id="3T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:tag-text-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "stromnetz": create_enum_sensor(
        key="stromnetz",
        node_id="4T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:power-plug-outline",
    ),
    "brennstoff": create_enum_sensor(
        key="brennstoff",
        node_id="6T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:pine-tree-fire",
    ),
    "automatische_zeitumstellung": create_enum_sensor(
        key="automatische_zeitumstellung",
        node_id="9T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:clock-time-eleven-outline",
    ),
    "einstiegsbild": create_enum_sensor(
        key="einstiegsbild",
        node_id="11T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:television-guide",
    ),
    "holzart": create_enum_sensor(
        key="holzart",
        node_id="13T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:tree-outline",
    ),
    "holzfeuchte": create_enum_sensor(
        key="holzfeuchte",
        node_id="14T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:water-percent",
    ),
    "automatische_zundung_aktivieren": create_enum_sensor(
        key="automatische_zundung_aktivieren",
        node_id="15T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:auto-fix",
    ),
    "auto_zundung_webcontrol_erlauben": create_enum_sensor(
        key="auto_zundung_webcontrol_erlauben",
        node_id="16T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:web-check",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "objektwarmebedarf": create_general_sensor(
        key="objektwarmebedarf",
        node_id="17T",
        polling_group=POLLING_GROUP_3_KEY,
        hdg_data_type="2",
        parse_as_type="float",
        hdg_formatter="iKW",
        ha_device_class=SensorDeviceClass.POWER,
        ha_native_unit_of_measurement=UnitOfPower.KILO_WATT,
        ha_state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:radiator",
    ),
    "minimale_nachlegemenge": create_percentage_sensor(
        key="minimale_nachlegemenge",
        node_id="18T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:basket-minus-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "nachlegeschritt_text": create_text_sensor(
        key="nachlegeschritt_text",
        node_id="19T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:stairs-up",
    ),
    "nachlegeschritt": create_percentage_sensor(
        key="nachlegeschritt",
        node_id="19T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:stairs",
    ),
    "nachlege_benachrichtigung": create_enum_sensor(
        key="nachlege_benachrichtigung",
        node_id="20T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:basket-clock",
    ),
    "offset_aussenfuhler": create_temp_sensor(
        key="offset_aussenfuhler",
        node_id="36T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:thermometer-offset",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "lagerinhalt_aktuell": create_mass_sensor(
        key="lagerinhalt_aktuell",
        node_id="21006T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:silo",
        hdg_formatter="iKG",
        unit=UnitOfMass.KILOGRAMS,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kesseltemperatur_sollwert_param": create_temp_sensor(
        key="kesseltemperatur_sollwert_param",
        node_id="2113T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:thermometer-lines",
    ),
    "frostschutzprogramm_aktivieren": create_enum_sensor(
        key="frostschutzprogramm_aktivieren",
        node_id="2114T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:snowflake-thermometer",
    ),
    "frostschutz_zirkulation_at_kleiner": create_temp_sensor(
        key="frostschutz_zirkulation_at_kleiner",
        node_id="2115T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:snowflake-alert",
    ),
    "frostschutz_rlt_kleiner": create_temp_sensor(
        key="frostschutz_rlt_kleiner",
        node_id="2116T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:snowflake-alert",
    ),
    "frostschutz_rlt_groesser": create_temp_sensor(
        key="frostschutz_rlt_groesser",
        node_id="2117T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:snowflake-check",
    ),
    "offset_kesseltemperatur_soll_maximum": create_kelvin_sensor(
        key="offset_kesseltemperatur_soll_maximum",
        node_id="2123T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:thermometer-plus",
    ),
    "anzunden_zeitdauer": create_duration_sensor(
        key="anzunden_zeitdauer",
        node_id="2302T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:timer-fire",
        hdg_formatter="iMIN",
        unit=UnitOfTime.MINUTES,
    ),
    "anzunden_primarluft": create_percentage_sensor(
        key="anzunden_primarluft",
        node_id="2303T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:weather-windy",
    ),
    "anzunden_sekundarluft": create_percentage_sensor(
        key="anzunden_sekundarluft",
        node_id="2304T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:weather-windy-variant",
    ),
    "anheizen_zeitdauer": create_duration_sensor(
        key="anheizen_zeitdauer",
        node_id="2306T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:fire-clock",
        hdg_formatter="iMIN",
        unit=UnitOfTime.MINUTES,
    ),
    "auto_zundung_einschaltverzogerung": create_duration_sensor(
        key="auto_zundung_einschaltverzogerung",
        node_id="2320T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:timer-cog-outline",
        hdg_formatter="iMIN",
        unit=UnitOfTime.MINUTES,
    ),
    "ausbrennen_primarluft": create_percentage_sensor(
        key="ausbrennen_primarluft",
        node_id="2402T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:air-filter",
    ),
    "ausbrennen_sekundarluft": create_percentage_sensor(
        key="ausbrennen_sekundarluft",
        node_id="2403T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:air-filter",
    ),
    "ausbrennen_bezugsgrosse": create_enum_sensor(
        key="ausbrennen_bezugsgrosse",
        node_id="2407T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:axis-arrow",
    ),
    "festwertvorgabe_primarluft": create_percentage_sensor(
        key="festwertvorgabe_primarluft",
        node_id="2603T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:tune-variant",
    ),
    "festwertvorgabe_sekundarluft": create_percentage_sensor(
        key="festwertvorgabe_sekundarluft",
        node_id="2604T",
        polling_group=POLLING_GROUP_3_KEY,
        icon="mdi:tune-variant",
    ),
    "pid3_o2_sekundarluft_minimum": create_percentage_sensor(
        key="pid3_o2_sekundarluft_minimum",
        node_id="2623T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:arrow-collapse-down",
    ),
    "pid3_o2_sekundarluft_maximum": create_percentage_sensor(
        key="pid3_o2_sekundarluft_maximum",
        node_id="2624T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:arrow-collapse-up",
    ),
    "rucklaufmischer_laufzeit_gesamt": create_duration_sensor(
        key="rucklaufmischer_laufzeit_gesamt",
        node_id="2805T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:timer-sync-outline",
        hdg_formatter="iSEK",
        unit=UnitOfTime.SECONDS,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "pid_sollwert_rucklauf_spreizung_minimum": create_kelvin_sensor(
        key="pid_sollwert_rucklauf_spreizung_minimum",
        node_id="2813T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-minus",
    ),
    "restwarmenutzung_puffer_bezug": create_enum_sensor(
        key="restwarmenutzung_puffer_bezug",
        node_id="2816T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:heat-wave",
    ),
    "freigabe_kesseltemperatur": create_temp_sensor(
        key="freigabe_kesseltemperatur",
        node_id="2901T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-check",
    ),
    "freigabe_abgastemperatur": create_temp_sensor(
        key="freigabe_abgastemperatur",
        node_id="2904T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-high",
    ),
    "puffer_1_bezeichnung": create_diagnostic_text_sensor(
        key="puffer_1_bezeichnung",
        node_id="4020T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:information-outline",
    ),
    "puffer_1_ladung_abbruch_temperatur_oben": create_temp_sensor(
        key="puffer_1_ladung_abbruch_temperatur_oben",
        node_id="4033T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-off",
    ),
    "puffer_1_fuhler_quelle": create_enum_sensor(
        key="puffer_1_fuhler_quelle",
        node_id="4036T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-lines",
    ),
    "puffer_1_energieberechnung_aktivieren": create_enum_sensor(
        key="puffer_1_energieberechnung_aktivieren",
        node_id="4060T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:calculator-variant-outline",
    ),
    "puffer_1_temperatur_kalt": create_temp_sensor(
        key="puffer_1_temperatur_kalt",
        node_id="4061T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-low",
    ),
    "puffer_1_temperatur_warm": create_temp_sensor(
        key="puffer_1_temperatur_warm",
        node_id="4062T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-high",
    ),
    "puffer_1_nachlegemenge_optimieren": create_enum_sensor(
        key="puffer_1_nachlegemenge_optimieren",
        node_id="4064T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:basket-check-outline",
    ),
    "puffer_1_grosse": create_general_sensor(
        key="puffer_1_grosse",
        node_id="4065T",
        polling_group=POLLING_GROUP_4_KEY,
        hdg_data_type="1",
        parse_as_type="float",
        hdg_formatter="iLITER",
        ha_device_class=SensorDeviceClass.VOLUME,
        ha_native_unit_of_measurement=UnitOfVolume.LITERS,
        ha_state_class=None,
        icon="mdi:propane-tank",
    ),
    "puffer_1_umladesystem_aktivieren": create_enum_sensor(
        key="puffer_1_umladesystem_aktivieren",
        node_id="4070T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:sync-circle",
    ),
    "puffer_1_beladeventil_aktivieren": create_enum_sensor(
        key="puffer_1_beladeventil_aktivieren",
        node_id="4090T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:valve-check",
    ),
    "puffer_1_zonenventil_aktivieren": create_enum_sensor(
        key="puffer_1_zonenventil_aktivieren",
        node_id="4091T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:valve-check",
    ),
    "puffer_1_y2_ventil_aktivieren": create_enum_sensor(
        key="puffer_1_y2_ventil_aktivieren",
        node_id="4095T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:valve-check",
    ),
    "puffer_art": create_enum_sensor(
        key="puffer_art",
        node_id="4099T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:propane-tank-outline",
    ),
    "puffer_2_bezeichnung": create_diagnostic_text_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_bezeichnung",
        node_id="4120T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:information-outline",
    ),
    "puffer_2_ladung_abbruch_temperatur_oben": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_ladung_abbruch_temperatur_oben",
        node_id="4133T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-off",
    ),
    "puffer_2_fuhler_quelle": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_fuhler_quelle",
        node_id="4136T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-lines",
    ),
    "puffer_2_energieberechnung_aktivieren": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_energieberechnung_aktivieren",
        node_id="4160T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:calculator-variant-outline",
    ),
    "puffer_2_temperatur_kalt": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_temperatur_kalt",
        node_id="4161T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-low",
    ),
    "puffer_2_temperatur_warm": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_temperatur_warm",
        node_id="4162T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:thermometer-high",
    ),
    "puffer_2_nachlegemenge_optimieren": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_nachlegemenge_optimieren",
        node_id="4164T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:basket-check-outline",
    ),
    "puffer_2_grosse": create_general_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_grosse",
        node_id="4165T",
        polling_group=POLLING_GROUP_4_KEY,
        hdg_data_type="1",
        parse_as_type="float",
        hdg_formatter="iLITER",
        ha_device_class=SensorDeviceClass.VOLUME,
        ha_native_unit_of_measurement=UnitOfVolume.LITERS,
        ha_state_class=None,
        icon="mdi:propane-tank",
    ),
    "puffer_2_umladesystem_aktivieren": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_umladesystem_aktivieren",
        node_id="4170T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:sync-circle",
    ),
    "puffer_2_beladeventil_aktivieren": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_beladeventil_aktivieren",
        node_id="4190T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:valve-check",
    ),
    "puffer_2_zonenventil_aktivieren": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_zonenventil_aktivieren",
        node_id="4191T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:valve-check",
    ),
    "puffer_2_y2_ventil_aktivieren": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_y2_ventil_aktivieren",
        node_id="4195T",
        polling_group=POLLING_GROUP_4_KEY,
        icon="mdi:valve-check",
    ),
    **get_hk_definitions(1, 6000, 26000),
    **get_hk_definitions(2, 6100, 26100),
    **get_hk_definitions(3, 6200, 26200),
    **get_hk_definitions(4, 6300, 26300),
    **get_hk_definitions(5, 6400, 26400),
    **get_hk_definitions(6, 6500, 26500),
    "aussentemperatur": create_temp_sensor(
        key="aussentemperatur",
        node_id="20000T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer",
    ),
    "software_version_touch": create_version_sensor(
        key="software_version_touch",
        node_id="20003T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:chip",
    ),
    "anlagenbezeichnung_sn": create_diagnostic_text_sensor(
        key="anlagenbezeichnung_sn",
        node_id="20026T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:tag",
    ),
    "mac_adresse": create_diagnostic_text_sensor(
        key="mac_adresse",
        node_id="20031T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:network-outline",
    ),
    "systemwarnungen": create_diagnostic_text_sensor(
        key="systemwarnungen",
        node_id="20029T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:message-alert-outline",
    ),
    "anlage_betriebsart": create_enum_sensor(
        key="anlage_betriebsart",
        node_id="20032T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:home-automation",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "anlage_status_text": create_enum_sensor(
        key="anlage_status_text",
        node_id="20033T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:power-settings",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "software_version_fa": create_version_sensor(
        key="software_version_fa",
        node_id="20036T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:chip",
    ),
    "extra_version_info": create_diagnostic_text_sensor(
        key="extra_version_info",
        node_id="20037T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:information-outline",
        parse_as_type="allow_empty_string",
    ),
    "hydraulikschema_nummer": create_diagnostic_text_sensor(
        key="hydraulikschema_nummer",
        node_id="20039T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:hydraulic-oil-level",
    ),
    "brennraumtemperatur": create_temp_sensor(
        key="brennraumtemperatur",
        node_id="22000T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-lines",
    ),
    "brennraumtemperatur_soll": create_temp_sensor(
        key="brennraumtemperatur_soll",
        node_id="2605T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-lines",
    ),
    "kessel_abgastemperatur_ist": create_temp_sensor(
        key="kessel_abgastemperatur_ist",
        node_id="22001T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-high",
    ),
    "kessel_restsauerstoff_ist": create_percentage_sensor(
        key="kessel_restsauerstoff_ist",
        node_id="22002T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:molecule-co2",
    ),
    "kesseltemperatur_ist": create_temp_sensor(
        key="kesseltemperatur_ist",
        node_id="22003T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer",
    ),
    "kessel_rucklauftemperatur_ist": create_temp_sensor(
        key="kessel_rucklauftemperatur_ist",
        node_id="22004T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-water",
    ),
    "materialmenge_aktuell": create_percentage_sensor(
        key="materialmenge_aktuell",
        node_id="22005T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:gauge",
    ),
    "primarluftklappe_ist": create_percentage_sensor(
        key="primarluftklappe_ist",
        node_id="22008T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:valve",
    ),
    "sekundarluftklappe_ist": create_percentage_sensor(
        key="sekundarluftklappe_ist",
        node_id="22009T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:valve",
    ),
    "kessel_status": create_enum_sensor(
        key="kessel_status",
        node_id="22010T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:fire",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_betriebsstunden": create_operating_hours_sensor(
        key="kessel_betriebsstunden",
        node_id="22011T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:timer-outline",
    ),
    "laufzeit_wt_reinigung": create_operating_hours_sensor(
        key="laufzeit_wt_reinigung",
        node_id="22012T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:broom",
    ),
    "laufzeit_entaschung": create_operating_hours_sensor(
        key="laufzeit_entaschung",
        node_id="22013T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:delete-sweep-outline",
    ),
    "laufzeit_hauptgeblase": create_operating_hours_sensor(
        key="laufzeit_hauptgeblase",
        node_id="22014T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:fan-clock",
    ),
    "laufzeit_zundgeblase": create_operating_hours_sensor(
        key="laufzeit_zundgeblase",
        node_id="22015T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:fan-plus",
    ),
    "anzahl_rostkippungen": create_general_sensor(
        key="anzahl_rostkippungen",
        node_id="22016T",
        polling_group=POLLING_GROUP_5_KEY,
        hdg_data_type="2",
        parse_as_type="float",
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:recycle-variant",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "primarluftklappe_soll": create_percentage_sensor(
        key="primarluftklappe_soll",
        node_id="22019T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:valve-closed",
    ),
    "kessel_haupt_betriebsart": create_enum_sensor(
        key="kessel_haupt_betriebsart",
        node_id="22020T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:cogs",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_externe_anforderung": create_percentage_sensor(
        key="kessel_externe_anforderung",
        node_id="22021T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:call-made",
    ),
    "kesselvorlauf_solltemperatur": create_temp_sensor(
        key="kesselvorlauf_solltemperatur",
        node_id="22022T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-chevron-up",
    ),
    "kesselrucklauf_solltemperatur": create_temp_sensor(
        key="kesselrucklauf_solltemperatur",
        node_id="22023T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-water",
    ),
    "kesselleistung_ist": create_percentage_sensor(
        key="kesselleistung_ist",
        node_id="22024T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:fire-circle",
    ),
    "kessel_restlaufzeit_wartung": create_duration_sensor(
        key="kessel_restlaufzeit_wartung",
        node_id="22025T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:wrench-clock",
        hdg_formatter="iSTD",
        unit=UnitOfTime.HOURS,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_betriebsphase_text": create_enum_sensor(
        key="kessel_betriebsphase_text",
        node_id="22026T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:state-machine",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_wirkungsgrad": create_percentage_sensor(
        key="kessel_wirkungsgrad",
        node_id="22028T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:chart-bell-curve-cumulative",
    ),
    "kessel_ausbrandgrund": create_enum_sensor(
        key="kessel_ausbrandgrund",
        node_id="22029T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:fire-alert",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_saugzuggeblase_ist": create_percentage_sensor(
        key="kessel_saugzuggeblase_ist",
        node_id="22030T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:fan",
    ),
    "kessel_unterdruck_ist": create_pressure_sensor(
        key="kessel_unterdruck_ist",
        node_id="22031T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:gauge-low",
    ),
    "sekundarluftklappe_soll": create_percentage_sensor(
        key="sekundarluftklappe_soll",
        node_id="22033T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:valve-closed",
    ),
    "betriebsstunden_rostmotor": create_operating_hours_sensor(
        key="betriebsstunden_rostmotor",
        node_id="22037T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:cog-counterclockwise",
    ),
    "betriebsstunden_stokerschnecke": create_operating_hours_sensor(
        key="betriebsstunden_stokerschnecke",
        node_id="22038T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:screw-lag",
    ),
    "betriebsstunden_ascheschnecke": create_operating_hours_sensor(
        key="betriebsstunden_ascheschnecke",
        node_id="22039T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:screw-lag",
    ),
    "restlaufzeit_schornsteinfeger": create_duration_sensor(
        key="restlaufzeit_schornsteinfeger",
        node_id="22040T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:account-hard-hat-outline",
        hdg_formatter="iMIN",
        unit=UnitOfTime.MINUTES,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_typ_info_leer": create_diagnostic_text_sensor(
        key="kessel_typ_info_leer",
        node_id="22041T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:information-off-outline",
        parse_as_type="allow_empty_string",
    ),
    "kessel_rucklaufmischer": create_percentage_sensor(
        key="kessel_rucklaufmischer",
        node_id="22043T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:valve-open",
    ),
    "abgasleitwert_ist": create_kelvin_sensor(
        key="abgasleitwert_ist",
        node_id="22044T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:delta",
    ),
    "kessel_restsauerstoff_korr": create_percentage_sensor(
        key="kessel_restsauerstoff_korr",
        node_id="22045T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:molecule-co2",
    ),
    "primarluft_korrektur_o2": create_enum_sensor(
        key="primarluft_korrektur_o2",
        node_id="22046T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:air-filter",
    ),
    "abgasleitwert_soll": create_kelvin_sensor(
        key="abgasleitwert_soll",
        node_id="22049T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:delta",
    ),
    "kessel_o2_sollwert": create_percentage_sensor(
        key="kessel_o2_sollwert",
        node_id="22050T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:target-variant",
    ),
    "kessel_puffer_ladegrad": create_percentage_sensor(
        key="kessel_puffer_ladegrad",
        node_id="22051T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:battery-charging-70",
    ),
    "kessel_nachlegemenge": create_percentage_sensor(
        key="kessel_nachlegemenge",
        node_id="22052T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:basket-fill",
    ),
    "kessel_nachlegezeitpunkt_2": create_general_sensor(
        key="kessel_nachlegezeitpunkt_2",
        node_id="22053T",
        polling_group=POLLING_GROUP_1_KEY,
        hdg_data_type="2",
        parse_as_type="hdg_datetime_or_text",
        hdg_formatter="iRSINLM",
        ha_device_class=SensorDeviceClass.TIMESTAMP,
        icon="mdi:clock-alert-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_energieverbrauch_tag_gesamt": create_energy_sensor(
        key="kessel_energieverbrauch_tag_gesamt",
        node_id="22054T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:lightning-bolt",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_nachlegebedarf": create_percentage_sensor(
        key="kessel_nachlegebedarf",
        node_id="22057T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:basket-unfill",
    ),
    "kessel_nachlegen_anzeige_text": create_diagnostic_enum_sensor(
        key="kessel_nachlegen_anzeige_text",
        node_id="22062T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:basket-alert-outline",
    ),
    "zeit_kesseluberhitzung_10_abbrande_std": create_operating_hours_sensor(
        key="zeit_kesseluberhitzung_10_abbrande_std",
        node_id="22064T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:timer-alert-outline",
    ),
    "zeit_kesseluberhitzung_10_abbrande_prozent": create_percentage_sensor(
        key="zeit_kesseluberhitzung_10_abbrande_prozent",
        node_id="22065T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:alert-circle-check-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "zeit_kesseluberhitzung_gesamt_std": create_operating_hours_sensor(
        key="zeit_kesseluberhitzung_gesamt_std",
        node_id="22066T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:timer-alert",
    ),
    "zeit_kesseluberhitzung_gesamt_prozent": create_percentage_sensor(
        key="zeit_kesseluberhitzung_gesamt_prozent",
        node_id="22067T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:alert-circle-check",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "stillstandszeit_soll": create_duration_sensor(
        key="stillstandszeit_soll",
        node_id="22068T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:timer-sand",
        hdg_formatter="iSTD",
        unit=UnitOfTime.HOURS,
    ),
    "kessel_warmemenge_gesamt": create_energy_sensor(
        key="kessel_warmemenge_gesamt",
        node_id="22069T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:lightning-bolt-circle",
        hdg_formatter="iMWH",
        unit=UnitOfEnergy.MEGA_WATT_HOUR,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "kessel_stillstandszeit": create_operating_hours_sensor(
        key="kessel_stillstandszeit",
        node_id="22070T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:timer-sand-complete",
    ),
    "angeforderte_temperatur_abnehmer": create_temp_sensor(
        key="angeforderte_temperatur_abnehmer",
        node_id="22098T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-alert",
    ),
    "puffer_temperatur_oben": create_temp_sensor(
        key="puffer_temperatur_oben",
        node_id="24000T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:coolant-temperature",
    ),
    "puffer_temperatur_mitte": create_temp_sensor(
        key="puffer_temperatur_mitte",
        node_id="24001T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:coolant-temperature",
    ),
    "puffer_temperatur_unten": create_temp_sensor(
        key="puffer_temperatur_unten",
        node_id="24002T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:coolant-temperature",
    ),
    "puffer_ladung_ein_temperatur": create_number_entity(
        key="puffer_ladung_ein_temperatur",
        node_id="4022T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:thermometer-chevron-up",
        setter_type="int",
        setter_min_val=0.0,
        setter_max_val=95.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
        entity_registry_enabled_default=False,
    ),
    "puffer_ladung_aus_temperatur": create_number_entity(
        key="puffer_ladung_aus_temperatur",
        node_id="4024T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:thermometer-chevron-down",
        setter_type="int",
        setter_min_val=0.0,
        setter_max_val=95.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
        entity_registry_enabled_default=False,
    ),
    "puffer_status": create_enum_sensor(
        key="puffer_status",
        node_id="24015T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:propane-tank-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "puffer_umladesystem": create_enum_sensor(
        key="puffer_umladesystem",
        node_id="24011T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:sync-circle",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "puffer_umladung_quelle": create_temp_sensor(
        key="puffer_umladung_quelle",
        node_id="24027T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer",
    ),
    "puffer_energie_max": create_energy_sensor(
        key="puffer_energie_max",
        node_id="24016T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:battery-arrow-up",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=None,
    ),
    "puffer_energie_aktuell": create_energy_sensor(
        key="puffer_energie_aktuell",
        node_id="24017T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:lightning-bolt",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.TOTAL,
    ),
    "puffer_ladezustand_alt": create_percentage_sensor(
        key="puffer_ladezustand_alt",
        node_id="24019T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:battery-70",
        ha_device_class=SensorDeviceClass.BATTERY,
    ),
    "puffer_energie_gesamt_zahler": create_energy_sensor(
        key="puffer_energie_gesamt_zahler",
        node_id="24020T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:counter",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "puffer_energie_ist": create_energy_sensor(
        key="puffer_energie_ist",
        node_id="24021T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:battery-heart-variant",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.MEASUREMENT,
        ha_device_class=None,
    ),
    "puffer_energie_aufnehmbar": create_energy_sensor(
        key="puffer_energie_aufnehmbar",
        node_id="24022T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:battery-plus-variant",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.MEASUREMENT,
        ha_device_class=None,
    ),
    "puffer_ladezustand": create_percentage_sensor(
        key="puffer_ladezustand",
        node_id="24023T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:battery-charging-70",
        ha_device_class=SensorDeviceClass.BATTERY,
    ),
    "puffer_vorlauf_extern": create_temp_sensor(
        key="puffer_vorlauf_extern",
        node_id="24098T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:thermometer-chevron-up",
    ),
    "puffer_rucklauf_extern": create_temp_sensor(
        key="puffer_rucklauf_extern",
        node_id="24099T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:thermometer-chevron-down",
    ),
    "puffer_2_temperatur_oben": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_temperatur_oben",
        node_id="24100T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:coolant-temperature",
    ),
    "puffer_2_temperatur_mitte": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_temperatur_mitte",
        node_id="24101T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:coolant-temperature",
    ),
    "puffer_2_temperatur_unten": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_temperatur_unten",
        node_id="24102T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:coolant-temperature",
    ),
    "puffer_2_ladung_ein_temperatur": create_number_entity(
        entity_registry_enabled_default=False,
        key="puffer_2_ladung_ein_temperatur",
        node_id="4122T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:thermometer-chevron-up",
        setter_type="int",
        setter_min_val=0.0,
        setter_max_val=95.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
    ),
    "puffer_2_ladung_aus_temperatur": create_number_entity(
        entity_registry_enabled_default=False,
        key="puffer_2_ladung_aus_temperatur",
        node_id="4124T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:thermometer-chevron-down",
        setter_type="int",
        setter_min_val=0.0,
        setter_max_val=95.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
    ),
    "puffer_2_status": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_status",
        node_id="24115T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:propane-tank-outline",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "puffer_2_energie_max": create_energy_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_energie_max",
        node_id="24116T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:battery-arrow-up",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=None,
    ),
    "puffer_2_energie_aktuell": create_energy_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_energie_aktuell",
        node_id="24117T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:lightning-bolt",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.TOTAL,
    ),
    "puffer_2_ladezustand_alt": create_percentage_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_ladezustand_alt",
        node_id="24119T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:battery-70",
        ha_device_class=SensorDeviceClass.BATTERY,
    ),
    "puffer_2_energie_gesamt_zahler": create_energy_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_energie_gesamt_zahler",
        node_id="24120T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:counter",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "puffer_2_energie_ist": create_energy_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_energie_ist",
        node_id="24121T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:battery-heart-variant",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.MEASUREMENT,
        ha_device_class=None,
    ),
    "puffer_2_energie_aufnehmbar": create_energy_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_energie_aufnehmbar",
        node_id="24122T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:battery-plus-variant",
        hdg_formatter="iKWH",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        ha_state_class=SensorStateClass.MEASUREMENT,
        ha_device_class=None,
    ),
    "puffer_2_ladezustand": create_percentage_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_ladezustand",
        node_id="24123T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:battery-charging-70",
        ha_device_class=SensorDeviceClass.BATTERY,
    ),
    "puffer_2_vorlauf_extern": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_vorlauf_extern",
        node_id="24198T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:thermometer-chevron-up",
    ),
    "puffer_2_rucklauf_extern": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="puffer_2_rucklauf_extern",
        node_id="24199T",
        polling_group=POLLING_GROUP_2_KEY,
        icon="mdi:thermometer-chevron-down",
    ),
    "ww1_temperatur_ist": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="ww1_temperatur_ist",
        node_id="28000T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer",
    ),
    "ww1_temperatur_vorlauf_solar_ist": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="ww1_temperatur_vorlauf_solar_ist",
        node_id="28003T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:solar-power-variant",
    ),
    "ww1_ladungspumpe_status_text": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="ww1_ladungspumpe_status_text",
        node_id="28004T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:pump",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "ww1_erhitzen_an_schwelle": create_number_entity(
        entity_registry_enabled_default=False,
        key="ww1_erhitzen_an_schwelle",
        node_id="8021T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-chevron-up",
        setter_type="int",
        setter_min_val=10.0,
        setter_max_val=60.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
        ha_state_class=SensorStateClass.MEASUREMENT,
    ),
    "ww1_erhitzen_aus_schwelle": create_number_entity(
        entity_registry_enabled_default=False,
        key="ww1_erhitzen_aus_schwelle",
        node_id="8022T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-chevron-down",
        setter_type="int",
        setter_min_val=20.0,
        setter_max_val=70.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
        ha_state_class=SensorStateClass.MEASUREMENT,
    ),
    "ww1_angeforderte_temperatur_status": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="ww1_angeforderte_temperatur_status",
        node_id="28099T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-plus",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "ww2_temperatur_ist": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="ww2_temperatur_ist",
        node_id="28100T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer",
    ),
    "ww2_temperatur_vorlauf_solar_ist": create_temp_sensor(
        entity_registry_enabled_default=False,
        key="ww2_temperatur_vorlauf_solar_ist",
        node_id="28103T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:solar-power-variant",
    ),
    "ww2_ladungspumpe_status_text": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="ww2_ladungspumpe_status_text",
        node_id="28104T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:pump",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "ww2_erhitzen_an_schwelle": create_number_entity(
        entity_registry_enabled_default=False,
        key="ww2_erhitzen_an_schwelle",
        node_id="8121T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-chevron-up",
        setter_type="int",
        setter_min_val=10.0,
        setter_max_val=60.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
        ha_state_class=SensorStateClass.MEASUREMENT,
    ),
    "ww2_erhitzen_aus_schwelle": create_number_entity(
        entity_registry_enabled_default=False,
        key="ww2_erhitzen_aus_schwelle",
        node_id="8122T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-chevron-down",
        setter_type="int",
        setter_min_val=20.0,
        setter_max_val=70.0,
        setter_step=1.0,
        ha_device_class=SensorDeviceClass.TEMPERATURE,
        ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        hdg_formatter="iTEMP",
        ha_state_class=SensorStateClass.MEASUREMENT,
    ),
    "ww2_angeforderte_temperatur_status": create_enum_sensor(
        entity_registry_enabled_default=False,
        key="ww2_angeforderte_temperatur_status",
        node_id="28199T",
        polling_group=POLLING_GROUP_1_KEY,
        icon="mdi:thermometer-plus",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "solar_kollektortemperatur": _with_group(
        create_temp_sensor(
            entity_registry_enabled_default=False,
            key="solar_kollektortemperatur",
            node_id="29000T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:solar-panel-large",
        ),
        "solar",
    ),
    "solar_pumpe_prozent": _with_group(
        create_percentage_sensor(
            entity_registry_enabled_default=False,
            key="solar_pumpe_prozent",
            node_id="29003T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:pump",
        ),
        "solar",
    ),
    "solar_pumpe_status_text": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_pumpe_status_text",
            node_id="29007T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:pump",
            entity_category=EntityCategory.DIAGNOSTIC,
        ),
        "solar",
    ),
    "solar_ertrag_gesamt": _with_group(
        create_energy_sensor(
            entity_registry_enabled_default=False,
            key="solar_ertrag_gesamt",
            node_id="29011T",
            polling_group=POLLING_GROUP_5_KEY,
            icon="mdi:solar-power",
            hdg_formatter="iKWH",
            unit=UnitOfEnergy.KILO_WATT_HOUR,
            ha_state_class=SensorStateClass.TOTAL_INCREASING,
        ),
        "solar",
    ),
    "solar_aktive_zone": _with_group(
        create_temp_sensor(
            entity_registry_enabled_default=False,
            key="solar_aktive_zone",
            node_id="29001T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:coolant-temperature",
        ),
        "solar",
    ),
    "solar_zone1_temperatur": _with_group(
        create_temp_sensor(
            entity_registry_enabled_default=False,
            key="solar_zone1_temperatur",
            node_id="29004T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:coolant-temperature",
        ),
        "solar",
    ),
    "solar_zone2_temperatur": _with_group(
        create_temp_sensor(
            entity_registry_enabled_default=False,
            key="solar_zone2_temperatur",
            node_id="29005T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:coolant-temperature",
        ),
        "solar",
    ),
    "solar_zone3_temperatur": _with_group(
        create_temp_sensor(
            entity_registry_enabled_default=False,
            key="solar_zone3_temperatur",
            node_id="29006T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:coolant-temperature",
        ),
        "solar",
    ),
    "solar_system_auswahl": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_system_auswahl",
            node_id="9020T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:solar-panel",
        ),
        "solar",
    ),
    "solar_pumpe_ein_differenztemperatur": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_pumpe_ein_differenztemperatur",
            node_id="9021T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-chevron-up",
            setter_type="int",
            setter_min_val=1.0,
            setter_max_val=50.0,
            setter_step=1.0,
            ha_native_unit_of_measurement=UnitOfTemperature.KELVIN,
            hdg_formatter="iKELV",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_kollektoruberhitzungsschutz": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_kollektoruberhitzungsschutz",
            node_id="9022T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-alert",
            setter_type="int",
            setter_min_val=80.0,
            setter_max_val=200.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_umschaltung_zone_1_2_referenztemperatur": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_umschaltung_zone_1_2_referenztemperatur",
            node_id="9023T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:swap-vertical",
            setter_type="int",
            setter_min_val=0.0,
            setter_max_val=100.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_umschaltung_zone_2_3_referenztemperatur": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_umschaltung_zone_2_3_referenztemperatur",
            node_id="9024T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:swap-vertical",
            setter_type="int",
            setter_min_val=0.0,
            setter_max_val=100.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.TEMPERATURE,
            ha_native_unit_of_measurement=UnitOfTemperature.CELSIUS,
            hdg_formatter="iTEMP",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_solarpumpe": _with_group(
        create_general_sensor(
            entity_registry_enabled_default=False,
            key="solar_solarpumpe",
            node_id="9038T",
            polling_group=POLLING_GROUP_4_KEY,
            hdg_data_type="2",
            parse_as_type="float",
            icon="mdi:pump",
        ),
        "solar",
    ),
    "solar_temperaturspreizung_soll": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_temperaturspreizung_soll",
            node_id="9040T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:delta",
            setter_type="int",
            setter_min_val=2.0,
            setter_max_val=20.0,
            setter_step=1.0,
            ha_native_unit_of_measurement=UnitOfTemperature.KELVIN,
            hdg_formatter="iKELV",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_drehzahl_minimum": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_drehzahl_minimum",
            node_id="9041T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:speedometer-slow",
            setter_type="int",
            setter_min_val=10.0,
            setter_max_val=100.0,
            setter_step=1.0,
            ha_native_unit_of_measurement=PERCENTAGE,
            hdg_formatter="iPERC",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_drehzahl_maximum": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_drehzahl_maximum",
            node_id="9042T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:speedometer",
            setter_type="int",
            setter_min_val=10.0,
            setter_max_val=100.0,
            setter_step=1.0,
            ha_native_unit_of_measurement=PERCENTAGE,
            hdg_formatter="iPERC",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_minimale_pause_laufzeit": _with_group(
        create_number_entity(
            entity_registry_enabled_default=False,
            key="solar_minimale_pause_laufzeit",
            node_id="9043T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:timer-cog-outline",
            setter_type="int",
            setter_min_val=10.0,
            setter_max_val=200.0,
            setter_step=1.0,
            ha_device_class=SensorDeviceClass.DURATION,
            ha_native_unit_of_measurement=UnitOfTime.SECONDS,
            hdg_formatter="iSEK",
            ha_state_class=SensorStateClass.MEASUREMENT,
        ),
        "solar",
    ),
    "solar_zone_1": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_zone_1",
            node_id="9080T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-lines",
        ),
        "solar",
    ),
    "solar_zone_2": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_zone_2",
            node_id="9081T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-lines",
        ),
        "solar",
    ),
    "solar_zone_3": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_zone_3",
            node_id="9082T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:thermometer-lines",
        ),
        "solar",
    ),
    "solar_invertierung_ventil_1_aktivieren": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_invertierung_ventil_1_aktivieren",
            node_id="9086T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:valve-check",
        ),
        "solar",
    ),
    "solar_invertierung_ventil_2_aktivieren": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_invertierung_ventil_2_aktivieren",
            node_id="9087T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:valve-check",
        ),
        "solar",
    ),
    "solar_solaranlage": _with_group(
        create_enum_sensor(
            entity_registry_enabled_default=False,
            key="solar_solaranlage",
            node_id="9099T",
            polling_group=POLLING_GROUP_4_KEY,
            icon="mdi:solar-power-variant-outline",
        ),
        "solar",
    ),
    "lager_pelletverbrauch_insgesamt": create_mass_sensor(
        entity_registry_enabled_default=False,
        key="lager_pelletverbrauch_insgesamt",
        node_id="21005T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:chart-histogram",
        hdg_formatter="iT",
        unit=UNIT_MASS_TONNES,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "lager_verbrauch_seit_fuellung": create_mass_sensor(
        entity_registry_enabled_default=False,
        key="lager_verbrauch_seit_fuellung",
        node_id="21007T",
        polling_group=POLLING_GROUP_5_KEY,
        icon="mdi:chart-timeline-variant",
        hdg_formatter="iKG",
        unit=UnitOfMass.KILOGRAMS,
        ha_state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "lager_letzte_fuellung": create_general_sensor(
        entity_registry_enabled_default=False,
        key="lager_letzte_fuellung",
        node_id="21008T",
        polling_group=POLLING_GROUP_5_KEY,
        hdg_data_type="4",
        parse_as_type="text",
        icon="mdi:calendar-clock",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    "externe_warmequelle_betriebsart": _with_group(
        create_select_entity(
            key="externe_warmequelle_betriebsart",
            node_id="25001T",
            polling_group=POLLING_GROUP_2_KEY,
            icon="mdi:fire",
            options=EXT_WQ_OPERATING_MODE_OPTIONS,
            uppercase_value=True,
            entity_registry_enabled_default=False,
        ),
        "ext_wq",
    ),
    "externe_warmequelle_temperatur": _with_group(
        create_temp_sensor(
            entity_registry_enabled_default=False,
            key="externe_warmequelle_temperatur",
            node_id="25006T",
            polling_group=POLLING_GROUP_1_KEY,
            icon="mdi:thermometer",
        ),
        "ext_wq",
    ),
}

_PREFIX_GROUP_MAP: Final[list[tuple[str, str]]] = [
    ("puffer_2_", "puffer_2"),
    ("ww1_", "ww1"),
    ("ww2_", "ww2"),
    ("lager_", "lager"),
]

for _k, _defn in SENSOR_DEFINITIONS.items():
    for _prefix, _group in _PREFIX_GROUP_MAP:
        if _k.startswith(_prefix):
            _defn["component_group"] = _group
            break

for _k in FEUERUNG_ENTITY_KEYS:
    _defn = SENSOR_DEFINITIONS[_k]
    assert not _defn.get("component_group"), f"{_k} already grouped"
    _defn["component_group"] = "feuerung"

# Import-time guard: a component_group must be a known option key, else the
# options-driven enabled-default resolution silently misses it.
for _k, _defn in SENSOR_DEFINITIONS.items():
    if (group := _defn.get("component_group")) and group not in COMPONENT_GROUP_OPTIONS:
        raise ValueError(f"Definition {_k!r} has unknown component_group {group!r}")
