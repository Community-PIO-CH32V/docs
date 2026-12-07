WCH-Link Probes
===============

WCH's WCH-Link and WCH-LinkE are the debug probes for all chips of this platform. They
connect to the chip's debug interface, have a USB-serial converter for the chip's UART, and
can power the target with 3.3 V or 5 V. The WCH-LinkE is the newer, faster one and the only
one that can program the CH32V00x family; get that one.

The platform drives them with WCH's OpenOCD (``upload_protocol = wch-link``, the default),
with ``minichlink`` from ch32fun, or with ``wlink`` (see :doc:`/usage/uploading`).

Wiring
------

.. list-table::
   :header-rows: 1

   * - Probe pin
     - 1-wire chips (CH32V002 to V007, CH32M007)
     - 2-wire chips (all others)
   * - 3V3 (or 5V)
     - VDD
     - VDD
   * - GND
     - GND
     - GND
   * - SWDIO
     - SWIO (CH32V003: PD1)
     - SWDIO
   * - SWCLK
     - not connected
     - SWCLK
   * - TX / RX
     - UART RX / TX of the chip, for the serial monitor
     - UART RX / TX of the chip, for the serial monitor

The debug pins of each chip are in its datasheet. On most chips they can be reused as GPIOs;
if the firmware does that, the probe can no longer connect while it runs. See
:doc:`/help/troubleshooting` for how to recover.

RISC-V and ARM mode
-------------------

The WCH-LinkE can also be an ARM (SWD/CMSIS-DAP) probe. For WCH's RISC-V chips it must be in
RISC-V mode: its blue LED is off, and it enumerates as USB ID ``1a86:8010`` (``1a86:8012`` is
ARM mode). To switch, hold the *ModeS* button while plugging it in, or use WCH's
*WCH-LinkUtility*.

Firmware
--------

The OpenOCD version the platform uses needs a recent probe firmware (2.10 or later for the
WCH-Link, 2.11 or later for the WCH-LinkE). With an older one, uploads fail with:

.. code:: text

   Info : WCH-LinkE  mode:RV version 2.9
   ..
   ** Programming Started **
   Info : device id = 0xabc8abcd
   Error: error writing to flash at address 0x00000000 at offset 0x00000000
   embedded:startup.tcl:1162: Error: ** Programming Failed **

The version is shown at the start of every upload. To update the firmware, use

- `WCH-LinkUtility <https://www.wch.cn/downloads/WCH-LinkUtility_ZIP.html>`__ (Windows): connect, then
  *Target > Query Chip Info*; it offers the update.
- `MounRiver Studio <http://www.mounriver.com/download>`__ (Windows, Linux, macOS): it
  updates the probe when it connects to it.

Other probes
------------

ST-Link, J-Link and CMSIS-DAP probes cannot talk to WCH's debug interface. ``minichlink``
also supports a few home-made programmers for the 1-wire chips (see the
`ch32fun documentation <https://github.com/cnlohr/ch32fun>`__); the UIAPduino and other
boards with a minichlink-compatible bootloader need no probe at all.
