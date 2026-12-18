Debugging
=========

All chips can be debugged with a WCH-Link(E): breakpoints, stepping, variables, registers and
peripheral registers (from the chip's SVD file), in VS Code or with GDB on the command line.

.. image:: ../img/vscode_debugging.png
   :alt: A debug session on a CH32V003 in VS Code

Starting a session
------------------

In VS Code, press F5 or open *Run and Debug* and start *PIO Debug*. PlatformIO

1. builds the project in debug mode (PlatformIO's ``-Og -g2 -ggdb2``, into ``.pio/build/<environment>``),
2. starts OpenOCD and connects GDB to it,
3. writes the firmware to the flash, resets the chip,
4. and runs to the first line of ``main()``.

From the command line, ``pio debug --interface=gdb -- -x .pioinit`` does the same and leaves you
at the GDB prompt:

.. image:: ../img/term_debug.svg
   :class: terminal
   :alt: Output of pio debug --interface=gdb

Configuration
-------------

PlatformIO's `debug options <https://docs.platformio.org/en/latest/projectconf/sections/env/options/debug/index.html>`__
work as usual. Useful ones:

.. code:: ini

   ; stop somewhere else at the start, or not at all
   debug_init_break = tbreak setup
   ; debug_init_break =

   ; debug the release build instead of a debug build
   build_type = release

   ; do not upload, only attach to the running program
   debug_load_mode = manual

   ; extra GDB commands after connecting
   debug_extra_cmds =
       set print pretty on

Variables
---------

For the best view of the variables, build the debug build without optimization:

.. code:: ini

   debug_build_flags = -O0 -g3 -ggdb3

This is the same as on PlatformIO's other platforms. PlatformIO's default for debug builds is
``-Og -g2 -ggdb2``, which keeps the code small and fast, but lets the compiler remove
variables. ``debug_build_flags`` only applies to debug sessions; ``pio run`` still builds the
release build. VS Code's *Variables* panel has three lists:

*Local*
   The variables of the current function, from GDB. With ``-Og``, a variable whose value the
   compiler does not need (e.g. one that is only ever incremented) is removed and missing from
   the list. ``-O0`` keeps all of them; so does ``volatile`` on the variable.
*Global*
   Read from the firmware's symbol table, not from GDB: only symbols marked as global are
   listed. Link-time optimization (LTO) turns globals that no other file uses into local
   symbols and removes the source file names from the symbol table, which empties the
   *Static* list too. So debug builds are made without LTO (ch32fun turns it on for release
   builds only). The openwch and UIAPduino Arduino cores use LTO in their own build scripts;
   there, ``build_unflags = -flto`` brings the globals and statics back.
*Static*
   The ``static`` variables of the current source file, also from the symbol table. The
   platform has GDB report files by their base name (``set filename-display basename``),
   which is how they are named in the symbol table. With two sources of the same name in
   different folders (e.g. ``src/main.c`` and ``lib/foo/main.c``), the list shows the static
   variables of both.

Every variable can also be added to the *Watch* panel or shown by hovering over it in the
editor; both ask GDB directly and work in all cases.

FreeRTOS tasks
--------------

With ``framework = freertos`` and ``debug_tool = wch-link``, the debugger shows the FreeRTOS
tasks as threads: in VS Code under *Call Stack*, in GDB with ``info threads``. Each task has its
own registers and backtrace, e.g. a waiting task in ``vTaskDelay()`` called from its task
function, and selecting it shows its variables. Tested on the CH32V307; not available for the
two cores of the CH32H41x.

The session first stops in ``vTaskStartScheduler()`` instead of ``main()``. Until the first
``xTaskCreate()``, FreeRTOS has no current task, and WCH's OpenOCD then reports a current
thread that does not exist (upstream OpenOCD has fixed this). VS Code takes that for the end of
the program: the session no longer stops at breakpoints and cannot be paused. So avoid stopping
before the tasks exist:

- ``debug_init_break = tbreak main`` and breakpoints early in ``main()`` (before the first
  ``xTaskCreate()``) run into this in VS Code.
- With GDB on the command line (``pio debug --interface=gdb -- -x .pioinit``), these stops
  work; GDB only reports a thread ``Remote target`` that exits.

To debug the start of ``main()`` in VS Code, switch the task view off; the session then
stops at ``main()`` again:

.. code:: ini

   board_debug.rtos = none

Debug tools
-----------

``debug_tool`` selects the debug server:

``wch-link`` (default)
   WCH's OpenOCD. Works with every chip. With the CH32H41x, each core has its own GDB port; see
   :doc:`/hardware/ch32h41x`. On the CH32H41x, the upload (``wlink`` by default) writes the
   firmware before the session starts, because GDB's ``load`` writes it in several parts.
``minichlink``
   ch32fun's ``minichlink`` as a GDB server. It needs the WinUSB/libusb driver on the WCH-Link
   (see :doc:`/usage/uploading`), with which WCH's OpenOCD does not work. Stepping,
   breakpoints, watchpoints, register writes and the CSRs work. The differences to OpenOCD:

   - Breakpoints are written into the flash (see below).
   - Watchpoints are software watchpoints: GDB single-steps the program, which is slow.
   - The firmware is flashed by the upload before the session (GDB's ``load`` works but is
     slow).

Breakpoints
-----------

With ``wch-link``, WCH's OpenOCD decides per chip whether a breakpoint uses one of the core's
few hardware breakpoints or is a software breakpoint, an ``ebreak`` instruction written into
the firmware. GDB's choice (``break`` or ``hbreak``) makes no difference.

Software breakpoints
   CH32V003, CH32V002/004/005/006/007, CH32M007, CH32V103, CH32V203, CH565/569, CH571/573,
   CH581/582/583 and the V3F core of the CH32H41x. OpenOCD writes the ``ebreak`` into the flash, so the probe
   rewrites a flash page each time GDB inserts or removes the breakpoints, that is, at every
   *Continue* and every stop. There is no limit on their number. On the CH32H41x V3F, only one
   breakpoint in flash works per reset; see :doc:`/hardware/ch32h41x`.
Hardware breakpoints
   All other chips, e.g. the CH32V208, CH32V30x, CH32V4x7, CH32X035, CH32L103, CH570/572,
   CH584/585, CH59x and the V5F core of the CH32H41x. There are only a few. If GDB cannot insert a breakpoint when
   continuing, delete some. On the CH32V208, CH32V30x, CH32L103, CH643, CH586/587 and the
   CH32H41x V5F, OpenOCD turns the fifth and further breakpoints into software breakpoints in
   the flash.

These rules come from WCH's OpenOCD v2.13 source; on a CH32V203, even ``hbreak`` puts an
``ebreak`` into the flash.

``minichlink`` instead writes an ``ebreak`` instruction into the flash for each breakpoint,
so there is no limit, and removes them when the session ends. If the session is cut off
(minichlink killed, probe unplugged), they stay in the flash, and the firmware then stops
at them without a debugger. The next upload or debug session writes the firmware again.

SysTick while halted
--------------------

WCH's OpenOCD sets ``stoptime`` in the debug control register ``dcsr``, so the SysTick
counter stops while the core is halted (on a CH32V203, it stayed the same for seconds).
Delays, ``millis()`` and RTOS ticks therefore go on after *Continue* as if no time had passed.

Stepping out of a function
--------------------------

Except on the CH5xx and the CH32H41x, the firmware is built with ``-msave-restore``:
functions save and restore their registers through the small helpers ``__riscv_save_N`` and
``__riscv_restore_N`` of the compiler's library instead of their own instructions, which
makes the firmware smaller. When a step
leaves such a function, the debugger stops once in ``__riscv_restore_N``, which has no
source; the next step continues in the calling function. *Step Over*, *Step Into* and *Step
Out* (``finish``) otherwise work as usual.

To step without that stop, build without the helpers (the firmware becomes a little bigger):

.. code:: ini

   build_unflags = -msave-restore

``build_flags = -mno-save-restore`` does not work for this: the platform adds
``-msave-restore`` after the project's flags, while ``build_unflags`` removes it at the end.

Interrupt handlers
------------------

Breakpoints and stepping work in interrupt handlers, and stepping out of a handler
continues in the interrupted code. The call stack shown in a handler is wrong, though, and
*Step Out* (``finish``) does not return: GCC describes the return address of an interrupt
handler as ``ra``, not ``mepc``. Where the handler interrupted the program is in ``mepc``:

.. code:: text

   (gdb) info symbol $mepc
   work + 22 in section .text

``$mcause`` gives the cause (``0x8000000c`` is interrupt 12, SysTick). Both debug tools show
the CSRs.

Peripheral registers
--------------------

The *Peripherals* view of VS Code shows the chip's registers. The register descriptions come
from WCH's SVD files, which the platform brings for all chip families.

Debugging and low-power modes
-----------------------------

In sleep and standby modes the debug interface can stop, and the debugger loses the
connection. Avoid the low-power modes while debugging, or keep the debug module powered with
the ``DBGMCU`` settings of the SDK where the chip has them.
