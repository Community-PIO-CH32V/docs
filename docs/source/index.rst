PlatformIO for WCH RISC-V chips
================================

`platform-ch32v <https://github.com/Community-PIO-CH32V/platform-ch32v>`__ is a
community `PlatformIO <https://platformio.org>`__ platform for WCH's RISC-V microcontrollers:
the CH32V, CH32X, CH32L, CH32M and CH32H families and the CH56x, CH57x, CH58x, CH59x and
CH64x chips. It builds, uploads and debugs firmware from VS Code (or any other editor, with
the ``pio`` command line), with these frameworks:

- WCH's **NoneOS SDK** (the "Standard Peripheral Library" from WCH's EVT packages),
- **Arduino**, with several cores to choose from,
- **ch32fun** (formerly ch32v003fun),
- the RTOS ports from WCH's EVT packages: **FreeRTOS**, **RT-Thread**, **Huawei LiteOS** and **TencentOS Tiny**,
- **Zephyr**,
- or no framework at all.

The toolchain is WCH's GCC 15 from MounRiver Studio (GCC 12 and 8 can be selected), or the
upstream xPack GCC. Uploads and debugging use a WCH-Link(E) probe through WCH's OpenOCD, or
the chip's USB bootloader through ``wchisp``.

.. figure:: img/vscode_debugging.png
   :alt: A debug session on a CH32V003 in VS Code

   Debugging a CH32V003 in VS Code with a WCH-LinkE.

.. note::
   This is a community project; it is not made or supported by WCH or the PlatformIO team.
   Questions and bug reports are welcome in the
   `issue tracker <https://github.com/Community-PIO-CH32V/platform-ch32v/issues>`__.

.. toctree::
   :maxdepth: 1
   :caption: Getting Started

   getting-started/installation
   getting-started/first-project
   getting-started/updating

.. toctree::
   :maxdepth: 1
   :caption: Hardware

   hardware/boards
   hardware/development-boards
   hardware/wch-link
   hardware/ch32h41x

.. toctree::
   :maxdepth: 1
   :caption: Usage

   usage/building
   usage/toolchains
   usage/clock
   usage/memory
   usage/uploading
   usage/option-bytes
   usage/debugging
   usage/serial-output

.. toctree::
   :maxdepth: 1
   :caption: Frameworks

   frameworks/noneos-sdk
   frameworks/arduino
   frameworks/ch32fun
   frameworks/rtos
   frameworks/zephyr
   frameworks/baremetal

.. toctree::
   :maxdepth: 1
   :caption: Examples

   examples

.. toctree::
   :maxdepth: 1
   :caption: Help

   help/troubleshooting
   help/mounriver-import
   help/contributing
