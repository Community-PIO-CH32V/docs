"""gen_examples.py <platform-ch32v checkout> <output .rst>

Writes the "Examples" page from the platform's examples/ folder: framework and
boards come from each example's platformio.ini, the description from the table
below (or, for a new example without an entry, from the comment at the top of
its platformio.ini). Run by Read the Docs before every build, like gen_boards.py.
"""
import configparser
import glob
import os
import re
import sys

DESCRIPTIONS = {
    "adc-cpu-temp-none-os": "Reads the chip's internal temperature sensor with the ADC.",
    "adc-simple-none-os": "Reads an analog input with the ADC.",
    "baremetal-ch32v003": "CH32V003 without any framework: startup code, linker script and register access in the project.",
    "baremetal-ch32v003-blinky": "Blinky for the CH32V003 without any framework.",
    "ble-hid-ch32v208": "Bluetooth LE HID device (keyboard) on the CH32V208.",
    "ble-hid-ch572": "Bluetooth LE HID device on the CH572.",
    "ble-hid-ch59x": "Bluetooth LE HID device on the CH59x.",
    "ble-usb-cdc-ch58x": "Bluetooth LE peripheral with a USB CDC serial port on the CH58x.",
    "blinky-arduino": "Blinky with the openwch Arduino core, for many CH32 chips.",
    "blinky-arduino-ch32-community": "Blinky with the ch32-community Arduino core (V002, V006, M007, X033, ...).",
    "blinky-arduino-ch32v003": "Blinky on the CH32V003 with the default Arduino core.",
    "blinky-arduino-ch32v307": "Blinky with the CH32V Arduino core on the CH32V307.",
    "blinky-arduino-tinyusb": "Blinky plus a USB CDC serial port through Adafruit TinyUSB (Arduino).",
    "blinky-ch32fun": "Blinky with ch32fun, for many chips.",
    "blinky-ch32fun-ch5xx": "Blinky with ch32fun on the CH5xx chips.",
    "blinky-cpp-none-os": "Blinky in C++ with the NoneOS SDK (global constructors, classes).",
    "blinky-freertos": "Blinking tasks with FreeRTOS.",
    "blinky-freertos-ch58x-ch59x": "Blinking tasks with FreeRTOS on the CH58x and CH59x.",
    "blinky-freertos-h41x-dual": "FreeRTOS on both cores of the CH32H41x (one environment per core).",
    "blinky-none-os": "Blinky with the NoneOS SDK, for many chips.",
    "blinky-none-os-ch5xx": "Blinky with the NoneOS SDK on the CH5xx chips.",
    "blinky-none-os-ch6xx": "Blinky with the NoneOS SDK on the CH641 and CH643.",
    "blinky-none-os-h41x-dual": "Blinky on both cores of the CH32H41x with the NoneOS SDK.",
    "ch32fun-blink": "The ch32fun blink example.",
    "ch32fun-oled": "SSD1306 OLED display over I2C with ch32fun.",
    "ch32fun-rv003usb-composite-hid": "Software USB (rv003usb) on the CH32V003: a composite HID keyboard and mouse.",
    "hello-world-harmony-liteos": "Hello world tasks with Huawei LiteOS.",
    "hello-world-harmony-liteos-ch5xx": "Hello world tasks with Huawei LiteOS on the CH5xx.",
    "hello-world-rt-thread": "Hello world threads with RT-Thread Nano.",
    "hello-world-rt-thread-ch5xx": "Hello world threads with RT-Thread Nano on the CH5xx.",
    "hello-world-rt-thread-h41x-dual": "RT-Thread on both cores of the CH32H41x.",
    "hello-world-tencent-os": "Hello world tasks with TencentOS Tiny.",
    "sdi-printf-ch32v003": "printf over the debug interface (SDI) of the CH32V003, no UART needed.",
    "tinyusb-arduino": "USB devices with Adafruit TinyUSB in the Arduino framework.",
    "uart-printf-none-os": "printf over a UART with the NoneOS SDK.",
    "usb-cdc-wch32v307-none-os": "USB CDC serial port on the CH32V307 with the NoneOS SDK.",
    "usb-pd-none-os": "USB Power Delivery sink with the NoneOS SDK.",
    "usb-pd-none-os-ch641": "USB Power Delivery on the CH641.",
    "usb-pdf-logger-none-os-ch592": "USB PD message logger on the CH592.",
    "webhid-arduino-uiapduino": "WebHID, keyboard and mouse on the UIAPduino Pro Micro CH32V003 (UIAPduino HID core).",
    "webserver-ch32h417-none-os": "Ethernet web server on the CH32H417 with the NoneOS SDK.",
    "webserver-ch32v307-none-os": "Ethernet web server on the CH32V307 (built-in 10M PHY) with the NoneOS SDK.",
    "zephyr-blink": "Blinky with the Zephyr RTOS.",
}

