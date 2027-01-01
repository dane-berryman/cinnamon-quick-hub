# SPDX-License-Identifier: GPL-2.0-or-later

"""Build a native package or release archives from the Cinnamon Spices payload."""

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import sys
import tarfile
import tempfile


ROOT = Path(__file__).resolve().parent.parent
PACKAGING = ROOT / "packaging"
NAME = "cinnamon-quick-hub"
URL = "https://github.com/dane-berryman/cinnamon-quick-hub"


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def write_guard(path, invocation):
    guard = (PACKAGING / "check-system-install.sh").read_text(encoding="utf-8")
    path.write_text(guard + "\n" + invocation + "\n", encoding="utf-8")
    path.chmod(0o755)


def native_payload(root, source, format_name):
    destination = root / "usr/share/cinnamon/applets" / source.name
    copytree(source, destination)
    (destination / f".cinnamon-quick-hub-{format_name}").touch()


def install_checker(destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    copy2(PACKAGING / "cinnamon-quick-hub-check", destination)
    destination.chmod(0o755)


def build_deb(version, cinnamon, payload, work, output):
    root = work / "deb"
    control = root / "DEBIAN"
    control.mkdir(parents=True)
    native_payload(root, payload, "deb")
    install_checker(root / "usr/bin/cinnamon-quick-hub-check")
    (control / "control").write_text(
        f"Package: {NAME}\nVersion: {version}-1\nArchitecture: all\n"
        "Maintainer: Dane Berryman <64777021+dane-berryman@users.noreply.github.com>\n"
        f"Depends: cinnamon (>= {cinnamon})\n"
        "Section: x11\nPriority: optional\n"
        f"Homepage: {URL}\n"
        "Description: Quick settings for the Cinnamon desktop\n"
        " A panel applet for network, sound, display, and power controls.\n",
        encoding="utf-8",
    )
    write_guard(control / "preinst", f'check_system_install "${{DPKG_ROOT:-}}" "{payload.name}" deb')
    docs = root / "usr/share/doc" / NAME
    docs.mkdir(parents=True)
    (docs / "copyright").write_bytes(
        (payload / "NOTICE").read_bytes() + b"\n" + (payload / "LICENSE").read_bytes()
    )
    run("dpkg-deb", "--root-owner-group", "--build", root, output / f"{NAME}_{version}-1_all.deb")


def tar_payload(payload, destination):
    with tarfile.open(destination, "w:gz") as archive:
        archive.add(payload, arcname=payload.name)


def build_rpm(version, cinnamon, payload, work, output):
    sources = work / "SOURCES"
    sources.mkdir()
    tar_payload(payload, sources / "cinnamon-quick-hub-payload.tar.gz")
    write_guard(sources / "preinstall.sh", f'check_system_install "" "{payload.name}" rpm')
    install_checker(sources / "cinnamon-quick-hub-check")
    run(
        "rpmbuild", "-bb",
        "--define", f"_topdir {work}",
        "--define", f"_rpmdir {output}",
        "--define", f"quickhub_version {version}",
        "--define", f"quickhub_uuid {payload.name}",
        "--define", f"quickhub_cinnamon {cinnamon}",
        PACKAGING / "rpm/cinnamon-quick-hub.spec",
    )
    rpm_dir = output / "noarch"
    (rpm_dir / f"{NAME}-{version}-1.noarch.rpm").rename(output / f"{NAME}-{version}-1.noarch.rpm")
    rpm_dir.rmdir()


def build_arch(version, cinnamon, payload, work, output):
    source = work / "cinnamon-quick-hub-payload.tar.gz"
    tar_payload(payload, source)
    copy2(PACKAGING / "arch/PKGBUILD", work / "PKGBUILD")
    checker = work / "cinnamon-quick-hub-check"
    install_checker(checker)
    with source.open("rb") as f:
        checksum = hashlib.file_digest(f, "sha256").hexdigest()
    env = {
        **os.environ,
        "PKGDEST": str(output),
        "QUICK_HUB_VERSION": version,
        "QUICK_HUB_UUID": payload.name,
        "QUICK_HUB_CINNAMON": cinnamon,
        "QUICK_HUB_PAYLOAD_SHA256": checksum,
        "QUICK_HUB_CHECKER_SHA256": hashlib.sha256(checker.read_bytes()).hexdigest(),
    }
    run("makepkg", "--nodeps", "--noconfirm", "--nocolor", cwd=work, env=env)


def build_archives(version, submission, standalone, output):
    copy2(standalone, output / f"{NAME}-{version}.zip")
    with tarfile.open(output / f"{NAME}-{version}-spices.tar.gz", "w:gz") as archive:
        archive.add(submission, arcname=submission.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("format", choices=("archives", "deb", "rpm", "arch"))
    parser.add_argument("version", help="Release version, without the v prefix")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}", args.version):
        parser.error("Version must be MAJOR.MINOR.PATCH without leading zeroes")

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="quick-hub-packaging-") as directory:
        work = Path(directory)
        staging = work / "spices"
        run(sys.executable, ROOT / "spices/build.py", staging)
        submission, = (path for path in staging.iterdir() if path.is_dir())
        payload = submission / "files" / submission.name
        metadata = json.loads((payload / "metadata.json").read_text(encoding="utf-8"))
        versions = metadata["cinnamon-version"]
        if not versions or any(not re.fullmatch(r"[0-9]+\.[0-9]+", item) for item in versions):
            parser.error("Expected Cinnamon major.minor versions in the applet metadata")
        cinnamon = min(versions, key=lambda item: tuple(map(int, item.split("."))))

        if args.format == "archives":
            build_archives(args.version, submission, staging / f"{submission.name}.zip", output)
        else:
            build = {"deb": build_deb, "rpm": build_rpm, "arch": build_arch}[args.format]
            build(args.version, cinnamon, payload, work, output)


if __name__ == "__main__":
    main()
