Development Boards
==================

Besides the generic chip definitions, the platform has definitions for these boards. Any other
board works with the generic definition of its chip (e.g. ``genericCH32V203C8T6``); only
the default clock source and upload method may need to be set (see :doc:`/usage/clock`
and :doc:`/usage/uploading`).

WCH evaluation boards
---------------------

WCH's "EVT" boards come with the chips' evaluation kits and are sold on AliExpress and
LCSC, often together with a WCH-LinkE.

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Board
     - ID
     - Notes
   * - CH32V003F4P6-EVT-R0
     - ``ch32v003f4p6_evt_r0``
     - 1-wire debug on PD1; UART TX on PD5.
   * - CH32V203C8T6-EVT-R0
     - ``ch32v203c8t6_evt_r0``
     -
   * - CH32V307 EVT (SCDZ)
     - ``ch32v307_evt``
     - With Ethernet. Not WCH's own, but close to it.
   * - CH32X035C8T6/F8U6/G8U6-EVT-R0
     - ``ch32x035c8t6_evt_r0``, ``ch32x035f8u6_evt_r0``, ``ch32x035g8u6_evt_r0``
     - With USB PD.
   * - CH32L103C8T6-EVT-R0
     - ``ch32l103c8t6_evt_r0``
     -
   * - CH32H417QEU6-R0
     - ``ch32h417qeu6_evt_r0``
     - Arduino (ch32h4 core); for the dual-core SDK projects see :doc:`ch32h41x`.

.. figure:: ../img/board_ch32v003_evt.jpg
   :width: 45%
   :alt: CH32V003F4P6-EVT-R0

   CH32V003F4P6-EVT-R0

.. figure:: ../img/board_ch32v203_evt.jpg
   :width: 45%
   :alt: CH32V203C8T6-EVT-R0

   CH32V203C8T6-EVT-R0

.. figure:: ../img/board_ch32v307_evt.jpg
   :width: 45%
   :alt: CH32V307 EVT

   CH32V307 EVT (SCDZ)

The EVT boards of chips with a BOOT0 pin (such as the CH32V10x, V20x, V30x and L103) have
BOOT0 and BOOT1 jumpers, or a *BOOT* button. Set both jumpers to GND to run the firmware:
with BOOT0 at 3.3 V, the chip starts its USB bootloader after every reset instead. Uploads
with the WCH-LinkE work in either position, so a firmware that uploads fine but never
starts is often only a BOOT0 jumper. The CH32V00x chips have no BOOT0 pin.

Third-party boards
------------------

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - Board
     - ID
     - Notes
   * - `Adafruit QT Py CH32V203 <https://www.adafruit.com/product/5996>`__
     - ``adafruit_qtpy_ch32v203``
     - Uploads through the USB bootloader (``isp``) by default: hold BOOT while plugging it in.
   * - `Adafruit Metro CH32V407 / CH32V467 <https://github.com/ch32-community/arduino_core_ch32/tree/main/variants/CH32V4x7/ADAFRUIT_METRO>`__
     - ``adafruit_metro_ch32v407``, ``adafruit_metro_ch32v467``
     - Rev A, with Ethernet, USB high speed and TinyUF2. Arduino only (ch32-community core);
       uploads as UF2 (``uf2``), see :doc:`/frameworks/arduino`.
   * - `BitTradeOne Suzuno32RV <https://www.github.com/verylowfreq/board_suzuno32rv>`__
     - ``suzuno32rv``
     - CH32V203; USB bootloader (``isp``) by default.
   * - `UIAPduino Pro Micro CH32V003 v1.4 <https://www.uiap.jp/uiapduino/pro-micro/ch32v003/v1dot4>`__
     - ``UIAPduino_Pro_Micro_CH32V003_v1dot4``
     - Uploads through its own USB bootloader with ``minichlink``, no probe needed. Has its own
       Arduino core with USB HID and WebHID (``board_build.core = uiap_hid``, see :doc:`/frameworks/arduino`).
   * - `USB PDMon <https://github.com/dragonlock2/kicadboards/tree/main/breakouts/usb_pdmon>`__
     - ``usb_pdmon_ch32x035g8u6``
     - CH32X035 USB PD monitor. No Zephyr support until Zephyr supports the CH32X035 (see
       :doc:`/frameworks/zephyr`).
   * - `XPU Labs Petros CH32V467 <https://www.analoglamb.com/products/petros-ch32v467-risc-v-dual-usb2-0-development-board>`__
     - ``xpulabs_petros_ch32v467``
     - CH32V467WEU6, 25 MHz crystal, Ethernet, two USB high speed ports. Uploads and debugs
       through its on-board WCH-LinkE, whose serial port is USART1 (PA9/PA10, Arduino's
       ``Serial``). Arduino uses the ch32-community core, at 100 MHz (the other frameworks:
       200 MHz), see :doc:`/frameworks/arduino`.

Boards with CH5xx chips
-----------------------

Boards with the Bluetooth chips (e.g. WeAct's CH573F and CH582F core boards) use the generic
definition of their chip, e.g. ``genericCH582F``. They are usually programmed through the
USB bootloader (``upload_protocol = isp``, hold BOOT while plugging in) or through the
2-wire debug interface with a WCH-LinkE; on many CH5xx chips, debugging has to be enabled
once in the option bytes with WCH's tools first.

Adding a board
--------------

Board definitions are JSON files in the platform's ``boards/`` folder, written by
``misc/scripts/gen_boarddefs.py``. To add one, add it to that script and open a pull request
(see :doc:`/help/contributing`). A project can also bring its own board definition in its
``boards/`` folder, see the
`PlatformIO documentation <https://docs.platformio.org/en/latest/platforms/creating_board.html>`__.
