# HP 14 · macOS Tahoe 26.7.5 on Intel Meteor Lake

**Intel Core Ultra 7 155H**  ·  **Intel Arc integrated graphics**  ·  **Experimental**

The owner reached the macOS Tahoe 26.7.5 desktop on an HP 14 laptop. The internal graphics provide display output, but **hardware graphics acceleration is unavailable on this setup**. The main research question is which parts of the laptop work reliably after boot.

> [!WARNING]
> This is a record of one machine. No configuration here is ready to boot as downloaded. Never replace a working EFI with this project. Keep a tested recovery USB and your original files.

[Included EFI](EFI/) · [Enabled component inventory](COMPONENTS.md) · [Boot procedure](docs/INSTALL.md)

[Boot Tahoe from USB](docs/INSTALL.md) · [Prepare a copy](docs/REVIEW.md) · [Test the laptop](docs/TESTING.md) · [Contribute](CONTRIBUTING.md) · [Project sources](docs/SOURCES.md)

## Hardware and results

| Item | Observation |
| --- | --- |
| Laptop | HP 14, reported model family 14-ep1xx. Exact product number pending |
| Processor | Intel Core Ultra 7 155H · Meteor Lake |
| Graphics | Integrated Intel Arc |
| macOS | Tahoe 26.7.5 reported by owner · build number unverified |
| OpenCore | Driver comments identify OpenCore 1.0.8 RELEASE (binary version unverified) |
| Display | Basic output confirmed by owner |
| Graphics acceleration | **Not working** |
| Internal keyboard | Working (owner-reported) |
| Keyboard backlight | Working (owner-reported) |
| Touchpad | Working (owner-reported) |
| Display brightness controls | Working (owner reports remaining features work) |
| Wi-Fi | Working (owner-reported) |
| Audio | Working (owner-reported) |
| Bluetooth | Not working |
| Microphone | Working (owner reports remaining features work) |
| All USB ports | Working (owner-reported) |
| Battery reporting | Working (owner-reported) |
| Sleep and wake | Working reliably (owner-reported) |
| Power management | Working (owner reports remaining features work, detailed tests not recorded) |
| External display | Not tested |
| Camera | Not tested |

These results describe the owner's original USB. The owner reports that the remaining features work, with the exceptions of Bluetooth and graphics acceleration; external displays and the camera have not been tested. A desktop screenshot alone cannot demonstrate graphics acceleration. No other HP model or macOS version has been verified.

## EFI and installation

This private repository contains the sanitized copy of the owner's USB EFI. Follow the [step-by-step boot and recovery guide](docs/INSTALL.md) and compare the [component inventory](COMPONENTS.md) with your hardware.

- **UEFIGraphicsFB.kext** is enabled. Basic display output was reported, with no GPU acceleration.
- **XeGfx.kext**, **AppleALC.kext**, **BrightnessKeys.kext** and **SMCBatteryManager.kext** are present but disabled in this configuration. Their presence does not establish device support.
- The configured SMBIOS model is MacBookPro16,2. The system serial, MLB, UUID and ROM are empty. Supply appropriate identifiers for your own machine only in a private test copy.
- The original USB and exact Tahoe build were not independently boot-tested. The configuration was checked for enabled component paths and common privacy fields.

The EFI and its binaries remain private pending a review of redistribution permissions and machine-specific embedded data. The [source notes](docs/SOURCES.md) describe this review.

## Next tests

1. Record the exact model, macOS build and OpenCore version.
2. Compare Graphics/Displays information with what is visible on the internal display. Record Metal support separately from resolution.
3. Test the camera and external displays, investigate Bluetooth, and collect detailed evidence for the reported working features using the [test sheet](docs/TESTING.md).

See the [source notes](docs/SOURCES.md) for OpenCore references and third-party credit requirements.
