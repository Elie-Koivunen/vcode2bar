# vcode2bar – handover (2026-12-14)

Work done in a Claude cloud project ("vcode2bar") and moving to Elie's PC. Everything below was true on
2026-12-14 at about 16:00 Finnish time.

## Finished

- **Repo check:** before any of this work, the local clone on "Grinder"
  (`C:\Users\admin\Documents\_Claude\vcode2bar-repo`) and GitHub `main` were both at `a0952b4`.
  Your local clone is now **behind**: run `git pull` before working.
- **Review:** six findings (Pillow advisories, a crash on corrupt PDFs/huge images, Python 3.9/3.10
  end of life, outdated actions and web libraries, unmaintained pyzbar, missing EPC QR support).
- **PR #2 merged into `main` as `dfb3160`** ("Release 1.6.0: zxing-cpp, EPC QR codes, Python 3.11+"):
  - zxing-cpp replaces pyzbar/ZBar. The Windows installer no longer needs the VC++ 2013 runtime; the
    Linux installer no longer installs ZBar; LGPL ZBar/libiconv sources and the `sources` job are gone;
    Zint's BSD-3 licence was added to the notices.
  - EPC QR codes (SEPA payment QR, Finnish profile): read from images and PDFs; write with
    *File → Save EPC QR code…*, `--qr NAME [--bic BIC]`, and the web page's *Save EPC QR code* button.
  - Damaged or password-protected PDFs and images over Pillow's pixel limit now give a one-line error
    per file (exit 5) instead of a traceback.
  - Python >= 3.11 (CI: 3.11 and 3.13), Pillow 13.0.0, pypdfium2 5.15.2, zxing-cpp 3.2.2,
    actions/checkout and setup-python v7, pdf.js 6.5.438, zxing-wasm 3.1.9.
  - `__version__` = 1.6.0, CHANGELOG section "1.6.0 – 2026-12-14", README and web data updated.
  - Tests: self-test 1041 checks, web tests 1807 checks, all pass. All CI checks on the PR passed,
    including the release workflow run by hand on the branch (Windows and Linux packages, and the
    Linux installer on Debian 12, Ubuntu 24.04, Fedora, openSUSE and Arch). Nothing was published.

## Half done

1. **Release 1.6.0 is NOT published.** The tag `vcode2bar-v1.6.0` does not exist on GitHub. Push it
   from your PC to start the release workflow (it checks the tag against `__version__` and takes the
   release notes from the CHANGELOG 1.6.0 section):
   ```
   git fetch origin
   git tag -a vcode2bar-v1.6.0 -m "vcode2bar 1.6.0" dfb3160
   git push origin vcode2bar-v1.6.0
   ```
2. **The 1.5.0 archive is NOT merged.** Elie-Koivunen/vibe PR #1 (branch
   `claude/archive-vcode2bar-1.5.0`) adds `vcode2bar/archive/v1.5.0/vcode2bar-1.5.0.zip`
   (`git archive` of tag `vcode2bar-v1.5.0`) and a README row, as the archive policy in
   `docs/DEVELOPMENT.md` asks before a new release. Its checks are green; it needs your merge.
3. The branch `claude/review-fixes-zxing-epc` is merged and can be deleted.

## Planned (proposed, not approved)

Research on other Nordic/European standards, ranked by value (none started):
1. Read any EPC QR code (non-Finnish IBAN, no reference) and show it as a payment, instead of
   rejecting what can't become a virtual barcode. Medium effort.
2. Norwegian KID helpers: 4–25 digits, MOD10 or MOD11 check digit (MOD11 can give "-"). Small.
3. Danish FI-kort code line `+71<15-digit payment ID+8-digit creditor no.<`, MOD10 check. Small.
4. Swedish OCR reference check (mod 10). Small, low value.
- Swiss QR-bill: only for a Swiss audience (IG v2.3; v2.4 from 14 Nov 2026; structured addresses
  mandatory). Large.
- Not worth it: EN 18184:2025 (no adoption yet, paywalled), EPC024-22 (point-of-sale), Request-to-Pay
  (needs a bank connection), Finvoice (another product), Swedish "UsingQR" (never adopted).
- Not verified: Estonian/Latvian rules, Czech/Slovak/Croatian QR formats.

## Your decisions

- Don't save the repository to the cloud project's settings (declined).
- Switch to zxing-cpp and apply all six review items.
- "Release directly upon completion": PR #2 merged; version chosen as 1.6.0 (minor bump: new
  feature and Python requirement change).
- Tag: you chose "create it via the GitHub API"; that was blocked too (see traps).
- "Request infopack from operations": the meaning was never clarified; nothing was done for it.
- Handover: project moves to your PC; no PR, no workflow, don't use the vibe repository.

## Traps

- **Cloud sessions can't push tags or write git refs** (git push of a tag: HTTP 403; GitHub API
  `git/tags`: 403). Tag from your PC.
- **Auto mode blocked** pushing to vibe `main` and merging vibe PRs; vibe changes need you.
- **The device shell on Grinder can't reach github.com** (proxy 403); it can reach PyPI and npm.
- `selftest.yml` and `web.yml` run on pushes to **any** branch (unless a commit says `[skip ci]`);
  `release.yml` runs on `vcode2bar-v*` tags and publishes only for those.
- zxing-cpp needs about 3 px per module: `_variants()` upscales small images up to 4×. Don't remove it.
- zxing-wasm's reader and writer builds both define the global `ZXingWASM`; `reader.js` captures and
  restores it (`zxingWriter()`).
- Ubuntu 22.04's Python 3.10 is too old now; use a newer Python there.
- `web/tools/gen_fixtures.py` must be re-run after changing strings, `__version__` or EPC code; CI
  fails if the generated web files are out of date.
- Windows packaging relies on zxing-cpp's bundled `zxing_cpp.libs/msvcp140-*.dll` (shipped by
  `zxing_libs()` in `packaging/vcode2bar.spec`); this passed CI on a clean runner.
