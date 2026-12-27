# References and credits

| Source | Use |
| --- | --- |
| [Acidanthera OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) | Bootloader, sample configuration and release tools |
| [OpenCore configuration reference](https://github.com/acidanthera/OpenCorePkg/blob/master/Docs/Configuration.pdf) | Configuration fields and version-specific behavior |
| [ocvalidate](https://github.com/acidanthera/OpenCorePkg/tree/master/Utilities/ocvalidate) | Configuration checks for a matching release |
| [Dortania OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/) | Background on EFI structure and platform settings |

These references do not establish support for Meteor Lake. The private repository includes the owner-supplied EFI. Kernel extensions and binaries retain their original content, including the notices present in the supplied bundles. Their distribution rights and provenance have not been independently verified. In particular, IOSkywalkFamily.kext and IO80211FamilyLegacy.kext may include Apple components. Do not make the repository public until redistribution rights for all files are established.

## Distribution record

Before adding an EFI, document each included project, exact version, upstream URL, licence, notices, modifications and any corresponding source obligations. Include disabled components and resources too. Identify custom ACPI tables and USB maps separately. The generated component inventory only covers enabled entries.

The repository does not grant an additional licence for third-party files. Keep proprietary installers, recovery images and Apple software out of this repository.

## Configuration-specific notes

The supplied config identifies OpenCore 1.0.8 RELEASE in driver comments. The full enabled-component list is in [COMPONENTS.md](../COMPONENTS.md). XeGfx, AppleALC, BrightnessKeys and SMCBatteryManager are present but disabled. The AMFIPass, AirPort RTW89, SimpleHDA and UEFIGraphicsFB binaries were supplied by the owner. The repository does not establish authorship or redistribution rights. ACPI tables and the USB map are hardware-specific.
