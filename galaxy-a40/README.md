# Samsung Galaxy A40 (SM-A405FN): LineageOS 24 (Android 17), without Google

What worked on **one single phone**, on 25 December 2026. Unofficial ROM: at your own risk.

**To continue this project, with or without an AI:** start with [AGENTS.md](AGENTS.md). Details are in [docs/technical.md](docs/technical.md), possible next steps (tests, Linux, Android 18) in [docs/next-steps.md](docs/next-steps.md).

## Tested phone

| | |
|---|---|
| Model | **SM-A405FN** (codename `a40`, Exynos 7904, 4/64 GB) |
| Base Samsung firmware | **A405FNXXU4CWC3** (Android 11, March 2023) |
| Bootloader | unlocked, version 4 (`RP SWREV B:4 K:4 S:4`) |
| KG STATE | `Checking` |
| PC | Fedora 45, `samloader` 3.0.0, `adb` |

Other variants (A405FM, A405S…) were not tested.

**Verified:** the ROM boots (about 1 minute), the LineageOS recovery opens, it installs the original zip through `adb sideload`, and the phone boots again afterwards.
**Not verified yet:** update started from the phone (Updater), calls, 4G, cameras, fingerprint, GPS, NFC, battery life.

## Files

| File | Purpose | Origin |
|---|---|---|
| `files/TWRP_3.6.2_11_Kevios12-a40-Unofficial.img` | a recovery that boots on this phone | [Eureka, SourceForge](https://sourceforge.net/projects/eurekaroms/files/Recoveries/A40/TWRP/) |
| `files/empty-vbmeta.img` | turns off verified boot | made by `tools/empty-vbmeta.py` |
| `files/update-binary-android14` | installer compatible with the TWRP kernel | taken from [/e/OS 4.1.1 for a40](https://sourceforge.net/projects/eosbuildsronnz98/files/) |

To download yourself:

- **LineageOS**: [lineage-24.0-20261013-UNOFFICIAL-a40.zip](https://github.com/Exynos7885-aosp/ota/releases/tag/a40-20261013-211715)
  SHA-256 `a85de6b63f9085fa584cd53f2a98ce923aafdad7945a5e118e204a44876bc98c`
- **samloader**: [topjohnwu/samloader-rs](https://github.com/topjohnwu/samloader-rs) (it also downloads Samsung firmware)

## Buttons

| To | Do |
|---|---|
| Enter download mode | phone off, hold **both volume keys** and plug in the cable, then short press on **Volume up** |
| Enter recovery | phone off, hold **Volume up + Power** until the logo |
| Force power off | hold **Volume down + Power** for about 7 seconds |

## Installation (tested path)

**This wipes the whole phone.** Bootloader already unlocked, `KG STATE : Checking` shown in download mode.

1. In download mode, write the vbmeta and TWRP (done here in two passes):
   ```
   samloader flash -p VBMETA files/empty-vbmeta.img --no-reboot
   samloader flash -p RECOVERY files/TWRP_3.6.2_11_Kevios12-a40-Unofficial.img --no-reboot
   ```
   Put the phone back into download mode between the two, then boot straight into recovery.
2. In TWRP, back up the IMEI and network partitions to the PC. **Never publish these files.**
   ```
   for p in efs sec_efs cpefs persistent steady param; do
     adb exec-out "cat /dev/block/by-name/$p" > $p.img
   done
   ```
3. In TWRP: **Wipe → Format Data**, type `yes`.
4. Fix the zip (see "signal: 6" below), then install it:
   ```
   python3 tools/fix-rom-zip.py lineage-24.0-20261013-UNOFFICIAL-a40.zip files/update-binary-android14 fixed.zip
   adb push fixed.zip /tmp/rom.zip
   adb shell twrp install /tmp/rom.zip
   ```
5. **Reboot → System**.
6. Once LineageOS has booted, replace TWRP with the LineageOS recovery (`recovery.img`, inside the ROM zip), so that updates can be installed:
   ```
   unzip lineage-24.0-20261013-UNOFFICIAL-a40.zip recovery.img
   samloader flash -p RECOVERY recovery.img
   ```

**Shorter path, probably possible but not tested:** write the LineageOS recovery directly in step 1, format data there, then send the original zip with `adb sideload`. TWRP and the zip fix are then not needed.

## Pitfalls

- **Never turn off "OEM unlocking" and never relock the bootloader.** It would refuse to boot LineageOS.
- **`KG STATE : Prenormal`**: every unofficial file is refused ("only official binaries are allowed"). Here the state became `Checking` a few hours later, after a factory reset, "OEM unlocking" turned on and one boot into One UI. The exact cause is unknown.
- **Endless boot loop**: the bootloader remembers recovery mode and goes back to it at every boot. A crashing recovery therefore makes the phone loop, even if Android is intact. Fix: download mode, then another recovery.
- **Recoveries that loop on this phone**: official TWRP 3.7.0_9-0 and the /e/OS 4.1.1 recovery.
- **Reinstalling the Samsung firmware without its recovery** does not fix the loop: that firmware itself requests a pass through recovery.
- **"Updater process ended with signal: 6"** (error 6): the Android 17 installer needs `MADV_WIPEONFORK`, which the TWRP kernel lacks. Nothing is written. `tools/fix-rom-zip.py` replaces only the installer. TWRP 3.6.1, OrangeFox R11.1 and PBRP 3.1.0 have the same kernel as TWRP 3.6.2, so probably the same problem.
- **Data is not encrypted**: with the phone and a cable, someone can read the files without the PIN. Same with /e/OS 4.1.1.
- **Bootloader version 4 cannot be undone**: going back to an older Samsung firmware is impossible.
- **"Transfer timed out"**: the USB session is stale. Leave download mode, enter it again, and run the flash as the very first command.
- **Same USB ID** (`04e8:685d`) in download mode and under LineageOS: do not rely on it to know what state the phone is in.
- **32-bit apps**: the ROM is 64-bit only.

## Tools

| Script | Purpose |
|---|---|
| `tools/fix-rom-zip.py` | replaces the installer of a ROM, checks that nothing else changes |
| `tools/verify-installed-rom.py` | builds a script that reads the phone partitions back and compares them to the ROM (Python module `brotli`) |
| `tools/test-recovery.sh` | writes a recovery and watches whether it boots (expects `samloader` in `tools/`) |
| `tools/empty-vbmeta.py` | makes `empty-vbmeta.img` |
| `tools/recovery-info.py` | before writing a recovery, checks whether it has the same kernel as BOOT |
| `tools/inspect-rom.py` | reads a ROM without installing it: encryption, version, traces of Google (`brotli`) |
| `tools/extract-partition.py` | rebuilds the `vendor` or `system` image of a ROM (`brotli`) |
| `tools/pit-info.py` | lists the partitions of a Samsung PIT file |
| `tools/boot-info.py`, `dtbo-info.py`, `ramdisk.py`, `compare-fdt.py` | inspect boot, dtbo and recovery images |
| `tools/download.sh`, `remote-unzip.py`, `unlz4.py`, `watch-usb.sh` | helpers: large downloads, extraction, USB tracking |

After installation, `verify-installed-rom.py` reports `system` as different: this is normal, the installation changes the mount date in the header of that partition.

## Licence

Scripts and documentation: [MIT](LICENSE). The TWRP image and `update-binary-android14` come from other projects and keep their own licences.

## Thanks to

[Gabriel2392](https://github.com/Gabriel2392) (LineageOS 24, [XDA thread](https://xdaforums.com/t/rom-unofficial-lineageos-24-0-cp2a-a40.4803069/)), Kevios12 and the Eureka team (TWRP), ronnz98 (/e/OS), topjohnwu (samloader), LineageOS.
