Arduino
=======

.. code:: ini

   framework = arduino

There are several Arduino cores for WCH's chips, each covering a different set of them. Every
board has a default core; ``board_build.core`` selects another:

.. list-table::
   :header-rows: 1
   :widths: 18 40 42

   * - ``board_build.core``
     - Core
     - Chips
   * - ``openwch``
     - `openwch/arduino_core_ch32 <https://github.com/openwch/arduino_core_ch32>`__, WCH's official core
     - CH32V003, V006, V103, V203, V303, V307, V407, V467, X035, L103 (default for these)
   * - ``ch32-community``
     - `ch32-community/arduino_core_ch32 <https://github.com/ch32-community/arduino_core_ch32>`__,
       a community fork of WCH's core with more chips
     - CH32V002, V006, M007, X033, CH32V003 in the A4M6 and J4M6 packages, Adafruit Metro
       CH32V407/V467, XPU Labs Petros CH32V467 (default for these), and the openwch chips
   * - ``uiap_hid``
     - `UIAPduino HID core <https://github.com/tarosay/arduino_core_ch32>`__
     - UIAPduino Pro Micro CH32V003, with USB HID and WebHID
   * - ``ch32h4``
     - `ArduinoCore-CH32H4 <https://github.com/Community-PIO-CH32V/ArduinoCore-CH32H4>`__
     - CH32H417 (``ch32h417qeu6_evt_r0``)
   * - ``deqingsun``
     - `DeqingSun/arduino_core_ch32 <https://github.com/DeqingSun/arduino_core_ch32>`__,
       Deqing Sun's fork of WCH's core (CH582 and CH583 in
       `our fork <https://github.com/Community-PIO-CH32V/arduino_core_ch32/tree/pio/deqingsun-ch57x>`__)
     - CH570, CH572, CH573, CH582 and CH583 (default for these)

The *Frameworks* lists on :doc:`/hardware/boards` show which boards have Arduino support.

The former ``ch32v`` (ArduinoCore-CH32V) and ``ch32v003`` (arduino-wch32v003) cores are no
longer supported; use ``openwch`` or ``ch32-community`` instead.

.. code:: ini

   [env:genericCH32V203C8T6]
   platform = ch32v
   board = genericCH32V203C8T6
   framework = arduino
   ; optional, openwch is the default for this chip
   board_build.core = ch32-community

The cores use the clock settings of the board (see :doc:`/usage/clock`) and, for the
openwch and ch32-community cores, the board's flash and RAM sizes (see :doc:`/usage/memory`).

USB with Adafruit TinyUSB
-------------------------

The openwch and ch32-community cores can use the `Adafruit TinyUSB <https://github.com/adafruit/Adafruit_TinyUSB_Arduino>`__
library for USB devices (CDC serial, HID, MSC, MIDI, ...) on the chips with USB:

.. code:: ini

   board_build.core = openwch
   build_flags = -D PIO_FRAMEWORK_ARDUINO_USBD

See the `blinky-arduino-tinyusb <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/blinky-arduino-tinyusb>`__
and `tinyusb-arduino <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/tinyusb-arduino>`__ examples.

CH570, CH572, CH573, CH582 and CH583
------------------------------------

Deqing Sun's fork of WCH's core is the Arduino core for the CH572 and CH573 (the
``genericCH572*`` and ``genericCH573*`` boards). The CH570 boards use its CH572 files: the
CH570 is a CH572 without BLE. The CH582 and CH583 (``genericCH582F``, ``genericCH582M``,
``genericCH583M``) are supported in our fork of the core, with one variant per package:
QFN28 (CH582F, the pins of the CH573F) and QFN48 (CH582M, CH583M, PA0–PA15 and PB0–PB23).
The CH581 isn't supported. The core clocks the chips at 60 MHz, whatever the board's
``f_cpu``, and has no ``LED_BUILTIN``. Its libraries:

- ``SimpleUsbSerial``: USB CDC serial as ``SerialUSB`` (also on the CH58x)
- ``CH573BlePeripheral``, ``CH58xBlePeripheral``: BLE peripheral with the BLEPeripheral API on WCH's
  TMOS stack. After ``startBle()`` the stack runs ``loop()`` every 20 ms. See the
  `ble-peripheral-arduino-ch58x <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/ble-peripheral-arduino-ch58x>`__
  example.
