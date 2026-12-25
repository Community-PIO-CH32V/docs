Clock Configuration
===================

The system clock is set in the ``platformio.ini`` with two options:

.. code:: ini

   board_build.clock_source = hse+pll
   board_build.f_cpu = 144000000L

The platform turns them into the macro that WCH's ``system_<series>.c`` uses to set up the
clock (e.g. ``SYSCLK_FREQ_144MHz_HSE``) and prints the result at the start of every build:

.. code:: text

   Clock configuration:
     Source: hsi+pll
     Frequency: 48000000 Hz
     Macro: SYSCLK_FREQ_48MHz_HSI=48000000

This applies to the NoneOS SDK, the RTOS frameworks and the Arduino cores. ch32fun and Zephyr
set up the clock in their own way (``funconfig.h`` and the devicetree). With Zephyr, the
platform sets the clock source of the devicetree from ``board_build.clock_source``; the
frequency is Zephyr's (see :doc:`/frameworks/zephyr`).

Clock sources
-------------

``hsi``
   The internal RC oscillator, without PLL (8 MHz on most chips, 24 MHz on the CH32V00x).
``hse``
   An external crystal, without PLL.
``hsilp``
   The low-power internal oscillator (CH32L10x only).
``hsi+pll``
   The internal oscillator through the PLL. Works on every board, no crystal needed.
``hse+pll``
   An external crystal through the PLL. More accurate, needed e.g. for USB on some chips and
   for Ethernet.

Without PLL, the chip runs at the oscillator's frequency and ``f_cpu`` is ignored.

Most boards default to ``hsi+pll`` at the chip's maximum frequency, so that a board without
a crystal starts. The development boards with a crystal (e.g. ``ch32v307_evt``,
``ch32v203c8t6_evt_r0``) and the generic CH32V4x7 and CH32X3x5 definitions default to
``hse+pll``.

.. warning::
   With ``hse`` or ``hse+pll`` and no crystal (or a crystal of another frequency than the
   SDK's ``HSE_VALUE``, usually 8 MHz), the chip does not start or runs at the wrong speed.

Frequencies
-----------

WCH's system files can only set a few frequencies. The platform checks ``f_cpu`` against the
list for the chip and stops the build with the allowed values if it is not one of them.

.. list-table::
   :header-rows: 1
   :widths: 25 55 20

   * - Series
     - ``f_cpu`` with PLL (MHz)
     - Default
   * - CH32V003, CH32V002 to V007, CH32M007
     - 8, 24, 48
     - 48
   * - CH32V103
     - 48, 56, 72
     - 72
   * - CH32V203, V208, V303, V305, V307, V317
     - 48, 56, 72, 96, 120, 144
     - 144
   * - CH32V205
     - 40, 80, 120, 160, 192
     - 192
   * - CH32V407, V467
     - 60, 120, 175, 200 (HCLK; the system clock is twice that)
     - 200
   * - CH32X033, X035
     - 8, 12, 16, 24, 48 (``hsi+pll`` only)
     - 48
   * - CH32X305, X315
     - 240, 312.5, 480 (core clock)
     - 480
   * - CH32L103
     - 48, 56, 72, 96
     - 96
   * - CH32H41x
     - 400, 480 (system clock), see :doc:`/hardware/ch32h41x`
     - 400
   * - CH641
     - 8, 24, 48 (``hsi+pll`` only)
     - 48
   * - CH643
     - 8, 12, 16, 24, 48 (``hsi+pll`` only)
     - 48
   * - CH56x
     - 15, 30, 60, 80, 96, 120 (``FREQ_SYS``)
     - 120

The ch32-community Arduino core also has 100 MHz for the CH32V407/V467 (``hse+pll`` with a
25 MHz crystal). The Adafruit Metro and XPU Labs Petros boards default to it there, because
the core's ``Wire`` needs it (see :doc:`/frameworks/arduino`). The CH32V467's PSRAM works at
100 and 200 MHz only.

The CH32V407/V467, CH32X3x5 and CH32H41x only run from the PLL, so their clock source must
be ``hsi+pll`` or ``hse+pll``.

CH57x, CH58x, CH59x
~~~~~~~~~~~~~~~~~~~

On the Bluetooth chips the program sets the clock itself, with
``SetSysClock(CLK_SOURCE_PLL_60MHz)`` or similar at the start of ``main()``.
``board_build.f_cpu`` is not used for them (it is only shown in the build output).

Without the platform's clock setup
----------------------------------

A project that has its own ``system_<series>.c`` (``board_build.use_builtin_system_code = no``,
see :doc:`/frameworks/noneos-sdk`) sets the clock there; the platform's macro is then
ignored.
