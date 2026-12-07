Installation
============

This page installs VS Code, PlatformIO, the CH32V platform and, depending on the
operating system, drivers or udev rules for the WCH-Link(E) probe and the USB bootloader.
PlatformIO's own guide is
`Getting started with VSCode + PlatformIO <https://docs.platformio.org/en/latest/integration/ide/vscode.html#installation>`__.

Install VS Code and PlatformIO
------------------------------

1. Download and install VS Code from https://code.visualstudio.com/.
2. Open the *Extensions* sidebar, search for "PlatformIO IDE" and click *Install*.

.. image:: ../img/pio_extension_install.png
   :alt: Installing the PlatformIO IDE extension

Install the CH32V platform
--------------------------

Click the PlatformIO icon (the ant head) in the sidebar and open *PIO Home*.

.. image:: ../img/pio_home.png
   :alt: Opening PIO Home

In PIO Home, go to *Platforms* and choose *Advanced Installation*.

.. image:: ../img/platform_install.png
   :alt: Platforms, Advanced Installation

Enter the repository URL and click *Install*:

::

   https://github.com/Community-PIO-CH32V/platform-ch32v.git

.. image:: ../img/platform_install_2.png
   :alt: Entering the platform URL

The platform is now installed as ``ch32v``. Toolchain and framework packages are downloaded
on the first build that needs them.

With the `PlatformIO Core CLI <https://docs.platformio.org/en/latest/integration/ide/vscode.html#platformio-core-cli>`__,
the same is one command:

.. code:: bash

   pio pkg install -g -p https://github.com/Community-PIO-CH32V/platform-ch32v.git

.. note::
   The platform is not in the PlatformIO registry. ``platform = ch32v`` in a
   ``platformio.ini`` uses the installed copy; a project can instead name the repository
   directly (``platform = https://github.com/Community-PIO-CH32V/platform-ch32v.git``),
   so that it installs itself on a new machine. See :doc:`updating`.

Supported host systems
----------------------

.. list-table::
   :header-rows: 1

   * - Host
     - Toolchain
     - Notes
   * - Windows x64
     - WCH GCC 15 (12, 8)
     - WCH-Link driver needed, see below
   * - Linux x86_64
     - WCH GCC 15 (12, 8)
     - udev rules needed, see below
   * - Linux ARM64 (e.g. Raspberry Pi)
     - xPack GCC 15
     - WCH has no toolchain for it
   * - macOS Apple Silicon
     - WCH GCC 15 (12, 8)
     -
   * - macOS Intel
     - WCH GCC 8 or xPack GCC 15, per chip
     - see :doc:`/usage/toolchains`

Windows: drivers
----------------

WCH-Link(E) probe
~~~~~~~~~~~~~~~~~

Uploading and debugging through a WCH-Link or WCH-LinkE need WCH's USB driver:

1. Download the `WCH-Link driver package <https://github.com/Community-PIO-CH32V/wchlink-driver-windows/archive/refs/heads/main.zip>`__
   and unpack it.
2. Run ``WCHLink\SETUP.EXE`` and follow the installer.
3. Run ``WCHLinkSER\SETUP.EXE`` and follow the installer.

With the probe plugged in, the device manager then shows an interface and a serial port
(the probe's UART):

.. image:: ../img/wchlink_driver.png
   :alt: WCH-Link in the device manager

USB bootloader
~~~~~~~~~~~~~~

Uploading through the chip's own USB bootloader (``upload_protocol = isp``) needs the WinUSB
driver for the bootloader device:

1. Download `Zadig <https://zadig.akeo.ie/>`__ and start it.
2. Enable *Options > List All Devices*.
3. Put the board into bootloader mode: on most boards, BOOT0 to 3.3 V (and BOOT1 to GND),
   or hold the *BOOT* button, while plugging it in.
4. Select the "USB Module" device.
5. Select *WinUSB* on the right and click *Replace Driver*.

.. image:: ../img/zadig.png
   :alt: Zadig with WinUSB for the USB Module

.. note::
   The CH5xx chips leave the bootloader after a few seconds. When you hear the USB
   disconnect sound during the driver installation, replug the board while holding BOOT;
   the installation then goes through.

Linux: udev rules
-----------------

Without udev rules, only root can open the WCH-Link(E) and the USB bootloader.

1. Install PlatformIO's udev rules, as in the
   `PlatformIO documentation <https://docs.platformio.org/en/latest/core/installation/udev-rules.html>`__.
2. Append these lines to ``/etc/udev/rules.d/99-platformio-udev.rules``:

   ::

      SUBSYSTEM=="usb|tty", ATTRS{idVendor}=="1a86", ATTRS{idProduct}=="8010", GROUP:="plugdev"
      SUBSYSTEM=="usb|tty", ATTRS{idVendor}=="4348", ATTRS{idProduct}=="55e0", GROUP:="plugdev"
      SUBSYSTEM=="usb|tty", ATTRS{idVendor}=="1a86", ATTRS{idProduct}=="8012", GROUP:="plugdev"
      SUBSYSTEM=="usb|tty", ATTRS{idVendor}=="1a86", ATTRS{idProduct}=="55e0", GROUP:="plugdev"

   ``1a86:8010`` and ``1a86:8012`` are the WCH-Link(E) in its RISC-V and ARM modes,
   ``4348:55e0`` and ``1a86:55e0`` the USB bootloader.
3. Make sure your user is in the ``plugdev`` group (``sudo usermod -aG plugdev $USER``);
   on distributions without it, use another group, e.g. ``uucp``.
4. Reload the rules (``sudo udevadm control --reload-rules && sudo udevadm trigger``) or reboot,
   and log in again for the group change.

macOS
-----

No drivers or rules are needed; the WCH-Link(E) and the USB bootloader are opened through libusb.

Next: :doc:`first-project`.
