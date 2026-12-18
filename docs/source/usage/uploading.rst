Uploading
=========

``pio run -t upload`` (or *Upload* in VS Code) builds the firmware and writes it to the chip.
How, is chosen with ``upload_protocol``:

.. list-table::
   :header-rows: 1
   :widths: 18 30 52

   * - ``upload_protocol``
     - Tool
     - Hardware
   * - ``wch-link`` (default on most boards)
     - WCH's OpenOCD
     - WCH-Link(E) on the debug interface
   * - ``wlink`` (default on the CH32V208 and CH32H41x)
     - `wlink <https://github.com/ch32-rs/wlink>`__
     - WCH-Link(E) on the debug interface
   * - ``minichlink``
     - `minichlink <https://github.com/cnlohr/ch32fun/tree/master/minichlink>`__ (ch32fun)
     - WCH-LinkE, or a minichlink-compatible bootloader (UIAPduino)
   * - ``isp``
     - `wchisp <https://github.com/ch32-rs/wchisp>`__
     - The chip's USB bootloader, no probe
   * - ``uf2``
     - the platform
     - A UF2 bootloader's USB drive (Adafruit Metro CH32V407/V467)
   * - ``espota``
     - ``espota.py`` of the Arduino core
     - Over the network (Arduino ch32h4 core)
   * - ``custom``
     - your own command
     -

The upload tools are downloaded on the first use. The output of a build lists the protocols
the board supports (*AVAILABLE*).

WCH-Link(E) with OpenOCD (``wch-link``)
---------------------------------------

The default for nearly all boards, but not for the CH32V208 and CH32H41x. It writes the ``.elf`` file, verifies it and resets the chip:

.. image:: ../img/term_upload.svg
   :class: terminal
   :alt: Output of pio run -t upload with OpenOCD

The probe's firmware must be recent; see :doc:`/hardware/wch-link`. If several probes are
connected, OpenOCD takes the first one.

WCH's OpenOCD normally programs only as much flash as the chip's ESIG register reports
(160 KB of the CH32V208's 448 KB, 32 KB of the CH32V203G6's 224 KB) or its own table says
(900 KB of the CH32H41x's 960 KB). Everything above is skipped (``no flash bank found for
address ...``), and only the verify fails. On these chips (the CH32V208, the CH32H41x and the
Adafruit QT Py CH32V203) the upload and the debug server add ``wch_riscv unfreeze``, the option
MounRiver Studio calls "non-zero wait area", so OpenOCD writes all of the flash.
``wlink`` is still the default on the CH32V208: it resets the chip before writing (a running
Ethernet DMA can otherwise write into the new firmware) and it is faster.

When a project raises ``board_upload.maximum_size`` above the ESIG size, it needs the same
option. For example, a CH32V203C8 has 224 KB of flash (not in WCH's datasheet, but written,
verified and run on one), of which the ESIG reports 64 KB:

.. code:: ini

   [env:genericCH32V203C8T6]
   board_upload.maximum_size = 229376
   board_debug.openocd_unfreeze = yes

On the CH32H41x, WCH's OpenOCD lets the chip run for half a second between two separate
parts of an ``.elf`` file, with the firmware only half written. If that firmware switches
the clocks or goes to sleep (the Arduino core does both), writing the next part fails
with ``Read-Protect Status Currently Enabled`` and the WCH-Link has to be unplugged. So
on these chips the upload gives OpenOCD the ``.bin`` file, which is one piece, at the
firmware's start address. ``wlink`` is still the default there: it is about ten times
faster.

wlink
-----

.. code:: ini

   upload_protocol = wlink

``wlink`` writes the ``.elf`` file through the WCH-Link(E) without OpenOCD. It is the default
on the CH32V208, whose whole flash it can write, and on the CH32H41x (see above). Before writing, it resets the chip
and keeps it halted. That way nothing the old firmware started keeps running during the upload:
before, an Ethernet DMA that kept receiving wrote network packets into the new firmware. It is also used for
``pio run -t erase`` on the CH32H41x (see :doc:`/hardware/ch32h41x`) and for switching SDI
printf on and off (see :doc:`serial-output`).

