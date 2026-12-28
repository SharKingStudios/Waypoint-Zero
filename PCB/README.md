# Waypoint Zero (OrphBot brain)

An ESP32-S3 board in the Pi Zero 2 W shape for Hack Club Waypoint's OrphBot kit. It plugs into the same 40-pin socket and runs micro-ROS over Wi-Fi. KiCad 10 project: `waypoint-zero.kicad_pro`.

![Top](../media/top.png)
![Bottom](../media/bottom.png)

| Folder or file | What it is |
|---|---|
| [`../production/`](../production/) | JLCPCB files: gerber zip, BOM and positions (top side only) |
| [`../media/`](../media/) | 3D renders and the overlay on the Pi Zero 2 W dimensions |
| `reports/` | ERC, DRC, schematic PDF, netlist and the check against the brief (`verify.txt`) |
| `waypoint-zero.pretty/`, `3dmodels/` | Project footprints and models |
| `scripts/` | Generators for the schematic, board and outputs. `bash scripts/export_all.sh` runs the checks and exports the production files and renders from the board as it is |

> **Don't run `build_all.sh` once the board has artwork or hand edits.** It regenerates the schematic and board from scratch. `export_all.sh` never changes the board. `relabel.py` replaces only the silkscreen text.

## Pin map

The Pi's BCM numbering is unchanged on the header. This table shows which ESP32-S3 GPIO sits behind each pin. The top silkscreen shows the ESP32-S3 GPIO number beside each pin: outer (even) pins along the board edge, inner (odd) pins on the other side of the header.

| Pi pin | Pi function | ESP32-S3 | Robot use |
|---|---|---|---|
| 1 | 3V3 | - | |
| 2 | 5V | - | |
| 3 | GPIO2 SDA | IO8 | I2C SDA |
| 4 | 5V | - | |
| 5 | GPIO3 SCL | IO9 | I2C SCL |
| 6 | GND | - | |
| 7 | GPIO4 | IO48 | breakout |
| 8 | GPIO14 TXD | IO43 |  |
| 9 | GND | - | |
| 10 | GPIO15 RXD | IO44 |  |
| 11 | GPIO17 | IO47 |  |
| 12 | GPIO18 | IO21 | SK6812 LED data |
| 13 | GPIO27 | IO18 |  |
| 14 | GND | - | |
| 15 | GPIO22 | IO16 |  |
| 16 | GPIO23 | IO17 |  |
| 17 | 3V3 | - | |
| 18 | GPIO24 | IO15 |  |
| 19 | GPIO10 MOSI | IO11 |  |
| 20 | GND | - | |
| 21 | GPIO9 MISO | IO13 | servo |
| 22 | GPIO25 | IO42 |  |
| 23 | GPIO11 SCLK | IO12 |  |
| 24 | GPIO8 CE0 | IO10 |  |
| 25 | GND | - | |
| 26 | GPIO7 CE1 | IO14 |  |
| 27 | GPIO0 | IO41 |  |
| 28 | GPIO1 | IO40 |  |
| 29 | GPIO5 | IO39 | breakout |
| 30 | GND | - | |
| 31 | GPIO6 | IO38 | motor PWM |
| 32 | GPIO12 | IO37 | motor PWM |
| 33 | GPIO13 | IO36 | motor PWM |
| 34 | GND | - | |
| 35 | GPIO19 | IO6 | motor PWM |
| 36 | GPIO16 | IO7 | motor PWM |
| 37 | GPIO26 | IO4 | motor PWM |
| 38 | GPIO20 | IO5 | motor PWM |
| 39 | GND | - | |
| 40 | GPIO21 | IO2 | motor PWM |

Not on the header:

| ESP32-S3 | Use |
|---|---|
| IO19 / IO20 | USB D- / D+ |
| IO0 | BOOT button (10k pull-up) |
| IO3 | Green status LED, active high. Sits by the PWR port, about 1 mm from where the Pi Zero 2 W has its green LED |
| IO45 / IO46 | White / yellow status LED, active high |
| IO1, IO35 | Spare, on bottom test pads |

