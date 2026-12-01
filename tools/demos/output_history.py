"""Retain earlier demo outputs when a new attempt replaces them."""

from pathlib import Path
import os
import tempfile


def archive_outputs(root, paths):
    """Move existing outputs into a unique sibling history, preserving relative paths.

    A failed attempt leaves old outputs recoverable and cannot make a stale manifest
    look like the new attempt succeeded. All moves stay on the same filesystem.
    """
    root = Path(root).resolve()
    existing = [Path(p) for p in paths if Path(p).exists()]
    if not existing:
        return None
    relatives = [p.resolve().relative_to(root) for p in existing]
    history = root / '.output-history'
    history.mkdir(parents=True, exist_ok=True)
    destination = Path(tempfile.mkdtemp(prefix='run-', dir=history))
    for source, relative in zip(existing, relatives):
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(source, target)
    return destination
