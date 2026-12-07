Your First Project
==================

This page builds and uploads a blinky to a board through a WCH-LinkE. It uses the
CH32V003F4P6-EVT-R0, but every board works the same way; pick yours from
:doc:`/hardware/boards`.

Create the project
------------------

In PIO Home, click *New Project*, enter a name, choose the board (type "CH32" in the
*Board* field to filter) and a framework, and click *Finish*.

.. image:: ../img/pio_home_open_project.png
   :alt: PIO Home, with New Project, Open Project and Project Examples

Alternatively, open one of the :doc:`/examples` (*Project Examples* in PIO Home, or open
the example's folder in VS Code), or create the ``platformio.ini`` yourself:

.. code:: ini

   [env:ch32v003f4p6_evt_r0]
   platform = ch32v
   board = ch32v003f4p6_evt_r0
   framework = noneos-sdk
   monitor_speed = 115200

``board`` is the board ID from :doc:`/hardware/boards`; ``framework`` is one of
``noneos-sdk``, ``arduino``, ``ch32fun``, ``freertos``, ``rt-thread``, ``harmony-liteos``,
``tencent-os`` or ``zephyr`` (see the *Frameworks* section).

The code
--------

``src/main.c`` for the NoneOS SDK, blinking an LED on PC1:

.. code:: c

   #include <ch32v00x.h>
   #include <debug.h>

   int main(void)
   {
       NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
       SystemCoreClockUpdate();
       Delay_Init();

       GPIO_InitTypeDef gpio = {0};
       RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC, ENABLE);
       gpio.GPIO_Pin = GPIO_Pin_1;
       gpio.GPIO_Mode = GPIO_Mode_Out_PP;
       gpio.GPIO_Speed = GPIO_Speed_50MHz;
       GPIO_Init(GPIOC, &gpio);

       uint8_t on = 0;
       while (1)
       {
           GPIO_WriteBit(GPIOC, GPIO_Pin_1, (on ^= 1) ? Bit_SET : Bit_RESET);
           Delay_Ms(500);
       }
   }

The SDK's headers are named after the chip family: ``ch32v00x.h`` for the CH32V003,
``ch32v30x.h`` for the CH32V30x, ``CH58x_common.h`` for the CH58x and so on. The
`blinky-none-os <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/blinky-none-os>`__
example has one ``main.c`` for all chips.

Build
-----

Click the check mark in the status bar (*PlatformIO: Build*), or run ``pio run``. The first
build downloads the toolchain and the framework, which takes a minute.

.. image:: ../img/term_build.svg
   :class: terminal
   :alt: Output of pio run

Connect and upload
------------------

Connect the WCH-LinkE to the board:

.. list-table::
   :header-rows: 1

   * - WCH-LinkE
     - CH32V002 to V007, CH32M007 (1-wire)
     - Most other chips (2-wire)
   * - 3V3
     - VDD
     - VDD
   * - GND
     - GND
     - GND
   * - SWDIO
     - SWIO (PD1 on the CH32V003)
     - SWDIO
   * - SWCLK
     -
     - SWCLK

Then click the arrow in the status bar (*PlatformIO: Upload*), or run ``pio run -t upload``:

.. image:: ../img/term_upload.svg
   :class: terminal
   :alt: Output of pio run -t upload

``** Verified OK **`` means the flash was written and checked; the chip is reset and runs
the program. If the upload fails, see :doc:`/hardware/wch-link` (the probe firmware must be
recent) and :doc:`/help/troubleshooting`. Other ways to upload, e.g. the USB bootloader,
are on :doc:`/usage/uploading`.

Serial monitor
--------------

With the NoneOS SDK, ``printf`` writes to USART1 (on the CH32V003, TX is PD5) at 115200
baud. Connect it to the WCH-LinkE's RX pin and open the monitor with the plug icon in the
status bar, or ``pio device monitor``. See :doc:`/usage/serial-output`, also for printf
through the debug wire without a UART.

Debug
-----

Press F5 (or *Run > Start Debugging*). PlatformIO builds a debug build, uploads it and stops
at ``main()``. See :doc:`/usage/debugging`.
