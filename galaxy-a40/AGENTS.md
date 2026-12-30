# Galaxy A40 (SM-A405FN): continuing the project

For an AI agent, or a human in a hurry. Read it all before the first command: it saves a whole night of trial and error. State as of 25 December 2026.

## Current state

- **LineageOS 24** (Android 17, unofficial build of 13 October 2026) is installed and boots.
- **The LineageOS recovery** has replaced TWRP. It reinstalled the original zip through `adb sideload`, without any fix.
- **VBMETA is empty** (verification off) and the bootloader is unlocked. Both must stay that way.
- **Next step:** the "To test" list in [docs/next-steps.md](docs/next-steps.md).

## Where to find what

| Need | File |
|---|---|
| Install the ROM, avoid the pitfalls | [README.md](README.md) |
| Partitions, bootloader, recoveries tried, errors explained | [docs/technical.md](docs/technical.md) |
| Possible next steps: tests, Linux, Android 18 | [docs/next-steps.md](docs/next-steps.md) |
| Scripts, with their usage at the top of each file | `tools/` |

## Rules before writing to the phone

1. Ask the owner before each write, naming the partition and the file.
2. Check the model, the checksum of the file and its size against the partition.
3. Keep a working recovery ready to be written again. Change one thing at a time.
4. Never write BOOTLOADER, CM, PARAM, EFS, SEC_EFS, CPEFS, m9kefs, PERSISTENT or STEADY by hand: risk of a dead phone or a lost IMEI.
5. Never relock the bootloader or turn off "OEM unlocking".
6. Back up the IMEI and network partitions before the first flash (command in the README).
7. Never publish those backups, the serial number, or a raw log from `adb`, TWRP or `samloader`: the serial number is in it.

## Already established, do not redo

- **Boot loop:** a crashing recovery is enough, even if Android is intact. Change the recovery before touching anything else.
- **Recoveries that crash here:** TWRP 3.7.0_9-0 and the one from /e/OS 4.1.1.
- **"signal: 6" in TWRP:** the Android 17 installer does not support the old TWRP kernel. Use the LineageOS recovery, or `tools/fix-rom-zip.py`.
- **TWRP 3.6.1, OrangeFox R11.1 and PBRP 3.1.0:** same kernel as TWRP 3.6.2, so there is no point in trying them against this error.
- **`system` differs from the ROM after installation:** normal, only the header changes.
- **`04e8:685d` on USB:** download mode **or** LineageOS. Also check `adb devices`.
- **Flashing:** `samloader`, run as the very first command after entering download mode. Otherwise: "Transfer timed out".
- **Linux:** two advanced ports already exist. Do not start from scratch.

## Still unknown

- Why the two recoveries above crash.
- What makes `KG STATE` go from `Prenormal` to `Checking`.
- Whether a full return to the Samsung firmware works: never done to the end.
- Whether the public build trees produce exactly the installed ROM.

## Maintaining this folder

- Write in English, keep it short. Only write "tested" for what was tested on the phone, with the date.
- Update "Current state" after every change on the phone.
- `.gitignore` blocks everything by default: add an exception for each new kind of file to publish.
