NoneOS SDK
==========

.. code:: ini

   framework = noneos-sdk

WCH's own SDK, as in the EVT packages of each chip family: the peripheral library
(``ch32v30x_gpio.c`` and so on, also called "Standard Peripheral Library"), the startup code,
the system/clock code and the ``debug.c`` with delays and ``printf``. Code from WCH's
examples and from MounRiver Studio projects runs on it unchanged. It supports every chip of
the platform.

The platform builds the SDK from the
`framework-wch-noneos-sdk <https://github.com/Community-PIO-CH32V/framework-wch-noneos-sdk>`__
package, which holds the SDK of every chip family, with a few documented patches.

Headers
-------

Include the header of the chip family, then ``debug.h``:

.. list-table::
   :header-rows: 1

   * - Chips
     - Header
   * - CH32V003
     - ``ch32v00x.h``
   * - CH32V002, V004, V005, V006, V007, CH32M007
     - ``ch32v00X.h``
   * - CH32V103
     - ``ch32v10x.h``
   * - CH32V203, V208
     - ``ch32v20x.h``
   * - CH32V205
     - ``ch32v205.h``
   * - CH32V303, V305, V307, V317
     - ``ch32v30x.h``
   * - CH32V407, V467
     - ``ch32v4x7.h``
   * - CH32X033, X035
     - ``ch32x035.h``
   * - CH32X305, X315
     - ``ch32x3x5.h``
   * - CH32L103
     - ``ch32l103.h``
   * - CH32H41x
     - ``ch32h417.h``
   * - CH5xx
     - ``CH56x_common.h``, ``CH57x_common.h``, ``CH58x_common.h``, ``CH59x_common.h``

The board also defines a macro for its family (e.g. ``CH32V30X``, ``CH32V00Xx``), which lets one
source file serve several families; see the
`blinky-none-os <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/blinky-none-os>`__ example.

Options
-------

The SDK's parts can be replaced by the project's own versions, e.g. when importing a MounRiver
Studio project with modified startup or system files (see :doc:`/help/mounriver-import`).

Startup file
~~~~~~~~~~~~

The SDK's startup file for the chip (e.g. ``startup_ch32v30x_D8C.S``) is built by default.
To use one from the project, turn it off:

.. code:: ini

   board_build.use_builtin_startup_file = no

and put the startup file in ``src/``. If it is in a folder that is not built, name it:

.. code:: ini

   board_build.startup = Startup/startup_ch32v30x_D8C.S
   ; same as
   board_build.startup = $PROJECT_DIR/Startup/startup_ch32v30x_D8C.S

Relative paths are relative to the project folder.

System file
~~~~~~~~~~~

The SDK's ``system_<family>.c`` sets up the clock, as configured with
``board_build.clock_source`` and ``board_build.f_cpu`` (see :doc:`/usage/clock`). To use the
project's own:

.. code:: ini

   board_build.use_builtin_system_code = no

Debug code
~~~~~~~~~~

The SDK's ``debug.c`` has the delay functions (``Delay_Init()``, ``Delay_Ms()``, ``Delay_Us()``),
``USART_Printf_Init()``, the ``_write()`` that sends ``printf`` to the UART and ``_sbrk()`` for
``malloc()``. To use the project's own:

.. code:: ini

   board_build.use_builtin_debug_code = no

C++
~~~

C++ works out of the box: the platform's startup files call the constructors of global objects
(``__libc_init_array``) and the platform adds weak ``_init()`` and ``_fini()``. With a startup
file of the project, that has to call ``__libc_init_array`` itself, or C++ support is turned
off with

.. code:: ini

   board_build.cpp_support = no

Exceptions and RTTI are disabled (``-fno-exceptions -fno-rtti``); see :doc:`/usage/toolchains`
before turning exceptions on. The
`blinky-cpp-none-os <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/blinky-cpp-none-os>`__ example uses classes
and global constructors.

Further options
~~~~~~~~~~~~~~~

- ``board_build.use_lto = yes``: link-time optimization, see :doc:`/usage/building`.
- ``board_build.ldscript``, ``board_build.stack_size``, memory sizes: see :doc:`/usage/memory`.

Interrupt handlers
------------------

WCH's code declares interrupt handlers with

.. code:: c

   void TIM2_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));

``WCH-Interrupt-fast`` uses the QingKe cores' hardware register stacking. With the xPack GCC,
the platform replaces it with the standard ``interrupt`` attribute; see :doc:`/usage/toolchains`.

Bluetooth, USB, Ethernet libraries
----------------------------------

WCH's Bluetooth stack (CH57x, CH58x, CH59x, CH32V208), Ethernet library (CH32V307,
CH32H41x) and USB code come as precompiled libraries and source files in WCH's EVT
packages. The examples (``ble-*``, ``webserver-*``, ``usb-*``) show how to use them in a
PlatformIO project; see :doc:`/examples`.
