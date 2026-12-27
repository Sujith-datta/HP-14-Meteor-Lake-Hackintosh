# Test sheet for the HP 14

Test the original setup before changing anything. Make one change at a time and keep a record of the last version that booted. Leave an item untested if you cannot verify it.

## Record the baseline

On Windows, open System Information with `msinfo32`. Copy only the system model and BIOS version. On macOS, run these read-only commands in Terminal.

```sh
sw_vers
system_profiler SPDisplaysDataType
```

Copy the macOS version and build, GPU name, reported memory, Metal support, panel resolution and refresh rate. Check the OpenCore version against the exact release used to build the USB. Leave unavailable values unknown. Do not paste full system reports, serials or device IDs.

## Repeatable checks

| Feature | Test | Record |
| --- | --- | --- |
| Boot | Start from the original USB twice | Picker, login and desktop reached on each attempt |
| Display | Move windows, resize one and inspect Graphics/Displays | Resolution, artifacts, Metal status and responsiveness |
| Input | Type, scroll, click, change brightness | Which controls respond |
| Audio | Play a local sound and record a short mic sample | Speaker, headphone and mic results separately |
| Wireless | Join a network and pair a Bluetooth accessory | Whether each connects and stays connected |
| USB | Try a spare data device on each port | Port location and whether the device appears |
| Battery | Compare status with charger attached and removed | Charge percentage, AC status and refresh |
| Sleep | Save work, sleep once and wake | Display, input, network and audio after wake |
| External screen | Connect a known working display | Connector, resolution and hot-plug behavior |

## Result to copy into a report

- Laptop model, BIOS version, macOS build and OpenCore release
- One feature tested and the steps taken
- Expected behavior and observed result
- Number of successful attempts out of total attempts
- Any differences from the last working configuration

For graphics claims, include the exact Metal status and relevant driver evidence. A working panel, a different GPU name or a higher reported memory value alone is inconclusive.
