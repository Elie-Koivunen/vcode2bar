# vcode2bar – release packages

Every release publishes, for **Windows** and **Linux** (x86-64), a portable package and an installer,
plus checksums. Everything the program needs is in the package, the barcode reader (ZXing-C++)
included, so neither installer has prerequisites to install.

| Package | Made by | Notes |
|---|---|---|
| `vcode2bar-<v>-windows-x64-setup.exe` | Inno Setup 6 (`windows/vcode2bar.iss`) | per-user by default; Start menu, optional desktop icon and PATH; uninstaller |
| `vcode2bar-<v>-windows-x64-portable.zip` | `build.py` | unzip and run |
| `vcode2bar-<v>-linux-x64-setup.sh` | `linux/setup-header.sh` + tar.gz payload | `~/.local` or `/usr/local`; menu entry; `--uninstall` |
| `vcode2bar-<v>-linux-x64-portable.tar.gz` | `build.py` | unpack and run |
| `SHA256SUMS.txt` | release workflow | all assets |

## Files

```text
packaging/
├── build.py                 builds, smoke-tests and packages for the current platform
├── vcode2bar.spec           PyInstaller: vcode2bar.exe (GUI) + vcode2bar-cli.exe on Windows, vcode2bar on Linux
├── entry_gui.py / entry_cli.py
├── requirements.txt         exact versions of the bundled libraries and of PyInstaller
├── windows/vcode2bar.iss    the Windows installer
├── linux/setup-header.sh    the Linux installer script (the program is appended as a payload)
├── licenses/                licence texts that no Python package ships (software inside Python, Tcl/Tk, Zint, DejaVu, Inno Setup)
├── assets/                  vcode2bar.ico / vcode2bar.png (made by make_icon.py)
└── make_icon.py
```

What goes into every package, next to the program: `LICENSE` (LGPL 3.0), `LICENSE.GPL` (GPL 3.0), `THIRD-PARTY-NOTICES.txt`,
`project.ini`, `README.txt` (written from `project.ini`), the icon, and a `licenses/` folder with the
full licence text of every bundled component (collected from the installed packages at build time).

## Licensing rules for the packages

- **Project details live in `project.ini`** (name, owner, copyright, website, web app, contact,
  licence). The program, the web page, `README.txt` and the Windows installer's publisher/URLs read
  them from there. Change them only there.
- **The licence wording describes the current terms only.**
- **Third-party components:** every bundled component is listed in `THIRD-PARTY-NOTICES.txt` with its
  licence, and its full licence text is in the package's `licenses/` folder. A new or updated
  dependency must be added there before release.
- **The build stops on an unlisted part:** `build.py` knows every native library and font in the
  packages (`check_bundled`). Anything else ends the build until it's added there and in the notices.
- **Linux system libraries** (X11, OpenSSL, the GCC runtime and others) come from the Ubuntu system
  that builds the package. `build.py` adds their licence texts and source addresses to
  `licenses/system-libraries/`. Build release packages on Ubuntu, as the workflow does.
- **GPL parts:** only the PyInstaller bootloader and, on Linux, the GCC runtime libraries, both with
  an exception that allows it. No LGPL libraries. zxing-cpp is Apache-2.0 and includes the BSD-licensed Zint backend, whose licence text
  zxing-cpp's package doesn't ship: `build.py` adds it from `licenses/zint-license.txt`.
- **No prerequisites are downloaded.** The C++ runtime that zxing-cpp's Windows package needs is
  inside that package (`zxing_cpp.libs`), and `vcode2bar.spec` ships it next to the program.
- **Trademarks:** names of other products are used only to describe compatibility; the
  non-affiliation notice is in `THIRD-PARTY-NOTICES.txt`.

## Building locally

```bash
python -m pip install -r packaging/requirements.txt
python packaging/build.py --out /tmp/vcode2bar-build --selftest      # Linux (needs a display, e.g. xvfb-run)
python packaging\build.py --out %TEMP%\vcode2bar-build --selftest     # Windows (needs Inno Setup 6)
```

`build.py` stops with a message if any step fails. It checks the built program: `--version`,
`--about`, `--licenses`, `--deps`, a real render with read-back, reading a PDF, and with `--selftest`
the whole built-in test suite. On Linux it also installs and uninstalls the setup script once.

## Releasing

1. Check that the outgoing version has its git tag here. Don't use the vibe repository (see
   [docs/DEVELOPMENT.md](../docs/DEVELOPMENT.md#releasing-a-new-version-archive-policy)).
2. Bump `__version__` in `vcode2bar.py`, add the CHANGELOG section (it becomes the release notes),
   regenerate the web data (`python web/tools/gen_fixtures.py`), run the tests.
3. Optionally run the **release** workflow by hand (Actions tab) first: it builds and tests every
   package without publishing; the packages are kept as artifacts for 14 days.
4. Commit, push, check that CI is green, then tag and push the tag:
   `git tag -a vcode2bar-v<v> -m "vcode2bar <v>"` and `git push origin vcode2bar-v<v>`.
5. The release workflow builds and tests on Windows and Linux, runs the Linux installer on Debian 12,
   Ubuntu 24.04, Fedora, openSUSE Tumbleweed and Arch Linux, and publishes the GitHub Release with all
   files and `SHA256SUMS.txt`. Nothing is published if any test fails.

## Updating a bundled component

1. Change the pin in `requirements.txt`.
2. Check its licence and update `THIRD-PARTY-NOTICES.txt`. For zxing-cpp, also check whether the
   bundled Zint changed (`licenses/zint-license.txt`).
3. Run the release workflow by hand and check every job.