FRAMEWORK_TITLES = [
    ("noneos-sdk", "NoneOS SDK"),
    ("arduino", "Arduino"),
    ("ch32fun", "ch32fun"),
    ("freertos", "FreeRTOS"),
    ("rt-thread", "RT-Thread"),
    ("harmony-liteos", "Huawei LiteOS"),
    ("tencent-os", "TencentOS"),
    ("zephyr", "Zephyr"),
    ("", "Without a framework"),
]

REPO = "https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/"


def header_comment(text):
    """The comment at the top of a platformio.ini, unless it is PlatformIO's template."""
    lines = []
    for line in text.splitlines():
        if not line.startswith(";"):
            break
        lines.append(line.lstrip("; ").rstrip())
    comment = " ".join(l for l in lines if l)
    if not comment or "PlatformIO Project Configuration File" in comment:
        return ""
    return comment


def main(platform_dir, out):
    examples = []
    for ini in sorted(glob.glob(os.path.join(platform_dir, "examples", "*", "platformio.ini"))):
        name = os.path.basename(os.path.dirname(ini))
        with open(ini, encoding="utf-8") as fp:
            text = fp.read()
        cp = configparser.ConfigParser(inline_comment_prefixes=(";", "#"), strict=False, interpolation=None)
        cp.read_string(text)
        framework, boards = "", []
        for section in cp.sections():
            if not (section == "env" or section.startswith("env:")):
                continue
            framework = cp[section].get("framework", framework).strip() or framework
            board = cp[section].get("board", "").strip()
            if board and board not in boards:
                boards.append(board)
        framework = framework.split(",")[0].strip()
        if framework == "ch32v003fun":
            framework = "ch32fun"
        desc = DESCRIPTIONS.get(name) or header_comment(text) or name
        examples.append(dict(name=name, framework=framework, boards=boards, desc=desc))

    lines = [
        ".. This file is generated by tools/gen_examples.py from the platform's examples/ folder. Do not edit.",
        "",
        "Examples",
        "========",
        "",
        "The platform comes with %d example projects, in the `examples folder <%s>`__" % (len(examples), REPO.rstrip("/")),
        "of the platform repository. To try one, open the folder in VS Code (*File > Open Folder*),",
        "or copy it and run ``pio run`` in it. Most examples have one environment per board;",
        "build a single one with ``pio run -e <environment>``.",
        "",
        "In PlatformIO Home, the examples are also listed under *Platforms > WCH CH32V > Examples*,",
        "where *Import* copies one into a new project.",
        "",
    ]
    known = [f for f, _ in FRAMEWORK_TITLES]
    for fw, title in FRAMEWORK_TITLES:
        members = [e for e in examples if e["framework"] == fw or (fw == "" and e["framework"] not in known)]
        if not members:
            continue
        lines += [title, "-" * len(title), ""]
        for e in members:
            boards = ", ".join("``%s``" % b for b in e["boards"][:6])
            if len(e["boards"]) > 6:
                boards += " and %d more" % (len(e["boards"]) - 6)
            lines += ["`%s <%s%s>`__" % (e["name"], REPO, e["name"]),
                      "   %s" % e["desc"]]
            if boards:
                lines += ["", "   Boards: %s" % boards]
            lines += [""]
    with open(out, "w", encoding="utf-8", newline="\n") as fp:
        fp.write("\n".join(lines))
    print("wrote %s (%d examples)" % (out, len(examples)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
