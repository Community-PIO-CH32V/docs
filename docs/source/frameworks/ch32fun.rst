ch32fun
=======

.. code:: ini

   framework = ch32fun   ; "ch32v003fun" also works

`ch32fun <https://github.com/cnlohr/ch32fun>`__ (formerly ch32v003fun) by CNLohr is a minimal
SDK: one header, ``ch32fun.h``, with register definitions and helpers, and very small
binaries. It started on the CH32V003 and supports most CH32V, CH32X, CH32L, CH32H and CH5xx
chips by now. Its ``extralibs`` (e.g. the rv003usb software USB stack, SSD1306) are in the
include path.

.. code:: c

   #include "ch32fun.h"

   int main()
   {
       SystemInit();
       funGpioInitAll();
       funPinMode(PD0, GPIO_Speed_10MHz | GPIO_CNF_OUT_PP);

       while (1) {
           funDigitalWrite(PD0, FUN_HIGH);
           Delay_Ms(250);
           funDigitalWrite(PD0, FUN_LOW);
           Delay_Ms(250);
       }
   }

Configuration
-------------

ch32fun is configured with a ``funconfig.h`` in ``src/`` or ``include/`` (clock source, printf
through the debug interface or the UART, ...). The chip define (e.g. ``CH32V003``) comes from
the board. A ``funconfig.h`` with all options commented out is in the
`blinky-ch32fun <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/blinky-ch32fun>`__ example;
see the ch32fun documentation for their meaning.

The clock is configured in ``funconfig.h`` (``FUNCONF_USE_PLL``, ``FUNCONF_USE_HSE``,
``FUNCONF_SYSTEM_CORE_CLOCK``), not with ``board_build.clock_source``.

printf
------

With ``FUNCONF_USE_DEBUGPRINTF`` (the default), ``printf`` goes through the debug interface to
the WCH-LinkE. ``pio run -t sdi_printf_monitor`` shows it, with ``minichlink -T``. With
``FUNCONF_USE_UARTPRINTF``, it goes to USART1 at ``FUNCONF_UART_PRINTF_BAUD``, for the serial
monitor.

Uploading and debugging
-----------------------

The default ``upload_protocol = wch-link`` (OpenOCD) works. ch32fun's own ``minichlink`` is the
alternative (``upload_protocol = minichlink``); see :doc:`/usage/uploading`. Debugging works
with both; OpenOCD is the more reliable one.

Examples
--------

``blinky-ch32fun``, ``blinky-ch32fun-ch5xx``, ``ch32fun-blink``, ``ch32fun-oled`` and
``ch32fun-rv003usb-composite-hid``, see :doc:`/examples`. Many more are in ch32fun's own
``examples`` folder; to build one, copy its ``.c`` files and ``funconfig.h`` into ``src/``.
