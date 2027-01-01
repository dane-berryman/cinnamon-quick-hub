# SPDX-License-Identifier: GPL-2.0-or-later

"""Build a Cinnamon Spices submission tree and its install ZIP."""

import argparse
import json
from pathlib import Path
from shutil import copy2, copytree, ignore_patterns
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Directory for the submission tree and ZIP")
    output = parser.parse_args().output
    root = Path(__file__).resolve().parent.parent

    applet_dir, = (entry.parent for entry in root.glob("*/applet.js"))
    uuid = json.loads((applet_dir / "metadata.json").read_text(encoding="utf-8"))["uuid"]
    if uuid != applet_dir.name:
        parser.error("The metadata UUID must match the applet directory")

    submission = output / uuid
    archive_path = output / f"{uuid}.zip"
    if submission.exists() or archive_path.exists():
        parser.error("The submission tree or ZIP already exists. Choose a fresh output directory.")

    payload = submission / "files" / uuid
    copytree(applet_dir, payload, ignore=ignore_patterns("__pycache__", "*.pyc"))
    for name in ("README.md", "info.json"):
        copy2(root / "spices" / name, submission / name)
    copy2(root / "screenshots" / "quick-settings.png", submission / "screenshot.png")

    with ZipFile(archive_path, "x", compression=ZIP_DEFLATED) as archive:
        for path in sorted(payload.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(payload.parent))

    print(submission)
    print(archive_path)


if __name__ == "__main__":
    main()
