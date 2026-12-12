Option Bytes
============

The CH32 chips keep a few settings in the user option bytes (the CH5xx have a configuration
word instead, see `CH5xx configuration`_): whether the independent watchdog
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
     - all except CH641. ``hardware`` starts the independent watchdog at reset; it cannot be
       stopped.
   * - ``stop_reset``
     - ``no`` (default), ``yes``
     - all except CH32V002–CH32V007, CH32M007, CH641, CH32H41x, CH32X3x5. ``yes``: entering
       Stop mode resets the chip.
   * - ``standby_reset``
     - ``no`` (default), ``yes``
     - all except CH32H41x, CH32X3x5. ``yes``: entering Standby mode resets the chip.
   * - ``rst_mode``
     - ``reset_128us``, ``reset_1ms``, ``reset_12ms``, ``gpio``
     - CH32V002–CH32V007, CH32M007, CH641: the reset pin (PD7 on the CH32V003, PA6 on the
       CH641) with the given reset
       pulse length, or a GPIO. The CH32V003 ships with ``reset_12ms``, the CH32V007 and
       CH32M007 with ``gpio``.
   * - ``rst_mode``
     - ``reset``, ``gpio``
     - CH32X035: the reset pin (PA21, PC3 or PB7 by package) or a GPIO. CH643: PC20 as reset
       pin or GPIO. CH32X3x5: the
       external reset pin on or off.
   * - ``start_mode``
     - ``user``, ``bootloader``
     - CH32V002–CH32V007, CH32M007, CH641, CH32X3x5: start the firmware or the bootloader
       after a reset.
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
       (CH32V20x/V30x, CH32V4x7) and the CH641's reserved bits stay as they are.

The CH5xx have their own settings; see `CH5xx configuration`_ below.

An unknown name or value stops the task with the list of what the chip has::

   Error: board_optionbytes.rst_mode = reset_12ms: use one of reset, gpio.

Tested on the CH32V003 (wlink, minichlink), CH32V208 (wlink, minichlink; the split stays) and
CH32X035 (wlink, minichlink).

CH5xx configuration
-------------------

The CH5xx have no option bytes but a configuration word (USER_CFG) that only the USB
bootloader can write. The same task sets it with wchisp, whatever the ``upload_protocol``.
Put the chip into the bootloader first: hold the download pin (BOOT, PB22 on most CH58x
boards) while connecting USB. The bootloader leaves after about 10 seconds without a command,
so start the task right away::

   Configuration:
     USER_CFG = 0x4FFF0F4D  -> USER_CFG = 0x4FFF0F5D
     rst_mode = reset
     debug = no             -> debug = yes
     iwdg = software
     bootloader = yes
     read_protection = yes
   Written; the chip was reset to load it.

.. list-table::
   :header-rows: 1
   :widths: 22 30 48

   * - Setting
     - Values
     - Chip families
   * - ``debug``
     - ``yes``, ``no``
     - all. The 1-/2-wire debug interface for a WCH-Link. Many boards ship with it off, so a
       probe cannot connect until it is turned on. On the CH570/CH572 ``read_protection``
       decides this instead; on the CH565/CH569 it only works with ``rst_mode = gpio``.
   * - ``rst_mode``
     - ``reset``, ``gpio``
     - all. The external reset pin (PB15 on the CH565/CH569) or a GPIO.
   * - ``rst_pin``
     - ``pa7``, ``pa8``
     - CH570/CH572: which pin is the reset pin.
   * - ``read_protection``
     - ``yes``, ``no``
     - all. ``yes``: a programmer cannot read the flash out.
   * - ``bootloader``
     - ``yes``, ``no``
     - all. With ``no`` the USB bootloader is gone; only a debug probe can program the chip.
   * - ``iwdg``
     - ``software``, ``hardware``
     - CH584/CH585, CH570/CH572. ``hardware`` starts the watchdog at reset.
   * - ``lockup_reset``
     - ``yes``, ``no``
     - CH565/CH569: a core LOCKUP resets the chip.
   * - ``ramx``
     - ``32k``, ``64k``, ``96k``
     - CH565/CH569: RAMX for high-speed DMA; the zero-wait ROM gets the rest (96, 64 or 32
       KB).

From the datasheets of the CH585/CH584, CH583/CH582/CH581, CH592/CH591, CH570/CH572 and
CH569/CH565; the CH58x and CH59x have the bits of the CH585 without ``iwdg``, and so do the
CH571/CH573. Tested on a CH585 and a CH573.

The *Reset Configuration Registers (ISP)* task (``reset_cfg``) writes the chip's default
configuration through the bootloader and is offered for every board with a bootloader, also
when uploading with a probe: it is the way back when a configuration turned off the debug
interface. On the CH585 the default is ``0x4FFF0FD5`` (debug on, reset pin off, readable).
