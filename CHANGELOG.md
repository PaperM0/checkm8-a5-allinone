# Changelog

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
- **Verified**: iPhone 4S (`0x8940`), iPad 3 (`0x8945`),
  Apple TV 3,1 (`0x8942`).

### Known limitations

- Apple TV 3,2 (`S5L8947`) is not supported (prints `Unsupported CPID`).
- Not supported: nothing else in the A5 family.
- The A5 exploit needs the device in DFU; Apple TV 3 must be put into DFU
  while connected to the shield.
- Arduino Uno USB power (400 mA shield budget) can brown out when a target
  draws charging current; power the Uno from its power jack / VIN instead.
