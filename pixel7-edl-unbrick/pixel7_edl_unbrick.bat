@echo off
REM Pixel 7 EDL Unbrick - Windows Batch Script
REM For locked bootloader + frozen screen scenarios

setlocal enabledelayedexpansion
title Pixel 7 EDL Unbrick Tool

REM Color codes (for Windows 10+)
set "GREEN=[92m"
set "RED=[91m"
set "YELLOW=[93m"
set "CYAN=[96m"
set "RESET=[0m"

REM Find fastboot
set "FB=%~dp0tools\platform-tools\fastboot.exe"
set "ADB=%~dp0tools\platform-tools\adb.exe"

if not exist "%FB%" (
    set "FB=fastboot.exe"
    set "ADB=adb.exe"
)

echo %CYAN%======================================================================
echo                    PIXEL 7 EDL UNBRICK TOOL
echo              Locked Bootloader Emergency Recovery
echo ======================================================================%RESET%
echo.

:MENU
echo %YELLOW%Select operation:%RESET%
echo.
echo  1. Diagnostic - Check device status
echo  2. Force Wipe (fastboot -w) - Try unlock-free wipe
echo  3. Recovery Mode Reset - Blind factory reset
echo  4. EDL Mode Guide - Enter Qualcomm 9008 mode
echo  5. Check EDL Detection - Verify 9008 mode
echo  6. QFIL Flash Guide - Instructions for EDL flash
echo  7. Exit
echo.
set /p choice="Enter choice (1-7): "

if "%choice%"=="1" goto DIAGNOSTIC
if "%choice%"=="2" goto FORCE_WIPE
if "%choice%"=="3" goto RECOVERY_RESET
if "%choice%"=="4" goto EDL_GUIDE
if "%choice%"=="5" goto EDL_DETECT
if "%choice%"=="6" goto QFIL_GUIDE
if "%choice%"=="7" goto END
goto MENU

:DIAGNOSTIC
echo.
echo %CYAN%=== DEVICE DIAGNOSTIC ===%RESET%
echo.
echo %YELLOW%Checking fastboot connection...%RESET%
"%FB%" devices 2>nul | findstr /v "List of" | findstr /r "."
if %ERRORLEVEL% EQU 0 (
    echo %GREEN%[+] Device found in fastboot mode%RESET%
    echo.
    echo %YELLOW%Reading device info...%RESET%
    "%FB%" getvar unlocked 2>&1 | findstr "unlocked:"
    "%FB%" getvar current-slot 2>&1 | findstr "current-slot:"
    "%FB%" getvar secure 2>&1 | findstr "secure:"
    "%FB%" flashing get_unlock_ability 2>&1 | findstr "get_unlock_ability:"
    echo.

    "%FB%" flashing get_unlock_ability 2>&1 | findstr "get_unlock_ability: 0" >nul
    if %ERRORLEVEL% EQU 0 (
        echo %RED%[!] Bootloader CANNOT be unlocked (OEM unlocking disabled)%RESET%
        echo %YELLOW%    → EDL mode required%RESET%
    ) else (
        echo %GREEN%[+] Bootloader CAN be unlocked%RESET%
        echo %YELLOW%    → Run: fastboot flashing unlock%RESET%
    )
) else (
    echo %RED%[!] No device in fastboot mode%RESET%
    echo.
    echo %YELLOW%Checking ADB connection...%RESET%
    "%ADB%" devices 2>nul | findstr /v "List of" | findstr /r "."
    if %ERRORLEVEL% EQU 0 (
        echo %GREEN%[+] Device found in ADB mode%RESET%
    ) else (
        echo %RED%[!] No device detected%RESET%
        echo.
        echo %YELLOW%Try:%RESET%
        echo   1. Hold Power + Volume Down to enter fastboot
        echo   2. Connect USB and run diagnostic again
        echo   3. If completely dead, follow EDL mode guide
    )
)
echo.
pause
goto MENU

