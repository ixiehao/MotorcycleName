#!/usr/bin/env python3
"""Validate the database, check generated files and prepare the Pages artifact."""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from check_pages import readback, site_manifest

ROOT = Path(__file__).resolve().parents[1]
DIST_FILES = ("motorcycle-names-database.json", "motorcycle-names-database.md")


def run(*command):
    print("+", " ".join(map(str, command)), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def python_script(name, *args):
    run(sys.executable, "-B", ROOT / "scripts" / name, *args)


def prepare_site(database, destination):
    shutil.copytree(ROOT / "website", destination, ignore=shutil.ignore_patterns(".DS_Store"))
    data = destination / "data"
    data.mkdir(exist_ok=True)
    shutil.copyfile(database, data / DIST_FILES[0])
    python_script("build_pages_preview.py", database, data / "motorcycle-names-preview.json")
    python_script("build_pages_languages.py", destination)


def maintain(mode, site_directory):
    if site_directory is not None and (site_directory.exists() or site_directory.is_symlink()):
        raise ValueError(f"Site directory already exists: {site_directory}. Choose a fresh directory.")

    python_script("validate.py")
    run(sys.executable, "-B", "-m", "unittest", "discover", "-s", "scripts", "-p", "test_*.py")
    for name in ("app.js", "promotion.js"):
        run("node", "--check", ROOT / "website" / name)

    with tempfile.TemporaryDirectory(prefix="motorcycle-maintain-") as temporary:
        temporary = Path(temporary)
        generated = temporary / "dist"
        python_script("build.py", "--out-dir", generated)
        changed = [
            name for name in DIST_FILES
            if not (ROOT / "dist" / name).is_file()
            or (ROOT / "dist" / name).read_bytes() != (generated / name).read_bytes()
        ]
        if changed and mode != "build":
            raise ValueError("Missing or stale dist files: " + ", ".join(changed)
                             + ". Run python3 scripts/maintain.py build after reviewing data/.")

        site = temporary / "site"
        prepare_site(generated / DIST_FILES[0], site)

        if mode == "build":
            (ROOT / "dist").mkdir(exist_ok=True)
            for name in changed:
                shutil.copyfile(generated / name, ROOT / "dist" / name)
                print(f"[OK] Updated dist/{name}")
        if site_directory is not None:
            shutil.copytree(site, site_directory)
            print(f"[OK] Prepared {site_directory}")
        if mode == "readback" and not readback(site_manifest(site)):
            raise ValueError("Public Pages readback did not match the verified site")
        if mode == "preview":
            print("Serving http://127.0.0.1:8000/ (Ctrl+C to stop)", flush=True)
            run(sys.executable, "-B", "-m", "http.server", "8000",
                "--bind", "127.0.0.1", "--directory", site)

    print("[OK] Data validation, regression tests, generated files and Pages build passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "build", "preview", "readback"),
                        help="check dist, rebuild dist, preview the site, or verify the public site")
    parser.add_argument("--site-dir", type=Path,
                        help="optionally copy the verified Pages site to a new directory")
    args = parser.parse_args()
    try:
        # Preview and readback use the same freshness requirement as check.
        if args.mode in ("preview", "readback") and args.site_dir is not None:
            parser.error("--site-dir is only available with check or build")
        maintain(args.mode, args.site_dir)
    except KeyboardInterrupt:
        if args.mode == "preview":
            return 0
        return 130
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"[FAIL] {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
