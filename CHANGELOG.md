# Changelog

What changed in each version of Disk Report. The downloads and the full notes of each version are on the
[Releases](https://github.com/znissou/disk-report/releases) page.

## 2.1.0 (25 December 2026)

A full review of the app: every file read, every button used, and what was found fixed. After updating, click
**Scan again**: labels and duplicates come from the scan, so an older one still shows the old ones.

### Deleting is safer

- **Drives without a Recycle Bin.** Where the Recycle Bin is missing or turned off, Windows deletes for good what it's
  asked to recycle, and says nothing. Disk Report said "Moved to the Recycle Bin". Now it says before you confirm that
  the drive has none, and offers only the permanent delete.
- **What was too big for the Recycle Bin** is shown as deleted, no longer as "in the Recycle Bin".
- **Folders that hold your Documents, Downloads or a synced folder** can't be deleted any more. The app protected those
  folders themselves, but not one they had been moved into, such as `D:\Data`.
- **The last copy of a duplicate.** When the other copies are already gone, the app says so before you delete it.
- **Duplicate folders** are now compared by the content of their files too, not only by names and sizes, and links to
  other folders aren't followed.
- **Files with several names** (hard links) aren't called duplicates: deleting one frees nothing.
- **Names that end with a dot or a space** are left alone by "Move to Recycle Bin": Windows drops that ending, and
  would have moved another file.
- **Deleting as administrator with another account's password** no longer takes apps installed only for you for
  uninstalled ones.
- Commands run as administrator start in Windows' own folder, and "Open in Explorer" can't start a program that has the
  same name as the folder.

### Labels

- `node_modules` counts as rebuildable only next to a `package.json`. An installed program's own `node_modules` could
  be labelled Safe to clean.
- The Recycle Bin, the caches of Android Studio and JetBrains IDEs, Maven's `.m2\repository` and `.cache` are
  **Optional**, with what you'd lose: emptying them isn't free.
- When Windows' list of Store apps can't be read, nothing is called a leftover because of it.
- On a drive other than the Windows one, `Users\<your name>` is yours, not "another account".

### The window

- **It opens on what you can clean**, with a Delete button on each row, and shows the free space first.
- **"Temporary files" can be emptied from the app.** Its button was missing.
- **The totals follow what you do.** After a delete, the groups, the bar and the duplicates are counted again.
- **What only an administrator can delete** stays marked on its row, with the button to finish, until it's done.
- **Closing during a scan asks first**, as the scan would be lost.
- **Small windows** show the report at once instead of a screen of header, and the window opens at the size and in the
  state you left it.
- **Themes:** Windows, Light or Dark, from a list. Texts have more contrast in both.
- Tabs work with the arrow keys, the search finds the files and folders listed inside items, and double-clicking Scan
  no longer shows an error.

### Scans

- **File names with half an emoji** no longer make the whole scan fail at the end.
- **A drive unplugged during a scan** stops it with a clear message. It could end in a report of an almost empty drive.
- **A full drive:** a scan that can't be saved is still shown, and saved once there's room. A damaged scan gives way to
  the one before it.
- **Cancel** answers at once, also while the list of Store apps is being read.
- A folder that can't be read to the end no longer stops the scan.

### Installing

- **Uninstalling asks before deleting your scans**, your settings and the log. A silent uninstall keeps them.
- Builds use exact versions of everything they need, and the job that installs them can't write to the repository.
- Tests also run on Python 3.15.

### Changed

- **The privacy notes are more exact.** They said that the app never connects to the internet. That is true of
  Disk Report's own code, but the app's window is drawn by Microsoft Edge WebView2, a part of Windows, which
  contacts Microsoft when it starts. The README, SECURITY.md and the press kit now say so. The app makes no
  connection of its own, as before.
- SECURITY.md links the VirusTotal results of version 2.0.4.

## 2.0.4 (4 December 2026)

### Fixed

- **Scanning a drive other than the Windows drive.** A scan of `D:` counted the Store apps of `C:` as if they
  were on `D:`: the report showed a `Program Files\WindowsApps` folder that isn't there, with their size. Store
  apps are now measured only when the drive being scanned is the one they're on.
- **`py disk_report.py`** answered "Python was not found" on PCs where Windows' `python3` shortcut to the
  Microsoft Store is turned on. The command in the README works again. `Disk Report.cmd` and the app were
  never affected.

### Added

- **A missing Microsoft Edge WebView2.** The app's window needs it. When it isn't installed, Disk Report now
  says so and offers to download Microsoft's installer.
- **Tests for the scan and the catalog**, next to those for deleting: sizes on disk, junctions, cloud-only
  files, hard links, project folders, a whole scan of a small made-up drive, and the shape of every rule.
- **Built on GitHub.** Every change is tested there on Python 3.9, 3.11 and 3.13. This is the first version
  whose installer and portable zip were built there from the source, with their SHA-256 checksums and a
  signed statement of where they were built. See [SECURITY.md](SECURITY.md).

## 2.0.3 (17 November 2026)

- **Restores are noticed.** When you restore something Disk Report moved to the Recycle Bin, its "In Recycle
  Bin" mark goes away and you can act on it again, without scanning again.
- **So is emptying the bin.** What Disk Report had moved there shows as deleted once you empty the Recycle Bin
  in Windows or delete the item from it.
- Disk Report looks again whenever you come back to its window, and every 20 seconds while it's visible.

## 2.0.2 (17 November 2026)

- **Installed apps are checked again before every delete**, so the folder of an app installed since the scan
  is never deleted by hand.
- **Old scans say so.** A report that is 3 days old or more tells you in its header and in the delete
  confirmation.
- **Program files of installed apps go by uninstalling.** Optional folders such as the CUDA Toolkit have no
  Delete button while their app is installed.
- **Things you set up yourself** (virtual machines, Android emulators) and apps' settings suggest the Recycle
  Bin first.
- **Docker's disk** is labelled Keep, like WSL's. Settings of older IDE versions are Optional instead of Safe
  to clean.
- What you delete, uninstall or empty while a scan runs shows in the new report.
- Uninstalling an app that was already removed says so instead of showing a Windows error.
- The administrator helper writes its results only where Disk Report expects them.

## 2.0.1 (16 November 2026)

- **Folders that hold other listed things.** The confirmation shows the full size of what goes and names the
  other items inside. Anything with a more careful label than the folder is left alone.
- **Other accounts and Windows' own files** are never deleted: another account's folder, the Public folders
  themselves, protected system files at the top of the drive.
- **Recycle Bin.** Everything you confirm goes there in one go, so Windows' Cancel button stops all of it.
- **Stop.** A permanent delete can be stopped midway.
- Closing the window during a delete waits until it's done and logged.
- The administrator helper first checks that its instructions weren't changed by another program.
- Uninstalling one of an app's several programs no longer marks the whole app as uninstalled, and a cancelled
  uninstaller is noticed after a minute.

## 2.0 (13 November 2026)

- **Disk Report is now a Windows app.** It opens on your latest scan and lets you act on what it finds, one
  item at a time: open in Explorer, delete (to the Recycle Bin or for good), uninstall, run a cleaning command,
  empty the Recycle Bin.
- Every action asks first. Disk Report never deletes Windows, program or user folders themselves, anything
  labelled Keep, or the folders of an app that's still installed.
- An installer for your account only (no administrator rights) and a portable zip.
- The command-line report still works as before and needs nothing but Python.