:FORCE_WIPE
echo.
echo %CYAN%=== FORCE WIPE (FASTBOOT -W) ===%RESET%
echo.
echo %RED%WARNING: This will erase ALL data on the device!%RESET%
echo %YELLOW%Note: May fail with locked bootloader, but worth trying%RESET%
echo.
set /p confirm="Continue? (yes/no): "
if /i not "%confirm%"=="yes" goto MENU

echo.
echo %YELLOW%Running: fastboot -w%RESET%
"%FB%" -w

if %ERRORLEVEL% EQU 0 (
    echo.
    echo %GREEN%[+] Wipe successful!%RESET%
    echo %YELLOW%Now rebooting device...%RESET%
    "%FB%" reboot
    echo.
    echo %GREEN%[+] Device should reboot to setup screen%RESET%
) else (
    echo.
    echo %RED%[!] Wipe failed (bootloader locked)%RESET%
    echo %YELLOW%    → Try EDL mode instead%RESET%
)
echo.
pause
goto MENU

:RECOVERY_RESET
echo.
echo %CYAN%=== RECOVERY MODE BLIND RESET ===%RESET%
echo.
echo %YELLOW%This will boot to recovery and guide you through blind reset%RESET%
echo.
set /p confirm="Continue? (yes/no): "
if /i not "%confirm%"=="yes" goto MENU

echo.
echo %YELLOW%[*] Rebooting to recovery mode...%RESET%
"%FB%" reboot recovery

echo.
echo %GREEN%[+] Device rebooting to recovery%RESET%
echo.
echo %YELLOW%=== WAIT 15 SECONDS FOR RECOVERY TO LOAD ===%RESET%
timeout /t 15 /nobreak

echo.
echo %CYAN%=== MANUAL BUTTON SEQUENCE ===%RESET%
echo.
echo %YELLOW%Perform these steps on the phone:%RESET%
echo.
echo   1. Press Volume Down  2 times   (navigate to "Wipe data/factory reset")
echo   2. Press Power button 1 time    (select option)
echo   3. Press Volume Down  1 time    (navigate to "Factory data reset")
echo   4. Press Power button 1 time    (confirm)
echo.
echo %CYAN%ALTERNATIVE:%RESET% Connect USB-C OTG keyboard
echo   Arrow keys = Volume buttons
echo   Enter = Power button
echo.
echo %YELLOW%Wait 2-3 minutes for reset to complete...%RESET%
echo.
pause
goto MENU

:EDL_GUIDE
echo.
echo %CYAN%======================================================================
echo                    QUALCOMM EDL MODE ENTRY
echo                   Emergency Download Mode (9008)
echo ======================================================================%RESET%
echo.
echo %YELLOW%This bypasses the locked bootloader by entering low-level flash mode%RESET%
echo.
echo %RED%IMPORTANT: Follow steps EXACTLY in order%RESET%
echo.
echo %CYAN%=== STEP 1: POWER OFF ===%RESET%
echo   • Hold Power button for 30+ seconds
echo   • Phone screen should be completely BLACK
echo   • %RED%Disconnect USB cable%RESET%
echo.
pause

echo.
echo %CYAN%=== STEP 2: PREPARE BUTTONS ===%RESET%
echo   • Press and HOLD: Volume Up + Volume Down (BOTH together)
echo   • Keep holding BOTH buttons firmly
echo   • %RED%DO NOT RELEASE yet%RESET%
echo.
pause

echo.
echo %CYAN%=== STEP 3: CONNECT USB ===%RESET%
echo   • While STILL holding both buttons, connect USB cable
echo   • Keep holding for 10 MORE seconds
echo   • Then release buttons
echo.
pause

echo.
echo %CYAN%=== STEP 4: VERIFY EDL MODE ===%RESET%
echo   • Phone screen should stay BLACK (this is normal)
echo   • Open Device Manager: Win+X → Device Manager
echo   • Look under "Ports (COM ^& LPT)" or "Other devices"
echo   • Should see: "Qualcomm HS-USB QDLoader 9008"
echo.
echo %YELLOW%If NOT detected:%RESET%
echo   • Install Qualcomm USB drivers: https://qfiltool.com/qualcomm-driver
echo   • Try the entry procedure again
echo   • Make sure phone was fully powered off
echo.
pause
goto MENU

