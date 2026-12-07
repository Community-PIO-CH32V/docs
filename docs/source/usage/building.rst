Building
========

``pio run`` (or *Build* in VS Code) builds every environment of the project; ``pio run -e <name>``
builds one. The firmware is ``.pio/build/<environment>/firmware.elf`` (plus ``.bin`` and ``.hex``).

All of PlatformIO's options for the ``platformio.ini`` work as usual, e.g. ``build_flags``,
``build_src_filter``, ``lib_deps`` and ``extra_scripts``; see the
`PlatformIO documentation <https://docs.platformio.org/en/latest/projectconf/sections/env/index.html>`__.
This page lists the options specific to this platform.

Compiler flags
--------------

With the NoneOS SDK, the RTOS frameworks, ch32fun and without a framework, the code is built
with ``-Os``, ``-std=gnu99`` (C) and ``-std=gnu++17`` (C++), without C++ exceptions and RTTI
(``-fno-exceptions -fno-rtti``), and unused functions are removed by the linker
(``-ffunction-sections -fdata-sections`` and ``--gc-sections``). ``build_flags`` and
``build_unflags`` change them, e.g.:

.. code:: ini

   build_flags = -O2 -DMY_DEFINE=1
   build_unflags = -Os

The Arduino cores and Zephyr bring their own flags.

Link-time optimization
~~~~~~~~~~~~~~~~~~~~~~

.. code:: ini

   board_build.use_lto = yes

builds and links with ``-flto``, which usually makes the firmware smaller. It is off by
default.

Instruction set and floating point
----------------------------------

``board_build.march`` and ``board_build.mabi`` are the ``-march`` and ``-mabi`` options.
Each board sets them to what its core supports, but without hardware floating point. The
chips with an FPU can use it by adding ``f`` to ``-march`` and using the ``ilp32f`` ABI, e.g.
on the CH32V303/V305/V307/V317 (QingKe V4F):

.. code:: ini

   board_build.march = rv32imafcxw
   board_build.mabi = ilp32f

On chips whose ``-march`` has more extensions (e.g. ``rv32imac_zba_zbb_zbc_zbs_xw`` on the
CH32H41x), insert the ``f`` the same way: ``rv32imafc_zba_zbb_zbc_zbs_xw``.

``f`` in ``-march`` lets the compiler use the FPU instructions, ``ilp32f`` passes ``float``
arguments in FPU registers. All code must be built with the same ``-mabi``, including
precompiled libraries (e.g. WCH's Bluetooth and Ethernet libraries, which come in a
soft-float version only for most chips). See SiFive's
`All Aboard, Part 1 <https://www.sifive.com/blog/all-aboard-part-1-compiler-args>`__ for the
meaning of the letters. ``xw`` stands for WCH's own extra compressed instructions; see
:doc:`toolchains`.

Linker script and memory
------------------------

See :doc:`memory`.

Build output
------------

.. image:: ../img/term_build.svg
   :class: terminal
   :alt: Output of pio run

- *PACKAGES* lists the framework, toolchain and tools with their versions, useful in bug reports.
- *Clock configuration* shows the clock the firmware sets up (see :doc:`clock`).
- *RAM* and *Flash* show the memory use. ``pio run -t size`` shows it per section, and
  *PlatformIO Home > Project Inspect* per symbol.

``pio run -v`` shows the full compiler and linker command lines.

Platform targets
----------------

Besides ``upload``, the platform has these targets (``pio run -t <target>``, or in VS Code
under *Project Tasks > <environment> > Platform*). Which ones exist depends on
``upload_protocol``; see :doc:`uploading`.

.. list-table::
   :header-rows: 1

   * - Target
     - Function
   * - ``size``
     - Memory use of the firmware.
   * - ``erase``
     - Erase the chip's flash.
   * - ``disable_flash_protection``, ``enable_flash_protection``, ``check_flash_protection``
     - Read protection of the flash (OpenOCD, minichlink, ISP).
   * - ``info``, ``reset``, ``reset_cfg``
     - Show chip info, reset the chip, reset the option bytes (ISP).
   * - ``sdi_printf``, ``disable_sdi_printf``
     - Turn printf over the debug interface on and off in the probe (wlink), see :doc:`serial-output`.
   * - ``sdi_printf_monitor``
     - printf over the debug interface for ch32fun (minichlink), see :doc:`serial-output`.
   * - ``buildfs``, ``uploadfs``
     - LittleFS image from ``data/`` (Arduino ch32h4 core).
