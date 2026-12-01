"""Retain earlier demo outputs when a new attempt replaces them."""

import os
import tempfile
from pathlib import Path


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


def archive_nets_build_outputs(out_dir, review_dir):
    """Keep shipped and opt-in builds' prior scene, metadata and actual preview."""
    out = Path(out_dir)
    review = Path(review_dir)
    archive_outputs(out, [out / 'nets_showcase.blend', out / 'nets_showcase' / 'meta.json'])
    archive_outputs(review, [review / 'nets_showcase_preview.png'])
