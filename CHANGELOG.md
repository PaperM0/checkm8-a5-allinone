# Changelog

## v1.1.0 (unreleased) - 2026-12-19

- **RP2040 / Pico all-in-one**: `pico/picom8-allinone-v1.1.uf2`, one UF2 for
  S5L8940 / 8942 / 8945, based on picom8 (Elcomsoft). picom8 already contains
  the CPID detection branches; the merge combines the per-SoC config/record
  blocks and adds two wrappers that patch the four SoC-specific words in the
  shared payload copy. Official UF2s and the merge source are in `pico/`.
  Verified on iPhone 4S (8940), iPad 3 (8945) and Apple TV 3,1 (8942).
- `pico/README.md`, `pico/merge/` (merge script and wrapper assembly),
  `pico/upstream/` (official per-SoC UF2s), pinout diagrams.
- `NOTICE` (third-party attribution; picom8 binaries are not MIT), legal
  disclaimer and FAQ in README, `pico/upstream/README.md` (provenance and
  SHA-256 of the official images), `scripts/fetch-usb-host-shield.sh`.

## v1.0.0 - 2026-12-15

First public release of checkm8-a5 all-in-one.

- **All-in-one for A5**: one firmware for S5L8940, S5L8942 and S5L8945.
  The CPID is read from the DFU serial string at runtime and the matching
  payload / padding is selected automatically.
- **Fail-stop**: a data-phase `hrSTALL` (0x05), or 200 consecutive requests
  without progress in `heap_feng_shui`, aborts the run with `FAILED: ...`
  instead of looping forever.
- **Auto-reset after a run**: after `Done!` or `FAILED`, unplugging the device
  makes the board reset itself via the watchdog, ready for the next device.
  The watchdog is disabled at boot (the Uno bootloader does not turn it off).
- **Wait for DFU**: a device attached in normal or recovery mode no longer
  causes the bus to be reset; the firmware polls the descriptor and prints
  `waiting for DFU (vid=0x.... pid=0x....)...` until the device re-enumerates
  as DFU.
- **Re-arm only after the bus was seen empty**, so a reset while the just-pwned
  device is still attached will not re-run the exploit on it.
- **Lower RAM usage**: serial strings moved to flash with `F()`
  (364 bytes RAM, 10888 bytes flash).
- **Verified**: iPhone 4S (`0x8940`), iPad 3 (`0x8945`).
  `0x8942` (iPad mini 1 / iPod touch 5 / Apple TV 3,1) not yet verified at
  release time.

### Known limitations

- Apple TV 3,2 (`S5L8947`) is not supported (prints `Unsupported CPID`).
- Not supported: nothing else in the A5 family.
- The A5 exploit needs the device in DFU; Apple TV 3 must be put into DFU
  while connected to the shield.
- Arduino Uno USB power (400 mA shield budget) can brown out when a target
  draws charging current; power the Uno from its power jack / VIN instead.
