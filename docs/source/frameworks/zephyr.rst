Zephyr
======

.. code:: ini

   framework = zephyr

The `Zephyr RTOS <https://www.zephyrproject.org>`__ supports some of WCH's chips. The platform builds it
from `framework-zephyr <https://github.com/Community-PIO-CH32V/framework-zephyr>`__, the same
way as PlatformIO's other platforms do (see
`PlatformIO's Zephyr documentation <https://docs.platformio.org/en/latest/frameworks/zephyr.html>`__).

So far, one board of the platform has Zephyr enabled: the USB PDMon (``usb_pdmon_ch32x035g8u6``),
with the `zephyr-blink <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/zephyr-blink>`__ example.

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
       ├── prj.conf             Kconfig options
       └── boards/
           └── usb_pdmon.overlay   devicetree overlay for the board

The first build downloads Zephyr, its modules and the build tools (CMake, Ninja, dtc), which
takes a while.

More boards
-----------

A board needs ``zephyr`` in its frameworks and a ``"zephyr": {"variant": "<Zephyr board name>"}``
entry in its definition (written by ``misc/scripts/gen_boarddefs.py``). Pull requests that add
further boards are welcome; see :doc:`/help/contributing`.
