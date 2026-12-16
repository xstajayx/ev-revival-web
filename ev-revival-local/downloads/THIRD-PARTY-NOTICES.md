# EV Revival Local for ESP32-2432S028 • 17 November 2026

The [application licence](LICENSE) covers JWorldCreations' original work.
The following components retain their own terms.

## Firmware

- Arduino-ESP32 3.3.12 (framework package 4.30312.261024), Espressif Systems,
  Arduino Team and contributors. [LGPL 2.1](licenses/Arduino-ESP32-LICENSE.md).
- arduinoWebSockets 2.7.2, copyright 2015 Markus Sattler and contributors.
  [LGPL 2.1 or later](licenses/arduinoWebSockets-LGPL-2.1.txt).
  The package includes [libb64](licenses/libb64.txt) by Chris Venter and Steve Reid’s
  public-domain SHA-1 source (the latter excluded by the ESP32 conditional).
- ArduinoJson 7.4.3, copyright 2014–2026 Benoit Blanchon. [MIT](licenses/ArduinoJson.txt).
- TFT_eSPI 2.5.43 by Bodmer and contributors incorporates Adafruit_ILI9341
  by Limor Fried for Adafruit Industries and portions of Adafruit_GFX.
  [MIT and BSD notices](licenses/TFT_eSPI.txt).
- XPT2046_Touchscreen 1.4, copyright 2015 Paul Stoffregen.
  [MIT notice](licenses/XPT2046_Touchscreen.txt).

The compliance ZIP alongside the installer provides LGPL library source,
application object files and relinking instructions under LGPL 2.1 §6(d).
You may modify the combined work for your own use and reverse engineer it
to debug those modifications.

## ESP32 platform

The [SDK index](licenses/esp32-sdk/INDEX.md) lists component notices and source references.
ESP-IDF 5.5.5, the bootloader and Espressif drivers include Apache 2.0 code.
The SDK also includes FreeRTOS, Newlib, lwIP, LittleFS, radio components and
cryptographic libraries. This release uses the Apache 2.0 option for Mbed TLS.
The GCC runtime is covered by [GPLv3](licenses/esp32-sdk/GCC-COPYING3.txt)
with the [GCC Runtime Library Exception](licenses/esp32-sdk/GCC-COPYING.RUNTIME.txt).

## Browser installer

[ESP Web Tools](../vendor/ESP-WEB-TOOLS-LICENSE) and its
[dependencies](../vendor/THIRD-PARTY-LICENSES.txt) run in the browser.

## Additional credits in the compliance package

Arduino networking includes Bjoern Hartmann’s UDP code (MIT, 2008).
See core/cores/esp32/Udp.h and core/libraries/Network/src/NetworkUdp.h
inside the ZIP for the full notice. Arduino library headers retain individual
credits including Nicholas Zambetti, Hristo Gochkov and Ivan Grokhotkov.
The separate esptool 5.4.0 utility is supplied in source form with its own
GPL and stub licence files inside esptool-5.4.0.tar.gz.
