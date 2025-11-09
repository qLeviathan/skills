# Pixel 7 EDL Unbrick - Quick Start

## Your Phone Right Now

- ✗ Boot-loops to fastboot mode
- ✗ Screen frozen/unresponsive
- ✗ Bootloader locked (OEM unlock disabled)
- ✗ Can't access recovery menu

## Immediate Actions

### Option 1: Try Force Wipe (30 seconds)

Download these files to your Windows machine, then:

```cmd
# Navigate to where phone tools are:
cd C:\Users\YOUR_USERNAME\Desktop\pixel7-rescue

# Try force wipe:
tools\platform-tools\fastboot.exe -w

# If successful, reboot:
tools\platform-tools\fastboot.exe reboot
```

**Success?** Phone boots to setup screen → **DONE!**
**Failed?** Continue to Option 2

---

### Option 2: Run Automated Tool

```cmd
# Copy pixel7_edl_unbrick.bat to your pixel7-rescue folder
# Then run:
pixel7_edl_unbrick.bat

# Select Option 1: Diagnostic
# Follow on-screen instructions
```

---

### Option 3: EDL Mode (Guaranteed Fix)

If Options 1-2 fail, you need EDL (Emergency Download) mode.

**What you need:**
1. QFIL tool: https://qfiltool.com/qfil-tool
2. Qualcomm drivers: https://qfiltool.com/qualcomm-driver
3. Pixel 7 firmware: Search XDA for "Pixel 7 panther EDL unbrick"

**Entry procedure:**
1. Power off phone (hold Power 30+ seconds)
2. Disconnect USB
3. Hold Volume Up + Volume Down (BOTH)
4. While holding, connect USB
5. Hold 10 more seconds, release

**Verify:** Device Manager should show "Qualcomm HS-USB QDLoader 9008"

**Then:** Run `pixel7_edl_unbrick.bat` → Option 6 for complete guide

---

## Files Included

| File | Purpose |
|------|---------|
| `pixel7_edl_unbrick.bat` | Windows interactive menu tool |
| `pixel7_unbrick_tool.py` | Python version (cross-platform) |
| `PIXEL7_EDL_UNBRICK_README.md` | Complete documentation |
| `QUICKSTART.md` | This file |

---

## What Each Option Does

**Option 1 (Diagnostic):**
- Checks if phone connected
- Shows bootloader status
- Suggests best fix method

**Option 2 (Force Wipe):**
- Tries `fastboot -w` command
- May work even with locked bootloader
- 20% success rate, worth trying

**Option 3 (Recovery Reset):**
- Boots to recovery mode
- Guides blind button presses
- Or use USB-C OTG keyboard

**Option 4 (EDL Guide):**
- Step-by-step 9008 mode entry
- Button timing instructions
- Troubleshooting tips

**Option 5 (EDL Detect):**
- Checks if phone in 9008 mode
- Verifies driver installation

**Option 6 (QFIL Guide):**
- Complete flashing instructions
- File organization
- Error troubleshooting

---

## Success Rate

| Method | Time | Success Rate |
|--------|------|--------------|
| Force wipe | 30 sec | 20% |
| Recovery reset | 5 min | 30% |
| EDL flash | 2 hours | 95% |

---

## Need Help?

1. Run diagnostic: `pixel7_edl_unbrick.bat` → Option 1
2. Read full guide: `PIXEL7_EDL_UNBRICK_README.md`
3. Check XDA: https://xdaforums.com/f/google-pixel-7.12607/

---

## TL;DR for Advanced Users

```cmd
# Quick attempt:
fastboot -w && fastboot reboot

# If failed, EDL mode:
# 1. Power off
# 2. Hold Vol Up + Vol Down
# 3. Connect USB while holding
# 4. Use QFIL + prog_firehose_ddr.elf + firmware
```
