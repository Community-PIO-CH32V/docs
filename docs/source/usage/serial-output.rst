Serial Output (printf)
======================

UART
----

With the NoneOS SDK and the RTOS frameworks, ``printf`` goes to a UART once
``USART_Printf_Init(115200)`` has been called (the SDK's ``debug.c``, see
:doc:`/frameworks/noneos-sdk`). The UART is USART1 by default (on the CH32V003: TX on PD5);
the ``DEBUG`` macro selects another one or another pin mapping (the values are in the
chip's ``debug.h``), e.g.:

.. code:: ini

   ; CH32V30x: USART2
   build_flags = -DDEBUG=DEBUG_UART2
   ; CH32V003: USART1 with TX on PD0
   ; build_flags = -DDEBUG=DEBUG_UART1_Remap1

Connect the chip's TX to the RX pin of the WCH-LinkE (or of any USB-serial adapter) and open
the serial monitor (the plug icon in VS Code's status bar, or ``pio device monitor``):

.. code:: ini

   monitor_speed = 115200

With Arduino, ``Serial.begin(115200)`` and ``Serial.print()`` do the same.

printf over the debug interface (SDI)
-------------------------------------

The CH32V003 and some other chips can send ``printf`` through the debug wire to the
WCH-LinkE, without a UART. The WCH-LinkE then outputs it on its serial port.

NoneOS SDK
~~~~~~~~~~

1. Build with ``SDI_PRINT``:

   .. code:: ini

      build_flags = -DSDI_PRINT=1
      monitor_speed = 921600

2. Call ``SDI_Printf_Enable()`` instead of ``USART_Printf_Init()`` at the start.
3. Switch the probe to SDI printf once: ``pio run -t sdi_printf`` (*Platform > Enable SDI
   Printf* in VS Code). ``pio run -t disable_sdi_printf`` switches it back to the UART.

   .. image:: ../img/sdi_printf.png
      :alt: The Platform tasks in VS Code, with Enable SDI Printf

4. Open the serial monitor on the WCH-LinkE's serial port.

The `sdi-printf-ch32v003 <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/sdi-printf-ch32v003>`__
example does all of this.

ch32fun
~~~~~~~

ch32fun has its own debug printf. ``pio run -t sdi_printf_monitor`` (*Monitor SDI Printf*)
shows it with ``minichlink -T``; the serial monitor is not used. See the
`ch32fun documentation <https://github.com/cnlohr/ch32fun>`__.

USB CDC
-------

Chips with USB can be a USB serial port themselves: with the Arduino cores via
Adafruit TinyUSB (see :doc:`/frameworks/arduino`), with the NoneOS SDK see the
`usb-cdc-wch32v307-none-os <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/usb-cdc-wch32v307-none-os>`__ example.
