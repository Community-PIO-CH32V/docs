Zephyr
======

.. code:: ini

   framework = zephyr

The `Zephyr RTOS <https://www.zephyrproject.org>`__ supports many of WCH's chips. The platform
builds it from PlatformIO's `framework-zephyr <https://registry.platformio.org/tools/platformio/framework-zephyr>`__
package, which is upstream Zephyr (4.5) with PlatformIO's build scripts, the same package as on
PlatformIO's other platforms (see
`PlatformIO's Zephyr documentation <https://docs.platformio.org/en/latest/frameworks/zephyr.html>`__).
WCH's chips are supported by Zephyr itself, with its ``hal_wch`` module.

Boards
------

Each PlatformIO board with Zephyr uses one of Zephyr's WCH boards, which decides the console
UART and the LED aliases (``led0``, ...). Where the Zephyr board has no LED, a devicetree overlay
can add one (see `Project layout`_):

.. list-table::
   :header-rows: 1

   * - PlatformIO board
     - Zephyr board
     - Console (TX)
     - ``led0``
   * - ``ch32v003f4p6_evt_r0``, ``genericCH32V003F4P6``, ``UIAPduino_Pro_Micro_CH32V003_v1dot4``
     - `ch32v003evt <https://docs.zephyrproject.org/latest/boards/wch/ch32v003evt/doc/index.html>`__
     - USART1, PD5
     - PD4
   * - ``genericCH32V103C8T6``
     - `ch32v103evt <https://docs.zephyrproject.org/latest/boards/wch/ch32v103evt/doc/index.html>`__
     - USART1, PA9
     - none
   * - ``ch32v203c8t6_evt_r0``, ``genericCH32V203C8T6``, ``suzuno32rv``
     - `ch32v203c8t6evt <https://docs.zephyrproject.org/latest/boards/wch/ch32v203c8t6evt/doc/index.html>`__
     - USART3, PB10
     - none
   * - ``genericCH32V303VCT6``
     - `ch32v303vct6_evt <https://docs.zephyrproject.org/latest/boards/wch/ch32v303vct6_evt/doc/index.html>`__
     - USART1, PA9
     - none
   * - ``genericCH32V305FBP6``
     - `ch32v305f_evt_r0 <https://docs.zephyrproject.org/latest/boards/wch/ch32v305f_evt_r0/doc/index.html>`__
     - USART3, PB10
     - PB6
   * - ``ch32v307_evt``, ``genericCH32V307VCT6``
     - `ch32v307v_evt_r1 <https://docs.zephyrproject.org/latest/boards/wch/ch32v307v_evt_r1/doc/index.html>`__
     - USART1, PA9
     - PD0

These are the boards whose chip is exactly the chip of the Zephyr board (same package, flash
and RAM). Other chips of the same series, and the chips Zephyr supports without a board
(CH32V208, CH32V317, CH570, CH572) or that the platform does not map yet (CH32V006, CH32H417) need their own Zephyr board definition; see
`More boards`_.

From the PlatformIO board, the platform adds to Zephyr's board:

- the clock source, ``board_build.clock_source`` (``hsi+pll``, ``hsi`` or ``hse+pll``): Zephyr's
  EVT boards use the crystal, and most PlatformIO boards the internal oscillator. The frequency
  is the one of Zephyr's clock tree; ``board_build.f_cpu`` has no effect.
- the flash size, ``board_upload.maximum_size``. The flash is at ``0x00000000`` on the CH32V003,
  as with the other frameworks; on the CH32V103, V20x and V30x it stays at ``0x08000000``, where
  Zephyr's startup code jumps to. Upload and debugging handle both.

Everything else is changed with a devicetree overlay in the project (see below).

.. note::
   The USB PDMon (``usb_pdmon_ch32x035g8u6``) had Zephyr support with an older, modified Zephyr
   3.5. Zephyr itself does not support the CH32X035 yet
   (`zephyrproject-rtos/zephyr#127332 <https://github.com/zephyrproject-rtos/zephyr/pull/127332>`__),
   so the board has no Zephyr support until it does.

Project layout
--------------

A Zephyr project has a ``zephyr/`` folder next to ``src/``:

.. code:: text

   project/
   ├── platformio.ini
   ├── src/
   │   └── main.c
   └── zephyr/
       ├── CMakeLists.txt
       ├── prj.conf                Kconfig options
       └── boards/
           └── ch32v003evt.overlay devicetree overlay for the Zephyr board (optional)

``zephyr/CMakeLists.txt``:

.. code:: cmake

   cmake_minimum_required(VERSION 3.20.0)
   find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
   project(my_project)

   target_sources(app PRIVATE ../src/main.c)

See the `zephyr-blink <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/zephyr-blink>`__
example.

The first build downloads Zephyr, the build tools (CMake, Ninja, dtc) and Zephyr's modules, and
installs Zephyr's Python packages; it takes several minutes, and needs ``git``. Later builds
are fast.

On Intel Macs, Zephyr is built with the xPack GCC, since WCH's GCC 8 does not know the
instruction set names Zephyr passes (see :doc:`/usage/toolchains`). With the xPack GCC, Zephyr
uses the toolchain's newlib-nano instead of its own picolibc, which does not compile against
xPack's headers; on the CH32V003 that leaves less room (the blinky example uses 16.0 of 16 KB).

Upload and debugging
--------------------

Uploading and debugging work as with the other frameworks (see :doc:`/usage/uploading` and
:doc:`/usage/debugging`); tested with ``wch-link`` (OpenOCD) and ``wlink``.

More boards
-----------

A PlatformIO board needs ``zephyr`` in its frameworks and a ``"zephyr": {"variant": "<Zephyr board>"}``
entry in its definition, written by ``misc/scripts/gen_boarddefs.py`` (``ZEPHYR_BOARDS``). For a
chip without a Zephyr board, the board definition has to be added to Zephyr, or to the project
with Zephyr's ``BOARD_ROOT``. Pull requests are welcome; see :doc:`/help/contributing`.
