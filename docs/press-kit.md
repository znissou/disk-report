# Press kit

For anyone writing about Disk Report, reviewing it, or deciding whether to try it: the facts, the numbers,
texts you can reuse and pictures you can use. Everything on this page may be copied.

## In one sentence

Disk Report is a free, open-source Windows app that scans a drive and tells you, item by item, what each
folder is, whether it's safe to delete, and how to clean it, with a button to do it.

## In a paragraph

Most disk tools show which folders are big and leave the rest to you. Disk Report explains them. One scan
sorts every byte into your files, apps and their data, caches, developer tools and Windows, and gives each
item a plain description, one of six safety labels (from "Safe to clean" to "Keep") and the exact setting,
menu or command that cleans it. You can then act from the same window, one item at a time: delete to the
Recycle Bin or for good, uninstall an app, run a cleaning command. Nothing happens unless you click and
confirm, Disk Report sends nothing anywhere, and it needs no administrator rights.

## Facts

| What | Detail |
| --- | --- |
| Name | Disk Report (the repository and the command line are `disk-report`) |
| Runs on | Windows 10 and 11, 64-bit |
| Price and licence | Free, [MIT](../LICENSE), open source |
| Latest version | 2.1.0, 25 December 2026 ([what changed](../CHANGELOG.md)) |
| Download | [Releases](https://github.com/znissou/disk-report/releases/latest): an installer (13 MB, for your account only, no administrator rights) or a portable zip (13 MB) |
| Also | A command line that writes the same report as one offline HTML file, with nothing but Python installed |
| Network | Disk Report's own code makes no connection: no account, no telemetry, no ads, no update check. The app's window is drawn by Microsoft Edge WebView2, a part of Windows that contacts Microsoft on its own when it starts ([details](../SECURITY.md)) |
| Administrator rights | Not needed. Optional, to also measure System Restore points and a few protected folders |
| Interface language | English |
| Written in | Python; the scan uses only the standard library |
| What it knows | 369 rules for known folders and 26 cleaning commands, in one readable file, [`catalog.py`](../catalog.py) |
| Tested | 146 automated tests, run on every change |
| Built | By GitHub Actions from the tagged source, with checksums and a signed statement of where each file was built ([how to check](../SECURITY.md)) |
| Author | Anis Zouaghi |

## Measured on a real drive

One scan with version 2.0.3, timed: the `C:` drive of the author's own PC (Windows 11, SSD), from the command
line, without administrator rights.

- 3.7 million files in 618,000 folders, 448 GB in use, read in **130 seconds**
- Every byte accounted for: the items add up to the used space Windows reports, exactly
- 480 items out of 480 explained, and **99.2%** of the space given a label other than Unknown
- 95 GB (21%) labelled Safe to clean
- 12.7 GB of Windows files that appear in two folders counted once; 4.3 GB of online-only cloud files left out

It is one PC, and the one the catalog was written on, so a best case. Numbers from other PCs are welcome in
an [issue](https://github.com/znissou/disk-report/issues).

## What it puts in one tool

- An explanation, a safety label and a way to clean for **every** item, not for a few categories
- Apps shown **with their data**: program files plus the settings, caches and downloads kept elsewhere
- Leftovers of apps you uninstalled, and program folders no installed app points to
- Project folders that can be rebuilt (`node_modules`, `.venv`, `build`, `target`…), recognised by the
  project files next to them and not by name alone
- Duplicate files and duplicate folders, with synced copies marked
- Totals that add up to what Windows reports: hard links counted once, cloud-only files left out, and a line
  for the space a scan can't see
- A report that is one HTML file and works offline

## What it doesn't do, said plainly

- **It isn't the fastest.** It walks the folders, which needs no administrator rights but takes a few
  minutes. Tools that read the drive's file table as administrator finish in seconds.
- **No map of the drive.** It lists and explains; it doesn't draw a treemap.
- **It isn't code-signed yet**, so Windows SmartScreen warns the first time it runs.
- **Explaining folders isn't unique to it any more.** Several small tools started doing it in 2026.
- **Windows only**, and the interface is in English only.
- **The app lists the drives built into the PC.** USB and network drives need the command line.
- Matching leftovers to apps is done by folder name, so the report says "probably" and asks you to check.

## What it never does

- Nothing on its own: every delete, uninstall or command is for one item and starts after you confirm.
- It never deletes Windows, Program Files, ProgramData, AppData or your user folders themselves, another
  account's files, anything labelled Keep, or the folder of an app that's still installed.
- Its own code never sends anything anywhere. (The part of Windows that draws its window does contact
  Microsoft: see [SECURITY.md](../SECURITY.md).)

## Pictures

Free to use in an article. They show made-up data, not a real PC.

| Picture | Shows |
| --- | --- |
| [`hero.jpg`](hero.jpg) | The banner |
| [`app-window.png`](app-window.png) | The app on its latest scan |
| [`item-details.png`](item-details.png) | One item opened: what it is, what to do, what's inside |
| [`apps.png`](apps.png) | Apps grouped with their data |
| [`safe-to-clean.png`](safe-to-clean.png) | The list of what can go without losing anything |
| [`delete-dialog.png`](delete-dialog.png) | The confirmation before a delete |
| [`overview.png`](overview.png) | The report in light mode |

![The app on its latest scan](app-window.png)

## Try it in two minutes

1. Download `DiskReport-<version>-portable.zip` from
   [Releases](https://github.com/znissou/disk-report/releases/latest), unzip it, run `Disk Report.exe`.
2. Click **Scan C: now**. The scan only reads.
3. The report opens on the **Safe to clean** list. Open any item to see what it is.

To check that the file is the one published here, see [SECURITY.md](../SECURITY.md).

## Questions

Open an [issue](https://github.com/znissou/disk-report/issues): questions from writers and reviewers are
welcome there, and the answers stay public.