BCM2 and BCM3 have 2.2k pull-ups to 3V3 (R13, R14), like the fixed 1.8k ones on a Pi. 2.2k is the nearest value in JLC's Basic library. They are always connected, so these two pins idle high.

The other pins have no fixed pulls. A Pi boots with BCM0-8 pulled high and BCM9-27 pulled low, but most ESP32-S3 pins float until firmware sets them.

Firmware note: the robot needs eight motor PWMs plus a servo, but the S3's LEDC block has only eight channels. Use MCPWM for the motors and LEDC for the servo.

## Power tree

```
header pins 2/4 (robot buck) ----------------+
USB port VBUS --- D1 SS54   -----------------+--- 5V rail --- AMS1117-3.3 --- 3V3 --- ESP32-S3
PWR port VBUS --- D2 SS54   -----------------+                                 +--- header pins 1/17 (sensors, OLED)
```

- A USB host can't be back-fed, because each port has its own diode.
- The header 5 V has no diode, same as a Pi. With USB plugged in, the 5V rail also feeds the robot's 5 V net, so the carrier's buck output must tolerate that.

### 3V3 headroom at 0.45 A

Load is the 355 mA Wi-Fi transmit peak, 50 mA for sensors, and the LEDs. The AMS1117 needs 1.1 V typical and 1.3 V maximum (both specified at 0.8 A). The SS54 diodes drop about 0.25 V at this current (typical curve), against about 0.39 V for the B5819W they replaced.

| Source | LDO input | Headroom | Margin to 1.1 V typ. | Margin to 1.3 V max. |
|---|---|---|---|---|
| Header 5.0 V | 5.0 V | 1.70 V | +0.60 V | +0.40 V |
| USB 5.0 V | about 4.75 V | 1.45 V | +0.35 V | +0.15 V |
| USB 4.75 V (low end of spec) | about 4.50 V | 1.20 V | +0.10 V | -0.10 V |

In the worst case 3V3 falls to about 3.2 V, still above the module's 3.0 V minimum. A long thin cable eats into this.

## USB

- **USB** is the only data port: flashing, the USB-Serial/JTAG console and debugging. Either plug orientation works.
- **PWR** is power only. The ESP32-S3 has one USB PHY, so its data pins are left open.
- D+/D- is a 41 mm pair matched to 0.01 mm, with ground on the opposite layer everywhere except at its own vias. It leaves the module on the back layer, passes the 22 ohm resistors beside the module, and finishes on the front. It isn't 90 ohm, which isn't practical on a 1.6 mm two-layer board. At 12 Mbit/s that is fine.

## Module and antenna placement

The whole module, antenna included, sits inside the 65 x 30 mm outline. Its antenna end is flush with the bottom edge, where the Pi has mini-HDMI. Only the USB-C shells stick out, by about 0.5 mm.

That needed the smaller ESP32-S3-MINI-1 (15.4 x 20.5 mm). The WROOM-1 (18 x 25.5 mm) can't fit: there is 24 mm between the header and the bottom edge, and 17 mm between the screw heads at the left edge.

- MINI-1-N8 has the same ESP32-S3 chip and 8 MB flash as the WROOM-1-N8R2, but **no PSRAM** (512 KB internal SRAM only).
- MINI-1-N4R2 (C3013941) fits the same pads with 2 MB PSRAM but only 4 MB flash.

There is no copper under the antenna, and none beside it for 14.7 mm on the USB side (Espressif asks for 15 mm). The exception is the grounded ring and screw of the bottom-left mounting hole, right beside the antenna. An antenna over bare board also performs a little worse than one hanging past the edge. Use a nylon screw in that hole if range is poor.

## Boot straps

| Pin | At reset | Set by |
|---|---|---|
| IO0 | high | 10k pull-up. Low while BOOT is held |
| IO45 | low (3.3 V flash) | internal pull-down |
| IO46 | low | internal pull-down |
| IO3 | floating | ignored unless the `EFUSE_STRAP_JTAG_SEL` eFuse is burnt |

An LED to ground doesn't act as a pull-down, because it doesn't conduct below its forward voltage. It also can't pull a pin high, so the internal pull-downs set the level and the LEDs are safe here. Don't burn that eFuse without adding a resistor on IO3.

## Bill of materials

