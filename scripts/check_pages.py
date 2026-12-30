#!/usr/bin/env python3
"""Fingerprint a verified Pages directory and check the public responses."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import time
from urllib.parse import quote

from build_pages_languages import SITE

RETRY_DELAYS = (0, 2, 4, 8, 16)


def site_manifest(directory):
    directory = Path(directory)
    if not (directory / "index.html").is_file():
        raise ValueError(f"Missing index.html in {directory}")
    manifest = {
        path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(directory.rglob("*")) if path.is_file()
    }
    manifest[""] = manifest["index.html"]  # Also check the actual public homepage URL.
    return manifest


def validate_manifest(manifest):
    if not isinstance(manifest, dict) or "index.html" not in manifest or manifest.get("") != manifest["index.html"]:
        raise ValueError("Expected site file hashes and a matching homepage hash")
    for path, digest in manifest.items():
        relative = PurePosixPath(path)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Invalid site path: {path}")
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"Invalid SHA-256 for {path or '/'}")


def check_file(path, expected):
    url = SITE + quote(path, safe="/")
    command = [
        "curl", "--silent", "--show-error", "--location", "--proto", "=https",
        "--proto-redir", "=https", "--connect-timeout", "8", "--max-time", "15",
        "--header", "Cache-Control: no-cache", "--user-agent", "MotorcycleName Pages verification",
        "--write-out", "\n%{http_code}\t%{url_effective}", url,
    ]
    try:
        result = subprocess.run(command, capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as error:
        return str(error)
    if result.returncode:
        return result.stderr.decode(errors="replace").strip() or f"curl exit {result.returncode}"
    try:
        body, metadata = result.stdout.rsplit(b"\n", 1)
        status, effective = metadata.decode().split("\t", 1)
    except ValueError:
        return "Missing or invalid HTTP response metadata"
    if status != "200" or effective != url:
        return f"HTTP {status}, effective URL {effective}"
    actual = hashlib.sha256(body).hexdigest()
    if actual != expected:
        return f"SHA-256 mismatch: expected {expected}, got {actual}"
    return None


def readback(manifest):
    validate_manifest(manifest)
    pending = dict(manifest)
    for delay in RETRY_DELAYS:
        if delay:
            time.sleep(delay)
        with ThreadPoolExecutor(max_workers=4) as executor:
            failures = list(executor.map(check_file, pending.keys(), pending.values()))
        next_pending = {}
        for (path, expected), error in zip(pending.items(), failures):
            if error is None:
                print(f"[OK] {path or '/'} HTTP 200 SHA-256 {expected}", flush=True)
            else:
                print(f"[RETRY] {path or '/'}: {error}", flush=True)
                next_pending[path] = expected
        pending = next_pending
        if not pending:
            break
    print(f"Published Pages matched: {len(manifest) - len(pending)}/{len(manifest)}", flush=True)
    if pending:
        print("[FAIL] Unverified pages: " + ", ".join(path or "/" for path in pending), file=sys.stderr)
    return not pending


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser("manifest", help="Print the verified site file hashes as JSON")
    capture.add_argument("site_dir", type=Path)
    commands.add_parser("readback", help="Read a JSON manifest from stdin and verify the public website")
    args = parser.parse_args()
    try:
        if args.command == "manifest":
            print(json.dumps(site_manifest(args.site_dir), separators=(",", ":")))
            return 0
        return 0 if readback(json.load(sys.stdin)) else 1
    except (ValueError, OSError) as error:
        print(f"[FAIL] {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
