"""The one reusable Warp runtime on this machine. Nothing in this module downloads.

Layout, under ``<main checkout>/.runtime`` (git-ignored, shared by every worktree)::

    manifest.json
    warp-1.20/   site-packages style folder holding warp/ and its dist-info (default)
    warp-1.19/   the same for the legacy release
    wheels/      the wheel files the copies were verified against
    kc/          Warp kernel cache; Warp adds its own version folder inside

Build it once with ``tools/runtime/setup_warp_runtime.py``.

``FLUIDSIM_WARP_RUNTIME`` picks the version (``1.20`` or ``1.19``);
``FLUIDSIM_WARP_RUNTIME_DIR`` moves the folder. A checkout that is not a worktree
of the one holding the runtime can name it in a ``.runtime-path`` file instead (one
line, the folder path; git-ignored).
"""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Mapping, MutableMapping
from dataclasses import dataclass, replace
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VERSIONS = ("1.20", "1.19")
DEFAULT_VERSION = "1.20"
VERSION_ENV = "FLUIDSIM_WARP_RUNTIME"
DIR_ENV = "FLUIDSIM_WARP_RUNTIME_DIR"
RUNTIME_DIR_NAME = ".runtime"
POINTER_NAME = ".runtime-path"
SETUP_SCRIPT = Path("tools") / "runtime" / "setup_warp_runtime.py"


class WarpRuntimeError(RuntimeError):
    """The runtime, or the requested version of it, is not available. One line."""


def main_checkout(repo: Path = REPO) -> Path:
    """The checkout that owns ``.git``, so linked worktrees share one runtime."""
    dot_git = Path(repo) / ".git"
    if not dot_git.is_file():
        return Path(repo)
    text = dot_git.read_text(encoding="utf-8").strip()
    if not text.startswith("gitdir:"):
        return Path(repo)
    git_dir = Path(text[len("gitdir:"):].strip())
    if not git_dir.is_absolute():
        git_dir = Path(repo) / git_dir
    common_file = git_dir / "commondir"
    if not common_file.is_file():
        return Path(repo)
    common = (git_dir / common_file.read_text(encoding="utf-8").strip()).resolve()
    return common.parent if common.name == ".git" else Path(repo)


def pointer_target(repo: Path = REPO) -> Path | None:
    """The folder a ``.runtime-path`` file in this or the main checkout names."""
    for folder in dict.fromkeys((Path(repo), main_checkout(repo))):
        try:
            text = (folder / POINTER_NAME).read_text(encoding="utf-8-sig").strip()
        except OSError:
            continue
        if text:
            return (folder / text).resolve()  # an absolute path replaces the folder
    return None


def runtime_root(environ: Mapping[str, str] | None = None, repo: Path = REPO) -> Path:
    environ = os.environ if environ is None else environ
    override = str(environ.get(DIR_ENV, "")).strip()
    if override:
        return Path(override).resolve()
    return pointer_target(repo) or main_checkout(repo) / RUNTIME_DIR_NAME


def selected_version(requested: str | None = None,
                     environ: Mapping[str, str] | None = None) -> str:
    environ = os.environ if environ is None else environ
    value = str(requested or environ.get(VERSION_ENV, "") or DEFAULT_VERSION).strip()
    short = ".".join(value.split(".")[:2])
    if short not in VERSIONS:
        raise WarpRuntimeError(
            f"unknown Warp runtime {value!r}; choose one of: {', '.join(VERSIONS)}")
    return short


@dataclass(frozen=True)
class WarpRuntime:
    version: str
    full_version: str
    root: Path
    site: Path
    # Set when another add-on had already imported this same Warp release: the
    # site-packages folder that copy came from, which stays the one in use.
    shared_from: Path | None = None

    @property
    def kernel_cache(self) -> Path:
        return self.root / "kc"

    def apply(self, env: MutableMapping[str, str]) -> MutableMapping[str, str]:
        """Point a child process environment at this runtime and its kernel cache."""
        self.kernel_cache.mkdir(parents=True, exist_ok=True)
        env["WARP_CACHE_PATH"] = str(self.kernel_cache)
        env[VERSION_ENV] = self.version
        env[DIR_ENV] = str(self.root)
        return env


def resolve(requested: str | None = None, environ: Mapping[str, str] | None = None,
            repo: Path = REPO) -> WarpRuntime:
    """The requested runtime, or a one-line error saying how to build it."""
    version = selected_version(requested, environ)
    root = runtime_root(environ, repo)
    site = root / f"warp-{version}"
    problem = WarpRuntimeError(
        f"Warp runtime {version} is missing from {root}; build it once with: "
        f'python "{Path(repo) / SETUP_SCRIPT}"')
    try:
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        full_version = str(manifest["versions"][version]["version"])
    except (OSError, ValueError, KeyError, TypeError):
        raise problem from None
    if not (site / "warp" / "__init__.py").is_file():
        raise problem
    return WarpRuntime(version, full_version, root, site)


def _module_version(module) -> str:
    version = getattr(module, "__version__", "") or getattr(
        getattr(module, "config", None), "version", "")
    return str(version or "")


def activate_in_process(requested: str | None = None) -> WarpRuntime | None:
    """For tests and scripts that import Warp themselves.

    Puts the runtime first on ``sys.path`` and points the kernel cache at it. A
    machine that has no runtime folder at all (CI, a cloud node) and did not ask
    for one keeps whatever Warp it has installed, and ``None`` is returned.

    If Warp is already imported from elsewhere (in Blender, usually by another
    add-on), the same release is kept and reported in ``shared_from``; any other
    release raises a one-line error that names both versions.
    """
    asked = (requested or os.environ.get(VERSION_ENV) or os.environ.get(DIR_ENV)
             or pointer_target())
    if not asked and not runtime_root().is_dir():
        return None
    runtime = resolve(requested)
    loaded = sys.modules.get("warp")
    if loaded is not None:
        origin = Path(str(getattr(loaded, "__file__", ""))).resolve()
        if runtime.site.resolve() not in origin.parents:
            found = _module_version(loaded)
            if found == runtime.full_version:
                # In an everyday Blender profile another add-on often imports Warp
                # first, from the extensions folder Blender shares between add-ons.
                # A process holds one ``warp``; this is the same release, so keep
                # it and leave sys.path and its kernel cache as they are.
                return replace(runtime, shared_from=origin.parent.parent)
            raise WarpRuntimeError(
                f"Warp {found or '(unknown version)'} is already imported from "
                f"{origin.parent}, most likely by another Blender add-on; the "
                f"{runtime.version} runtime needs Warp {runtime.full_version}. Turn "
                f"off the add-ons that ship a different Warp and restart Blender, "
                f"or start Blender with --factory-startup and a private "
                f"BLENDER_USER_EXTENSIONS directory (--factory-startup alone "
                f"deletes your installed extensions' wheels)")
    if str(runtime.site) in sys.path:
        sys.path.remove(str(runtime.site))
    sys.path.insert(0, str(runtime.site))
    runtime.apply(os.environ)
    return runtime
