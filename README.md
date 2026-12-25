<p align="center">
  <img src="docs/hero.jpg" alt="disk-report: see what fills your drive and what's safe to clean" width="100%">
</p>

<p align="center">
  <b>Find out what's really filling your Windows drive, and what you can safely delete.</b><br>
  One scan, one readable report, and a button next to each thing to act on it.
  Nothing is deleted unless you click and confirm.
</p>

<p align="center">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-2a78d6">
  <img alt="Your data stays on your PC" src="https://img.shields.io/badge/data-stays%20on%20your%20PC-1baf7a">
  <img alt="Actions" src="https://img.shields.io/badge/actions-one%20at%20a%20time-eda100">
  <img alt="Nothing automatic" src="https://img.shields.io/badge/deletes-only%20when%20you%20confirm-e87ba4">
  <img alt="MIT License" src="https://img.shields.io/badge/license-MIT-898781">
  <a href="https://github.com/znissou/disk-report/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/znissou/disk-report/actions/workflows/tests.yml/badge.svg"></a>
</p>

---

Tools like WizTree and WinDirStat tell you *which* folders are big. They don't tell you what
`AppData\Local\NVIDIA\DXCache` is, whether `.gradle` can go, or why `C:\Users\you` takes 240 GB
when your documents are only 50 GB.

**disk-report** answers those questions. It scans the drive once and sorts every byte into six
groups (your files, apps and their data, caches, developer tools, Windows, other), then tells you
for each item:

- **what it is**, in plain words
- **whether it's safe to delete**: safe to clean, optional with a trade-off, your files, uninstall
  to remove, keep, or unknown
- **how to clean it**: the exact setting, menu or command, with a Copy button

…and gives you a button to do it right there: delete, uninstall, or run the cleaning command, one item
at a time.

![Disk Report showing the latest scan of the C: drive](docs/app-window.png)

<sub>Screenshots in this README use made-up data.</sub>

## Measured on a real drive

One scan with version 2.0.3, timed: the `C:` drive of the author's own PC (Windows 11, SSD), from the command
line, without administrator rights.

- **Read:** 3.7 million files in 618,000 folders, 448 GB in use, in **130 seconds**
- **Accounted for:** every byte. The items add up to the used space Windows reports, exactly
- **Explained:** 480 items out of 480, and **99.2%** of the space got a label other than Unknown
- **Safe to clean:** 95 GB (21%), listed biggest first
- **Counted once:** 12.7 GB of Windows files that appear in two folders; 4.3 GB of online-only cloud files
  left out

This is one PC, and the one the catalog was written on, so it's a best case. On your drive more will be
**Unknown**: [tell the catalog about it](CONTRIBUTING.md) and the next person gets the explanation.

## Install

