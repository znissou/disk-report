# Security

Disk Report can delete files, start uninstallers and run cleaning commands, so mistakes here matter. This page
says what the app is allowed to do, how to check a download, and how to report a problem.

## What the app does and doesn't do

- **It doesn't use the network.** Neither the scan nor the app connects to the internet, and nothing about your
  drive leaves your PC. The one exception is on a PC without Microsoft Edge WebView2: the app then offers to open
  Microsoft's download for it in your browser, and does so only if you click Yes.
- **A scan only reads.** It reads file names, sizes and dates, Windows' list of installed apps, Android emulator
  settings files, and samples of large files when looking for duplicates.
- **Nothing is deleted on its own.** Every delete, uninstall or command is for one item and starts only after
  you click it and confirm.
- **Deleting is checked twice.** Before any delete, [`actions.py`](actions.py) checks the path again against the
  scan and the rules: never Windows, Program Files, ProgramData, AppData or your user folders themselves, never
  another account's files, never anything labelled Keep, never the folder of an app that's still installed.
- **Commands are a fixed list.** Only the exact commands in `COMMANDS`, at the end of [`catalog.py`](catalog.py),
  get a Run button. They run in a terminal window you can watch.
- **Administrator rights are asked for, never taken.** The app runs without them. When Windows refuses to delete
  some files, the app offers to finish as administrator: Windows shows its usual prompt, and the helper it starts
  first checks that its instructions weren't changed.
- **Everything you do is written down** in `%LOCALAPPDATA%\Disk Report\actions.jsonl`.

## Check your download

Download only from the [Releases](https://github.com/znissou/disk-report/releases) page of this repository.

Each release lists the SHA-256 checksum of its files. To compare, in PowerShell:

```
Get-FileHash .\DiskReport-Setup-2.0.3.exe
```

Releases built by this repository's [Build workflow](.github/workflows/build.yml) also carry a signed statement
that GitHub built the file from this source (an artifact attestation). With the
[GitHub CLI](https://cli.github.com/):

```
gh attestation verify .\DiskReport-Setup-<version>.exe -R znissou/disk-report
```

Versions up to 2.0.3 were built on the author's PC and have checksums only.

The app isn't code-signed yet, so Windows SmartScreen warns the first time it runs
("Windows protected your PC" → **More info → Run anyway**). Some antivirus programs also flag apps packaged
with PyInstaller, as this one is. If yours does, please open an issue with the antivirus name and what it says.

## Report a problem

If you found a way to make Disk Report delete, uninstall or run something the person didn't confirm, act outside
the rules above, or run someone else's code, please report it privately:
**[Report a vulnerability](https://github.com/znissou/disk-report/security/advisories/new)**
(Security tab of this repository). Say which version, what you did and what happened. Please don't open a public
issue for it.

Anything else (a wrong label, a folder the report misreads, a crash) is a normal
[issue](https://github.com/znissou/disk-report/issues). Reports and scans hold your folder and file names: don't
attach them, copy only the lines that matter.

Fixes go into the latest version.
