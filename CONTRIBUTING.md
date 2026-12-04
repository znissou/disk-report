# Contributing

The most useful thing you can add is knowledge: what a folder is, and whether it can go. Disk Report explains
only what its catalog knows, and everything else shows up as **Unknown**.

## Tell it about a folder

Found an **Unknown** item, a wrong label or a wrong explanation? Open an
[issue](https://github.com/znissou/disk-report/issues) with:

- the path, with your user name replaced (`C:\Users\<you>\AppData\Local\SomeApp\Cache`)
- the app it belongs to
- what's in it, and what happens when it's deleted (does the app rebuild it? is something lost?)

Don't attach a report or a scan: they hold your folder and file names.

## Add a rule yourself

Rules live in `RULES`, in [`catalog.py`](catalog.py). One rule is one line of knowledge:

```python
R(r"%LOCAL%\SomeApp\Cache", "SomeApp cache", CACHE, SAFE,
  "Images and data SomeApp saved to load faster.",
  "Close SomeApp and delete the folder; it's rebuilt automatically.", "SomeApp"),
```

In order: the path, the name shown, the category, the safety label, what it is, what to do about it, and the
app it belongs to.

**Path.** It starts from a known place, never from a drive letter or a user name:

| Token | Folder |
| --- | --- |
| `~` | your user profile |
| `%LOCAL%`, `%ROAMING%`, `%LOCALLOW%` | `AppData\Local`, `AppData\Roaming`, `AppData\LocalLow` |
| `%PD%` | `ProgramData` |
| `%PF%`, `%PF86%`, `%CF%` | `Program Files`, `Program Files (x86)`, `Program Files\Common Files` |
| `%WIN%`, `%ROOT%` | the Windows folder, the top of the drive |
| `%DOCUMENTS%` `%DESKTOP%` `%DOWNLOADS%` `%PICTURES%` `%VIDEOS%` `%MUSIC%` | your own folders, wherever they are |

A path part may use `*` and `?`. Rules are tried in order and the first to claim a folder wins. A rule for a
deeper folder carves it out of the rule for its parent, so a cache inside an app's data folder is counted once,
as cache.

**Category.** `USER` (your files), `APP` (installed programs), `APPDATA` (apps' settings and data), `CACHE`,
`DEV` (SDKs, emulators, build folders), `SYSTEM` (Windows), `OTHER`.

**Safety label.** This is the part people trust, so choose the more careful one when unsure:

| Label | Use it when |
| --- | --- |
| `SAFE` | Deleting loses nothing: the app rebuilds it or downloads it again on its own. Say how to clean it. |
| `OPTIONAL` | It can go, with a cost you explain: a long download, a setting lost, an environment to rebuild. |
| `REVIEW` | The person's own files. Only they can tell. |
| `UNINSTALL` | Program files: remove the app instead of deleting the folder. |
| `KEEP` | Windows or an app needs it. |

**Texts.** Write for someone who doesn't know the app: what the folder holds in plain words, then the exact
setting, menu or command that cleans it. A command goes between backticks. It gets a **Run** button only if
it's also listed in `COMMANDS` at the end of the catalog, which is for commands that are safe to run as they
are, without a path or a name to fill in.

The top of [`catalog.py`](catalog.py) describes the rest: merging several folders into one item, matching an
installed app by name, and the special handlers.

## Check your change

```
py -m unittest discover tests
py disk_report.py
```

The first runs the tests, in temporary folders: they check that every rule is well formed, what the scan
counts, and what may be deleted. They need nothing but Python 3.9 or later. The second scans your drive and
opens the report, so you can see your rule at work.

To run the app from source, `py -m pip install -r requirements.txt`, then `py app.py`.

## Changes to the code

- The scan (`disk_report.py`, `catalog.py`) uses only Python's standard library. Please keep it that way.
- A change to what can be deleted, uninstalled or run (`actions.py`, the guard in `app.py`) needs a test in
  [`tests/test_actions.py`](tests/test_actions.py) that shows the case.
- Tests never touch real files: build what you need in a temporary folder.
- One subject per pull request, with a line in [CHANGELOG.md](CHANGELOG.md) under "Not released yet".
