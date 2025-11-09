#!/usr/bin/env python3
"""
Pixel 7 (Panther) EDL Unbrick Automation Tool
Handles locked bootloader, frozen screen, and EDL flash scenarios
"""

import subprocess
import time
import sys
import os
import re
from pathlib import Path

class Pixel7Unbrick:
    def __init__(self):
        self.device_id = None
        self.tools_path = self.find_platform_tools()
        self.fastboot = os.path.join(self.tools_path, "fastboot.exe") if self.tools_path else "fastboot"
        self.adb = os.path.join(self.tools_path, "adb.exe") if self.tools_path else "adb"

    def find_platform_tools(self):
        """Locate platform-tools directory"""
        possible_paths = [
            "tools/platform-tools",
            "../pixel7-rescue/tools/platform-tools",
            "platform-tools",
            os.path.expanduser("~/platform-tools"),
        ]

        for path in possible_paths:
            if os.path.exists(path) and os.path.exists(os.path.join(path, "fastboot.exe")):
                print(f"[+] Found platform-tools at: {path}")
                return path

        print("[!] platform-tools not found, using PATH")
        return None

    def run_cmd(self, cmd, timeout=10):
        """Run command and return output"""
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return -1, "", "Command timed out"
        except Exception as e:
            return -1, "", str(e)

    def check_fastboot(self):
        """Check if device is in fastboot mode"""
        print("\n[*] Checking fastboot connection...")
        code, out, err = self.run_cmd(f"{self.fastboot} devices")

        devices = [line for line in out.split('\n') if 'fastboot' in line.lower()]
        if devices:
            self.device_id = devices[0].split()[0]
            print(f"[+] Device found in fastboot: {self.device_id}")
            return True

        print("[!] No device in fastboot mode")
        return False

    def check_adb(self):
        """Check if device is in ADB mode"""
        print("\n[*] Checking ADB connection...")
        code, out, err = self.run_cmd(f"{self.adb} devices")

        devices = [line for line in out.split('\n') if '\tdevice' in line or '\trecovery' in line]
        if devices:
            self.device_id = devices[0].split()[0]
            print(f"[+] Device found in ADB: {self.device_id}")
            return True

        print("[!] No device in ADB mode")
        return False

    def get_device_info(self):
        """Get device information via fastboot"""
        print("\n[*] Reading device info...")

        info = {}
        vars_to_check = [
            'unlocked',
            'current-slot',
            'slot-count',
            'version-bootloader',
            'product',
            'secure',
        ]

        for var in vars_to_check:
            code, out, err = self.run_cmd(f"{self.fastboot} getvar {var}", timeout=5)

            # Parse output
            for line in (out + err).split('\n'):
                if var in line.lower():
                    value = line.split(':', 1)[1].strip() if ':' in line else "unknown"
                    info[var] = value
                    print(f"  {var}: {value}")

        return info

    def check_unlock_ability(self):
        """Check if bootloader can be unlocked"""
        print("\n[*] Checking unlock ability...")
        code, out, err = self.run_cmd(f"{self.fastboot} flashing get_unlock_ability", timeout=5)

        for line in (out + err).split('\n'):
            if 'get_unlock_ability' in line.lower():
                print(f"  {line.strip()}")
                if '1' in line:
                    return True

        return False

    def try_force_wipe(self):
        """Attempt to wipe device even with locked bootloader"""
        print("\n[*] Attempting force wipe (fastboot -w)...")
        print("[!] This may fail with locked bootloader, but worth trying...")

        code, out, err = self.run_cmd(f"{self.fastboot} -w", timeout=30)

        print(out)
        print(err)

        if code == 0 and 'OKAY' in (out + err):
            print("[+] Force wipe succeeded!")
            return True
        else:
            print("[!] Force wipe failed (expected with locked bootloader)")
            return False

    def try_recovery_blind_reset(self):
        """Boot to recovery and attempt blind factory reset"""
        print("\n[*] Booting to recovery mode...")

        code, out, err = self.run_cmd(f"{self.fastboot} reboot recovery")
        if code != 0:
            print("[!] Failed to reboot to recovery")
            return False

        print("[+] Rebooted to recovery")
        print("\n[*] MANUAL STEP REQUIRED:")
        print("    Wait 15 seconds for recovery to load...")
        print("    Then perform these button presses:")
        print("    1. Volume Down x2 (navigate to 'Wipe data/factory reset')")
        print("    2. Power button (select)")
        print("    3. Volume Down x1 (navigate to 'Factory data reset')")
        print("    4. Power button (confirm)")
        print("\n    OR connect USB-C OTG keyboard and use arrow keys + enter")

        time.sleep(15)

        # Check if device shows in ADB (recovery)
        if self.check_adb():
            print("\n[+] Device accessible via ADB in recovery!")
            print("[*] You can now run: adb reboot recovery")
            return True

        return False

    def detect_edl_mode(self):
        """Check if device is in EDL (9008) mode"""
        print("\n[*] Checking for EDL (9008) mode...")
        print("[!] Note: This requires checking Windows Device Manager")
        print("    Look for: 'Qualcomm HS-USB QDLoader 9008' or 'QHSUSB_BULK'")

        # Try to detect via Windows Management (requires admin)
        code, out, err = self.run_cmd('wmic path Win32_PnPEntity get Caption | findstr /i "Qualcomm 9008"', timeout=5)

        if '9008' in out:
            print("[+] EDL mode detected!")
            return True

        print("[!] EDL mode not detected via command")
        print("    Please check Device Manager manually")
        return False

    def guide_edl_entry(self):
        """Guide user through EDL mode entry"""
        print("\n" + "="*60)
        print("QUALCOMM EDL MODE ENTRY PROCEDURE")
        print("="*60)
        print("\n[*] This will bypass the locked bootloader")
        print("[*] Follow these steps EXACTLY:\n")

        steps = [
            ("1. POWER OFF", [
                "Hold Power button for 30+ seconds",
                "Phone should be completely off (screen black)",
                "Disconnect USB cable"
            ]),
            ("2. PREPARE EDL ENTRY", [
                "Hold Volume Up + Volume Down buttons together",
                "Keep holding BOTH buttons firmly"
            ]),
            ("3. CONNECT USB", [
                "While still holding both buttons, connect USB cable",
                "Keep holding buttons for 10 more seconds",
                "Then release buttons"
            ]),
            ("4. VERIFY EDL MODE", [
                "Open Device Manager (devmgmt.msc)",
                "Look under 'Ports (COM & LPT)' or 'Other devices'",
                "You should see: 'Qualcomm HS-USB QDLoader 9008'"
            ])
        ]

        for title, instructions in steps:
            print(f"\n{title}:")
            for inst in instructions:
                print(f"  • {inst}")

        print("\n" + "="*60)

        input("\nPress Enter when device is in EDL mode (9008)...")

        return self.detect_edl_mode()

    def download_qfil_tools(self):
        """Guide user to download QFIL and firmware"""
        print("\n" + "="*60)
        print("EDL FLASH TOOLS REQUIRED")
        print("="*60)

        print("\n[*] You need the following files:")
        print("\n1. QFIL Tool:")
        print("   https://qfiltool.com/qfil-tool")
        print("   Extract to: C:\\QFIL\\")

        print("\n2. Qualcomm USB Drivers:")
        print("   https://qfiltool.com/qualcomm-driver")
        print("   Install before running QFIL")

        print("\n3. Pixel 7 (Panther) EDL Firmware:")
        print("   Search XDA: 'Pixel 7 panther EDL unbrick package'")
        print("   https://xdaforums.com/t/panther-pixel-7-edl-unbrick.4520000/")
        print("   Need files:")
        print("     - prog_firehose_ddr.elf (programmer)")
        print("     - rawprogram_unsparse.xml")
        print("     - patch0.xml")
        print("     - All firmware partition images")

        print("\n4. Organize files:")
        print("   C:\\QFIL\\")
        print("   C:\\QFIL\\Panther_Firmware\\")
        print("   C:\\QFIL\\Panther_Firmware\\prog_firehose_ddr.elf")
        print("   C:\\QFIL\\Panther_Firmware\\rawprogram_unsparse.xml")
        print("   C:\\QFIL\\Panther_Firmware\\patch0.xml")
        print("   C:\\QFIL\\Panther_Firmware\\*.img files")

        print("\n" + "="*60)

    def run_qfil_flash(self):
        """Instructions for QFIL flashing"""
        print("\n" + "="*60)
        print("QFIL FLASHING PROCEDURE")
        print("="*60)

        print("\n[*] With device in EDL mode (9008):")
        print("\n1. Open QFIL.exe (run as Administrator)")
        print("\n2. Configuration:")
        print("   • Click 'Select Port' → Choose Qualcomm 9008 COM port")
        print("   • Click 'Flat Build' tab")
        print("   • Click 'Select Programmer':")
        print("     → Browse to prog_firehose_ddr.elf")
        print("\n3. Load Flash Files:")
        print("   • Click 'Load XML'")
        print("   • Select rawprogram_unsparse.xml")
        print("   • Select patch0.xml")
        print("\n4. START FLASH:")
        print("   • Click 'Download' button")
        print("   • Wait 5-10 minutes")
        print("   • Progress shows in log window")
        print("   • Success message: 'Download Succeed'")
        print("\n5. After Flash:")
        print("   • Disconnect USB")
        print("   • Hold Power button to boot")
        print("   • Phone should boot to Android setup")

        print("\n" + "="*60)

    def run_diagnostic(self):
        """Run full diagnostic and suggest fix"""
        print("\n" + "="*70)
        print(" "*20 + "PIXEL 7 UNBRICK TOOL")
        print(" "*15 + "Locked Bootloader Recovery Mode")
        print("="*70)

        # Check fastboot
        in_fastboot = self.check_fastboot()

        if in_fastboot:
            info = self.get_device_info()
            can_unlock = self.check_unlock_ability()

            print("\n[*] DIAGNOSIS:")
            print(f"  • Device Mode: Fastboot")
            print(f"  • Bootloader Locked: {info.get('unlocked', 'unknown') == 'no'}")
            print(f"  • Can Unlock: {can_unlock}")
            print(f"  • Current Slot: {info.get('current-slot', 'unknown')}")

            # Suggest fix path
            print("\n" + "="*70)
            print("RECOMMENDED FIX PATH:")
            print("="*70)

            if can_unlock:
                print("\n[✓] Bootloader CAN be unlocked!")
                print("    Run: fastboot flashing unlock")
                print("    Then flash factory image")
            else:
                print("\n[✗] Bootloader CANNOT be unlocked (OEM unlocking disabled)")
                print("\n[*] Option 1: Try force wipe (may fail)")
                choice = input("\nTry fastboot -w force wipe? (y/n): ")
                if choice.lower() == 'y':
                    if self.try_force_wipe():
                        print("\n[+] SUCCESS! Try rebooting:")
                        print(f"    {self.fastboot} reboot")
                        return

                print("\n[*] Option 2: Blind recovery factory reset")
                choice = input("\nTry recovery mode reset? (y/n): ")
                if choice.lower() == 'y':
                    self.try_recovery_blind_reset()
                    return

                print("\n[*] Option 3: EDL mode flash (RECOMMENDED)")
                choice = input("\nEnter EDL mode and flash firmware? (y/n): ")
                if choice.lower() == 'y':
                    if self.guide_edl_entry():
                        self.download_qfil_tools()
                        self.run_qfil_flash()
                    return

        # Check ADB
        in_adb = self.check_adb()

        if in_adb:
            print("\n[+] Device is in ADB mode (recovery or system)")
            print("    You may be able to sideload an OTA or reboot")

        if not in_fastboot and not in_adb:
            print("\n[!] No device detected")
            print("    1. Make sure USB debugging is enabled (if OS boots)")
            print("    2. Try holding Power + Volume Down to enter fastboot")
            print("    3. If completely bricked, follow EDL entry guide")

            choice = input("\nShow EDL entry guide? (y/n): ")
            if choice.lower() == 'y':
                if self.guide_edl_entry():
                    self.download_qfil_tools()
                    self.run_qfil_flash()

def main():
    print("Initializing Pixel 7 Unbrick Tool...")

    if sys.platform == "win32":
        # Windows - can run directly
        tool = Pixel7Unbrick()
        tool.run_diagnostic()
    else:
        # Linux/WSL
        print("\n[*] Running from Linux/WSL")
        print("[*] Will use .exe tools via Wine/WSL")
        tool = Pixel7Unbrick()
        tool.run_diagnostic()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[!] Aborted by user")
    except Exception as e:
        print(f"\n[!] Error: {e}")
        import traceback
        traceback.print_exc()
