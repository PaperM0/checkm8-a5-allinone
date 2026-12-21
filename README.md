# checkm8-a5 all-in-one (Arduino Uno + USB Host Shield / RP2040 Pico)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Platform: Arduino Uno](https://img.shields.io/badge/platform-Arduino%20Uno-00979D)](https://www.arduino.cc/)
[![Platform: RP2040](https://img.shields.io/badge/platform-RP2040%20(Pico)-C51A4A)](pico/)

**One firmware for all three A5 SoCs.** It reads the target's CPID from the
DFU serial string, picks the matching payload/padding, and pwns the device into
pwned DFU. Also: auto reset after a run, fail-stop when the device stops
answering, and waiting for a device that is not yet in DFU mode.

Modified from [LukeZGD/checkm8-a5](https://github.com/LukeZGD/checkm8-a5)
("more stable" checkm8-a5 port), which is based on the A5 port by
a1exdandy & nyan_satan.

**By PaperMo (Github@PaperM0), 2026.**

**Releases:** [v1.1.0](https://github.com/PaperM0/checkm8-a5-allinone/releases/tag/v1.1.0) (RP2040/Pico all-in-one), [v1.0.0](https://github.com/PaperM0/checkm8-a5-allinone/releases/tag/v1.0.0)
(Uno hex) — see [CHANGELOG.md](CHANGELOG.md).

**RP2040 / Pico version:** [`pico/`](pico/README.md) — one UF2 for all three SoCs
based on picom8 (`picom8-allinone-v1.1.uf2`, verified on 8940, 8945 and 8942).

---

## Repository contents

| Path | What it is |
|---|---|
| `src/checkm8-a5.ino` | firmware (all-in-one, auto-detect, fail-stop, auto-reset, wait-for-DFU, watchdog fix) |
| `src/constants3.h` | the three payloads plus their paddings, and the shared `overwrite` |
| `firmware/checkm8-a5-all-A5-uno.hex` | prebuilt Arduino Uno image |
| `patches/usb_host_library.patch` | patch that must be applied to USB Host Shield Library 2.0 |
| `platformio.ini` | PlatformIO build configuration (env `uno`) |
| `pico/` | RP2040 (Pico) all-in-one: prebuilt UF2, README, merge scripts, official UF2s |
| `CHANGELOG.md` | release notes |
| `LICENSE` | MIT licence, original copyright (a1exdandy & nyan_satan) |
| `UPSTREAM-README.md` | copy of the upstream LukeZGD/checkm8-a5 README |

## Supported SoCs

| CPID | SoC | Devices (model -> identifier) |
|---|---|---|
| `0x8940` | A5 (45 nm) | iPhone 4S (`iPhone4,1`); iPad 2 (`iPad2,1` Wi-Fi, `iPad2,2` GSM, `iPad2,3` CDMA) |
| `0x8942` | A5R2 (32 nm) | iPad 2 Rev A (`iPad2,4`); iPad mini 1 (`iPad2,5` Wi-Fi, `iPad2,6` GSM, `iPad2,7` CDMA); iPod touch 5 (`iPod5,1`); Apple TV 3,1 (`AppleTV3,1`) |
| `0x8945` | A5X | iPad 3 (`iPad3,1` Wi-Fi, `iPad3,2` GSM, `iPad3,3` CDMA) |

The CPID is read at runtime from the DFU serial string
(`CPID:8940 CPRV:21 ...`), so there is **no need to build a separate firmware
per SoC**.

**Not supported:** Apple TV 3,2 (`AppleTV3,2`, `S5L8947`) - the firmware prints
`Unsupported CPID - aborting` and stops.

### Verified status

| SoC | Arduino all-in-one | RP2040 / Pico all-in-one |
|---|---|---|
| `0x8940` | verified (iPhone 4S) | verified (iPhone 4S) |
| `0x8945` | verified (iPad 3) | verified (iPad 3) |
| `0x8942` | **not yet verified** | verified (Apple TV 3,1) |

`0x8942` on the RP2040/Pico all-in-one is verified on an Apple TV 3,1 (A1427).
The Arduino all-in-one `0x8942` path is still pending (planned: iPad mini 1 /
iPod touch 5).

## RP2040 / Pico version

[`pico/`](pico/README.md) holds the RP2040 all-in-one: `picom8-allinone-v1.1.uf2`
is a merged picom8 image with the same three-SoC auto-detect. It is built by
splicing the per-SoC data of the three official UF2s and adding two tiny patch
wrappers (`pico/merge/`). Verified on 8940 (iPhone 4S), 8945 (iPad 3) and
8942 (Apple TV 3,1).

## What this adds over upstream

1. **All-in-one, CPID auto-detect** - `constants3.h` carries all three payloads
   (640 bytes each); the active one is selected from the serial string.
2. **Fail-stop** - in `heap_feng_shui`, a data-phase `hrSTALL` (0x05), or 200
   consecutive requests without progress, aborts the run with
   `FAILED: ...` instead of looping forever and flooding the serial port.
3. **Auto-reset for the next device** - after `Done!` (or `FAILED`), unplugging
   the device makes the board reset itself via the watchdog, ready for the next
   device - no RESET button needed. The watchdog is disabled again at boot.
4. **Re-arm only after the bus was seen empty** - a reset while the just-pwned
   device is still plugged in will not re-run the exploit on it.
5. **Wait for DFU** - if a device is attached in normal/recovery mode, the
   firmware does not reset the bus: it polls the descriptor and prints
   `waiting for DFU (vid=0x.... pid=0x....)...` until the device re-enumerates
   as DFU (`0x05AC:0x1227`).
6. **ASCII-only source, strings in flash** - all banners and parentheses are
   plain ASCII; serial strings use `F()` so RAM use is 364 bytes instead of 1526.

## Hardware

- Arduino Uno (ATmega328P)
- USB Host Shield 2.0 (MAX3421E) - the usual white/blue clone is fine
- Connect the target device to the shield's USB-A port; that is all the wiring
  needed.

**Shield power jumpers (important):** many clones ship with the solder jumpers
open. For an official Uno, bridge **all three**:

| Jumper | Purpose |
|---|---|
| `3.3V` | powers the MAX3421E |
| `5V` | powers the rest of the shield |
| `VBUS PWR 5V` | powers the USB-A port |

Use the **5V** side for VBUS, not 3.3V. (See the USB Host Shield Hardware
Manual.)

**Power note:** the Arduino spec limits the shield to 400 mA when the Uno is
powered from its USB port, and 500 mA with a separate supply on the power jack.
A target device that draws charging current can brown out the shield. Power the
Uno from a 7-12 V adapter or a charger (DC jack / VIN) when this happens.

**macOS note:** in our testing the shield did not detect any USB device at all
when the Uno was connected to a Mac. Use a Windows host for now.

## Build

PlatformIO (AVR core) is used. Put the patched library in `lib/USB_Host_Shield_2.0`
(PlatformIO picks it up automatically):

```ini
[env:uno]
platform = atmelavr
board = uno
framework = arduino
lib_ldf_mode = deep+
build_flags = -Wl,--gc-sections
```

The firmware needs **USB Host Shield Library 2.0** at commit
`cd87628af4a693eeafe1bf04486cf86ba01d29b8` with
`patches/usb_host_library.patch` applied (adds `ctrlReq_SETUP()`, disables
`Configuring()`, sets `USB_XFER_TIMEOUT` to 12 ms).

```sh
git clone https://github.com/felis/USB_Host_Shield_2.0
cd USB_Host_Shield_2.0
git checkout cd87628af4a693eeafe1bf04486cf86ba01d29b8
git apply ../patches/usb_host_library.patch
```

Or, from the repository root (does the same into `lib/`):

```sh
sh scripts/fetch-usb-host-shield.sh
```

Then:

```sh
pio run -e uno -t upload
```

A prebuilt hex is in `firmware/checkm8-a5-all-A5-uno.hex`
(`10888` bytes of flash, `364` bytes RAM).

## Usage

1. Open the serial port at **115200**.
2. Put the target into DFU mode.
3. Plug it into the shield.
4. Watch the log:

```
checkm8 started
A5 all-in-one 8940/8942/8945 auto-detect, auto-reset, fail-stop
By PaperMo (Github@PaperM0) | base: LukeZGD/checkm8-a5 (MIT)
CPID detected: 0x8940
SoC: A5 8940 (iPhone 4S / iPad 2: iPad2,1 Wi-Fi, iPad2,2 GSM, iPad2,3 CDMA)
1. heap feng-shui
...
Done! unplug the device - board will reset for the next one
```

5. Unplug the device - it is now in **pwned DFU** (`PWND:[CHECKM8]` in the
   device ID when connected to a PC). The board resets itself for the next one.

If the device stops answering:

```
FAILED: heap feng-shui - device STALL (setup=0xD data=0x5) after N requests
FAILED - unplug the device, reset it to clean DFU, then try again
```

Unplug it, put it into a clean DFU again, and retry.

If the device is attached but not in DFU:

```
waiting for DFU (vid=0x5AC pid=0x1281)...
```

Put it into DFU (for Apple TV 3: enter DFU with the shield already attached:
disconnect power, hold Menu+Play, apply power, keep holding for ~7 s).

## FAQ

- **Do I need to know the CPID before flashing?** No — for the Uno all-in-one
  and `pico/picom8-allinone-v1.1.uf2`, the firmware reads `CPID:...` from the
  DFU serial string and selects the SoC automatically. Only the upstream
  single-SoC Pico images (`pico/upstream/894x.uf2`) are per-SoC.
- **Shield/Uno is not detected on macOS.** Known issue in our testing; use a
  Windows host (or Linux) for now.
- **Does checkm8-a5 work on Pico 2 / Pico 2 W (RP2350)?** No.
- **What does `FAILED: ...` mean?** The device stopped answering (STALL) or made
  no progress. Unplug it, put it into clean DFU, and retry. See "Usage".
- **Why is the Pico firmware closed source?** picom8 is Elcomsoft's closed
  build. This repository ships the merged image plus the scripts that build it
  from the official images; see [NOTICE](NOTICE).
- **Are other A5 devices supported?** Apple TV 3,2 (`S5L8947`) is not supported.

## Legal / disclaimer

This is a security research and device-recovery project, provided **as is**
without warranty. Use it only on devices you own or are authorized to test.
Not affiliated with Apple, Elcomsoft or Raspberry Pi Ltd. checkm8 is a bootrom
vulnerability by axi0mX; the A5 port is by a1exdandy & nyan_satan.

Third-party components and license details are in [NOTICE](NOTICE). The
closed-source picom8 images under [`pico/`](pico/README.md) are not covered by
the MIT license.

## Credits / license

- Original checkm8: axi0mX
- A5 port: a1exdandy & nyan_satan (`LICENSE`, MIT)
- "More stable" fork: [LukeZGD/checkm8-a5](https://github.com/LukeZGD/checkm8-a5)
- All-in-one, auto-detect, fail-stop, auto-reset: **PaperMo (Github@PaperM0)**

MIT License - see `LICENSE`.
