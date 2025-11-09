# Pixel 7 Unbrick - Command Reference

Quick reference for all fastboot/adb commands used in unbrick process.

## Device Detection

```cmd
# Check fastboot connection:
fastboot devices

# Check ADB connection:
adb devices

# Check COM ports (EDL mode):
wmic path Win32_PnPEntity get Caption | findstr /i "9008"
```

## Diagnostics

```cmd
# Get all device variables:
fastboot getvar all

# Check bootloader unlock status:
fastboot getvar unlocked

# Check unlock ability:
fastboot flashing get_unlock_ability

# Check current slot:
fastboot getvar current-slot

# Check bootloader version:
fastboot getvar version-bootloader

# Check if device is secure:
fastboot getvar secure
```

## Recovery Commands

```cmd
# Force wipe (try even with locked bootloader):
fastboot -w

# Erase userdata partition:
fastboot erase userdata

# Erase cache:
fastboot erase cache

# Boot to recovery:
fastboot reboot recovery

# Boot to bootloader:
fastboot reboot bootloader

# Normal reboot:
fastboot reboot
```

## Bootloader Unlock (Only if OEM unlocking enabled)

```cmd
# Check unlock ability:
fastboot flashing get_unlock_ability
# Output should be: get_unlock_ability: 1

# Unlock bootloader (if ability = 1):
fastboot flashing unlock

# Unlock critical partitions:
fastboot flashing unlock_critical
```

## Slot Management

```cmd
# Check current slot:
fastboot getvar current-slot

# Switch to slot A:
fastboot set_active a
fastboot reboot

# Switch to slot B:
fastboot set_active b
fastboot reboot
```

## Factory Image Flash (Requires unlocked bootloader)

```cmd
# Flash individual partitions:
fastboot flash boot boot.img
fastboot flash system system.img
fastboot flash vendor vendor.img
fastboot flash dtbo dtbo.img
fastboot flash vbmeta vbmeta.img

# Flash to both slots:
fastboot flash boot_a boot.img
fastboot flash boot_b boot.img

# Format userdata:
fastboot format:ext4 userdata

# Complete flash sequence:
fastboot flash bootloader bootloader.img
fastboot reboot-bootloader
fastboot flash radio radio.img
fastboot reboot-bootloader
fastboot -w
fastboot flash boot boot.img
fastboot flash system system.img
fastboot flash vendor vendor.img
fastboot reboot
```

## ADB Commands (When in recovery)

```cmd
# Check ADB connection:
adb devices

# Reboot to recovery:
adb reboot recovery

# Reboot to bootloader:
adb reboot bootloader

# Sideload OTA:
adb sideload panther-ota-XXXXXX.zip

# Push files to device:
adb push localfile.zip /sdcard/

# Access ADB shell:
adb shell
```

## EDL Mode Commands (After entering 9008 mode)

### Using QFIL (Windows GUI)
```
1. Select Port → Choose COM port
2. Select Programmer → prog_firehose_ddr.elf
3. Load XML → rawprogram_unsparse.xml, patch0.xml
4. Download → Start flash
```

### Using edl.py (Linux/Python)
```bash
# Print GPT partition table:
python3 edl.py printgpt

# Read partition:
python3 edl.py r boot boot_backup.img

# Write partition:
python3 edl.py w boot boot.img

# Flash entire firmware:
python3 edl.py flash --loader=prog_firehose_ddr.elf --rawprogram=rawprogram_unsparse.xml --patch=patch0.xml
```

## Troubleshooting Commands

```cmd
# Check USB connection:
fastboot devices
adb devices

# Kill ADB server and restart:
adb kill-server
adb start-server

# Check bootloader variables:
fastboot getvar all 2>&1 | findstr /i "version lock slot"

# Check battery level:
fastboot getvar battery-voltage

# Check partition info:
fastboot getvar partition-size:boot
fastboot getvar partition-type:system
```

## Windows Device Manager

```cmd
# Open Device Manager:
devmgmt.msc

# Check COM ports via command line:
wmic path Win32_PnPEntity get Caption | findstr /i "COM"

# List all USB devices:
wmic path Win32_PnPEntity get Caption | findstr /i "USB"
```

## Pixel Repair Tool (Web-based)

