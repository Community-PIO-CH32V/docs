Option Bytes
============

The CH32 chips keep a few settings in the user option bytes: whether the independent watchdog
starts by itself, whether Stop and Standby mode reset the chip, the function of the reset pin
and two bytes of user data (DATA0, DATA1). The chip loads them at reset.

Setting them
------------

Put the settings into the ``platformio.ini`` as ``board_optionbytes.<name>``:

.. code:: ini

   [env:my_board]
   board_optionbytes.rst_mode = gpio
   board_optionbytes.data0 = 0x42

and run the *Set Option Bytes* task (``optionbytes``; ``fuses`` does the same, as on AVR):

.. code:: bash

   pio run -t optionbytes

The task reads the option bytes, shows the old and the new values and writes them only if
they differ. Afterwards it resets the chip so that it loads them::

   Option bytes:
     USER = 0xFF         -> USER = 0xE5
     iwdg = software
     stop_reset = no     -> stop_reset = yes
     standby_reset = no
     rst_mode = gpio     -> rst_mode = reset
     DATA0 = 0xFF        -> DATA0 = 0x42
     DATA1 = 0xFF
   Written; the chip was reset to load them.

Only the bits of the given settings change. Without any ``board_optionbytes.*`` setting the
task only shows the current values.

Uploads do not write these settings; only the task does. The flash/RAM split, which also lives
in the option bytes, is the exception: the upload sets it, because a firmware built for another
split does not run (see :doc:`memory`). Read protection has its own tasks (see
:doc:`uploading`); the task refuses to write the option bytes of a read-protected chip.

The task works with ``upload_protocol`` ``wlink``, ``wch-link`` (both through wlink) and
``minichlink``. Like the upload, it passes the ``upload_flags`` to wlink (with
``upload_protocol = wlink``) and to minichlink, one argument per line or as ``--device=<serial>``,
together with the board's ``board_upload.minichlink_flags``.

Settings per chip family
------------------------

From the "User option bytes" tables of WCH's reference manuals. Values are case-insensitive.

.. list-table::
   :header-rows: 1
   :widths: 22 30 48

   * - Setting
     - Values
     - Chip families
   * - ``iwdg``
     - ``software`` (default), ``hardware``
     - all. ``hardware`` starts the independent watchdog at reset; it cannot be stopped.
   * - ``stop_reset``
     - ``no`` (default), ``yes``
     - all except CH32V002–CH32V007, CH32M007, CH641, CH32H41x, CH32X3x5. ``yes``: entering
       Stop mode resets the chip.
   * - ``standby_reset``
     - ``no`` (default), ``yes``
     - all except CH32H41x, CH32X3x5. ``yes``: entering Standby mode resets the chip.
   * - ``rst_mode``
     - ``reset_128us``, ``reset_1ms``, ``reset_12ms``, ``gpio``
     - CH32V002–CH32V007, CH32M007: the reset pin (PD7 on the CH32V003) with the given reset
       pulse length, or a GPIO. The CH32V003 ships with ``reset_12ms``, the CH32V007 and
       CH32M007 with ``gpio``.
   * - ``rst_mode``
     - ``reset``, ``gpio``
     - CH32X035: the reset pin (PA21, PC3 or PB7 by package) or a GPIO. CH32X3x5: the
       external reset pin on or off.
   * - ``start_mode``
     - ``user``, ``bootloader``
     - CH32V002–CH32V007, CH32M007, CH32X3x5: start the firmware or the bootloader after a
       reset.
   * - ``can_busoff``
     - ``fast`` (default), ``standard``
     - CH32L103, CH32V205: recovery from CAN bus-off, fast or by the CAN protocol.
   * - ``por_time``
     - ``16ms``, ``41ms``
     - CH32V103: power-on reset time.
   * - ``usart_download``, ``usbfs_download``
     - ``yes`` (default), ``no``
     - CH32H41x, CH32X3x5: the bootloader's keyless USART download and USBFS download.
   * - ``data0``, ``data1``
     - ``0x00``–``0xFF``
     - all. Free for the firmware, which reads them at ``0x1FFFF804`` and ``0x1FFFF806`` (or
       from ``FLASH->OBR``).
   * - ``user``
     - ``0x00``–``0xFF``
     - all. The whole USER byte, for bits without a name. The bits of the flash/RAM split
       (CH32V20x/V30x, CH32V4x7) stay as they are.

The CH641 and CH643 have no reference manual with this chapter; for them only the
settings above that all CH32 share are offered, and ``user`` for the rest. The CH5xx keep
their configuration elsewhere (``wchisp config`` with ``upload_protocol = isp``) and are not
supported by the task.

An unknown name or value stops the task with the list of what the chip has::

   Error: board_optionbytes.rst_mode = reset_12ms: use one of reset, gpio.

Tested on the CH32V003 (wlink, minichlink), CH32V208 (wlink, minichlink; the split stays) and
CH32X035 (wlink, minichlink).
