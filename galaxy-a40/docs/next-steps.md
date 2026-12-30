# Possible next steps

## 1. To test on LineageOS 24

None of this has been checked yet. Write down the result and the date.

- [ ] Outgoing and incoming call, on 4G (VoLTE) and 3G
- [ ] SMS, mobile data, dual SIM
- [ ] Wi-Fi, Bluetooth, GPS, NFC
- [ ] Fingerprint, cameras, video
- [ ] Speaker, earpiece, microphone, headphone jack
- [ ] microSD card, charging, battery life
- [ ] Update started from Settings → System → Updater

## 2. Linux: possible right now

Two active ports exist. This table comes from their documentation and commits: **neither was tested here.**

| | Debian 13 | Gentoo |
|---|---|---|
| Repository | [mskvortsov/debian-a405f](https://github.com/mskvortsov/debian-a405f) | [qcom-toolbox/a40-gentoo](https://github.com/qcom-toolbox/a40-gentoo) |
| Kernel | 7.3.5 ([linux-a405f](https://github.com/mskvortsov/linux-a405f), branch `a405f`) | 7.4 (patch on v7.4-rc4, plus separate modules) |
| Ready-made image | yes, version 20261119 | no, must be compiled |
| Interface | none announced, access through SSH | Plasma Mobile |
| Screen, touch, GPU | yes | yes |
| Wi-Fi, Bluetooth, battery, charging | yes | yes |
| SMS and mobile data | yes, with [shannon](https://github.com/mskvortsov/shannon) | no |
| Speaker, microphone | no | yes |
| Cameras, sensors, vibration | no | yes, basic photo |
| Calls, GPS, fingerprint | not announced | no |

**The most promising idea is to combine both.** Debian brings the modem. Gentoo brings sound, sensors, photo and the interface. Both repositories are GPL-2.0.

1. Install the Debian image as is, then check screen, touch, Wi-Fi, SMS and data.
2. Add a mobile interface.
3. Bring the Gentoo modules to the Debian kernel: `mainline/a40-abox` (sound), `mainline/sensors`, `mainline/haptic`, `mainline/camera`.
4. Find out how to make calls: the command on the modem side, then the audio between the modem and the sound chip. This is the real gap, neither project announces it.

**Before trying:**

- It replaces BOOT and USERDATA, so LineageOS and all data. RECOVERY is not touched.
- Planned way back: LineageOS recovery, wipe data, then `adb sideload` of the original zip. Not tested in this direction.
- Boot LineageOS once normally before writing a new BOOT (see `REBOOT_MODE` in [technical.md](technical.md)).
- The `vendor` of LineageOS 24 already contains the Wi-Fi, audio and photo firmware. In principle, there is no need to put the Samsung one back.
- The Debian image accepts `root` with password `root` over SSH: change it immediately.
- The Debian documentation uses Heimdall. Here, `samloader flash -p BOOT boot.img` is planned instead.
- It also writes `rootfs.img` with `sudo dd` to a USB disk: check the disk name with `lsblk`, a mistake wipes the PC.
- Compiling the kernel does not need a big machine: the Gentoo documentation plans for a 14 GB volume.

## 3. LineageOS 25 (Android 18): not before mid-2027

- **No code before the release.** Google only publishes Android sources in the [2nd and 4th quarters](https://source.android.com/docs/setup/download), and Android 18 is [planned for the 2nd quarter of 2027](https://developer.android.com/blog/posts/the-first-beta-of-android-18).
- **It will be unofficial.** LineageOS [no longer accepts 4.4 kernels](https://lineageos.org/Changelog-32/) beyond version 22.2, because the workarounds are becoming too heavy to maintain.
- **It takes a big machine:** [64 GB of RAM and 400 GB of disk](https://wiki.lineageos.org/devices/a21s/build/).

**Public build trees, to get started:**

| Part | Repository | Branch |
|---|---|---|
| Kernel | [Exynos7885-aosp/kernel_samsung_exynos7885](https://github.com/Exynos7885-aosp/kernel_samsung_exynos7885) | `lineage-24.0` |
| Common to the SoC | [device](https://github.com/Roynas-Android-Playground/device_samsung_exynos7885-common) and [vendor](https://github.com/Roynas-Android-Playground/vendor_samsung_exynos7885-common) `_samsung_exynos7885-common` | `lineage-24.0`, `cupcakes` |
| A40 | [device](https://github.com/Roynas-Android-Playground/device_samsung_a40) and [vendor](https://github.com/Roynas-Android-Playground/vendor_samsung_a40) `_samsung_a40` | `cupcakes` |

`cupcakes` seems to be the Android 17 branch (last commits on 25 November 2026). To be confirmed. Nothing proves either that the installed ROM comes exactly from these trees.

**First useful step, possible right now:** rebuild LineageOS 24 for the A40 and get a ROM that boots. Without that, there is no point in aiming for Android 18.

**Workarounds already present:** the 4.4 kernel is presented as a 5.10 to the BPF system (common tree, 25 November 2026), and `MADV_WIPEONFORK` was added to the kernel.

**People to contact:** Gabriel2392 (ROM and kernel, [XDA thread](https://xdaforums.com/t/rom-unofficial-lineageos-24-0-cp2a-a40.4803069/)) and Royna2544 (trees).

## 4. Keep an eye on the 4.4 kernel

The ROM uses 4.4.302-cip115, according to its sources. Long-term maintenance of 4.4 is [planned until January 2027](https://wiki.linuxfoundation.org/civilinfrastructureplatform/). After that, kernel security fixes will depend on the ROM developer.
