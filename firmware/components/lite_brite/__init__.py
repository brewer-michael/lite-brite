"""lite-brite LED sign as an ESPHome external component.

ESPHome provides Wi-Fi, OTA, logging and the clock (sntp). The sign keeps its
own MQTT session, because Home Assistant leaves retained messages for it while
it deep-sleeps, and it publishes its own MQTT discovery (scripts, blueprint and
entities in homeassistant/ are unchanged).

Every option here becomes a define read by lb_config.h. The portable core
(firmware/lib/litebrite_core, unit-tested on the host) is added as a library.
"""

from pathlib import Path

import esphome.codegen as cg
from esphome.components import time as time_
from esphome.components.esp32 import include_builtin_idf_component
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_TIME_ID

CODEOWNERS = ["@brewer-michael"]
DEPENDENCIES = ["wifi"]

lite_brite_ns = cg.esphome_ns.namespace("lite_brite")
LiteBriteComponent = lite_brite_ns.class_("LiteBriteComponent", cg.Component)

CORE_LIB = Path(__file__).resolve().parents[2] / "lib" / "litebrite_core"

GPIO = cv.int_range(min=-1, max=48)  # -1 = not fitted
COLOR_ORDERS = ["RGB", "RBG", "GRB", "GBR", "BRG", "BGR"]

# option: (define, default). Strings and numbers are written as C literals.
OPTIONS = {
    "sign_id": ("LB_DEVICE_ID", "entryway"),
    "sign_name": ("LB_DEVICE_NAME", "Entryway sign"),
    "board_name": ("LB_BOARD_NAME", "XIAO-ESP32S3-rev4"),
    "topic_prefix": ("LB_TOPIC_PREFIX", "lite-brite"),
    "discovery_prefix": ("LB_DISCOVERY_PREFIX", "homeassistant"),
    "mqtt_broker": ("LB_MQTT_HOST", None),
    "mqtt_port": ("LB_MQTT_PORT", 1883),
    "mqtt_username": ("LB_MQTT_USER", ""),
    "mqtt_password": ("LB_MQTT_PASSWORD", ""),
    "led_max_ma": ("LB_LED_MAX_MA", 1000),
    "matrix_width": ("LB_MATRIX_WIDTH", 32),
    "matrix_height": ("LB_MATRIX_HEIGHT", 8),
    "matrix_column_major": ("LB_MATRIX_COLUMN_MAJOR", True),
    "matrix_serpentine": ("LB_MATRIX_SERPENTINE", True),
    "matrix_flip_x": ("LB_MATRIX_FLIP_X", False),
    "matrix_flip_y": ("LB_MATRIX_FLIP_Y", False),
    "led_data_pin": ("LB_PIN_LED_DATA", 4),
    "led_power_pin": ("LB_PIN_LED_POWER", 5),
    "led_power_active_high": ("LB_LED_POWER_ACTIVE_HIGH", True),
    "pir_pin": ("LB_PIN_PIR", 1),
    "pir_active_high": ("LB_PIR_ACTIVE_HIGH", True),
    "battery_pin": ("LB_PIN_VBAT", 2),
    "battery_divider": ("LB_VBAT_DIVIDER", 2.0),
    "usb_sense_pin": ("LB_PIN_VBUS", -1),
    "always_powered": ("LB_ALWAYS_POWERED", False),
}

VALIDATORS = {
    "sign_id": cv.All(cv.string_strict, cv.Length(min=1, max=32)),
    "sign_name": cv.string_strict,
    "board_name": cv.string_strict,
    "topic_prefix": cv.string_strict,
    "discovery_prefix": cv.string_strict,
    "mqtt_broker": cv.string_strict,
    "mqtt_port": cv.port,
    "mqtt_username": cv.string,
    "mqtt_password": cv.string,
    "led_max_ma": cv.int_range(min=100, max=10000),
    "matrix_width": cv.int_range(min=1, max=256),
    "matrix_height": cv.int_range(min=1, max=64),
    "battery_divider": cv.positive_float,
    "led_data_pin": GPIO,
    "led_power_pin": GPIO,
    "pir_pin": cv.int_range(min=-1, max=21),  # an RTC GPIO, so it can wake the chip
    "battery_pin": GPIO,
    "usb_sense_pin": GPIO,
}


def _option(key, default):
    validator = VALIDATORS.get(key, cv.boolean)
    if default is None:
        return cv.Required(key), validator
    return cv.Optional(key, default=default), validator


CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(LiteBriteComponent),
            cv.Optional(CONF_TIME_ID): cv.use_id(time_.RealTimeClock),
            cv.Optional("color_order", default="GRB"): cv.one_of(*COLOR_ORDERS, upper=True),
            **dict(_option(k, d) for k, (_, d) in OPTIONS.items()),
        }
    ).extend(cv.COMPONENT_SCHEMA),
    cv.only_on_esp32,
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

    for key, (define, _) in OPTIONS.items():
        value = config[key]
        if isinstance(value, bool):
            value = int(value)
        elif isinstance(value, float):
            value = cg.RawExpression(f"{value}f")
        cg.add_define(define, value)
    cg.add_define("LB_LED_COLOR_ORDER", cg.RawExpression(config["color_order"]))

    if CONF_TIME_ID in config:
        clock = await cg.get_variable(config[CONF_TIME_ID])
        cg.add(var.set_time(clock))

    # The sign talks MQTT through ESP-IDF's esp-mqtt client, which ESPHome
    # leaves out of builds unless a component asks for it.
    include_builtin_idf_component("mqtt")
    cg.add_library("litebrite_core", None, f"file://{CORE_LIB.as_posix()}")