minichlink
----------

.. code:: ini

   upload_protocol = minichlink

ch32fun's programmer. It talks to the WCH-LinkE directly through libusb (on Windows, this
may need the WinUSB driver; see the
`minichlink documentation <https://github.com/cnlohr/ch32fun/tree/master/minichlink>`__) and is
the default for the UIAPduino Pro Micro, whose USB bootloader it reaches without a probe. ``board_upload.minichlink_flags``
in a board definition adds arguments (e.g. ``-c 0x1209b803`` for the UIAPduino);
``upload_flags`` in the ``platformio.ini`` too.

USB bootloader (``isp``)
------------------------

Most chips have a USB bootloader in ROM, which ``wchisp`` talks to:

1. Windows: install the WinUSB driver for the bootloader once, see :doc:`/getting-started/installation`.
2. Start the bootloader: hold BOOT0 high (or the *BOOT* button) while plugging the board in
   or resetting it.
3. ``pio run -t upload``.

.. code:: ini

   upload_protocol = isp

Then release BOOT0 and reset the board to run the program. Further targets with ``isp``:

- ``pio run -t info``: chip type, flash protection, option bytes.
- ``pio run -t disable_flash_protection``: remove the read protection (``wchisp config unprotect``).
- ``pio run -t reset_cfg``: reset the option bytes to their defaults.
- ``pio run -t erase``, ``pio run -t reset``.

The CH32V003 and other chips without USB have no USB bootloader. Serial (UART) bootloaders
are not supported.

UF2 bootloader (``uf2``)
------------------------

Boards with a UF2 bootloader, such as the Adafruit Metro CH32V407/V467 with TinyUF2, show up
as a USB drive in the bootloader. The build also writes ``firmware.uf2``, linked behind the
bootloader, and ``upload_protocol = uf2`` (the default on these boards) copies it to the
drive:

1. If the bootloader's drive is not there yet, the upload resets the board through the
   sketch's USB serial port at 1200 baud. Only a port with the board's own USB IDs is used.
   Without a running sketch (a new board, or one that crashed), double-tap the board's
   RESET button instead.
2. It waits up to 15 seconds for the drive and copies the file there. It only takes a drive
   whose ``INFO_UF2.TXT`` names this board (``Board-ID``), not the drive of another UF2
   board that is plugged in.

``upload_port`` can name the drive (``E:``, ``/media/user/METRO407``) or the serial port to
reset through. The bootloader starts the firmware when it has written it.

Network (``espota``)
--------------------

The Arduino core for the CH32H41x (``board_build.core = ch32h4``) can update the firmware over
the network through ArduinoOTA:

.. code:: ini

   upload_protocol = espota
   upload_port = 192.168.1.50      ; or the board's mDNS name
   upload_flags = --auth=secret    ; if the sketch sets a password

The sketch on the board has to be running and calling ``ArduinoOTA.handle()``.

Custom command
--------------

.. code:: ini

   upload_protocol = custom
   upload_command = my_tool --write $SOURCE

``$SOURCE`` is the firmware file. See
`upload_command <https://docs.platformio.org/en/latest/projectconf/sections/env/options/upload/upload_command.html>`__.

Flash protection
----------------

A read-protected chip cannot be read and, depending on the family, not written by a debugger.
To remove the protection (this erases the flash):

.. code:: bash

   pio run -t disable_flash_protection

It works with ``wch-link``, ``wlink``, ``minichlink`` and ``isp``. ``enable_flash_protection``
sets it, and with ``wch-link`` and ``wlink`` ``check_flash_protection`` shows the state.

The chip loads its option bytes, which hold the protection, at reset. With ``wlink``,
``enable_flash_protection`` therefore resets the chip after setting the protection, and then
shows the state.

The other option bytes (watchdog, reset pin, user data) are set with the ``optionbytes`` task;
see :doc:`option-bytes`.

Erasing
-------

``pio run -t erase`` erases the whole flash with the selected protocol. This also helps when
the firmware reconfigured the debug pins and the probe cannot connect any more; see
:doc:`/help/troubleshooting`.
