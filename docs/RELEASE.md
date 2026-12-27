# Private repository and release review

## Upload from Windows

1. Follow [START-HERE.txt](../START-HERE.txt) and the [privacy checklist](REVIEW.md). Use the ZIP option if you want a local file only.
2. For GitHub, the launcher asks GitHub CLI for the active account. Verify the displayed owner before confirming UPLOAD. The destination is a **new private** repository named HP-14-Meteor-Lake-Hackintosh.
3. The launcher creates a fresh Git history in the upload folder. It includes the audited EFI, COMPONENTS.md and the project files named in tools/publish.py. It excludes the original USB, recovery images and unrelated Git history. GitHub CLI creates the repository and pushes main. The launcher checks the remote commit ID and repository visibility.
4. Open the verified link. Check the README, component list and EFI tree. The upload folder is now the local checkout. Use that folder for future changes.

## If the upload stopped

Check GitHub first. If creation failed, keep the upload folder and add it as a local repository in GitHub Desktop. Publish privately only if the destination is available. If the repository exists but the push failed, open the upload folder in GitHub Desktop, confirm the origin URL belongs to the intended private repository, and push main only if the remote is empty. Never force a push to resolve a collision. If files are already visible on GitHub, check the latest commit and visibility before trying anything else.

## Before making anything public

- Review every tracked file and commit for identifying details. Automated checks cover only selected fields. Inspect screenshots for serial numbers, Wi-Fi names, Apple accounts, device IDs and personal paths.
- List included binaries, upstream versions, licences, required notices and source obligations in [SOURCES.md](SOURCES.md). Remove anything you lack permission to redistribute before making a public copy.
- Add exact OS and OpenCore versions only if verified. A cropped About This Mac screenshot is optional. Keep graphics acceleration marked unavailable until tested.
- Run the offline tests, verify enabled paths and check the matching private configuration with ocvalidate. Test a spare USB without changing the original.
- If a secret made it into a commit, keep the repo private and address the exposure before sharing. Removing it from the latest file leaves the old commit intact.

The launcher never changes an existing repository to public or creates a public release.

[GitHub CLI repository creation](https://cli.github.com/manual/gh_repo_create) · [Browser sign-in](https://cli.github.com/manual/gh_auth_login)
