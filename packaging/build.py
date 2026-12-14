#!/usr/bin/env python3
# Copyright (c) 2026 Elie Koivunen
# SPDX-License-Identifier: LGPL-3.0-only
"""Build the vcode2bar release packages for the current platform.

    python packaging/build.py [--out DIR] [--selftest] [--no-installer]

Windows: vcode2bar-<v>-windows-x64-portable.zip and vcode2bar-<v>-windows-x64-setup.exe (Inno Setup 6)
Linux:   vcode2bar-<v>-linux-x64-portable.tar.gz and vcode2bar-<v>-linux-x64-setup.sh
plus SHA256SUMS-<platform>.txt.

Needs the pinned tools from packaging/requirements.txt; on Windows also Inno Setup 6 (ISCC.exe on
PATH, in its default folder, or in the ISCC environment variable). Every package is smoke-tested
here: --version/--about/--licenses/--deps, a real render with read-back, and (with --selftest) the
full built-in test suite; on Linux the setup script is also installed and uninstalled once.
"""
from __future__ import annotations

import argparse
import configparser
import hashlib
import importlib.metadata as md
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "packaging"
WINDOWS = sys.platform == "win32"
PLATFORM = "windows-x64" if WINDOWS else "linux-x64"
SAMPLE = "479440520200360820048831500000000868516259619897100612"   # official test invoice 1


def version() -> str:
    m = re.search(r'^__version__ = "([^"]+)"', (ROOT / "vcode2bar.py").read_text(encoding="utf-8"), re.M)
    return m.group(1)


