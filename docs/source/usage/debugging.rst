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

Debug tools
-----------

``debug_tool`` selects the debug server:

``wch-link`` (default)
   WCH's OpenOCD. Works with every chip. With the CH32H41x, each core has its own GDB port; see
   :doc:`/hardware/ch32h41x`.
``minichlink``
   ch32fun's ``minichlink`` as a GDB server, for the 1-wire chips. Not as reliable as OpenOCD;
   use it only if OpenOCD is not an option.

Breakpoints
-----------

The firmware runs from flash, so GDB uses the core's hardware breakpoints, of which there
are only a few. If GDB cannot insert a breakpoint when continuing, delete some.

Peripheral registers
--------------------

The *Peripherals* view of VS Code shows the chip's registers. The register descriptions come
from WCH's SVD files, which the platform brings for all chip families.

Debugging and low-power modes
-----------------------------

In sleep and standby modes the debug interface can stop, and the debugger loses the
connection. Avoid the low-power modes while debugging, or keep the debug module powered with
the ``DBGMCU`` settings of the SDK where the chip has them.
