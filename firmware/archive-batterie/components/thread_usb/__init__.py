"""Appairage Thread par le port USB natif (voir protocol.h). Outil cote ordinateur : reseau.py."""
import esphome.codegen as cg
from esphome.components.logger import request_console
import esphome.config_validation as cv
from esphome.const import CONF_ID

DEPENDENCIES = ["logger", "openthread"]
ThreadUsb = cg.esphome_ns.namespace("thread_usb").class_("ThreadUsb", cg.Component)
CONFIG_SCHEMA = cv.Schema({cv.GenerateID(): cv.declare_id(ThreadUsb)}).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    request_console(640)  # la plus longue ligne fait 529 octets
