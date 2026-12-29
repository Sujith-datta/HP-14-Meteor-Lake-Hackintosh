# References, redistribution review and public-release status

Reviewed 2026-12-29. This review covers the supplied EFI, including disabled kexts, and the three commits present before the latest hardware-results update. The findings concern this private repository. They do not certify that the EFI boots on other hardware or establish a legal determination.

## Result

The full EFI should remain private for now. The principal issue is the two Apple-supplied kernel extensions and the absence of verified redistribution rights for every exact binary. Open-source projects can also require attribution, licence text and corresponding source. A driver's presence on another GitHub repository does not establish permission to redistribute a particular binary.

| Item | Finding | Public distribution decision |
| --- | --- | --- |
| OpenCore (driver comments: 1.0.8), BOOTx64, OpenRuntime, OpenHfsPlus | [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) is BSD-3-Clause at project level. Exact supplied executable provenance and bundled notices not independently matched. | Prefer official release and include applicable notices if redistributing. |
| Lilu 1.7.2, VirtualSMC / SMCBatteryManager 1.3.8, RestrictEvents 1.1.6, AppleALC 1.9.8, BrightnessKeys 1.0.3 | [Lilu](https://github.com/acidanthera/Lilu), [VirtualSMC](https://github.com/acidanthera/VirtualSMC), [RestrictEvents](https://github.com/acidanthera/RestrictEvents), [AppleALC](https://github.com/acidanthera/AppleALC) and [BrightnessKeys](https://github.com/acidanthera/BrightnessKeys) identify BSD-3-Clause at project level. The bundled copies lack standalone licence files for these projects. | Include matching licence/attribution and establish the exact origin, or link to upstream releases. |
| NVMeFix 1.1.3 | [Upstream licence file](https://github.com/acidanthera/NVMeFix/blob/master/LICENSE.txt) contains BSD-style and GPL-2.0 terms. | Check applicable terms for this build and source obligations. |
| VoodooPS2Controller 2.3.7 and PS2 keyboard plugin | [Upstream licence](https://github.com/acidanthera/VoodooPS2/blob/master/LICENSE.md) is Apple Public Source License; source files may have additional notices. | Verify matching source and applicable notices before rehosting. |
| VoodooI2C 2.9.1, VoodooGPIO, VoodooInput, VoodooI2CServices, VoodooI2CHID | [VoodooI2C](https://github.com/VoodooI2C/VoodooI2C) identifies GPL-3.0 at project level. Plugin-specific obligations and redistribution for the exact [VoodooI2CHID](https://github.com/VoodooI2C/VoodooI2CHID) build require review. | Use matching upstream releases or meet all licence and corresponding-source requirements. |
| AirPort_RTW89 0.8.5 and AirPortRTW89Front | Bundled credits trace it to [FranciumOS AirPort_RTW89](https://github.com/FranciumOS-org/AirPort_RTW89) and [RTLAirLink](https://github.com/xnpty/RTLAirLink). Included notices identify GPL-2.0, Lilu BSD terms and Realtek firmware terms. Exact source/build match unverified. | Preserve notices, identify the corresponding source for this build, and check firmware terms; otherwise link upstream. |
| IOSkywalkFamily 1.0 and IO80211FamilyLegacy 12.0 | Bundle metadata identifies Apple Inc. copyright and Apple bundle identifiers. No explicit redistribution permission for these executable copies was found. Apple's [macOS Tahoe licence](https://www.apple.com/legal/sla/docs/macOSTahoe.pdf) reserves rights and restricts copying/redistribution except as licensed. | Exclude these binaries from a public release unless explicit permission is established. |
| AMFIPass 1.4.1, UEFIGraphicsFB 1.0.0 | Bundle metadata credits Dhinak G and Goldfish64 respectively. Matching source/licence for the exact files could not be verified. | Exclude the executables pending provenance and redistribution terms. |
| SimpleHDA 1.0.3 | [Upstream project](https://github.com/laobamac/SimpleHDA) includes third-party licence materials and audio-driver compatibility work. Exact supplied binary and third-party rights not independently verified. | Link the official project and verify the matching build and its notices before rehosting. |
| XeGfx 0.0.48 (disabled) | [Upstream XeGfx / WTLIntelGfx](https://github.com/watchthelight-labs/XeGfx) currently describes mixed licences. The supplied bundle includes Intel firmware and a firmware licence but the exact historical release terms are unverified. | Exclude the binary and firmware pending release-specific review. |
| ACPI tables, USBMap 1.0 | Hardware-specific content. DSDT and APIC contain HP OEM table identifiers; no exact ownership/licence for the modified firmware tables was established. | Retain privately. Share a non-identifying hardware/patch description; verify source and rights before distributing the tables. |

## Privacy review

- Verified the supplied file manifest for all 95 files (75 under EFI); no local hash mismatches. The EFI configuration hash corresponds to the copy fetched from GitHub. The visible main-branch history before the hardware-results update consisted of the initial README, the sanitized EFI upload, and a README update.
- The original system serial, MLB, system UUID and ROM were absent from the inspected copy, including checks for common text, binary, hexadecimal, UUID, and UTF-16 encodings. The config contains empty SMBIOS identity fields and no populated OpenCore password hash or salt.
- No recognizable MAC, UUID, email or product-key text patterns were found in the raw ACPI tables or USB map; the scan found no common explicit token/private-key patterns in the tracked files. The USB map did not contain named sensitive keys in its plist.
- These are pattern-based checks on the supplied file bytes; they cannot rule out every possible embedded identifier or prove the provenance of compiled firmware or driver code.
- The latest completed repository-check workflow observed before the README update passed. These checks do not validate licensing or boot the EFI.

## Clean release approach

A public documentation release can describe the hardware, reported results, component inventory, and known limitations without redistributing bundled software. Keep this repository private. Use a fresh repository or clean history that never contained the binaries for that public release. A normal deletion commit leaves previous file versions in Git history; see [GitHub's history removal guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).

## Further reading

- [OpenCore documentation](https://github.com/acidanthera/OpenCorePkg/tree/master/Docs) and [ocvalidate](https://github.com/acidanthera/OpenCorePkg/tree/master/Utilities/ocvalidate)
- [Dortania OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/)
- [Enabled component inventory](../COMPONENTS.md) and [hardware testing](TESTING.md)

The licence for each independent upstream project governs its own files. This documentation does not grant redistribution rights for third-party material.