Download **`DiskReport-Setup-<version>.exe`** from [Releases](https://github.com/znissou/disk-report/releases)
and run it. It installs for your account only (no administrator rights needed) and adds **Disk Report** to the
Start menu. Prefer nothing to install? Take **`DiskReport-<version>-portable.zip`**, unzip it anywhere and run
`Disk Report.exe`.

> The app isn't code-signed, so the first time Windows may say **"Windows protected your PC"**. Click
> **More info → Run anyway**. [SECURITY.md](SECURITY.md) says how to check that your download is the file
> published here, and links to what about 70 antivirus programs say about it on VirusTotal.

Open the app and click **Scan C: now**. The scan usually takes a few minutes. After that the app opens on your
latest report; click **Scan again** whenever you want a fresh one. Each PC keeps its own scans. If you uninstall
Disk Report, it asks whether to delete them too.

## Act on what you find

The report opens on what is **safe to clean**, biggest first, with a Delete button on each row. Open any item to see
what it is, and act on it right there, one thing at a time:

- **Open in Explorer** the folder, or any file or folder listed inside it.
- **Delete** a cache, a leftover, a big file, an extra copy of a duplicate. You choose **Move to Recycle Bin**
  (you can restore it, and the report notices when you do) or **Delete permanently** (the space is freed now, and
  you can stop it midway). Caches are
  emptied in place: the folder stays and the app fills it again when it needs to. Files in use are skipped and
  counted; if Windows needs administrator rights for some of them, the row says how many are left, with a button to
  finish as administrator. On a drive whose Recycle Bin is missing or turned off, the app says so and offers only
  the permanent delete. Before the last copy of a duplicate goes, it tells you that it's the last one.
- **Uninstall** an app: the app's own uninstaller starts, as it would from Settings → Apps. Disk Report notices
  when the app is gone, and its leftover folders can then be deleted too.
- **Run** a cleaning command from the catalog (`npm cache clean --force`, `docker system prune`,
  `powercfg /h off`…) in a terminal window you can follow and answer.
- **Empty the Recycle Bin**, or open the Windows Settings page an item talks about.

![Deleting asks first and says exactly what happens](docs/delete-dialog.png)

What the app never does:

- Nothing happens on its own. Every action is for one item and starts only after you confirm it.
- It never deletes Windows, Program Files, ProgramData, AppData, your user folder or the Documents,
  Downloads, Desktop… folders themselves (only things inside them), nor anything labelled **Keep**. That holds
  wherever you moved them: a folder that has your Documents inside is refused too.
- It never deletes another account's files, nor what Windows marks as protected system files at the top of
  the drive.
- It never deletes the folders of an app that's still installed: you uninstall the app instead. Before every
  delete it reads Windows' list of installed apps again, so an app installed since the scan is safe too.
- When a folder you delete holds other things the report lists, the confirmation names them with their size.
  Those Windows or an installed app needs are left alone, and so are those with a more careful label than the
  folder: a cache that's **Safe to clean** never takes **Optional** AI models with it.
- Everything you do is written to `%LOCALAPPDATA%\Disk Report\actions.jsonl`.

> Right-click Disk Report → **Run as administrator** to also measure System Restore points and a few
> protected folders.

## Command line and running from source

The scan also works as a single report, without the app. Install [Python 3](https://www.python.org/downloads/)
(3.9 or later), download this repository, and double-click **`Disk Report.cmd`**, or from a terminal:

```
py disk_report.py              # scan C: and open the report
py disk_report.py --drive D    # scan another drive
py disk_report.py --no-open    # save the report without opening it
py disk_report.py --json scan.json   # also save the raw results
```

The report opens in your browser and is saved in `reports\`. It's a single HTML file that works offline, so
you can keep it to compare with a later scan. The command line needs nothing but Python.

To run the app from source: `py -m pip install -r requirements.txt`, then `py app.py`.

## What's in the report

**Every item explains itself.** Open any row to see what it is, what to do about it, what's
inside, which file types it holds, how old they are, and its biggest files. Each file and folder
listed has a button to show it in File Explorer and one to delete it.

![An item opened in the report: Downloads](docs/item-details.png)

**Apps come with their data.** Each app shows its program files plus the settings, caches and
downloads it keeps elsewhere, so you know what uninstalling it would free, and an Uninstall button
next to it.

![Apps grouped with their data](docs/apps.png)

**Quick wins first.** Caches and leftovers that can go without losing anything are listed
together, biggest first.

![Safe to clean list](docs/safe-to-clean.png)

It also finds:

- **Rebuildable project folders**: `node_modules`, Python `.venv`, `build`, `.next`, `.dart_tool`,
  `target`… across all your projects, recognised by the project files next to them
- **Leftovers**: data of apps you uninstalled, program folders no installed app points to, old IDE
  versions, Python installs Windows no longer knows about
- **Unused Android emulator images**, matched against your emulators
- **Duplicate files and folders** in your own folders, with synced copies (OneDrive, Synology…)
  marked
- **Space the scan can't see**: restore points and file-system data, so the totals add up to
  what Windows reports

The light and dark themes follow your Windows setting, or you choose one at the top of the window.

![The report in light mode](docs/overview.png)

## Safety labels

| Label | Meaning |
| --- | --- |
| **Safe to clean** | Deleting it loses nothing: it's rebuilt or downloaded again (caches, temp files, build outputs). |
| **Optional** | It can go, with a trade-off explained in the item (AI models download again, an emulator is lost, a venv must be rebuilt). |
| **Your files** | Only you can tell what's still needed. |
| **Uninstall to remove** | Remove the app in Settings → Apps instead of deleting its folders. |
| **Keep** | Needed by Windows or by an app you use. |
| **Unknown** | Not recognised. Check what it is first. |

## How it compares

What each kind of tool says it does on its own pages, read in December 2026 ("No" means the pages don't say
it does):

| | Shows what's big | Says what each folder is | Labels how safe it is to remove | Says how to clean it |
| --- | --- | --- | --- | --- |
| **Size viewers** (maps and lists of folder sizes) | Yes, with a map | No | No | No |
| **Windows Settings → Storage** | By category | By category | No | In part (Cleanup recommendations) |
| **Classic cleaners** | No: they list what they can clean | At most a note per cleaner | At most a warning on some | No: they clean what you tick |
| **disk-report** | Yes, as a list | Every item | Six labels | The setting, menu or command, per item |

Explaining folders isn't unique to disk-report any more: several small tools started doing it in 2026. What
this one puts in a single tool is the explanation, the label and the way to clean for every item, apps shown
with their data, leftovers of uninstalled apps, project folders recognised by their files, duplicate files and
folders, totals that add up, and a report that works offline.

Where the others are better: the size viewers are much faster. The fastest read the drive's file table as
administrator and publish a few seconds for a whole drive, where disk-report walks the folders without
administrator rights and takes a couple of minutes. They also draw a map of the drive, which disk-report
doesn't.

## How it works

- **One pass over the drive.** Pure Python (`os.scandir`): 3.7 million files in about two minutes on an SSD
  (see the measurement above). Sizes are size on disk.
- **Counted once.** Windows files that appear both in `WinSxS` and `System32` (hard links) are
  counted once. Online-only cloud files are skipped because they use no local space. Junctions and
  symlinks aren't followed.
- **A knowledge base of folders.** [`catalog.py`](catalog.py) holds more than 300 rules for known locations:
  browser, GPU and package-manager caches, SDKs, emulators, Docker and WSL disks, Windows
  components, and app data. Each rule says what the folder is, how safe it is, and how to clean it.
- **Windows' own list of apps.** Installed programs (from the registry) and Store apps link program
  folders and app data to the app they belong to, and expose folders nothing points to any more.
- **Projects are detected by their files.** `build` counts as rebuildable only next to a
  `pubspec.yaml`, `build.gradle`, `CMakeLists.txt`…; `target` only next to a `Cargo.toml` or
  `pom.xml`, `node_modules` only next to a `package.json`, and so on.
- **Duplicates.** Files of 20 MB or more with the same size and identical content at the start,
  middle and end; folders with the same files: names, sizes, and samples of their content.
- **The app** shows the same report in its own window ([pywebview](https://pywebview.flowrl.com/), using
  the Edge WebView2 engine built into Windows; on a PC without it, the app says so and offers Microsoft's
  download). Scans are kept in `%LOCALAPPDATA%\Disk Report`. Before any
  delete, [`actions.py`](actions.py) checks the path against the scan and the rules above, again.

## Teach it a new folder

Add a rule to `RULES` in [`catalog.py`](catalog.py):

```python
R(r"%LOCAL%\SomeApp\Cache", "SomeApp cache", CACHE, SAFE,
  "Images and data SomeApp saved to load faster.",
  "Close SomeApp and delete the folder; it's rebuilt automatically.", "SomeApp"),
```

Paths can use `~`, `%LOCAL%`, `%ROAMING%`, `%PD%` (ProgramData), `%PF%`, `%PF86%`, `%WIN%` and `*`
wildcards. A command written in backticks gets a **Run** button in the app when it's also listed in
`COMMANDS`, at the end of the catalog. Pull requests with new rules are welcome:
[CONTRIBUTING.md](CONTRIBUTING.md) explains how to choose the label and how to check a rule. No time for a
pull request? [Open an issue](https://github.com/znissou/disk-report/issues/new/choose) with the folder.

## Build the app

```
py -m pip install -r requirements-build.txt
py build.py
```

`dist\` then holds the app folder, the portable zip and, when [Inno Setup](https://jrsoftware.org/isinfo.php)
is installed, the installer. `py -m unittest discover tests` runs the tests: the scan, the catalog and the
delete rules. They need nothing but Python. GitHub runs them on every change, and can build the installer and
the zip from this source with their checksums (see [SECURITY.md](SECURITY.md)).
[CHANGELOG.md](CHANGELOG.md) lists what changed in each version.

## Privacy

Everything runs on your PC. Disk Report's own code never connects to the internet: no account, no telemetry,
no update check, and nothing about your drive is sent anywhere.

One part isn't Disk Report's own. The app's window is drawn by Microsoft Edge WebView2, a part of Windows, and
that component contacts Microsoft when it starts, as Edge does. [SECURITY.md](SECURITY.md) says what was
measured and how to limit it. The command line doesn't use that component and has no network code at all.

The scan reads file names, sizes and dates. The only contents it reads are Android emulator settings
files and samples of the files it compares when looking for duplicates. Reports contain your folder and
file names, so `reports/` is git-ignored, and the app keeps its scans in your own AppData folder.

## Limitations

- Windows only.
- A scan takes a few minutes: it walks the folders instead of reading the drive's file table, which
  would need administrator rights.
- The app lists the drives built into the PC. For a USB drive or a network drive, use the command line:
  `py disk_report.py --drive E`.
- "Probably left over" and app matching are based on folder names. Check before deleting.
- Without administrator rights, System Restore points and a few protected folders are counted under
  "Space the scan can't see" instead of being measured.
- The app isn't code-signed yet, so Windows SmartScreen warns the first time it runs.

## Writing about it

The [press kit](docs/press-kit.md) has the facts, the measured numbers, texts you can reuse and pictures
you can use.

## License

[MIT](LICENSE)
