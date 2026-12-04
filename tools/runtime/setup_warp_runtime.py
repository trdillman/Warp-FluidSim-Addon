#!/usr/bin/env python3
"""Build the reusable Warp runtime once. No launcher or test ever calls this.

Each version is taken from copies already on disk, and only ``--download`` may
touch the network::

    python tools/runtime/setup_warp_runtime.py \
        --from-site <venv>/Lib/site-packages --wheel <file holding the wheel>

``--from-site`` copies an installed Warp (the source is never modified).
``--wheel`` is a wheel file under any name (a pip cache entry works): it is kept
in ``wheels/``, used to verify a copy of the same version, or unpacked when no
site copy was given.
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.runtime import warp_runtime as rt

LOCK_PATH = rt.REPO / "tools" / "release" / "wheels.lock.json"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _record_hash(path: Path) -> str:
    raw = hashlib.sha256(path.read_bytes()).digest()
    return "sha256=" + base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _record_rows(text: str) -> list[tuple[str, str]]:
    """``(path, hash)`` for the hashed package and metadata files of a RECORD."""
    rows = []
    for row in csv.reader(io.StringIO(text)):
        if len(row) >= 2 and row[1] and row[0].split("/")[0].startswith("warp"):
            rows.append((row[0], row[1]))
    return rows


def _verify_tree(root: Path, rows: list[tuple[str, str]], what: str) -> int:
    for name, expected in rows:
        path = root / name
        if not path.is_file() or _record_hash(path) != expected:
            raise rt.WarpRuntimeError(f"{what}: {name} is missing or does not match")
    return len(rows)


def _dist_info(names: list[str]) -> tuple[str, str]:
    """``(dist-info folder, full version)`` of the warp_lang metadata in ``names``."""
    for name in names:
        if name.startswith("warp_lang-") and name.endswith(".dist-info"):
            return name, name[len("warp_lang-"):-len(".dist-info")]
    raise rt.WarpRuntimeError("no warp_lang metadata found")


def inspect_site(site: Path) -> dict:
    info, version = _dist_info([p.name for p in site.iterdir()])
    return {"kind": "site-packages", "path": site, "info": info, "version": version}


def inspect_wheel(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        tops = sorted({name.split("/")[0] for name in archive.namelist()})
        info, version = _dist_info(tops)
        meta = archive.read(f"{info}/WHEEL").decode("utf-8")
        record = archive.read(f"{info}/RECORD").decode("utf-8")
    tag = next(line.split(":", 1)[1].strip() for line in meta.splitlines()
               if line.startswith("Tag:"))
    return {"kind": "wheel", "path": path, "info": info, "version": version,
            "name": f"warp_lang-{version}-{tag}.whl", "rows": _record_rows(record)}


def _check_lock(wheel: dict, digest: str) -> None:
    """A wheel the release lock names must match the locked checksum."""
    locked = json.loads(LOCK_PATH.read_text(encoding="utf-8"))["files"].get(wheel["name"])
    if locked and locked["sha256"] != digest:
        raise rt.WarpRuntimeError(f"{wheel['name']} does not match the release lock")


def build_version(root: Path, version: str, site: dict | None, wheel: dict | None) -> dict:
    """Assemble ``warp-<version>`` beside its final place, verify, then swap it in."""
    target = root / f"warp-{version}"
    staging = root / f"warp-{version}.partial"
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__")
    if site:
        for name in ("warp", site["info"]):
            shutil.copytree(site["path"] / name, staging / name, ignore=ignore)
    else:
        with zipfile.ZipFile(wheel["path"]) as archive:
            archive.extractall(staging)
    record = (staging / (site or wheel)["info"] / "RECORD").read_text(encoding="utf-8")
    # An installer rewrites its own metadata, so the code is checked file by file.
    code = [row for row in _record_rows(record) if row[0].startswith("warp/")]
    checked = _verify_tree(staging, code, f"Warp {version} copy")
    entry = {
        "version": (site or wheel)["version"],
        "source_kind": "site-packages" if site else "wheel",
        "source": str((site or wheel)["path"]),
        "files_verified": checked,
        "wheel": None,
        "wheel_sha256": None,
    }
    if wheel:
        _verify_tree(staging, [r for r in wheel["rows"] if r[0].startswith("warp/")],
                     f"Warp {version} copy against {wheel['name']}")
        digest = _sha256(wheel["path"])
        _check_lock(wheel, digest)
        kept = root / "wheels" / wheel["name"]
        kept.parent.mkdir(parents=True, exist_ok=True)
        if not kept.is_file() or _sha256(kept) != digest:
            shutil.copyfile(wheel["path"], kept)
        entry.update(wheel=wheel["name"], wheel_sha256=digest,
                     wheel_source=str(wheel["path"]))
    shutil.rmtree(target, ignore_errors=True)
    staging.rename(target)
    return entry


def download(version: str, into: Path) -> Path:
    """The only network access in the project's launch tooling, and only on request."""
    subprocess.run([sys.executable, "-m", "pip", "download", f"warp-lang=={version}.0",
                    "--no-deps", "--only-binary=:all:", "-d", str(into)], check=True)
    return next(into.glob(f"warp_lang-{version}.*.whl"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, help="runtime folder (default: the shared one)")
    parser.add_argument("--from-site", type=Path, action="append", default=[])
    parser.add_argument("--wheel", type=Path, action="append", default=[])
    parser.add_argument("--download", action="store_true",
                        help="download any version that no --from-site or --wheel provides")
    args = parser.parse_args(argv)
    root = (args.root or rt.runtime_root()).resolve()
    manifest_path = root / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        manifest = {"default": rt.DEFAULT_VERSION, "versions": {}}
    short = lambda item: ".".join(item["version"].split(".")[:2])
    sites = {short(s): s for s in map(inspect_site, (p.resolve() for p in args.from_site))}
    wheels = {short(w): w for w in map(inspect_wheel, (p.resolve() for p in args.wheel))}
    missing = []
    with tempfile.TemporaryDirectory() as scratch:
        for version in rt.VERSIONS:
            site, wheel = sites.get(version), wheels.get(version)
            if not site and not wheel:
                if version in manifest["versions"] and (root / f"warp-{version}" / "warp").is_dir():
                    print(f"Warp {version}: already present")
                    continue
                if not args.download:
                    missing.append(version)
                    continue
                wheel = inspect_wheel(download(version, Path(scratch)))
            root.mkdir(parents=True, exist_ok=True)
            entry = build_version(root, version, site, wheel)
            manifest["versions"][version] = entry
            temporary = manifest_path.with_name("manifest.json.tmp")
            temporary.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            temporary.replace(manifest_path)
            print(f"Warp {entry['version']}: copied from {entry['source']} "
                  f"({entry['files_verified']} files verified)")
    print(f"runtime folder: {root}")
    if missing:
        print(f"error: no source for Warp {', '.join(missing)}; pass --from-site or --wheel, "
              "or --download to fetch it.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except rt.WarpRuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
