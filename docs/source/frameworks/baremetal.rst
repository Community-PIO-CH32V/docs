Without a Framework
===================

Without a ``framework`` line, the platform only compiles and links the project's own files,
with the toolchain and flags of :doc:`/usage/building`. The project brings everything else:
startup code, linker script, register definitions.

.. code:: ini

   [env:ch32v003f4p6_evt_r0]
   platform = ch32v
   board = ch32v003f4p6_evt_r0
   board_build.ldscript = src/ch32v003.ld
   build_flags = -lgcc

See the `baremetal-ch32v003 <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/baremetal-ch32v003>`__
and `baremetal-ch32v003-blinky <https://github.com/Community-PIO-CH32V/platform-ch32v/tree/develop/examples/baremetal-ch32v003-blinky>`__
examples. Uploading, debugging and the ``sdi_printf_monitor`` target work as with any framework.