- ``CH572BlePeripheral``: the CH572's TMOS BLE stack with WCH's API (not on the CH570)
- ``CH572RF``: WCH's proprietary 2.4 GHz RF protocol

Sketches are uploaded over USB with WCH's bootloader (``upload_protocol = isp``; hold the boot
button while plugging the board in, the bootloader leaves after a short time without a
connection) or with a WCH-Link. See the
`usb-serial-arduino-ch5xx <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/usb-serial-arduino-ch5xx>`__
example.

UIAPduino Pro Micro
-------------------

The ``uiap_hid`` core makes the CH32V003 a USB HID device (keyboard, mouse, WebHID) with the
rv003usb software USB stack. The Arduino IDE's *Tools* menu options are ``platformio.ini``
options:

.. code:: ini

   board = UIAPduino_Pro_Micro_CH32V003_v1dot4
   framework = arduino
   board_build.core = uiap_hid
   board_build.uiap.usb = webhid     ; webhid | kbd | kbdweb | terminal | nousb
   board_build.uiap.serial = none    ; none (UIAPSerial) | uart1 (HardwareSerial Serial)
   board_build.uiap.pwm = default    ; default (TIM2 on pin 2) | remap3 (pins 9/15/16)
   board_build.uiap.rtlib = none     ; none (ch32fun) | nano (newlib nano)

To upload, hold the board's button while plugging it in; ``minichlink`` then reaches the
USB bootloader. See the
`webhid-arduino-uiapduino <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/webhid-arduino-uiapduino>`__ example.

Adafruit Metro CH32V407 / CH32V467
----------------------------------

The two Metro boards (``adafruit_metro_ch32v407``, ``adafruit_metro_ch32v467``) share the
ch32-community core's ``CH32V4x7/ADAFRUIT_METRO`` variant: the same pins and a 25 MHz
crystal, with a CH32V407RET6 or CH32V467RET6. They ship with the TinyUF2 bootloader in the
first 32 KB of the flash, so sketches are linked at 0x8000 (480 KB) and uploaded as UF2
(see :doc:`/usage/uploading`). ``Serial`` is USB CDC through TinyUSB; ``Serial1`` is on D0/D1.

The CPU runs at 100 MHz, from the 200 MHz PLL with HCLK divided by 2, which ``Wire`` (the I3C
controller in I2C mode) needs. 200 MHz works without ``Wire``:

.. code:: ini

   board = adafruit_metro_ch32v407
   framework = arduino
   ; optional, 100 MHz is the default
   board_build.f_cpu = 200000000L

A WCH-LinkE on SWIO (PA13) is needed for debugging and for installing the bootloader on a
blank board; the variant's
`README <https://github.com/ch32-community/arduino_core_ch32/tree/main/variants/CH32V4x7/ADAFRUIT_METRO>`__
describes that and the ``Wire`` limits.

XPU Labs Petros CH32V467
------------------------

The board (``xpulabs_petros_ch32v467``) uses the ch32-community core's
``CH32V4x7/XPULABS_PETROS_CH32V467`` variant, with all GPIOs of the QFN68 package.
``Serial`` is USART1 (PA9/PA10), the serial port of the on-board WCH-LinkE.
``LED_BUILTIN`` is the Ethernet socket's orange LED (PE8).

Arduino runs the board at 100 MHz, which ``Wire`` (the I3C controller in I2C mode, PB11 SDA,
PB10 SCL) needs; the other frameworks run it at 200 MHz. 200 MHz works without ``Wire``:

.. code:: ini

   board = xpulabs_petros_ch32v467
   framework = arduino
   ; optional, 100 MHz is the default
   board_build.f_cpu = 200000000L

The variant's
`README <https://github.com/ch32-community/arduino_core_ch32/tree/main/variants/CH32V4x7/XPULABS_PETROS_CH32V467>`__
has the pin table.

CH32H417
--------

The ``ch32h4`` core supports uploads over the network (``upload_protocol = espota``) and a
LittleFS filesystem: files in the project's ``data/`` folder become an image with
``pio run -t buildfs`` and are written with ``pio run -t uploadfs``. See
:doc:`/usage/uploading`.

Toolchain
---------

On Intel Macs, Arduino projects are built with the xPack GCC, because the linker of WCH's
GCC 8 rejects the cores' linker scripts; see :doc:`/usage/toolchains`.
