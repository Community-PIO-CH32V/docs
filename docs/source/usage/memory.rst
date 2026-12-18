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

Flash beyond the datasheet size
-------------------------------

The CH32V203F6 to CH32V203C8 have 224 KB of code flash, although their datasheets say 32 or
64 KB (WCH's reference manual: "Code FLASH 224KB max, includes 0 wait and non-0 waiting
areas"). Only the datasheet's 32 or 64 KB are zero-wait; code behind them runs slower. The
boards use all 224 KB: a firmware that fits the zero-wait part is not affected, a larger one
still runs. ``wlink`` and WCH's OpenOCD (with ``wch_riscv unfreeze``, see :doc:`uploading`)
write all of it.

To stay within the datasheet's flash, e.g. for a product, lower the size:

.. code:: ini

   [env:genericCH32V203C8T6]
   board = genericCH32V203C8T6
   board_upload.maximum_size = 65536

Configurable flash/RAM split
----------------------------

Some CH32V20x and CH32V30x chips split one memory block between flash and RAM. The split is
set in the chip's option bytes:

.. list-table::
   :header-rows: 1

   * - Chips
     - Flash + RAM
   * - CH32V303RC, CH32V303VC, CH32V307, CH32V317
     - 288 + 32 KB, **256 + 64 KB** (default), 224 + 96 KB, 192 + 128 KB
   * - CH32V203RB, CH32V208
     - **160 + 32 KB** (default), 144 + 48 KB, 128 + 64 KB

**The flash of a split is only its zero-wait part**, which the chip copies into fast memory at
reset. The code flash goes on behind it, slower: 480 KB in all on the CH32V208 and the CH32V30x
chips above, 224 KB on the CH32V203RB. The boards use all of it by default; a firmware that fits
the zero-wait part runs at full speed, code beyond it runs slower. The CH32V208 boards use
448 KB, like WCH's BLE projects (WCH's BLE library alone is about 144 KB; the last 32 KB are for
data such as the bonding keys). WCH's OpenOCD writes all of it with ``wch_riscv unfreeze`` (see
:doc:`uploading`). The upload says when a firmware is larger than the zero-wait flash::

   Note: the firmware (164644 bytes) is larger than the 128 KB of zero-wait flash; the code behind it runs slower.

The firmware is built for the sizes in ``board_upload.maximum_size`` and
``board_upload.maximum_ram_size``, by default the board's. The RAM size decides the split; the
flash size may be the split's or anything up to the code flash. For another split, set both:

.. code:: ini

   [env:ch32v307_evt]
   board = ch32v307_evt
   ; flash 192 KB + RAM 128 KB
   board_upload.maximum_size = 196608
   board_upload.maximum_ram_size = 131072

.. list-table:: Sizes in bytes
   :header-rows: 1

   * - Flash + RAM
     - ``maximum_size``
     - ``maximum_ram_size``
   * - 288 + 32 KB
     - 294912
     - 32768
   * - 256 + 64 KB
     - 262144
     - 65536
   * - 224 + 96 KB
     - 229376
     - 98304
   * - 192 + 128 KB
     - 196608
     - 131072
   * - 160 + 32 KB
     - 163840
     - 32768
   * - 144 + 48 KB
     - 147456
     - 49152
   * - 128 + 64 KB
     - 131072
     - 65536

**The platform sets the chip's split to match.** Before an upload with ``upload_protocol =
wch-link``, ``wlink``, ``minichlink`` or ``isp``, and before a debug session, it reads the split from the
chip and, if it differs, changes it and resets the chip so that the new split takes effect.
The upload then shows e.g.::

   Changed the chip's flash/RAM split from 256 KB flash + 64 KB RAM to 192 KB flash + 128 KB RAM

A RAM size that is none of the chip's splits, or a flash size beyond the code flash, stops the
upload with an error (only a warning with
an own linker script, see below). With other upload protocols, the platform only prints which
split the firmware needs; set it with WCH-LinkUtility, WCH's ISP tool or MounRiver Studio.

To leave the chip's split alone, e.g. when the option bytes are managed otherwise:

.. code:: ini

   board_upload.set_memory_split = no

.. warning::
   If the firmware's sizes do not match the chip's split, the chip does not start: e.g. the
   stack is placed in RAM that the chip does not have.

.. note::
   Newer CH32V30x lots also have a 128 KB flash + 192 KB RAM split. The platform cannot set it
   (neither the WCH-Link nor the bootloader commands it uses can); set it with WCH's tools or
   ``minichlink -S 128 192``, and ``board_upload.set_memory_split = no``.

   ``minichlink -S`` itself leaves the other option bytes (DATA0/1, write protection) erased
   and invalid. The platform does not use it: it rewrites all option bytes, unchanged except
   for the split. The CH32V4x7's split is not supported yet.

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
