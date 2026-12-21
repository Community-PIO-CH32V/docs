RTOS: FreeRTOS, RT-Thread, LiteOS, TencentOS
=============================================

The platform has the RTOS ports from WCH's current EVT packages. Each is built on top of the
:doc:`noneos-sdk`, so the SDK's peripheral library, ``debug.c`` and all of its options are
available too.

.. list-table::
   :header-rows: 1
   :widths: 22 18 60

   * - RTOS
     - ``framework``
     - Chips
   * - FreeRTOS
     - ``freertos``
     - CH32V002/004/005/006/007, CH32M007, CH32V10x, V20x, V30x, V4x7, X035, X3x5, L103, CH643, CH32H41x (both cores), CH58x, CH585, CH59x
   * - RT-Thread Nano
     - ``rt-thread``
     - CH32V10x, V20x, V30x, V4x7, X035, X3x5, L103, CH643, CH32H41x (both cores), CH58x, CH585, CH59x
   * - Huawei LiteOS-M (OpenHarmony)
     - ``harmony-liteos``
     - CH32V10x, V20x, V30x, V4x7, X035, X3x5, L103, CH643, CH58x, CH585, CH59x
   * - TencentOS Tiny
     - ``tencent-os``
     - CH32V10x, V20x, V30x, V4x7, X035, X3x5, L103, CH643

The CH32V003 (2 KB RAM) is too small for them.

CH32V002/004/005/006/007 and CH32M007
-------------------------------------

WCH has no RTOS port for these chips. The platform's FreeRTOS port is WCH's CH32X035 port,
changed to save only the 16 registers of the RV32E core. With 4 to 8 KB RAM, use static
allocation: with ``configSUPPORT_STATIC_ALLOCATION`` 1 and ``configSUPPORT_DYNAMIC_ALLOCATION`` 0
in ``FreeRTOSConfig.h``, the firmware has no FreeRTOS heap at all. The
`blinky-freertos-static-ch32v00x <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/blinky-freertos-static-ch32v00x>`__
example does this; its two tasks, a queue and a software timer need 2.5 KB RAM in total.

Write interrupt handlers with ``INT_STACK_IRQ_HANDLER(TIM2_IRQHandler) { ... }``, so that they
run on the interrupt stack and the tasks' stacks can stay small.

Configuration from the project
------------------------------

The RTOS's configuration header comes from the project, as in WCH's examples. Put it in
``src/`` or ``include/``:

.. list-table::
   :header-rows: 1

   * - RTOS
     - Files from the project
   * - FreeRTOS
     - ``FreeRTOSConfig.h``
   * - RT-Thread
     - ``ch32v_it.c``/``ch32v_it.h`` (interrupt handlers); ``rtconfig.h`` comes with the port
   * - LiteOS
     - ``target_config.h``, ``ch32v_it.c``/``ch32v_it.h``
   * - TencentOS
     - nothing; the configuration comes with the port

The easiest start is the matching example, which has these files for every supported chip:
`blinky-freertos <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/blinky-freertos>`__,
`hello-world-rt-thread <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/hello-world-rt-thread>`__,
`hello-world-harmony-liteos <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/hello-world-harmony-liteos>`__,
`hello-world-tencent-os <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/hello-world-tencent-os>`__,
and the ``-ch5xx`` and ``-h41x-dual`` variants for the Bluetooth chips and the CH32H41x.

Startup file
------------

The RTOS ports need small changes in the startup code (e.g. for the interrupt stack and the
context switch). The platform makes them automatically; on the CH5xx chips it uses the port's
own startup file instead of the SDK's. With ``board_build.use_builtin_startup_file = no``,
the project's startup file must have these changes itself.

Example
-------

.. code:: ini

   [env:genericCH32V307VCT6]
   platform = ch32v
   board = genericCH32V307VCT6
   framework = freertos
   monitor_speed = 115200

.. code:: c

   #include "debug.h"
   #include "FreeRTOS.h"
   #include "task.h"

   static void blink_task(void *arg)
   {
       while (1) {
           printf("tick\r\n");
           vTaskDelay(pdMS_TO_TICKS(500));
       }
   }

   int main(void)
   {
       NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);
       SystemCoreClockUpdate();
       Delay_Init();
       USART_Printf_Init(115200);

       xTaskCreate(blink_task, "blink", 256, NULL, 5, NULL);
       vTaskStartScheduler();
       while (1) {}
   }
