# Prepare a shareable copy

Keep the bootable USB as your original. Use a separate folder on the PC and a separate spare USB for any future boot tests. No EFI partition needs to be formatted or mounted by these tools.

## 1. Prepare

On Windows, run **Prepare-EFI.cmd** and select the folder containing BOOT and OC. Windows may hide the .cmd extension. For a command line alternative, run from the extracted project folder with Python 3.9 or newer.

```powershell
py -3 tools/efi.py --prepare "E:\EFI"
```

Replace E with the pendrive letter. On macOS or Linux use `python3 tools/efi.py --prepare "/path/to/EFI"`. If you only see a recovery folder and no EFI, stop and check which partition you opened. Do not initialize or format a drive to make it visible.

A successful run creates two items, both ignored by Git.

- **review/EFI/** contains selected boot files, a redacted config, ACPI tables, kexts, drivers, tools and supported resources.
- **review/COMPONENTS.md** lists enabled entries and the versions available from kext metadata. Disabled files may still be in the copy.

The tool omits other bootloaders, logs, root-level backups and unrelated folders. It checks file paths and selected fields. It cannot prove binary integrity, licensing, anonymity, hardware compatibility or a successful boot. For a missing file, compare the named path with the USB and check the matching Enabled entry in your own config. Do not replace it with an arbitrary download.

## 2. Inspect before sharing

- [ ] Open **review/EFI/OC/config.plist** in a plist editor or text editor. Verify the values of SystemSerialNumber, SystemUUID, MLB and ROM are empty. Keep the original values private.
- [ ] Check PlatformInfo overrides, NVRAM, boot arguments, DeviceProperties, comments and custom entries for names, serials, paths, tokens, unique IDs or network details. Inspect any embedded data separately.
- [ ] Check kext settings, custom USB maps, compiled tables, binaries and filenames. A field-name filter can miss embedded information. Omit anything you cannot verify.
- [ ] Review the inventory and compare all required files with the source. Include source links, applicable notices and redistribution terms for each file you intend to publish. Leave the repository documentation-only if you cannot redistribute the files.
- [ ] Record the exact OpenCore release. Check a private working copy with the matching [ocvalidate](https://github.com/acidanthera/OpenCorePkg/tree/master/Utilities/ocvalidate) before testing it. Blanked identifiers can trigger warnings on a shared copy. Never put private values back into the repository to silence them.

If the tool stops because of a password, Vault or a sensitive companion plist, leave the original security settings alone and keep the EFI local. To repeat an import, move the old review folder outside the repository first. Never use the USB as the output folder.

## 3. Accept and publish

Run **Accept-Reviewed-EFI.cmd** only after review. It checks the copy again and moves it into the root as **EFI/** alongside **COMPONENTS.md**. The command line equivalent is `py -3 tools/efi.py --accept`. It refuses to replace an existing EFI or inventory. Check the result with `py -3 tools/efi.py --check`.

1. In [GitHub Desktop](https://desktop.github.com/), choose **File → Add local repository** and select the extracted folder containing README.md and the hidden .git directory.
2. Review the complete change list. Update README.md and docs/SOURCES.md with verified details. Commit only reviewed files to main. If no EFI was accepted, you can still publish the documentation.
3. Choose **Publish repository**. Keep it private for the first review. Check the files and commit history before changing visibility. Deleting a file in a later commit does not remove it from earlier commits.

The [GitHub Desktop guide](https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-an-existing-project-to-github-using-github-desktop) covers publication. Do not upload the project ZIP, the hidden .git folder or an unreviewed USB archive through the web interface.

## Using a published reference

Compare hardware and firmware first. Build your own private configuration following the [OpenCore documentation](https://github.com/acidanthera/OpenCorePkg/tree/master/Docs). Supply your own identifiers only in a private copy outside this project. A shared configuration with cleared fields is for comparison. Keep the original working USB available to recover from a failed test.
