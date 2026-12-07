PlatformIO CH32V documentation
==============================

Source of https://pio-ch32v.readthedocs.io/, the documentation of
`platform-ch32v <https://github.com/Community-PIO-CH32V/platform-ch32v>`__.

A push to ``main`` rebuilds the site on Read the Docs. The boards and examples pages
are generated from the platform's ``develop`` branch during the build (``tools/``,
``.readthedocs.yaml``).

Local build::

   pip install -r requirements.txt
   python tools/gen_boards.py ../platform-ch32v docs/source/hardware/boards.rst
   python tools/gen_examples.py ../platform-ch32v docs/source/examples.rst
   sphinx-build -b html docs/source docs/build/html
