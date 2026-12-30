# Technical sheet

Where each piece of information comes from: **tested** = seen on the phone, **read** = found in a file or in code, **reported** = written by someone else.

## Partitions

Read from the PIT of firmware A405FNXXU4CWC3 with `tools/pit-info.py`. PIT sizes are in blocks of **512 bytes**, not 4096. The number is also the one in `/dev/block/mmcblk0pN` (confirmed by TWRP).

| No. | Name | Size | Current content |
|---|---|---|---|
| 3, 4, 5 | EFS, SEC_EFS, CPEFS | 20, 20, 8 MB | IMEI and network: never write |
| 12 | PARAM | 8 MB | bootloader settings, including `REBOOT_MODE` |
| 15 | BOOT | 36 MB | LineageOS |
| 16 | RECOVERY | 53 MB | LineageOS recovery |
| 17, 18 | DTB, DTBO | 8, 8 MB | LineageOS |
| 19 | RADIO | 45 MB | Samsung CWC3 modem |
| 22 | VBMETA | 0.5 MB | empty vbmeta, flags 3 |
| 25 | SYSTEM | 4920 MB | LineageOS, exactly the size of the ROM |
| 26 | VENDOR | 656 MB | LineageOS |
| 27 | PRODUCT | 496 MB | Samsung firmware, not written by LineageOS |
| 28 | CACHE | 400 MB | formatted |
| 32 | USERDATA | the rest | data, not encrypted |

The phone is "A-only": a single set of partitions, with a real recovery. No repartitioning is needed.

## Boot

The Samsung bootloader (S-Boot, signed, cannot be replaced) starts the kernel from BOOT or RECOVERY.

**`REBOOT_MODE`** (read in `sboot.bin`, then tested): S-Boot stores the boot mode in PARAM.

- 4 = recovery, 0 = normal.
- It becomes 4 with Volume up + Power, or when CACHE is written, which is part of both the CSC **and** HOME_CSC files from Samsung.
- It only goes back to 0 when a kernel reboots cleanly.
- So a crashing recovery loops forever, and Android is never tried. With a healthy recovery, the phone opens it on its own, without any key: this is how the cause was confirmed.

The [Gentoo port](https://github.com/qcom-toolbox/a40-gentoo) takes this into account: its 4.4 kernel clears this mode on a plain reboot (`kernel/a40-local-changes.patch`).

**Before trying a new BOOT:** reboot once normally, to start from a `REBOOT_MODE` of 0. Otherwise it is impossible to know which one crashes, BOOT or RECOVERY.

**Normal messages with an unlocked bootloader:** the red warning about software integrity, then "press power key to continue".

## Identifying the mode over USB

Tested with `lsusb` and `adb devices`.

| Mode | USB | `adb devices` |
|---|---|---|
| Download | `04e8:685d` | nothing |
| LineageOS | `04e8:6860`, then `04e8:685d` | `device` |
| TWRP 3.6.2 | `04e8:6860` | `recovery` |
| LineageOS recovery, waiting for a zip | `18d1:d001` | `sideload` |

Right after LineageOS is installed, `adb` shows `device` but refuses everything (`error: closed`). Probably Android's restricted mode during initial setup.

## Recoveries

| Recovery | Kernel | Result | SHA-256 (start) |
|---|---|---|---|
| LineageOS 24, `recovery.img` in the ROM zip | identical to the one in BOOT | **works** | `4a07e62cafeb9675` |
| [TWRP 3.6.2_11](https://sourceforge.net/projects/eurekaroms/files/Recoveries/A40/TWRP/) (Kevios12) | 4.4.288 Eureka R8.0.1 | **works**, except Android 17 installers | `51eb39ce9478ceef` |
| Official TWRP 3.7.0_9-0 | 4.4.177 | crashes and loops | `8869ad39bcb22b57` |
| /e/OS 4.1.1 | 4.4.302-p6, v0 header without dtbo | crashes and loops | `c5bfeaed319b514f` |
| TWRP 3.6.1_11 (Eureka) | same as TWRP 3.6.2 | not tried | `df4579351866b92d` |
| OrangeFox R11.1 | same as TWRP 3.6.2 | not tried | `57e1410e8c15bfb1` (zip) |
| PBRP 3.1.0 | same as TWRP 3.6.2 | not tried | `51e5ad8a34e67fc8` (zip) |

Before writing a recovery, `tools/recovery-info.py` checks whether it has the same kernel as the BOOT that already runs. This is how it was predicted that the LineageOS one would boot.

## "Updater process ended with signal: 6"

- **Cause** (read, then tested): the Android 17 `update-binary` requires `MADV_WIPEONFORK`. The 4.4.288 kernel of TWRP does not have it. The LineageOS one does (`mm/madvise.c`).
- **Proof** (tested): run without arguments in TWRP, the LineageOS 24 installer stops with code 134, while the /e/OS 4.1.1 one starts and asks for its arguments (code 1).
- **Damage**: none, it stops before writing.
- **Fixes** (tested): use the LineageOS recovery with the original zip, or replace the installer with `tools/fix-rom-zip.py`.

## Encryption

Read from the fstab of each `vendor`, with `tools/inspect-rom.py`.

| System | `/data` encrypted |
|---|---|
| LineageOS 24 (13 October 2026) | no |
| /e/OS 4.1.1 (1 August 2026) | no |
| Samsung CWC3 | yes (`fileencryption=ice`) |

## Verifying an installation

`tools/verify-installed-rom.py` builds a script that reads the partitions back from TWRP. Result: vendor, boot, dtb and dtbo identical to the ROM. In system, 508 areas out of 509 are identical, and the last one differs by 20 bytes: mount date, last mount point and counters, written by the ROM script.

## Samsung firmware

```
samloader download -m SM-A405FN -r XEF
```

- **Version used:** A405FNXXU4CWC3, region XEF (France). It moves the bootloader to version 4, with no way back.
- **Full return to stock: never done to the end.** Writing BL, AP, CP and CSC finished without error, but RECOVERY had been excluded, so the loop continued.
- **To really go back**, do not exclude any partition. The `CSC_…` file erases the data:

```
samloader flash -b BL_….tar.md5 -a AP_….tar.md5 -c CP_….tar.md5 -s CSC_….tar.md5
```

## Chip firmware, useful for Linux

Read from the `vendor` of LineageOS 24 with `tools/extract-partition.py` and `debugfs`. The Linux ports need these files, and LineageOS kept them:

- **Wi-Fi and Bluetooth:** `etc/wifi/mx140.bin`, `mx140_wlan.hcf`, `mx140_bt.hcf`
- **Sound:** `firmware/calliope_sram.bin`, `calliope_dram.bin`
- **Cameras:** `firmware/fimc_is_lib.bin`, `fimc_is_rta.bin`, `setfile_2p6.bin`, `setfile_5e9.bin`, `setfile_2x5.bin`
