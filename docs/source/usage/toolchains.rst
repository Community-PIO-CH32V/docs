Toolchains
==========

The platform has two compiler toolchains: WCH's GCC from MounRiver Studio, and the upstream
xPack GNU RISC-V Embedded GCC. It picks one per host and chip; ``platformio.ini`` can
override the choice.

WCH GCC (default)
-----------------

WCH's GCC knows the extensions of WCH's QingKe cores: the ``xw`` compressed instructions,
the ``WCH-Interrupt-fast`` interrupt attribute for the hardware register stacking (HPE), and
the ``mcpy`` instruction. Three versions are available:

.. list-table::
   :header-rows: 1

   * - ``board_build.gcc_version``
     - Version
     - Hosts
   * - ``15`` (default)
     - GCC 15.2.0, MounRiver Studio 3.0.0 (``riscv32-wch-elf-``)
     - Windows x64, Linux x86_64, macOS Apple Silicon
   * - ``12``
     - GCC 12 (``riscv-wch-elf-``)
     - Windows x64, Linux x86_64, macOS Apple Silicon
   * - ``8``
     - GCC 8 (``riscv-none-embed-``)
     - Windows x64, Linux x86_64, both kinds of Mac; the only one for Intel Macs

.. code:: ini

   [env:my_board]
   board_build.gcc_version = 12

.. note::
   With WCH's GCC 15, C++ exceptions do not work: WCH built its ``libstdc++`` without unwind
   tables, so every ``throw`` ends in ``std::terminate``. Exceptions are off by default anyway
   (``-fno-exceptions``); a project that needs them can use GCC 12 or xPack.

xPack GCC
---------

The `xPack GNU RISC-V Embedded GCC <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack>`__
15.2.0 is upstream GCC (``riscv-none-elf-``), with builds for Windows, Linux x86_64 and ARM64,
and both kinds of Mac:

.. code:: ini

   [env:my_board]
   board_build.toolchain = xpack   ; wch (default) or xpack

Upstream GCC does not know WCH's extensions, so the platform adapts the build:

- ``xw`` is removed from ``-march``; the code is slightly larger.
- ``__attribute__((interrupt("WCH-Interrupt-fast")))`` becomes the standard ``interrupt``
  attribute. The handler then saves the registers it uses itself, even where the hardware
  stacking already did; this costs up to about 70 bytes and some cycles per handler, but is
  correct.
- WCH's ``mcpy`` instruction (used by the SDK's ``__MCPY()``) is emitted with an assembler macro.
- ``printf`` is newlib-nano's, which is about 4 KB larger than WCH's ``libprintf``; on the
  CH32V003 with its 16 KB flash that matters.
- ``<stdint.h>`` is included in every file, as WCH's ``<stdio.h>`` effectively does: code
  written for WCH's toolchain often uses ``uint32_t`` and friends without including it.

Defaults per host
-----------------

.. list-table::
   :header-rows: 1

   * - Host
     - Default
   * - Windows x64, Linux x86_64, macOS Apple Silicon
     - WCH GCC 15
   * - Linux ARM64 (Raspberry Pi, ...)
     - xPack GCC (WCH has no toolchain for it)
   * - macOS Intel
     - WCH GCC 8 where it can build the project, otherwise xPack GCC (below)

On Intel Macs, WCH only has GCC 8, which falls short for some chips. These use xPack GCC:

- chips with instruction set extensions GCC 8 lacks: the CH32V002/V004/V005/V006/V007, CH32M007
  and CH641 (``zmmul``, hardware multiplication) and the CH32H41x, CH32X305/X315, CH32V205
  and CH570/572/584/585 (``zba``, ``zbb``, ``zbc``, ``zbs``). GCC 8 would leave them out,
  e.g. multiply in software;
- the CH32V407/V467, whose SDK uses CSRs GCC 8's assembler does not know;
- the Arduino framework, whose linker scripts and flags GCC 8's linker rejects;
- the Zephyr framework, which always builds with ``zicsr`` and ``zifencei`` in ``-march``.

Everything else on Intel Macs keeps WCH's GCC 8, which has all their instructions including
``xw``. ``board_build.toolchain = wch`` or ``xpack`` always overrides the default.

With ``board_build.gcc_version = 8`` set explicitly, WCH's GCC 8 also builds for the chips of the
first point: the platform drops the ``z...`` extensions from ``-march`` (e.g.
``rv32imafc_zba_zbb_zbc_zbs_xw`` becomes ``rv32imafcxw``), so the code runs without those
instructions.

Instruction sets per toolchain
------------------------------

The platform passes the largest instruction set that the chip and the selected toolchain have in
common. For the CH32V407/V467, the chips with the most extensions, and the Arduino
framework or the NoneOS SDK, that is:

.. list-table::
   :header-rows: 1

   * - Toolchain
     - ``-march``
     - Vector code
   * - WCH GCC 15
     - ``rv32imac_zba_zbb_zbc_zbs_zve64x_zvl64b_zvbb_xw``
     - yes; its C library also uses the bit manipulation instructions
   * - xPack GCC 15
     - ``rv32imac_zicsr_zifencei_zba_zbb_zbc_zbs_zve64x_zvl64b_zvbb``
     - yes; the C library is built without vector and bit manipulation instructions
   * - WCH GCC 12
     - ``rv32imac_zba_zbb_zbc_zbs_xw``
     - no
   * - WCH GCC 8
     - ``rv32imacxw``
     - no; it cannot build the SDK of these chips either (see above)

On Intel Macs, xPack is therefore the only toolchain with vector instructions, and the default
for these chips. See :doc:`building` for the other frameworks
and for setting ``-march`` yourself.

Using a toolchain outside the platform
--------------------------------------

The toolchains are PlatformIO packages: ``toolchain-riscv`` (WCH) and ``toolchain-riscv-xpack``.
Their ``bin/`` folders are in ``~/.platformio/packages/``. ``platform_packages`` can replace
them, e.g. with a local build:

.. code:: ini

   platform_packages = toolchain-riscv@symlink:///path/to/my/toolchain
