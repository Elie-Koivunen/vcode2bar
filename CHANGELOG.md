# Changelog – vcode2bar

Versions follow [semantic versioning](https://semver.org/) and are tagged `vcode2bar-v<version>` in git.
Versions before 1.4.0 are no longer published.

## Unreleased

### Fixed
- **Amount field:** a currency sign or a space inside a number no longer joins the digits. `12€50`,
  `12 EUR 50` and `12 50` were read as 1250.00 €; they are now refused as invalid amounts. A currency
  sign or `EUR` is accepted before or after the number, and a space only between groups of three
  digits (`1 234,56`). The same rule applies in the desktop program, the command line and the web
  version ([#4](https://github.com/Elie-Koivunen/vcode2bar/issues/4)).

## 1.6.0 – 2026-12-14

zxing-cpp instead of ZBar, EPC QR codes (SEPA payment QR), Python 3.11+, and the move to LGPL-3.0-only.

### Changed
- **Licence: LGPL-3.0-only** (was PolyForm Noncommercial 1.0.0), from 1.6.0.
  - [LICENSE](LICENSE) holds the GNU LGPL 3.0 text, and [LICENSE.GPL](LICENSE.GPL) the GNU GPL 3.0
    text it builds on. Both go into every package and onto the web version.
  - `pyproject.toml` and `project.ini` use the SPDX id `LGPL-3.0-only`.
  - Source files carry an `SPDX-License-Identifier` line.
  - Releases up to and including 1.5.0 keep the terms they were published with.
- **Barcode reader: zxing-cpp replaces pyzbar/ZBar.** ZBar is unmaintained; zxing-cpp is a plain pip
  wheel with no system library, so:
  - the Windows installer no longer needs or installs the Visual C++ 2013 runtime;
  - the Linux installer no longer installs ZBar (its `--no-prerequisites` and `--prerequisites-only`
    options are gone), and the portable packages read barcodes out of the box;
  - the LGPL-2.1 ZBar and libiconv sources are no longer shipped with the release.
- **Python 3.11 or newer** (3.9 and 3.10 are end of life). CI tests 3.11 and 3.13.
- **Dependencies:** Pillow 13.0 (fixes the security advisories in 12.x), pypdfium2 5.15.2; web:
  zxing-wasm 3.1.9, PDF.js 6.5.438; GitHub Actions `checkout`/`setup-python` v7.

### Added
- **EPC QR codes (SEPA payment QR), Finnish profile.**
  - Reading: photos, scans and PDFs with an EPC QR code give the same virtual barcode as the bank
    barcode; a page with both lists the payment once. Other QR codes are skipped.
  - Writing: *File → Save EPC QR code…* (GUI), `--qr NAME [--bic BIC]` (command line, also puts the QR
    on the PDF page and checks it with `--verify`), and *Save EPC QR code* on the web page.

### Fixed
- A damaged, password-protected or non-PDF file named `.pdf`, or an image over Pillow's pixel limit,
  crashed `--read` with a traceback and stopped the batch. Each now gives a one-line error for that
  file (exit 5) and the other files are still read. The web version reports damaged PDFs the same way.
- **Licence notices match the packages** ([#1](https://github.com/Elie-Koivunen/vcode2bar/issues/1)): the
  DejaVu font, the Linux system libraries, the Microsoft runtime and, for the web version, Zint are now
  listed, with their licence texts. The build stops if a package contains anything that isn't listed.

## 1.5.0 – 2026-10-16

Installers and portable packages for Windows and Linux, and the licensing and notices that go with them.

### Added
- **Release packages for Windows and Linux (x86-64)** on the GitHub Releases page. Python isn't needed.
  - **Windows installer** (`…-windows-x64-setup.exe`, Inno Setup): installs for the current user
    without administrator rights, or for all users. It adds a Start-menu entry, an optional desktop
    icon and, optionally, the command-line tool on PATH, and has an uninstaller.
    - It checks for the Microsoft Visual C++ 2013 runtime that the barcode reader needs. If it's
      missing, it offers to download Microsoft's official installer, checked against a pinned SHA-256
      checksum, and install it. Silent installs use `/VERYSILENT /CURRENTUSER`, plus
      `/INSTALLVCREDIST=1` for the runtime.
  - **Windows portable** zip, with `vcode2bar.exe` (the window) and `vcode2bar-cli.exe` (the command
    line).
  - **Linux installer** (`…-linux-x64-setup.sh`): checks for the ZBar library and offers to install
    it with apt, dnf, zypper or pacman, then installs per user (`~/.local`) or system-wide (as root),
    with a menu entry and icon.
    - Options: `--yes`, `--prefix`, `--no-prerequisites`, `--prerequisites-only`, `--uninstall`.
  - **Linux portable** tar.gz.
  - **Checksums and sources:** `SHA256SUMS.txt`, plus the source code of the LGPL libraries in the
    Windows packages.
- **`project.ini`:** the product name, owner, copyright, website, contact and licence details live in
  one file. The About window, `--about`, the web page, the package readme and the Windows installer
  read them from there; none of it is written into the code.
- **Third-party notices:** `THIRD-PARTY-NOTICES.txt` lists every component the packages and the web
  version include, with its licence and source. It also has the trademark and non-affiliation notices.
  - Each package carries the full licence texts in a `licenses/` folder.
  - The program shows the notices under the new *Help → Third-party licences* window and with
    `--licenses`; the web version shows them in Help and links them from the footer.
- **`--about`** prints the version, licence, copyright, website and contact.
- **`packaging/`:** the build script (it smoke-tests every package and runs the full self-test inside
  the built program), the PyInstaller spec, both installers, the pinned build tools and third-party
  files, and the release routine (`packaging/README.md`).
- **The `release` workflow:** builds and tests both platforms, runs the Linux installer on Debian 12,
  Ubuntu 24.04, Fedora, openSUSE Tumbleweed and Arch Linux, checks the LGPL sources, and publishes
  the release when a `vcode2bar-v*` tag is pushed.
- The window uses the vcode2bar icon when it's available (packaged builds).

### Changed
- The About window and the licence texts describe only the current licence terms. The licence,
  copyright and contact lines come from `project.ini` instead of the translated texts.
- The web footer and Help take the licence, copyright and links from `project.ini`.

### Fixed
- **A test that depended on the computer.** On WSL, the GUI test for *Paste image* read the real
  Windows clipboard, so its result depended on what was copied at the time. It now tests the regular
  path with a stub; the WSL path keeps its own stubbed test.

## 1.4.0 – 2026-10-11

The web version, and a new license.

### Added
- **Web version** at **https://elie-koivunen.github.io/vcode2bar/web/**, documented in
  [docs/WEB.md](docs/WEB.md). It runs entirely in the browser, on a computer or a phone, with
  nothing to install.
  - **Same features as the GUI:** paste a code or invoice text, decoded fields with copy buttons,
    barcode preview with an automatic read-back check, and PNG (600 dpi with a `pHYs` chunk), SVG
    (sized in mm) and A4 PDF output plus printing. The Create form has *Add check digit* and
    *Convert to RF*. There's the list, CSV export (Excel-Nordic / standard) and batch-CSV import,
    four languages, and help.
  - **Reading** from photos, scans, screenshots and invoice PDFs (text layer and rendered pages), by
    file picker, **drag & drop** or **Ctrl+V**.
  - **New: camera scanning** on phones and laptops.
  - **New:** `#code` links open a code directly, and the page warns before you leave with an
    unexported list.
  - **Privacy is enforced:** a Content Security Policy with `connect-src 'self'` stops the page from
    connecting anywhere else. There are no analytics, cookies or third-party CDNs. Only the
    language and CSV format are stored, in the browser.
  - **Built on the Python version:** the texts, the Code 128 table and the test vectors are
    generated from `vcode2bar.py` (`web/tools/gen_fixtures.py`). The validation is a line-by-line
    port that's tested against Python's own results, including exact error messages and CSV bytes.
  - **Bundled, unmodified libraries:** zxing-wasm 3.1.5 (MIT; ZXing-C++) and PDF.js 6.4.299
    (Apache-2.0), with their licenses and checksums in `web/vendor/`. No build step and no npm at
    runtime.
  - **Tests:** a test page with about 1,730 checks, including the real page in a frame, file reading
    and camera scanning through a synthetic video stream. It runs headless via
    `web/tools/run_browser_tests.py`; there's also `web/tools/serve.py` for local use.
  - **CI:** the new `.github/workflows/web.yml` checks that the generated files match
    `vcode2bar.py`, runs the tests in headless Chrome, and only then publishes to GitHub Pages. The
    Python self-test workflow now skips web-only changes.

### Changed
- **License: PolyForm Noncommercial 1.0.0** (was MIT). The full text is in [LICENSE](LICENSE),
  headed by the `Required Notice` copyright line. `pyproject.toml` uses the SPDX id
  `PolyForm-Noncommercial-1.0.0` and the classifier "Free for non-commercial use". The program's
  header and the *About* window state the license in all four languages, and the README has a
  short summary. Versions 1.2.0–1.3.2 keep the MIT license they were released under.
