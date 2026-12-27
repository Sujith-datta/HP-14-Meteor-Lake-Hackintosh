# Booting macOS Tahoe 26.7.5 on the HP 14

**Owner's result** · Tahoe reached the desktop on a Core Ultra 7 155H with Intel Arc integrated graphics. Basic display output worked. Graphics acceleration did not. The owner recalls version 26.7.5. The build number, BIOS settings, OpenCore version, patches and installer method are unconfirmed.

This guide describes how to repeat a USB boot and, optionally, prepare recovery media. It does not reconstruct the owner's exact installation history. This HP is outside [Apple's supported Tahoe hardware](https://support.apple.com/en-us/122867). Check the applicable software licences before proceeding.

## A. Boot an existing installation

If Tahoe is already installed, use this section. There is no need to erase a disk, reinstall macOS or change the Windows bootloader.

1. **Keep a fallback.** Back up important files and keep the original working pendrive unchanged. If Windows uses drive encryption, ensure you have access to your [BitLocker recovery key](https://support.microsoft.com/en-us/windows/security/encryption/back-up-your-bitlocker-recovery-key). Keep the key private.
2. **Use your private configuration.** Use the original known-working USB for the baseline boot. For later experiments, duplicate the working setup onto a separate test USB. The copy prepared for GitHub has cleared identifiers and may omit other files.
3. **Select the USB once.** Shut down, connect the USB and turn the laptop on. On many HP notebooks, tap **F9** at startup or use **Esc → Boot Device Options**. Follow the prompts for your exact model. Select the UEFI entry for the pendrive. Keep the existing firmware settings that produced the successful boot.
4. **Choose the installed system.** In the OpenCore picker, select the macOS volume you previously used. Its name may be Macintosh HD or a custom name. Avoid Recovery, Install macOS and Reset NVRAM when repeating a normal boot.
5. **Record the result.** At the desktop, open Terminal and run the following read-only checks.

```sh
sw_vers -productVersion
sw_vers -buildVersion
system_profiler SPDisplaysDataType
```

The first two lines report the exact version and build. If you no longer have access to Tahoe, keep 26.7.5 labelled as owner-reported and leave the build number unknown. Record the GPU label, resolution and reported Metal support separately. Share only the relevant lines. Leave out serial numbers, device IDs and account names.

6. **Return to Windows.** Shut down normally, unplug the test USB and select Windows Boot Manager from the one-time menu if necessary. Preserve the original Windows EFI and recovery partitions.

## B. Prepare a separate test USB

Use this section only for making an independent test copy. A shared EFI alone cannot install Tahoe.

1. Use a separate, empty USB with an existing writable FAT32 partition accessible to UEFI. Verify its capacity and drive letter. If it contains anything important or Windows asks to initialize it, stop. These steps require no disk erasure.
2. For your own machine, copy the **private, tested** EFI from your original USB to the root of the spare USB. Check that the paths end in `EFI/BOOT/BOOTx64.efi`, `EFI/OC/OpenCore.efi` and `EFI/OC/config.plist`. Avoid nesting an extra EFI directory.
3. If starting from a shared reference, compare hardware, ACPI, USB mapping, drivers and kernel extensions with your own machine. Create your own valid private identifiers for your chosen platform in a separate copy. Never publish them. No universal SMBIOS, BIOS toggle or CPU patch has been established for this project.
4. Use the [OpenCore release](https://github.com/acidanthera/OpenCorePkg/releases) matching your actual bootloader. From a Windows terminal in its Utilities/ocvalidate directory, run the Windows validator against the **private test copy**. Replace E with the verified drive letter.

```powershell
.\ocvalidate.exe "E:\EFI\OC\config.plist"
```

Resolve configuration errors before booting. Successful validation cannot establish hardware compatibility. Test the spare USB using section A before changing anything else.

## C. Optional recovery installation

Only use this path when you actually need installation media. Recovery downloads are separate from the EFI. Keep them out of Git. A working network connection in Recovery is needed for an online installation. Wi-Fi and Ethernet have not been verified on this laptop.

1. On Windows, extract the matching OpenCore release. Open PowerShell in `Utilities/macrecovery` and check the **Tahoe** entry in the project's [recovery command list](https://github.com/acidanthera/OpenCorePkg/blob/master/Utilities/macrecovery/recovery_urls.txt). The documented invocation at time of writing is below.

```powershell
py -3 macrecovery.py -b Mac-CFF7D910A743CAAF -m 00000000000000000 -os latest download
```

2. The command requests the latest recovery Apple offers for that board ID. It does not pin a particular Tahoe build. Verify that the installer offers macOS Tahoe before continuing. Stop if the offered OS differs. This download identifier is unrelated to your own serial and UUID.
3. Put the matching recovery image and chunklist together in `com.apple.recovery.boot` at the root of the **spare** USB. This folder and `EFI` must be siblings. Keep their original filenames. See [Dortania's Windows USB instructions](https://dortania.github.io/OpenCore-Install-Guide/installer-guide/windows-install.html).
4. Boot the spare USB as in section A. Select Recovery or the installer entry. If auxiliary entries are hidden, press Space in the picker. Confirm the displayed OS version and network access.
5. Use only an independently backed-up, dedicated target already prepared with a GUID partition map and APFS volume. In Disk Utility use **View → Show All Devices** to confirm its identity and capacity. Quit Disk Utility without erasing anything. If you cannot identify a separate target, stop. Do not select your Windows disk, the EFI partition or either USB.
6. Choose the install or reinstall option for Tahoe, read the licence and select the dedicated target. After each restart, boot through the spare USB again. When present, choose the temporary **macOS Installer** entry on the target disk while the installation continues. Then select the installed system and finish Setup Assistant. See the [OpenCore installation sequence](https://dortania.github.io/OpenCore-Install-Guide/installation/installation-process.html).
7. Repeat the checks in section A and use the [test sheet](TESTING.md). Leave any untested hardware marked unknown. Keep booting via USB until recovery and normal startup are both confirmed.

## If a boot fails

| Symptom | First check |
| --- | --- |
| USB missing in startup menu | Verify the correct USB, FAT32 partition and BOOTx64.efi path. Compare with the original USB. |
| OpenCore appears but no macOS volume | Check whether the drive is detected and whether auxiliary entries are hidden. Avoid formatting the disk. |
| Stops before login | Return to the original USB. Record the last visible error with personal details removed. |
| Desktop works but animations stutter | This matches the reported acceleration limitation. Record Metal status. A GPU name change alone would not confirm a fix. |
| Windows asks for a recovery key | Use your own saved recovery key privately. Avoid further firmware changes. |

HP's [boot options guidance](https://support.hp.com/us-en/document/ish_6930187-6931079-16) covers the startup menu. No firmware security change is part of this procedure.
