# Waypoint Zero

### A drop-in "replacement" for a Raspberry Pi Zero 2 W, using an ESP32

![Waypoint Zero](media/perspective.png)

Welcome! The Waypoint Zero is an ESP32-S3 board in the shape of a Pi Zero 2 W. It's made to be the brain of Hack Club Waypoint's OrphBot, where it plugs into the same 40-pin socket as the Pi and runs micro-ROS over Wi-Fi.

> [!NOTE]
> v1.0 boards haven't been built and tested yet! Wait a bit before trying your own.

## Features

The Waypoint Zero features:

- same outline, mounting holes and 40-pin header as the Raspberry Pi Zero 2 W
- an ESP32-S3 with Wi-Fi, Bluetooth LE and 8 MB of flash
- 28 GPIO pins, with power, ground, I2C, SPI and UART where the Pi has them
- two USB-C ports: one for data and power, one for power only
- a green LED (IO3) close to where the Pi has its own, plus white (IO45) and yellow (IO46) LEDs
- BOOT and RESET buttons
- built-in I2C pull-ups, like the Pi
- test pads on the back, including two spare GPIOs (IO1 and IO35)

| Front | Back |
| --- | --- |
| <img src="media/top.png" width="400" alt="Front of the Waypoint Zero"/> | <img src="media/bottom.png" width="400" alt="Back of the Waypoint Zero"/> |

## Usage

Plug a USB-C cable into the port marked **USB** and program it like any other ESP32-S3 board.

Some board specific stuff:

- The numbers printed next to the pins are **ESP32 GPIOs**, not the Pi's BCM numbers. The full table is in the [pin map](PCB/README.md#pin-map).
- The LEDs are active-high, so set the pin high to turn them on. The Pi's green LED works the other way round.

## What's in Here?

- [`PCB/`](PCB/) - the KiCad project, with the [design notes](PCB/README.md)
- [`production/`](production/) - everything you need to order boards
- [`media/`](media/) - renders and pictures

---

## Ordering

Want to fabricate your own? Here's a short guide for using JLCPCB to produce assembled versions of these boards!

1. Clone and extract this repository. All production files are in the [`production`](production/) directory.
2. Open up JLCPCB, and get to the "Order Now" screen.
3. Drag and drop `waypoint-zero.zip` under the Gerber box at the top.
4. Set PCB settings as desired. Keep the default 2 layers and 1.6 mm thickness. We suggest:
    - Quantity - however much you please
    - PCB Color - black, to match the pictures (any color works)
    - Surface Finish - ENIG if you want exposed metal to look gold
5. Scroll to the bottom and check "PCB Assembly".
6. Set PCBA Type to Economic and the assembly side to Top. If Economic isn't offered with your color or finish, use Standard.
7. Set PCBA Quantity as desired.
8. Press "Next" until you reach the file uploads.
9. Upload `bom.csv` and `positions.csv` to their corresponding file uploads (BOM File & CPL File).
10. Check that every part is found and in stock, then press "Next".
11. _**Check the position and rotation of U1, U2, J2, J3 and D1 to D6**_ in the Component Placements preview, then press "Next".
12. You've made it! Review the price and press Save to Cart.

The 40-pin header isn't assembled by JLCPCB. Solder on a 2x20 2.54 mm male header (LCSC C50980) yourself.
