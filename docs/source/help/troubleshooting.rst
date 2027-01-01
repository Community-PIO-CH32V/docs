Troubleshooting
===============

Upload: ``Error writing to flash`` / ``Programming Failed``
-----------------------------------------------------------

.. code:: text

   Info : WCH-LinkE  mode:RV version 2.9
   ** Programming Started **
   Error: error writing to flash at address 0x00000000 at offset 0x00000000
   embedded:startup.tcl:1162: Error: ** Programming Failed **

The WCH-Link(E)'s firmware is too old for the OpenOCD version; update it, see
:doc:`/hardware/wch-link`.

Upload: ``Can't find wch-riscv.cfg``
------------------------------------

.. code:: text

   embedded:startup.tcl:26: Error: Can't find wch-riscv.cfg

A bug in the platform versions of 2026-12-06 and 2026-12-07 (e.g. ``c50eb83``), see
`#157 <https://github.com/Community-PIO-CH32V/platform-ch32v/issues/157>`__. Update the platform
(:doc:`/getting-started/updating`).

Upload: the probe is not found
------------------------------

If the upload tool cannot open the WCH-Link(E):

- Windows: install the WCH-Link driver (:doc:`/getting-started/installation`).
- Linux: install the udev rules and log in again (:doc:`/getting-started/installation`).
- The WCH-LinkE must be in RISC-V mode (blue LED off), see :doc:`/hardware/wch-link`.
- Another program (MounRiver Studio, WCH-LinkUtility, a running debug session) may have the
  probe open.

Upload: the probe is found, but not the chip
--------------------------------------------

If the probe is found, but cannot connect to the chip:

- Check the wiring and the power supply of the chip (:doc:`/hardware/wch-link`).
- The firmware on the chip may have turned the debug pins into GPIOs, or put the chip to sleep
  right after starting. Erase it: WCH-LinkUtility's *Clear All Code-Flash-By Power Off*
  erases the chip while powering it up, before the firmware runs. Chips with a USB
  bootloader can also be erased through it (``upload_protocol = isp``, ``pio run -t erase``).
- The flash may be read-protected: ``pio run -t disable_flash_protection``.

Build: ``Invalid frequency ... Allowed: ...``
---------------------------------------------

``board_build.f_cpu`` is not one of the frequencies WCH's system code can set; see
:doc:`/usage/clock`.

Build: a board, framework or option from this documentation is unknown
-----------------------------------------------------------------------

The installed platform is older than the documentation; update it
(:doc:`/getting-started/updating`).

Build on an Apple Silicon Mac: ``different Team IDs``
-----------------------------------------------------

.. code:: text

   Library not loaded: @loader_path/libzstd.1.dylib
   ... mapping process and mapped file (non-platform) have different Team IDs

The first GCC 15 package for Apple Silicon had a library without WCH's signature, which macOS
refuses to load. Update the platform (:doc:`/getting-started/updating`); the next build
downloads the corrected toolchain.

The chip does not start after uploading
---------------------------------------

- ``hse`` or ``hse+pll`` without a crystal: use ``hsi+pll`` (:doc:`/usage/clock`).
- CH32V20x/V30x/V4x7 with a flash/RAM split that does not match the firmware's: the platform sets it
  before uploads with the WCH-Link, minichlink or the USB bootloader; with other upload protocols, or with
  ``board_upload.set_memory_split = no``, set it yourself (:doc:`/usage/memory`).
- BOOT0 is high (the BOOT0 jumper of an EVT board, or still held after a USB bootloader upload),
  so the chip starts its bootloader after the reset: set BOOT0 to GND (:doc:`/hardware/development-boards`).

Debugging stops in the wrong place or not at ``main``
-----------------------------------------------------

Update the platform; older versions lost the breakpoint at ``main`` when loading the firmware
(`#130 <https://github.com/Community-PIO-CH32V/platform-ch32v/issues/130>`__). Make sure that
``build_type`` is ``debug`` (the default for debug sessions) and that the code is not optimized
away.

Getting help
------------

Search the `issues <https://github.com/Community-PIO-CH32V/platform-ch32v/issues>`__ and open a new
one if needed. Include:

- the ``platformio.ini``,
- the complete output of the failing command with ``-v`` (e.g. ``pio run -t upload -v``),
- the output of ``pio pkg list`` in the project (platform and package versions),
- the operating system, and the probe with its firmware version.
