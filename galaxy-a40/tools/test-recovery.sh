#!/bin/bash
# Waits for the phone in download mode, writes ONLY the recovery partition,
# then watches over USB whether the recovery boots.
# usage: test-recovery.sh image.img md5 log-file.log [seconds-to-watch]
set -u
IMG=$1; MD5=$2; LOG=$3
ICI=$(dirname "$(readlink -f "$0")")

vu() { # vu 04e8 685d: is the USB device present? (passive read)
  for d in /sys/bus/usb/devices/*/idVendor; do
    [ "$(cat "$d" 2>/dev/null)" = "$1" ] && [ "$(cat "${d%Vendor}Product" 2>/dev/null)" = "$2" ] && return 0
  done
  return 1
}

echo "$MD5  $IMG" | md5sum -c --quiet || { echo "DAMAGED IMAGE: nothing was written"; exit 10; }

echo "$(date +%T) waiting for download mode (60 min max)"
fin=$((SECONDS+3600))
# LineageOS also uses 04e8:685d: if adb answers, this is not download mode
until vu 04e8 685d && [ -z "$(adb devices 2>/dev/null | awk 'NR>1 && NF')" ]; do
  [ $SECONDS -ge $fin ] && { echo "$(date +%T) phone never seen: nothing was written"; exit 11; }
  sleep 1
done
echo "$(date +%T) phone seen in download mode"
sleep 2

# first command after entering download mode, otherwise the USB session is stale
"$ICI/samloader" flash -p RECOVERY "$IMG" > "$LOG" 2>&1
code=$?
echo "$(date +%T) flash finished, code $code"
tr '\r' '\n' < "$LOG" | grep -vE '^\s*$' | tail -4 | cut -c1-160
[ $code -ne 0 ] && exit 12

fin=$((SECONDS+${4:-240})); avant=""
while [ $SECONDS -lt $fin ]; do
  usb=$(lsusb | grep -E '04e8|18d1' | cut -d' ' -f6- | tr '\n' ';')
  etat=$(adb devices 2>/dev/null | awk 'NR>1 && NF {print $2; exit}')
  [ "$usb|$etat" != "$avant" ] && { echo "$(date +%T) USB: ${usb:-nothing} | adb: ${etat:-nothing}"; avant="$usb|$etat"; }
  if [ "$etat" = recovery ]; then
    echo "RECOVERY BOOTED"
    adb shell 'getprop ro.twrp.version; getprop ro.product.device; uname -r; cat /proc/cmdline | tr " " "\n" | grep -E "bootmode|boot_recovery|verifiedboot|warranty|bootloader"' 2>&1 | head -20
    exit 0
  fi
  sleep 2
done
echo "$(date +%T) no recovery seen over USB in time"
exit 13