def project() -> configparser.ConfigParser:
    cp = configparser.ConfigParser(interpolation=None)
    cp.read(ROOT / "project.ini", encoding="utf-8")
    return cp


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def run(cmd, **kw) -> subprocess.CompletedProcess:
    print("  $", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


# ---------------------------------------------------------------- licences
def dist_license_files(name: str) -> list:
    files = md.distribution(name).files or []
    return [f for f in files if re.search(r"(licen[cs]e|copying|notice|authors)", str(f), re.I)
            and "dist-info" in str(f)]


def collect_licenses(app: Path) -> None:
    lic = app / "licenses"
    lic.mkdir()
    # Python itself
    for cand in (Path(sys.base_prefix) / "LICENSE.txt", Path(sysconfig.get_paths()["stdlib"]) / "LICENSE.txt",
                 Path(sys.base_prefix) / "share" / "doc" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "copyright"):
        if cand.is_file():
            (lic / "python").mkdir()
            shutil.copy2(cand, lic / "python" / "LICENSE.txt")
            break
    else:
        sys.exit("Python's LICENSE.txt not found - cannot ship without it")
    # software built into Python's own files, which check_bundled can't see
    shutil.copy2(PKG / "licenses" / "python-bundled-software.rst", lic / "python" / "bundled-software.rst")
    shutil.copy2(PKG / "licenses" / "hacl-license.txt", lic / "python" / "hacl-LICENSE.txt")
    shutil.copy2(PKG / "licenses" / "expat-license.txt", lic / "python" / "expat-COPYING.txt")
    (lic / "tcl-tk").mkdir()
    shutil.copy2(PKG / "licenses" / "tcl-tk-license.terms", lic / "tcl-tk" / "license.terms")
    for dist, folder in (("python-barcode", "python-barcode"), ("pillow", "pillow"), ("zxing-cpp", "zxing-cpp"),
                         ("pypdfium2", "pypdfium2"), ("pyinstaller", "pyinstaller")):
        files = dist_license_files(dist)
        if not files:
            sys.exit(f"no licence file found in the {dist} package")
        for f in files:
            src = Path(f.locate())
            rel = Path(*[p for p in f.parts if not p.endswith(".dist-info") and p != "licenses"])
            dst = lic / folder / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    shutil.copy2(PKG / "licenses" / "zint-license.txt", lic / "zxing-cpp" / "zint-LICENSE.txt")
    shutil.copy2(PKG / "licenses" / "dejavu-license.txt", lic / "dejavu-license.txt")
    if WINDOWS:
        shutil.copy2(PKG / "licenses" / "inno-setup-license.txt", lic / "inno-setup-license.txt")
    else:
        collect_system_licenses(app)
    texts = "".join(f.read_text(encoding="utf-8", errors="replace") for f in lic.rglob("*") if f.is_file())
    for who in ("Stefan Krah", "HACL", "Expat maintainers", "Bitstream", "Robin Stuart"):
        if who not in texts:
            sys.exit(f"licence text missing from the package: {who}")


# Every native file in a package must be known here and named in THIRD-PARTY-NOTICES.txt. A build with
# anything else stops, so that a new or changed dependency can't slip in without its licence.
# Files inside a Python package's own folder are covered by that package's licence files.
PACKAGE_DIRS = {"PIL", "pillow.libs", "pypdfium2", "pypdfium2_raw", "zxingcpp", "zxing_cpp.libs", "python3.12"}
KNOWN_WINDOWS = re.compile(
    r"python3(12)?\.dll|vcruntime140(_1)?\.dll|msvcp140(-[0-9a-f]+)?\.dll|ucrtbase\.dll|api-ms-win-[a-z0-9-]+\.dll"
    r"|libcrypto-3\.dll|libssl-3\.dll|libffi-8\.dll|tcl86t\.dll|tk86t\.dll|zlib1\.dll|[a-z0-9_]+\.pyd|[a-z0-9_]+\.cp312-win_amd64\.pyd", re.I)
KNOWN_LINUX = re.compile(
    r"libpython3\.12\.so\.1\.0|[A-Za-z0-9_]+\.cpython-312-x86_64-linux-gnu\.so|[a-z]+\.abi3\.so")
SYSTEM_LINUX = {                                        # taken from the Ubuntu system that builds the package
    "libX11.so.6", "libXau.so.6", "libXdmcp.so.6", "libXext.so.6", "libXft.so.2", "libXrender.so.1", "libXss.so.1",
    "libbrotlicommon.so.1", "libbrotlidec.so.1", "libbsd.so.0", "libbz2.so.1.0", "libcrypto.so.3", "libexpat.so.1",
    "libffi.so.8", "libfontconfig.so.1", "libfreetype.so.6", "libgcc_s.so.1", "liblzma.so.5", "libmd.so.0",
    "libpng16.so.16", "libssl.so.3", "libstdc++.so.6", "libtcl8.6.so", "libtk8.6.so", "libuuid.so.1", "libz.so.1"}
KNOWN_FONTS = {"DejaVuSansMono.ttf"}


def native_files(app: Path) -> tuple[list[Path], list[Path]]:
    """(native files outside the Python packages' own folders, all font files)"""
    files = [f for f in (app / "_internal").rglob("*") if f.is_file() and not f.is_symlink()]
    native = [f for f in files if re.search(r"\.(dll|pyd|so(\.[0-9.]+)?)$", f.name, re.I)
              and f.relative_to(app / "_internal").parts[0] not in PACKAGE_DIRS]
    return native, [f for f in files if f.suffix.lower() in (".ttf", ".otf", ".pfb", ".woff", ".woff2")]


def check_bundled(app: Path) -> None:
    native, fonts = native_files(app)
    known = (lambda n: KNOWN_WINDOWS.fullmatch(n)) if WINDOWS else (lambda n: n in SYSTEM_LINUX or KNOWN_LINUX.fullmatch(n))
    unknown = sorted({f.name for f in native if not known(f.name)} | {f.name for f in fonts if f.name not in KNOWN_FONTS})
    folders = {p.name for p in (app / "_internal").iterdir() if p.is_dir()}
    unknown += sorted(folders - PACKAGE_DIRS - {"barcode", "_tcl_data", "_tk_data", "tcl8", "lib-dynload"})
    if unknown:
        sys.exit("not in THIRD-PARTY-NOTICES.txt: " + ", ".join(unknown)
                 + "\nCheck the licence, add the notice and the licence text, then add the name in packaging/build.py")
    print(f"bundled parts: {len(native)} native files and {len(fonts)} fonts, all known", flush=True)


def collect_system_licenses(app: Path) -> None:
    """Linux: the licence text of every system library in the package, from the distribution's own
    package it came from, and where that package's source is."""
    lic = app / "licenses" / "system-libraries"
    lic.mkdir()
    rows = []
    for f in sorted(native_files(app)[0]):
        if f.name not in SYSTEM_LINUX:
            continue
        r = subprocess.run(["dpkg-query", "-S", f"*/{f.name}"], capture_output=True, text=True)
        owners = {line.split(":")[0] for line in r.stdout.splitlines() if line.endswith("/lib/x86_64-linux-gnu/" + f.name)}
        if len(owners) != 1:
            sys.exit(f"{f.name}: cannot tell which system package it comes from ({sorted(owners)}); build on Ubuntu or Debian")
        pkg = owners.pop()
        text = Path("/usr/share/doc") / pkg / "copyright"
        if not text.is_file():
            sys.exit(f"{f.name}: no licence text in {text}")
        shutil.copy(text, lic / f"{pkg}.txt")
        src, ver = subprocess.run(["dpkg-query", "-W", "-f=${source:Package} ${source:Version}\n", pkg], check=True,
                                  capture_output=True, text=True).stdout.splitlines()[0].split()
        rows.append(f"{f.name:<24}{pkg:<18}https://launchpad.net/ubuntu/+source/{src}/{ver}")
    common = Path("/usr/share/common-licenses")             # the full texts those files refer to
    for name in ("GPL-2", "GPL-3", "LGPL-2.1", "Apache-2.0"):
        shutil.copy(common / name, lic / f"{name}.txt")
    (lic / "SOURCES.txt").write_text(
        "System libraries in this package, unmodified, as built by Ubuntu.\n"
        "Library, Ubuntu package (its licence text is <package>.txt here), source code:\n\n"
        + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"system libraries: licence texts and sources of {len(rows)} files", flush=True)


def package_readme(v: str, cp: configparser.ConfigParser) -> str:
    p = cp["project"]
    lic = cp["license"]
    prereq = ("Everything is included, the barcode reader too: nothing else needs to be installed.\n"
              if WINDOWS else
              "Everything is included, the barcode reader too: nothing else needs to be installed.\n"
              "The window needs a desktop (X11 or Wayland); the command line works without one.\n")
    start = ("Start vcode2bar.exe (window) or vcode2bar-cli.exe (command line, e.g. 'vcode2bar-cli --help')."
             if WINDOWS else "Start ./vcode2bar (without arguments it opens the window; './vcode2bar --help' for the command line).")
    return (f"{p.get('name')} {v} - {p.get('description')}\n\n"
            f"{start}\n\n{prereq}\n"
            f"Licence: {lic.get('name')} - {lic.get('summary')} (see LICENSE and LICENSE.GPL)\n"
            f"Third-party components and their licences: THIRD-PARTY-NOTICES.txt and the licenses folder.\n"
            f"{p.get('copyright')}\nWebsite: {p.get('website')}\nContact: {p.get('contact')}\n")


# ---------------------------------------------------------------- tests of the built program
def smoke_test(app: Path, v: str, full_selftest: bool) -> None:
    cli = app / ("vcode2bar-cli.exe" if WINDOWS else "vcode2bar")
    # a packaged program ignores PYTHONIOENCODING and writes to a pipe in the system's encoding
    # (the ANSI code page on Windows, UTF-8 on Linux), as Python does: read it the same way

    def out(*args, rc=0) -> str:
        r = subprocess.run([str(cli), *args], capture_output=True, text=True, errors="replace", timeout=600)
        if r.returncode != rc:
            sys.exit(f"smoke test failed: {' '.join(args)} -> {r.returncode}\n{r.stdout}\n{r.stderr}")
        return r.stdout + r.stderr

    print("smoke tests:", flush=True)
    assert out("--version").strip() == f"vcode2bar {v}"
    about = out("--about", "--lang", "en")
    assert project()["license"]["name"] in about and project()["project"]["contact"] in about, about
    assert "zxing-cpp" in out("--licenses").lower()
    deps = out("--deps")
    print(deps)
    for name in ("python-barcode", "Pillow", "zxing-cpp", "pypdfium2"):
        assert any(line.startswith("OK") and name in line for line in deps.splitlines()), (name, deps)
    assert "4 883,15" in out("--decode", SAMPLE, "--lang", "en")
    with tempfile.TemporaryDirectory() as t:
        out(SAMPLE, "-o", str(Path(t) / "x"), "--format", "all", "--verify",       # render + read-back,
            "--qr", "Testi Oy")                                                    # EPC QR code too
        assert all((Path(t) / f).exists() for f in ("x.png", "x.svg", "x.pdf", "x_qr.png", "x_qr.svg"))
        found = out("--read", str(Path(t) / "x.pdf"), "--json")                    # PDFium + ZXing-C++
        assert SAMPLE in found, found
        found = out("--read", str(Path(t) / "x_qr.png"), "--json")                 # EPC QR code
        assert SAMPLE in found, found
    if full_selftest:
        print(out("--selftest", "1"))
    print("smoke tests passed", flush=True)


# ---------------------------------------------------------------- packages
def portable(app: Path, out: Path, v: str) -> Path:
    top = f"vcode2bar-{v}"
    if WINDOWS:
        dst = out / f"vcode2bar-{v}-{PLATFORM}-portable.zip"
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for f in sorted(app.rglob("*")):
                z.write(f, Path(top) / f.relative_to(app))
    else:
        dst = out / f"vcode2bar-{v}-{PLATFORM}-portable.tar.gz"
        with tarfile.open(dst, "w:gz", compresslevel=9) as tz:
            tz.add(app, arcname=top)
    return dst


def find_iscc() -> Path:
    for cand in (os.environ.get("ISCC"), shutil.which("ISCC"),
                 r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe"):
        if cand and Path(cand).is_file():
            return Path(cand)
    sys.exit("Inno Setup 6 (ISCC.exe) not found: install it, or set ISCC to its path")


def installer_windows(app: Path, out: Path, v: str) -> Path:
    p = project()["project"]
    run([find_iscc(), "/Q", f"/DAppVersion={v}", f"/DSourceDir={app}", f"/DOutputDir={out}", f"/DRepoDir={ROOT}",
         f"/DAppName={p['name']}", f"/DAppPublisher={p['owner']}", f"/DAppURL={p['website']}",
         f"/DAppWebURL={p['web_app']}", f"/DAppContact={p['contact']}", PKG / "windows" / "vcode2bar.iss"])
    return out / f"vcode2bar-{v}-{PLATFORM}-setup.exe"


def installer_linux(app: Path, out: Path, v: str) -> Path:
    dst = out / f"vcode2bar-{v}-{PLATFORM}-setup.sh"
    header = (PKG / "linux" / "setup-header.sh").read_text(encoding="utf-8").replace("@VERSION@", v)
    assert header.endswith("__PAYLOAD_BELOW__\n")
    with tempfile.TemporaryDirectory() as t:
        payload = Path(t) / "payload.tar.gz"
        with tarfile.open(payload, "w:gz", compresslevel=9) as tz:
            tz.add(app, arcname="vcode2bar")
        with open(dst, "wb") as f:
            f.write(header.encode("utf-8"))
            f.write(payload.read_bytes())
    dst.chmod(0o755)
    return dst


def trial_install_linux(setup: Path, v: str) -> None:
    with tempfile.TemporaryDirectory() as t:
        prefix = Path(t) / "prefix"
        run(["sh", setup, "--yes", "--no-prerequisites", "--prefix", prefix])
        exe = prefix / "bin" / "vcode2bar"
        r = subprocess.run([str(exe), "--version"], capture_output=True, text=True, check=True)
        assert r.stdout.strip() == f"vcode2bar {v}", r.stdout
        assert (prefix / "share" / "applications" / "vcode2bar.desktop").is_file()
        run(["sh", prefix / "share" / "vcode2bar" / "setup.sh", "--uninstall", "--prefix", prefix])
        assert not exe.exists() and not (prefix / "share" / "vcode2bar").exists()
    print("trial install and uninstall passed", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "packaging" / "out", help="output folder (absolute)")
    ap.add_argument("--selftest", action="store_true", help="also run the full built-in test suite in the build")
    ap.add_argument("--no-installer", action="store_true", help="portable package only")
    a = ap.parse_args()
    out = a.out.resolve()
    v = version()
    if out.exists():
        shutil.rmtree(out)                              # build output only, never sources
    out.mkdir(parents=True)
    work = out / "work"

    print(f"building vcode2bar {v} for {PLATFORM}", flush=True)
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--distpath", out / "dist",
         "--workpath", work, PKG / "vcode2bar.spec"])
    app = out / "dist" / "vcode2bar"
    for f in ("LICENSE", "LICENSE.GPL", "THIRD-PARTY-NOTICES.txt", "project.ini"):
        shutil.copy2(ROOT / f, app / f)
    shutil.copy2(PKG / "assets" / "vcode2bar.png", app / "vcode2bar.png")
    (app / "README.txt").write_text(package_readme(v, project()), encoding="utf-8")
    check_bundled(app)
    collect_licenses(app)
    smoke_test(app, v, a.selftest)

    made = [portable(app, out, v)]
    if not a.no_installer:
        made.append(installer_windows(app, out, v) if WINDOWS else installer_linux(app, out, v))
        if not WINDOWS:
            trial_install_linux(made[-1], v)
    sums = out / f"SHA256SUMS-{PLATFORM}.txt"
    sums.write_text("".join(f"{sha256(p)}  {p.name}\n" for p in made), encoding="utf-8")
    shutil.rmtree(work, ignore_errors=True)
    print("\nbuilt:")
    for p in made + [sums]:
        print(f"  {p.name}  ({p.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
