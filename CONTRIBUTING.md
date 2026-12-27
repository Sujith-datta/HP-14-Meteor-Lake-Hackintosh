# Contributing

Reports from matching hardware are especially useful. Follow the [test sheet](docs/TESTING.md) and open a hardware report. Separate observations from proposed fixes. For proposed graphics changes, include before and after evidence for the same macOS build.

Keep each pull request focused on one change. Explain how to reproduce and undo it. Leave out raw USB dumps, personal identifiers, account details, logs and unverified binaries.

Run these offline checks from the project root with Python 3.9 or newer. On Windows replace python3 with py -3.

```sh
python3 -m unittest discover -s tests -v
python3 tools/efi.py --check
```

The tests use temporary dummy files. The second command reports when no EFI is present. GitHub checks run after upload, so inspect everything locally before committing.
