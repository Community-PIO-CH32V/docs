Memory and Linker Script
========================

Generated linker script
-----------------------

With the NoneOS SDK and the RTOS frameworks, the platform generates the linker script from
the board's memory sizes, based on WCH's linker script for the chip family. The sizes come
from the board definition and can be changed in the ``platformio.ini``:

.. list-table::
   :header-rows: 1

   * - Option
     - Meaning
   * - ``board_upload.maximum_size``
     - Flash size in bytes.
   * - ``board_upload.maximum_ram_size``
     - RAM size in bytes.
   * - ``board_upload.offset_address``
     - Start of the firmware in flash, e.g. ``0x00005000`` behind a bootloader. Also used by
       the upload.
   * - ``board_upload.ram_reserved_size``
     - Bytes at the start of RAM that the firmware leaves alone (the CH32V4x7 needs its first
       1 KB for the hardware interrupt stacking).
   * - ``board_upload.maximum_ramx_size``
     - Size of a separate RAMX region, on the chips that have one.
   * - ``board_build.stack_size``
     - Stack size in bytes. Default 2048; 256 on chips with 2 KB RAM (CH32V003), 512 on
       chips with up to 8 KB, or WCH's own value for some families.

The CH32H41x and older SDK versions use WCH's linker scripts unchanged.

The heap is the RAM between the end of the data and the stack; ``malloc`` uses it.

Configurable flash/RAM split
----------------------------

Some CH32V20x and CH32V30x chips split one memory block between flash and RAM. The
CH32V307, for example, can have

.. list-table::
   :header-rows: 1

   * - Flash
     - RAM
     - ``maximum_size``
     - ``maximum_ram_size``
   * - 288 KB
     - 32 KB
     - 294912
     - 32768
   * - 256 KB
     - 64 KB
     - 262144
     - 65536
   * - 224 KB
     - 96 KB
     - 229376
     - 98304
   * - 192 KB
     - 128 KB
     - 196608
     - 131072

The split is set in the chip's option bytes, with WCH-LinkUtility, WCH's ISP tool or
MounRiver Studio. The ``platformio.ini`` must then use the same sizes:

.. code:: ini

   [env:ch32v307_evt]
   board = ch32v307_evt
   ; flash 192 KB + RAM 128 KB, as set in the option bytes
   board_upload.maximum_size = 196608
   board_upload.maximum_ram_size = 131072

.. warning::
   If the sizes in the ``platformio.ini`` do not match the option bytes, the chip does not
   start: e.g. the stack is placed in RAM that the chip does not have.

Own linker script
-----------------

.. code:: ini

   board_build.ldscript = path/to/my_linker_script.ld

uses a linker script from the project instead (relative paths are relative to the project
folder). The sizes above are then only used for the memory usage shown after the build.

Arduino, ch32fun, Zephyr
------------------------

These bring their own linker scripts. The openwch and ch32-community Arduino cores take the
flash and RAM sizes from ``board_upload.maximum_size`` and ``maximum_ram_size``, so the
flash/RAM split works there too. ch32fun uses the sizes of the chip from its own linker
script template; ``board_build.ldscript`` replaces it. Zephyr takes the flash size from
``board_upload.maximum_size`` and the RAM size from its devicetree (see :doc:`/frameworks/zephyr`).
