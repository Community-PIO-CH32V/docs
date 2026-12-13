Updating
========

The platform changes often: new chips, new SDK versions, fixes. If a board, framework or
option from this documentation is missing, update the platform first.

Installed platform (``platform = ch32v``)
-----------------------------------------

.. code:: bash

   pio pkg update -g -p ch32v

In VS Code: PIO Home > *Platforms* > *Updates*.

This installs the newest version of the ``develop`` branch. The packages the platform uses
(toolchains, frameworks, tools) are pinned by the platform and are updated on the next build.

Platform from the repository in the project
-------------------------------------------

A project can name the platform's repository instead:

.. code:: ini

   [env]
   ; the development version, updated with "pio pkg update"
   platform = https://github.com/Community-PIO-CH32V/platform-ch32v.git

   ; or a fixed commit, for reproducible builds
   ; platform = https://github.com/Community-PIO-CH32V/platform-ch32v.git#c50eb83

``pio pkg update`` in the project folder updates the first form.

Starting from scratch
---------------------

If an update leaves something broken, delete the platform and its packages, then build again;
everything is downloaded anew. On Windows, the folders are

- ``C:\Users\<user>\.platformio\platforms\ch32v*``
- ``C:\Users\<user>\.platformio\packages\framework-*ch*``, ``...\packages\toolchain-riscv*``,
  ``...\packages\tool-openocd-riscv-wch``, ``...\packages\tool-wlink``, ``...\packages\tool-wchisp``
  and ``...\packages\tool-minichlink``
- ``C:\Users\<user>\.platformio\.cache``

On Linux and macOS, ``~/.platformio/`` instead.
