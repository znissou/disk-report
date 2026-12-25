# Security

Disk Report can delete files, start uninstallers and run cleaning commands, so mistakes here matter. This page
says what the app is allowed to do, how to check a download, and how to report a problem.

## What the app does and doesn't do

- **Disk Report's own code doesn't use the network.** No account, no telemetry, no update check: it sends
  nothing about your drive anywhere. On a PC without Microsoft Edge WebView2, the app offers to open Microsoft's
  download for it in your browser, and does so only if you click Yes.
- **The window is drawn by a part of Windows that does.** The app shows its page, which is on your PC, in
  Microsoft Edge WebView2. That component contacts Microsoft on its own when it starts, as Edge does. Measured
  on version 2.0.4: connections to Microsoft's servers from `msedgewebview2.exe`, and none from Disk Report's
  own process. Microsoft describes what it collects in
  [Data and privacy in WebView2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/data-privacy):
  diagnostic data, which you can limit in Windows under **Settings → Privacy & security → Diagnostics &
  feedback**, and its SmartScreen check. The command line (`py disk_report.py`) doesn't use WebView2 and has no
  network code: its report is one HTML file that loads nothing from the internet.
- **A scan only reads.** It reads file names, sizes and dates, Windows' list of installed apps, Android emulator
  settings files, and samples of the files it compares when looking for duplicates.
- **Nothing is deleted on its own.** Every delete, uninstall or command is for one item and starts only after
  you click it and confirm.
- **Deleting is checked twice.** Before any delete, [`actions.py`](actions.py) checks the path again against the
  scan and the rules: never Windows, Program Files, ProgramData, AppData or your user folders themselves, never
  another account's files, never anything labelled Keep, never the folder of an app that's still installed. A folder
  that holds one of these (your Documents moved to `D:\Data`, a synced folder) is refused as well.
- **The Recycle Bin is only offered where there is one.** Asked to recycle something on a drive whose Recycle Bin is
  missing or turned off, Windows deletes it for good without a word. Disk Report checks first, and looks afterwards
  whether what it moved is really there.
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
Get-FileHash .\DiskReport-Setup-<version>.exe
```

Releases built by this repository's [Build workflow](.github/workflows/build.yml) also carry a signed statement
that GitHub built the file from this source (an artifact attestation). With the
[GitHub CLI](https://cli.github.com/):

```
gh attestation verify .\DiskReport-Setup-<version>.exe -R znissou/disk-report
```

Versions up to 2.0.3 were built on the author's PC and have checksums only.

The app isn't code-signed yet, so Windows SmartScreen warns the first time it runs
("Windows protected your PC" → **More info → Run anyway**).

### What antivirus programs say

The files of version 2.0.4 were given to [VirusTotal](https://www.virustotal.com/), a site that checks a file
with about 70 antivirus programs. The results on 5 December 2026:

| File | Flagged by | Result |
| --- | --- | --- |
| `DiskReport-2.0.4-portable.zip` | 0 of 65 | [on VirusTotal](https://www.virustotal.com/gui/file/01fc80632ebf5d74cda75540dd9255cf83933c6bf27710f245ebeb5791a2552b) |
| `Disk Report.exe`, the app inside the zip | 3 of 68 | [on VirusTotal](https://www.virustotal.com/gui/file/bd3145c483a82c2e6a5bf73db6ca3efc789b7105974743095bcac8ef2a96e10f) |
| `DiskReport-Setup-2.0.4.exe` | 4 of 69 | [on VirusTotal](https://www.virustotal.com/gui/file/b5ce68e35bbc536163d6527d690c60df856e82d181dbbc55d89bd829e6fbfaf6) |

The ones that flag it are Arctic Wolf, SecureAge and Skyhigh, plus Trapmine for the installer. None of them
names a known virus: their answers are general ones ("Unsafe", "Malicious", "BehavesLike…"), from programs that
guess from the way a file is built. That happens to apps that are new, not code-signed and packaged with
PyInstaller, and this one is all three. Microsoft Defender, Kaspersky, Bitdefender, ESET, Sophos, Symantec,
Malwarebytes and the others find nothing.

Those pages show the latest check, so the numbers can change. If your antivirus flags Disk Report, please open
an issue with its name and what it says.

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