| Ref | Part | LCSC | JLC type | Qty |
|---|---|---|---|---|
| U1 | ESP32-S3-MINI-1-N8 | C2913206 | Extended | 1 |
| J2, J3 | TYPE-C-31-M-12 | C165948 | Extended | 2 |
| U2 | AMS1117-3.3 | C6186 | Basic | 1 |
| D1, D2 | SS54 | C22452 | Basic | 2 |
| SW1, SW2 | TS-1187A-B-A-B | C318884 | Basic | 2 |
| C1, C2 | CL21A226MAQNNNE | C45783 | Basic | 2 |
| C3 | CL21A106KAYNNNE | C15850 | Basic | 1 |
| C4, C5, C6, C7 | CL05B104KO5NNNC | C1525 | Basic | 4 |
| C8 | CL05A105KA5NQNC | C52923 | Basic | 1 |
| R1, R2 | 0402WGF1002TCE | C25744 | Basic | 2 |
| R3, R4 | 0402WGF220JTCE | C25092 | Basic | 2 |
| R5, R6, R7, R8 | 0402WGF5101TCE | C25905 | Basic | 4 |
| R9, R11 | 0402WGF2200TCE | C25091 | Basic | 2 |
| R10, R12 | 0402WGF4700TCE | C25117 | Basic | 2 |
| R13 | 0402WGF2201TCE | C25879 | Basic | 1 |
| R14 | 0603WAF2201T5E | C4190 | Basic | 1 |
| D3 | KT-0603W | C2290 | Basic | 1 |
| D4 | KT-0805Y | C2296 | Basic | 1 |
| D5 | KT-0805G | C2297 | Basic | 1 |
| D6 | KT-0603R | C2286 | Basic | 1 |

The 2x20 header (C50980) comes with the kit and isn't assembled by JLC. Library types were checked against JLCPCB on 2026-12-27.

## Silkscreen and artwork

The front has its artwork: the Hack Club flag, the character between the BOOT button and the regulator, and the compass star beside the name. The back has just the name, version and test pad labels so far, and the rest is reserved for artwork.

The renders show black solder mask and an ENIG (gold) finish. The mask color isn't stored in the gerbers, so pick it when ordering. For pictures in another color, run `MASK=RRGGBBAA bash scripts/export_all.sh`.

To add art, use KiCad's Image Converter, export each colour as a footprint, and place it on the board:

- **White** goes on the silkscreen layer (`B.Silkscreen` or `F.Silkscreen`).
- **Gold** (or silver with a HASL finish) goes on the solder mask layer (`B.Mask` or `F.Mask`). It shows metal only where there is copper underneath, and it exposes that copper. Keep it over the ground pour, away from signal tracks.
- The strip below the antenna has no copper, so only white works there. Don't add copper to it.

White ink is trimmed around pads and test pads in the exported files. Via holes will show as small dots.

The text is live KiCad text in FOT-Yuruka Std UB, so that font must be installed to edit the board or export new gerbers. The gerbers in `../production/` already contain the shapes. The font is not included here. Its letters print about 1.2 times taller than the size KiCad shows, so size 0.66 gives 0.8 mm letters. Text lines are at least 0.15 mm wide, JLC's minimum. Artwork should be too. The compass star is mostly 0.06 to 0.1 mm wide and parts of the character are 0.1 to 0.15 mm, so they may print faint or broken unless thickened.

## Not verified

- **No hardware has been built.** Everything here is checked by ERC, DRC and geometry only.
- **Antenna range** hasn't been measured or simulated.
- **JLC placement preview.** Footprints use the EasyEDA orientation, so CPL angles should need no correction. Still check U1, U2, J2, J3, D1-D6 in the preview, both rotation and position.
- **Two USB plugs at once.** The Pi's port spacing is 12.6 mm and a USB-C plug can be 12.35 mm wide, so bulky plugs will collide.
- **Pi dimensions** come from the design brief. The original drawing wasn't opened.
- **AMS1117 stability.** Its datasheet specifies a 22 uF tantalum output capacitor. This board uses 22 uF ceramic, which is common but outside the datasheet's wording.
- **ESD.** The USB lines have no ESD protection part.