:EDL_DETECT
echo.
echo %CYAN%=== EDL MODE DETECTION ===%RESET%
echo.
echo %YELLOW%Checking for Qualcomm 9008 device...%RESET%
wmic path Win32_PnPEntity get Caption | findstr /i "9008" >nul
if %ERRORLEVEL% EQU 0 (
    echo.
    echo %GREEN%[+] EDL MODE DETECTED!%RESET%
    echo %YELLOW%Device found in 9008 mode%RESET%
    wmic path Win32_PnPEntity get Caption | findstr /i "9008"
    echo.
    echo %GREEN%[+] Ready for QFIL flashing%RESET%
) else (
    echo.
    echo %RED%[!] EDL mode NOT detected%RESET%
    echo.
    echo %YELLOW%Please:%RESET%
    echo   1. Follow EDL mode entry guide (Option 4)
    echo   2. Check Device Manager manually for "QDLoader 9008"
    echo   3. Install Qualcomm drivers if needed
)
echo.
pause
goto MENU

:QFIL_GUIDE
echo.
echo %CYAN%======================================================================
echo                         QFIL FLASHING GUIDE
echo                    Emergency Download Mode Flash
echo ======================================================================%RESET%
echo.
echo %YELLOW%Prerequisites:%RESET%
echo.
echo   1. Device in EDL mode (9008) - Run "Option 5" to verify
echo   2. QFIL tool downloaded and extracted
echo   3. Pixel 7 firmware files ready
echo.
echo %CYAN%=== DOWNLOAD REQUIRED FILES ===%RESET%
echo.
echo %YELLOW%QFIL Tool:%RESET%
echo   https://qfiltool.com/qfil-tool
echo   Extract to: C:\QFIL\
echo.
echo %YELLOW%Qualcomm USB Drivers:%RESET%
echo   https://qfiltool.com/qualcomm-driver
echo   Install before using QFIL
echo.
echo %YELLOW%Pixel 7 EDL Firmware:%RESET%
echo   XDA Thread: https://xdaforums.com/t/panther-pixel-7-edl-unbrick.4520000/
echo   Search: "Pixel 7 panther EDL unbrick package"
echo.
echo   Required files:
echo     - prog_firehose_ddr.elf (Firehose programmer)
echo     - rawprogram_unsparse.xml (Flash layout)
echo     - patch0.xml (Partition config)
echo     - *.img files (All partition images)
echo.
pause

echo.
echo %CYAN%=== QFIL FLASHING PROCEDURE ===%RESET%
echo.
echo %YELLOW%1. Launch QFIL:%RESET%
echo   • Run QFIL.exe as Administrator
echo   • Phone must be in 9008 mode
echo.
echo %YELLOW%2. Select Port:%RESET%
echo   • Click "Select Port" dropdown
echo   • Choose the Qualcomm 9008 COM port
echo.
echo %YELLOW%3. Configure Programmer:%RESET%
echo   • Select "Flat Build" tab
echo   • Click "Select Programmer"
echo   • Browse to: prog_firehose_ddr.elf
echo.
echo %YELLOW%4. Load XML Files:%RESET%
echo   • Click "Load XML" button
echo   • Select rawprogram_unsparse.xml
echo   • Select patch0.xml
echo   • Ensure all *.img files are in same folder
echo.
echo %YELLOW%5. Start Flash:%RESET%
echo   • Click "Download" button
echo   • Progress will show in log window
echo   • Wait 5-10 minutes (DO NOT UNPLUG!)
echo.
echo %YELLOW%6. Success:%RESET%
echo   • Log will show "Download Succeed"
echo   • Disconnect USB
echo   • Hold Power button to boot
echo   • Phone boots to Android setup screen
echo.
echo %GREEN%=== UNBRICK COMPLETE ===%RESET%
echo.
pause
goto MENU

:END
echo.
echo %CYAN%Exiting Pixel 7 EDL Unbrick Tool%RESET%
echo.
exit /b 0
