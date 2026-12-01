Micropython Apps
================

Open source embedded software applications for [MicroPython](https://micropython.org/) devices such as ESP32, OpenMV, Pi Pico, etc.


Flashing MicroPython
--------------------

Some platforms may run MicroPython by default, others will require [a recent MicroPython build](https://micropython.org/download/) to be flashed.

### ESP32

ESP32 boards can be flashed using [esptool](https://docs.espressif.com/projects/esptool/).  Installing esptool, for instance on modern Ubuntu distros, may be as simple as follows:

    pipx install esptool

To confirm if the target ESP32 board is connected via USB:

    esptool chip-id

Once confirmed that the target ESP32 board is connected, erase the flash:

    esptool erase-flash

Then download and flash the corresponding _board-specific_ MicroPython image to the specified start address, updating the image version in the command as required:

| Board | MicroPython Image | Command |
|:------|:------------------|:--------|
| [XIAO ESP32-C5](https://www.seeedstudio.com/Seeed-Studio-XIAO-ESP32C5-p-6609.html) | [SEEED_XIAO_ESP32C5](https://micropython.org/download/SEEED_XIAO_ESP32C5/) | `esptool write-flash 0x2000 SEEED_XIAO_ESP32C5-20260824-v1.29.0.bin` |
| [XIAO ESP32-S3](https://www.seeedstudio.com/XIAO-ESP32S3-p-5627.html) | [SEEED_XIAO_ESP32S3](https://micropython.org/download/SEEED_XIAO_ESP32S3/) | `esptool write-flash 0 SEEED_XIAO_ESP32S3-20260824-v1.29.0.bin` |


Contributing
------------

Discover [how to contribute](CONTRIBUTING.md) to this open source project which upholds a standard [code of conduct](CODE_OF_CONDUCT.md).


Security
--------

Consult our [security policy](SECURITY.md) for best practices using this open source software and to report vulnerabilities.


License
-------

MIT License

Copyright (c) 2026 [reelyActive](https://www.reelyactive.com)

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.