```
URL: https://pixelrepair.withgoogle.com/

Requirements:
- Chrome browser
- Responsive screen (won't work if frozen)
- USB debugging enabled (if in OS)
- Or fastboot mode
```

## OTA Sideload Process

```cmd
# 1. Boot to recovery:
fastboot reboot recovery

# 2. Navigate to "Apply update from ADB"
#    (Volume buttons + Power to select)

# 3. On PC:
adb devices
# Should show: SERIAL    recovery

# 4. Sideload OTA:
adb sideload panther-ota-ap2a.241105.003-xxxxxxxx.zip

# 5. Wait 10-15 minutes for completion
# 6. Select "Reboot system now" in recovery
```

## Google Factory Image Sources

```
Factory Images:
https://developers.google.com/android/images#panther

OTA Images:
https://developers.google.com/android/ota#panther

Latest for Pixel 7 (panther):
Look for device codename "panther"
Download appropriate Android version
```

## QFIL File Requirements

```
Required files for EDL flash:

1. Programmer (Firehose loader):
   prog_firehose_ddr.elf

2. Flash configuration:
   rawprogram_unsparse.xml
   patch0.xml

3. Partition images:
   abl_a.img, abl_b.img
   aop_a.img, aop_b.img
   boot_a.img, boot_b.img
   dtbo.img
   modem_a.img, modem_b.img
   system_a.img, system_b.img
   system_ext_a.img, system_ext_b.img
   product_a.img, product_b.img
   recovery.img
   userdata.img
   vbmeta_a.img, vbmeta_b.img
   vendor_a.img, vendor_b.img
   vendor_boot_a.img, vendor_boot_b.img

All files must be in same directory as XMLs.
```

## Success/Failure Indicators

### Fastboot Success
```
OKAY [  0.XXXs]
Finished. Total time: X.XXXs
```

### Fastboot Failure
```
FAILED (remote: 'XXX')
fastboot: error: Command failed
```

### ADB Success
```
Total xfer: X.XXx
```

### QFIL Success
```
Download Succeed
```

### QFIL Failure
```
Sahara Fail
Firehose Fail
```

## Emergency Commands (Use with caution)

```cmd
# Format all user data (DESTRUCTIVE):
fastboot erase metadata
fastboot erase userdata
fastboot erase cache

# Flash empty vbmeta (disables AVB, requires unlock):
fastboot --disable-verity --disable-verification flash vbmeta vbmeta.img

# Force bootloader reboot:
fastboot reboot-bootloader

# OEM commands (device-specific):
fastboot oem help
fastboot oem device-info
```

---

## Command Sequence for Common Scenarios

### Scenario 1: Soft Brick (Bootloader unlocked)
```cmd
fastboot erase userdata
fastboot erase cache
fastboot reboot
```

### Scenario 2: Boot Loop (Unlocked)
```cmd
fastboot set_active a
fastboot erase userdata
fastboot reboot
# If fails, try slot b
```

### Scenario 3: Corrupted System (Unlocked)
```cmd
fastboot flash boot boot.img
fastboot flash system system.img
fastboot flash vendor vendor.img
fastboot -w
fastboot reboot
```

### Scenario 4: Hard Brick (Locked bootloader)
```cmd
# Can't fix via fastboot - use EDL mode:
# 1. Enter 9008 mode (Vol Up + Down + USB)
# 2. Use QFIL with prog_firehose_ddr.elf
# 3. Flash complete firmware package
```

---

## Quick Reference by Problem

| Problem | Command |
|---------|---------|
| Check connection | `fastboot devices` |
| Check if locked | `fastboot getvar unlocked` |
| Try quick wipe | `fastboot -w` |
| Boot to recovery | `fastboot reboot recovery` |
| Switch slot | `fastboot set_active a` |
| Check unlock ability | `fastboot flashing get_unlock_ability` |
| Enter EDL | Hold Vol Up+Down, connect USB |
| Check EDL | Device Manager → QDLoader 9008 |

---

## Resources

**Platform Tools:**
https://developer.android.com/tools/releases/platform-tools

**QFIL:**
https://qfiltool.com/qfil-tool

**Qualcomm Drivers:**
https://qfiltool.com/qualcomm-driver

**XDA Pixel 7:**
https://xdaforums.com/f/google-pixel-7.12607/

**Google Support:**
https://support.google.com/pixelphone
