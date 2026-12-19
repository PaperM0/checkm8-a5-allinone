# checkm8-a5 all-in-one for RP2040 (Raspberry Pi Pico)

**One UF2 for all three A5 SoCs.** CPID is read from the DFU serial string at
runtime; no need to know it beforehand.

Prebuilt: [`picom8-allinone-v1.1.uf2`](picom8-allinone-v1.1.uf2)
(82,944 bytes, SHA-256 `130d80f6f7ae976573e7ae950e591220b8d833ccbd2e3818a00fdd98fa7ffe1b`).

Based on **picom8**, the closed-source RP2040 checkm8-a5 firmware by Elcomsoft,
as distributed in
[LukeZGD/Legacy-iOS-Kit-Keys](https://github.com/LukeZGD/Legacy-iOS-Kit-Keys)
(`checkm8-pico.zip`). The three official UF2s already contain the CPID
detection branches; this image merges the per-SoC data into one firmware.

## Supported SoCs

| CPID | SoC | Devices |
|---|---|---|
| `0x8940` | A5 | iPhone 4S, iPad 2 (`iPad2,1/2,2/2,3`) |
| `0x8942` | A5R2 | iPad 2,4, iPad mini 1, iPod touch 5, Apple TV 3,1 |
| `0x8945` | A5X | iPad 3 |

## Verified

| SoC | Device | Firmware | Result |
|---|---|---|---|
| `0x8940` | iPhone 4S | all-in-one v1 / v1.1 | `PWND:[checkm8]` |
| `0x8945` | iPad 3 | all-in-one v1 / v1.1 | `PWND:[checkm8]` |
| `0x8942` | Apple TV 3,1 | all-in-one v1 / v1.1 | `PWND:[checkm8]` (multiple runs) |

The `0x8940`, `0x8945` and `0x8942` tests were done on a USB-C RP2040
Pico-compatible board. The image itself is unchanged by the test setup.

## Hardware

- RP2040 board: Raspberry Pi Pico / Pico H, or a Pico-compatible clone
  (USB-C clones work; the tested board was one).
- Pico W works, but its LED does not show the state; wait ~15 s.
- **Not supported:** Pico 2 / Pico 2 W (RP2350); Apple TV 3,2 (S5L8947).
- A USB-A female port for the target:
  - micro-USB Pico: "Micro USB 2-in-1 OTG Y cable" (USB-A female for the target,
    micro-USB male to the Pico, micro-USB female to 5 V power).
  - USB-C board: USB-C male -> USB-A female OTG adapter, plus 5 V on
    **VBUS (pin 40)** or **VSYS (pin 39)**, **GND (pin 38)**.
    For host mode VBUS needs 5 V, otherwise the target will not enumerate.
  - or wire VBUS / GND / D+ / D- directly.

Pinouts: [`pico-pinout.png`](pico-pinout.png), [`usb-c-pinout.png`](usb-c-pinout.png).

## Flashing

1. Hold **BOOTSEL** and plug the board into USB -> an `RPI-RP2` drive appears.
2. Drag `picom8-allinone-v1.1.uf2` into it; the board reboots automatically.
3. For comparison with a single-SoC build use `upstream/8940.uf2`,
   `upstream/8942.uf2` or `upstream/8945.uf2`.

## Usage

1. Wire and power the board.
2. Put the target into DFU mode (iPhone 4S / iPad: hold Power+Home 10 s, release
   Power, keep Home 5-8 s until the screen is black). Apple TV 3: with the board
   already attached, cut power, hold Menu+Play, apply power, keep holding ~7 s.
3. Plug the target into the USB-A female port.
4. LED:
   - 1 Hz blink: waiting for a device
   - fast blink: exploiting
   - 0.5 s blink: success
   - two quick blinks repeating: device detected, but not in DFU
5. Unplug the target and connect it to a PC: the device ID ends in
   `PWND:[checkm8]` (Legacy-iOS-Kit: `Pwned: checkm8`).

## UART log (optional)

UART0 on **GP0 (pin 1)** = TX, **GND (pin 3)**, 115200 8N1, via a 3.3 V
USB-TTL adapter. Logs include `[picom8] ...`,
`Got config for device with CPID:0x....`.

## How the merge works

See [`merge/make_picom8_allinone.py`](merge/make_picom8_allinone.py).
The three official images share all code and differ in 152 bytes of data:

- 88-byte config blocks at `0x8288` (8940), `0x82E0` (8942), `0x8338` (8945);
- 32-byte record blocks at `0x8718`, `0x8738`, `0x8758`;
- four words in the shared payload copied from `0x8390` (`0x84B0`,
  `0x85F8`, `0x85FC`, `0x8600`).

The merged image:

1. takes the 8940 image as base and copies the 8942 / 8945 config and record
   blocks into their slots;
2. appends two tiny wrappers at `0x1000A000` (source:
   [`merge/wrappers.s`](merge/wrappers.s), binary: `merge/wrappers.bin`) and
   redirects the 8942 / 8945 branches' payload `memcpy` calls to them, so the
   four SoC-specific words are patched right after the copy (all branches share
   one copy of the payload);
3. appends an author marker string at `0x1000A0C0` (visible with `strings`; no
   behavioural effect);
4. wraps the result back into a UF2 (family `rp2040`).

Rebuild:

```sh
python3 merge/make_picom8_allinone.py upstream/ picom8-allinone.uf2
```

`merge/wrappers.bin` was produced from `merge/wrappers.s` with
`arm-none-eabi-gcc -mthumb -mcpu=cortex-m0plus` linked at `0x1000A000`.

No picom8 C source is available (Elcomsoft firmware is closed source); the
scripts here are the full source of this merge.

## Files

| Path | What it is |
|---|---|
| `picom8-allinone-v1.1.uf2` | merged all-in-one firmware (flash this) |
| `upstream/8940.uf2`, `8942.uf2`, `8945.uf2` | official per-SoC UF2s (reference) |
| `merge/make_picom8_allinone.py` | merge script |
| `merge/wrappers.s`, `merge/wrappers.bin` | patch wrappers |
| `pico-pinout.png`, `usb-c-pinout.png` | pinouts |

## Credits

- picom8: Elcomsoft (prebuilt UF2s via LukeZGD/Legacy-iOS-Kit-Keys)
- checkm8-a5 port: a1exdandy & nyan_satan; LukeZGD fork (MIT)
- all-in-one merge: PaperMo (Github@PaperM0)

## License

The merge scripts, wrapper source and documentation in this directory are
released under the repository's MIT license (see `../LICENSE`).

The picom8 firmware images themselves — `picom8-allinone-v1.1.uf2` and the
files under `upstream/` — are closed-source Elcomsoft binaries and are **not**
covered by the MIT license. The upstream images are redistributed unmodified
from `checkm8-pico.zip` (LukeZGD/Legacy-iOS-Kit-Keys). See `../NOTICE`.
