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
default, except with ch32fun, which uses it for release builds as ch32fun's own Makefile does
(``board_build.use_lto = no`` turns it off). Debug builds of ch32fun are made without LTO, so
that the debugger can list the global variables (see :doc:`debugging`).

Instruction set and floating point
----------------------------------

The CH32V303/V305/V307/V317 (QingKe V4F), the CH32X305/X315 (QingKe V3F) and both cores of
the CH32H41x (V3F and V5F) have a single-precision floating-point unit. The boards build
without it by default; ``board_build.floating_point`` switches it on:

.. code:: ini

   board_build.floating_point = hard

.. list-table::
   :header-rows: 1
   :widths: 12 30 58

   * - Value
     - ``-march`` / ``-mabi`` (CH32V307)
     - Meaning
   * - ``soft``
     - ``rv32imacxw`` / ``ilp32``
     - Default (the CH32H417 EVT board's default is ``hard``, as in its Arduino core). No
       FPU instructions: the compiler calls library functions for ``float`` arithmetic.
   * - ``softfp``
     - ``rv32imafcxw`` / ``ilp32``
     - FPU instructions, but ``float`` arguments and return values are still passed in
       integer registers, as with ``soft``. This links with libraries built for ``soft``,
       such as WCH's precompiled Bluetooth and Ethernet libraries.
   * - ``hard``
     - ``rv32imafcxw`` / ``ilp32f``
     - FPU instructions, and ``float`` arguments in FPU registers, which saves the moves
       between the two register files on each call. All code must be built this way:
       libraries built for ``soft`` do not link (``can't link soft-float modules with
       single-float modules``).

``f`` in ``-march`` lets the compiler use the FPU instructions; ``-mabi`` says how ``float``
values are passed. This is what ARM calls ``-mfloat-abi=soft/softfp/hard``. Each board lists
its ``-march``/``-mabi`` pair with the FPU (``build.fpu`` in the board JSON), which is right
for every toolchain of the platform: on the CH32X3x5 and CH32H41x the ``f`` goes into
``rv32imac_zba_zbb_zbc_zbs_xw`` as ``rv32imafc_zba_zbb_zbc_zbs_xw``. On a chip without an
FPU, ``softfp`` and ``hard`` stop the build with an error. Zephyr has its own option:
``CONFIG_FPU=y`` in ``prj.conf``.

With ch32fun, ``soft`` defines ``DISABLED_FLOAT``, as ch32fun's Makefile does with
``ENABLE_FPU=0``: its startup code then leaves the FPU switched off.

The FPU is off by default because it also costs code that uses no ``float`` at all. An
interrupt handler that calls another function has to save the FPU registers that a call may
change: all 32 with ``softfp`` (in the ``ilp32`` ABI none of them survive a call), 20 with
``hard``. With an RTOS, each task's saved context is 132 bytes larger, so the task stacks may
need to grow. In return, ``float`` arithmetic is many times faster than with ``soft``.

With an RTOS (FreeRTOS, RT-Thread, Harmony LiteOS, TencentOS), the task switch saves the FPU
registers whenever the code is built for the FPU (``softfp`` or ``hard``): the RTOS packages
read the compiler's ``__riscv_flen`` macro. A project can still set the RTOS's own option
(``ARCH_FPU``/``configENABLE_FPU`` for FreeRTOS, ``ARCH_RISCV_FPU`` for the others).

Vector instructions
-------------------

The CH32V407/V467 (QingKe V3V) have a vector unit: the RISC-V extensions ``Zve64x`` and
``Zvbb``, with integers of 8 to 64 bits, 64-bit vector registers and no floating point (these
chips have no scalar FPU either). Projects with the Arduino framework or the NoneOS SDK use it
without any setting.

GCC turns loops into vector code at ``-O2`` and ``-O3``. The default ``-Os`` hardly does, so a
project that wants the speed has to ask for it:

.. code:: ini

   build_unflags = -Os
   build_flags = -O3

Speedup over ``-O3`` without vector instructions, measured on a CH32V467 at 200 MHz with WCH's
GCC 15, for plain C and for the same function written with the intrinsics of
``<riscv_vector.h>``:

.. list-table::
   :header-rows: 1

   * - Function
     - Plain C
     - Intrinsics
   * - Dot product, 16-bit
     - 5.9x
     - 10.9x
   * - FIR filter, 16-bit, 32 taps
     - 5.8x
     - 14.6x
   * - Alpha blending, 8-bit
     - 6.4x
     - 12.1x
   * - Threshold, 8-bit
     - 8.9x
     - 13.6x
   * - Saturating addition, 16-bit
     - 3.3x
     - 13.9x
   * - Addition, 32-bit
     - 3.1x
     - 4.5x

Code without such loops (sorting, recursion, ``printf``, ``float`` arithmetic) runs about as
fast as before.

The platform also passes ``-mrvv-max-lmul=m4``, which lets GCC use groups of four vector
registers. With GCC's default of a single 64-bit register, most of the gain is lost.
``build_flags`` can set another value, e.g. ``-mrvv-max-lmul=m8``.

**Interrupts.** GCC does not save the vector registers in interrupt handlers. The core can do
it in hardware, into the first 1 KB of RAM, but this is off after a reset. The platform
switches it on before ``main`` (``VCONTROL`` bit 0). Do not clear that bit: vector code in a
handler then corrupts the interrupted code.

**Core freeze.** The V3V core has a hardware bug: it freezes until the next interrupt when a
result moves from a vector to an integer register (``vmv.x.s``, ``vcpop.m``, ``vfirst.m``) while
a vector load and a following vector instruction are still queued, and a normal load comes soon
after:

.. code-block:: asm

    vle32.v    v8, (a0)
    vredsum.vs v8, v8, v1
    vmv.x.s    a0, v8
    lw         ra, 28(sp)

GCC's vectorized loops mostly have enough instructions in between, but short sums without a loop
can end like this. When an interrupt is active, such as a 1 ms system tick, the core goes on with
the next one, so the bug shows only as a delay.

A ``fence`` in front of the move avoids it, as WCH does in its own
`neural network library <https://github.com/openwch/Qingke_RV_NN>`__. When the build may contain vector instructions, the
platform has the assembler insert it everywhere: in compiled code, in intrinsics and in assembly
(``builder/compat/v3v_fence.s``). It also links the toolchain's C library without vector
instructions, because the vector version of the full ``libc.a`` contains such code (``clock()``). Libraries that come
precompiled with vector instructions are not covered. Do not use ``-pipe``, the assembler step fails with it.

**LTO.** GCC 15 can stop with an *internal compiler error* when code with the intrinsics of
``<riscv_vector.h>`` is built with ``-flto`` (or with *target specific builtin not available*).
Leave ``-flto`` out in such projects. The openwch Arduino core sets it by default; this turns it
off:

.. code:: ini

   build_unflags = -flto

Plain C and C++ code is not affected, and NMSIS-CH32V (below) turns it off for itself.

**DSP and neural networks.** `NMSIS-CH32V <https://github.com/Community-PIO-CH32V/NMSIS-CH32V>`__
has the functions of CMSIS-DSP and CMSIS-NN for RISC-V, with vector instructions:

.. code-block:: ini

    lib_deps = https://github.com/Community-PIO-CH32V/NMSIS-CH32V.git

**RTOS.** The platform leaves the vector extensions out with FreeRTOS, RT-Thread, Harmony LiteOS
and TencentOS. FreeRTOS's task switch does save the vector registers, but when interrupt
handlers use vector instructions as well, tasks get wrong results. The other three have the
saving switched off. The platform cannot see an RTOS that is added as a library to an Arduino
project: take the extensions out with ``board_build.march`` (below) in that case.

**Without a framework**, the vector extensions are left out too, because the project's own
startup code has to enable the vector unit (``mstatus.VS``) and the stacking first.

Choosing ``-march`` yourself
----------------------------

Each board lists everything its chip can do, and the platform takes out what the selected
toolchain or framework cannot use (see :doc:`toolchains`). ``board_build.march`` replaces the
result, e.g. to build for the CH32V467 without vector instructions:

.. code:: ini

   board_build.march = rv32imac_zba_zbb_zbc_zbs_xw

The vector extensions in such a setting are kept for every framework and with GCC 12, where
they may not work. The conversions for the toolchain still apply: xPack GCC gets no ``xw``, and
WCH's GCC 8 no ``z...`` extensions.

``board_build.march`` and ``board_build.mabi`` set ``-march`` and ``-mabi`` directly, for
anything else. See SiFive's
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

Besides PlatformIO's general tasks (*Build*, *Upload*, *Monitor*, *Clean*, ...), the platform
adds its own. In VS Code they are in the PlatformIO sidebar under *Project Tasks >
<environment> > Platform*; on the command line they are ``pio run -t <target>``.

.. figure:: ../img/sidebar_pio_tasks.png
   :alt: PlatformIO sidebar with the Platform tasks

   The *Platform* tasks of an environment with ``upload_protocol = wch-link`` (the default) and
   ``framework = ch32fun``.

Which tasks appear depends on the environment's ``upload_protocol`` and ``framework``: each task
uses the tool of the selected upload method, so that it works with the hardware that is
connected. After changing ``upload_protocol`` or ``framework``, refresh the task list (the
circular arrow at the top of *Project Tasks*).

.. list-table::
   :header-rows: 1
   :widths: 27 23 50

   * - Task (VS Code)
     - ``pio run -t``
     - Shown when / what it does
   * - Program Size
     - ``size``
     - Always. Memory use of the firmware per section.
   * - Erase Flash
     - ``erase``
     - Always, except with ``espota``. Erases the whole flash with the tool of the upload
       method (OpenOCD, wlink, minichlink; *Erase Flash (ISP)* with ``isp``). On the CH32H41x
       it always uses wlink, see :doc:`/hardware/ch32h41x`.
   * - Disable / Enable / Check Flash Protection
     - ``disable_flash_protection``, ``enable_flash_protection``, ``check_flash_protection``
     - ``wch-link`` (OpenOCD) and ``wlink``: all three. ``minichlink``: *Disable* and
       *Enable*. Turns the read protection of the flash off (this erases the chip) or on.
       With ``wlink``, *Enable* resets the chip afterwards, so that the protection takes
       effect right away.
   * - Set Option Bytes
     - ``optionbytes`` (also ``fuses``)
     - ``wch-link``, ``wlink`` and ``minichlink`` on the CH32 chips; on the CH5xx through the
       bootloader with any protocol. Writes the
       ``board_optionbytes.*`` settings (watchdog, reset pin, Stop/Standby reset, DATA0/DATA1)
       and resets the chip; without settings it shows them. See :doc:`option-bytes`.
   * - Disable Flash Protection (ISP)
     - ``disable_flash_protection``
     - ``isp``. The same through the USB bootloader (``wchisp config unprotect``).
   * - Device Info (ISP)
     - ``info``
     - ``isp``. Chip type, unique ID, flash protection and option bytes.
   * - Reset Configuration Registers (ISP)
     - ``reset_cfg``
     - Every board with a USB bootloader, whatever the ``upload_protocol``. Writes the default
       option bytes (CH5xx: the default configuration) through the bootloader and resets the
       chip. On the CH5xx this is the way back when the debug interface was turned off.
   * - Reset (ISP)
     - ``reset``
     - ``isp``. Resets the chip, so that it leaves the bootloader and runs the firmware.
   * - Enable / Disable SDI Printf (NoneSDK)
     - ``sdi_printf``, ``disable_sdi_printf``
     - Always (with wlink, whatever the upload method). Switches the WCH-LinkE's serial port
       between the UART pins and printf over the debug interface; see :doc:`serial-output`.
   * - Monitor SDI Printf (ch32fun)
     - ``sdi_printf_monitor``
     - ``framework = ch32fun``, no framework, or ``upload_protocol = minichlink``. Shows
       ch32fun's debug printf with ``minichlink -T``; see :doc:`serial-output`.
   * - Build Filesystem Image / Upload Filesystem Image
     - ``buildfs``, ``uploadfs``
     - Arduino ``ch32h4`` core, when the sketch reserves a filesystem. A LittleFS image of
       the ``data/`` folder; see :doc:`/frameworks/arduino`.

For example, the same project with ``upload_protocol = isp`` shows *Device Info (ISP)*,
*Disable Flash Protection (ISP)*, *Reset (ISP)* and *Erase Flash (ISP)* instead of the OpenOCD tasks, and with ``framework = noneos-sdk`` and
``upload_protocol = wch-link`` there is no *Monitor SDI Printf (ch32fun)*.
