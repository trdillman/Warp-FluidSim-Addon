#!/usr/bin/env python3
"""Show any demo live: latest add-on in a temporary Blender profile, playing in the viewport.

One command builds the add-on from this checkout, installs it into a brand new
Blender profile (your normal profile is never touched), opens the demo, turns on
Live Simulation with cache playback off and the Liquid Deck on, and presses Play
in the 3D Viewport. The solver steps as the timeline plays; nothing is baked or
replayed from a cache.

    python tools/demos/live_demo.py --blender "C:/path/to/blender.exe" --demo dam_break
    python tools/demos/live_demo.py --blender ... --demo nets_showcase --build
    python tools/demos/live_demo.py --list

One saved Blender profile lives in the runtime folder (``blender-profile``), so
Blender settings persist between launches. The add-on in it is rebuilt from this
checkout, reinstalled and compared file by file on every launch. ``--fresh-profile``
uses a throwaway temporary profile instead (deleted when Blender closes;
``--keep-profile`` keeps it), as does a launch while another demo holds the saved one.
Warp is never downloaded here: it comes from the reusable runtime built once by
``tools/runtime/setup_warp_runtime.py`` (Warp 1.20 by default, ``--warp 1.19`` or
``FLUIDSIM_WARP_RUNTIME=1.19`` for the legacy release). The Warp kernel cache
lives in that runtime too, so kernels compile once and survive closing Blender.
Needs a CUDA GPU, like every FluidSim run.

Opt-in demos (``tsunami_parthenon``, ``upres_cove``) and the 1 mm hero of
``nets_showcase`` (``--preset hero``) are not tracked ``.blend`` files. Their scene
is built first with ``--build`` (or already exists). ``nets_showcase`` needs the
Surface Nets backend, which this script switches on; the tracked 2 mm draft plays
far faster than the 1 mm hero.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BOOT_SCRIPT = Path(__file__).resolve().with_name("live_demo_boot.py")
sys.path.insert(0, str(REPO))
try:
    from tools.runtime import warp_runtime
finally:
    sys.path.pop(0)
EXTENSION_ID = "fluidsim_warp"
REPOSITORY_ID = "fluidsim_live"
SAVED_PROFILE_NAME = "blender-profile"

SHIPPED = (
    "dam_break", "crown_splash", "paddle_stir", "chromatic_vortex",
    "buoyancy_ladder", "water_wheel", "viscosity_race", "deep_plunge",
    "capillary_droplet", "nets_showcase",
)
OPT_IN = ("tsunami_parthenon", "upres_cove", "milk_pour")
ALL_DEMOS = SHIPPED + OPT_IN

# Opt-in demos whose builder saves into demos/ rather than artifacts/review_demos.
SAVED_IN_DEMOS = ("tsunami_parthenon",)

# The Surface Nets backend is read from the environment when the solver is
# created and a .blend cannot store it. Keep these in step with
# tools/demos/nets_showcase.py (BACKEND_ENV / BACKEND).
# Walls the offline render shows as clear glass but the viewport draws solid; seen from the
# demo camera the front wall would hide the liquid. They stay colliders, drawn as wire.
# Keep in step with tools/demos/nets_showcase.py (GLASS_WALLS).
VIEWPORT_WIRE = {"nets_showcase": ("Nets Trough Front",)}

DEMO_ENV = {"nets_showcase": {"FLUIDSIM_SURFACE_BACKEND": "nets"}}


def demo_blend(demo: str, repo: Path = REPO, preset: str | None = None) -> Path:
    """Where a demo's .blend lives: tracked demos/, or the opt-in review folder.

    The tracked Nets Showcase is the 2 mm draft; the 1 mm hero is built on demand
    into the review folder (``--preset hero``).
    """
    if demo == "nets_showcase" and preset == "hero":
        return repo / "artifacts" / "review_demos" / f"{demo}.blend"
    if demo in SHIPPED or demo in SAVED_IN_DEMOS:
        return repo / "demos" / f"{demo}.blend"
    if demo in OPT_IN:
        return repo / "artifacts" / "review_demos" / f"{demo}.blend"
    raise ValueError(f"unknown demo {demo!r}; choose one of: {', '.join(ALL_DEMOS)}")


def host_platform_suffix() -> str:
    return "windows_x64" if os.name == "nt" else "linux_x64"


def blender_command(blender: Path, blend: Path, boot: Path,
                    warp_site: Path | None = None) -> list[str]:
    """Normal interactive start, offline. No --factory-startup: it would ignore the
    profile's preferences, which is where the installed extension is switched on.
    The runtime's Warp goes on the search path before the .blend is opened."""
    command = [str(blender), "--offline-mode"]
    if warp_site is not None:
        command += ["--python-expr", warp_first_expression(warp_site)]
    return [*command, str(blend), "--python", str(boot)]


def warp_first_expression(warp_site: Path) -> str:
    """Python that puts the launcher's Warp ahead of anything else Blender can import.

    A Blender install can carry its own (older) Warp in its site-packages, so that
    one wins unless ours is put in front. PYTHONPATH alone is not enough.
    """
    return f"import sys; sys.path.insert(0, {str(warp_site)!r})"


def build_builder_command(blender: Path, demo: str, warp_site: Path) -> list[str]:
    # --python-use-system-env also lets Blender's Python see PYTHONPATH.
    return [str(blender), "--python-use-system-env", "--background", "--factory-startup",
            "--offline-mode", "--python-expr", warp_first_expression(warp_site),
            "--python", str(REPO / "tools" / "demos" / "build_demo_scenes.py"), "--", demo]


def launch_environment(demo: str, profile: Path, config: Path, base=None,
                       runtime=None) -> dict[str, str]:
    """A profile-isolated environment for one demo. Installed add-on only: developer
    import overrides (PYTHONPATH and friends) are dropped so the temp install is what runs."""
    sys.path.insert(0, str(REPO))
    try:
        from tools.release.build_extension import _blender_process_environment
    finally:
        sys.path.pop(0)
    env = _blender_process_environment(
        dict(os.environ if base is None else base), profile_dir=profile)
    env.update(DEMO_ENV.get(demo, {}))
    env["FLUIDSIM_LIVE_DEMO_CONFIG"] = str(config)
    if runtime is not None:
        runtime.apply(env)  # settings stay in the temp profile; Warp and kernels persist
    return env


def builder_environment(build_profile: Path, base: dict[str, str], runtime) -> dict[str, str]:
    """Environment for the scene builder. It loads the add-on from source, which only
    finds Warp on PYTHONPATH, so the runtime's Warp goes there."""
    sys.path.insert(0, str(REPO))
    try:
        from tools.release import build_extension as be
    finally:
        sys.path.pop(0)
    build_profile.mkdir(parents=True, exist_ok=True)
    env = be._blender_process_environment(
        base, profile_dir=build_profile, allow_source_imports=True)
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(runtime.site) + (os.pathsep + existing if existing else "")
    runtime.apply(env)
    return env


def lock_profile(lock_path: Path):
    """Hold the saved profile for this launcher's lifetime; ``None`` if another has it.
    The operating system drops the lock when the process ends, however it ends."""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    handle = lock_path.open("a+b")
    try:
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        return None
    return handle


def stale_addon_files(package: Path, installed: Path) -> list[str]:
    """How the installed add-on differs from the package just built from this checkout."""
    with zipfile.ZipFile(package) as archive:
        wanted = {n: archive.read(n) for n in archive.namelist() if not n.endswith("/")}
    wrong = [name for name, data in wanted.items()
             if not (installed / name).is_file() or (installed / name).read_bytes() != data]
    wrong += [path.relative_to(installed).as_posix() for path in installed.rglob("*.py")
              if path.relative_to(installed).as_posix() not in wanted]
    return sorted(wrong)


def write_config(path: Path, *, demo: str, report: Path, profile: Path,
                 shading: str, camera_view: bool, warp_path: Path,
                 warp_version: str | None = None, quit_after: float | None = None,
                 quality: str | None = None) -> None:
    path.write_text(json.dumps({
        "demo": demo,
        "report": str(report),
        "profile": str(profile),
        "extension_id": EXTENSION_ID,
        "repository_id": REPOSITORY_ID,
        "shading": shading,
        "camera_view": camera_view,
        "warp_path": str(warp_path),
        "warp_version": warp_version,
        "quit_after_s": quit_after,
        "quality": quality,
        "viewport_wire": list(VIEWPORT_WIRE.get(demo, ())),
        "expected_env": DEMO_ENV.get(demo, {}),
    }, indent=2), encoding="utf-8")


def _run(command: list[str], env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, env=env, check=True, cwd=REPO)


def stage_addon(work: Path) -> Path:
    """Copy this checkout's add-on to build from, leaving behind local leftovers (an old
    wheels folder, build output, caches) that the extension builder rightly refuses."""
    source = work / "src"
    ignore = shutil.ignore_patterns(
        "wheels", "dist", "__pycache__", ".pytest_cache", ".ruff_cache")
    shutil.copytree(REPO / "fluidSim_warp_blender51", source / "fluidSim_warp_blender51",
                    ignore=ignore)
    shutil.copytree(REPO / "tools" / "release", source / "tools" / "release", ignore=ignore)
    return source / "fluidSim_warp_blender51"


def build_package(blender: Path, work: Path) -> Path:
    sys.path.insert(0, str(REPO))
    try:
        from tools.release import build_extension as be
    finally:
        sys.path.pop(0)
    packages = be.build(stage_addon(work), blender, work / "dist", run_python_checks=False,
                        demo_source=REPO / "demos")
    wanted = f"-{host_platform_suffix()}.zip"
    for package in packages:
        if str(package).endswith(wanted):
            return Path(package)
    raise RuntimeError(f"no {wanted} package among {[str(p) for p in packages]}")


def install_package(blender: Path, package: Path, profile: Path, env: dict[str, str]) -> None:
    """Install the zip into the temp profile's own extension repository and switch it on."""
    repo_dir = profile / "extension-repo"
    repo_dir.mkdir(parents=True, exist_ok=True)
    # A saved profile still holds the last launch's copy: remove it so nothing stale stays.
    if (repo_dir / EXTENSION_ID).exists():
        shutil.rmtree(repo_dir / EXTENSION_ID)
    prefix = [str(blender), "--background", "--offline-mode"]
    _run([*prefix, "--command", "extension", "repo-add", REPOSITORY_ID,
          "--name", "FluidSim Live Demo", "--directory", str(repo_dir), "--clear-all"], env)
    _run([*prefix, "--command", "extension", "install-file",
          "-r", REPOSITORY_ID, "-e", str(package)], env)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--blender", type=Path, help="blender executable")
    parser.add_argument("--demo", choices=ALL_DEMOS, help="demo to show")
    parser.add_argument("--list", action="store_true", help="list demos and exit")
    parser.add_argument("--warp", choices=warp_runtime.VERSIONS,
                        help="runtime Warp version (default: FLUIDSIM_WARP_RUNTIME, else 1.20)")
    parser.add_argument("--build", action="store_true",
                        help="build the opt-in demo's .blend first (or rebuild it)")
    parser.add_argument("--preset", choices=("hero", "draft"),
                        help="nets_showcase only: the 2 mm draft (default, tracked) or the "
                             "1 mm hero (built into artifacts/review_demos; ~1 frame a second)")
    parser.add_argument("--quality", choices=("DRAFT", "PREVIEW", "FINAL", "ULTRA"),
                        type=str.upper,
                        help="pick this Quality tier when the demo opens (its real-world cell size)")
    parser.add_argument("--shading", choices=("MATERIAL", "SOLID", "RENDERED"),
                        default="MATERIAL",
                        help="viewport shading; falls back to RENDERED then SOLID when this "
                             "Blender does not offer it (default MATERIAL)")
    parser.add_argument("--no-camera-view", action="store_true",
                        help="stay in the free viewport instead of looking through the camera")
    parser.add_argument("--fresh-profile", action="store_true",
                        help="use a throwaway temporary profile instead of the saved one")
    parser.add_argument("--keep-profile", action="store_true",
                        help="do not delete the temporary profile when Blender closes")
    parser.add_argument("--quit-after", type=float,
                        help="close Blender by itself after this many seconds of playback")
    parser.add_argument("--report", type=Path,
                        help="where Blender writes its live status JSON (default: in the profile)")
    parser.add_argument("--prepare-only", action="store_true",
                        help="build and install, then stop without opening Blender")
    args = parser.parse_args(argv)
    if args.list:
        return args
    if args.blender is None or args.demo is None:
        parser.error("--blender and --demo are required")
    if args.preset and args.demo != "nets_showcase":
        parser.error("--preset only applies to nets_showcase")
    return args


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.list:
        print("shipped:", " ".join(SHIPPED))
        print("opt-in (build with --build):", " ".join(OPT_IN))
        return 0
    blender = args.blender.resolve()
    blend = demo_blend(args.demo, preset=args.preset)
    try:
        runtime = warp_runtime.resolve(args.warp)
    except warp_runtime.WarpRuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"Warp runtime: {runtime.full_version} from {runtime.site}", flush=True)
    # Short path: Blender's Python on Windows struggles beyond MAX_PATH.
    scratch = Path(tempfile.mkdtemp(prefix="fsl-")).resolve()
    profile, lock = scratch, None
    try:
        if not args.fresh_profile:
            lock = lock_profile(runtime.root / f"{SAVED_PROFILE_NAME}.lock")
            if lock is None:
                print("another live demo is using the saved profile; using a temporary one",
                      flush=True)
            else:
                profile = (runtime.root / SAVED_PROFILE_NAME).resolve()
                profile.mkdir(parents=True, exist_ok=True)
        env = launch_environment(args.demo, profile, profile / "config.json", None, runtime)
        if args.build or (args.demo in OPT_IN and not blend.is_file()):
            build_env = dict(os.environ)
            build_env.update(DEMO_ENV.get(args.demo, {}))
            if args.demo == "nets_showcase":
                build_env["NETS_SHOWCASE_PRESET"] = args.preset or "draft"
                # The tracked copy is the draft; the hero is built beside it, untracked.
                # Set both ways so a value inherited from the shell cannot mismatch the preset.
                build_env["NETS_SHOWCASE_SHIP"] = "1" if (args.preset or "draft") == "draft" else "0"
            builder_env = builder_environment(scratch / "build", build_env, runtime)
            _run(build_builder_command(blender, args.demo, runtime.site), builder_env)
        if not blend.is_file():
            print(f"error: {blend} does not exist. "
                  f"Run again with --build to create it.", file=sys.stderr)
            return 2
        package = build_package(blender, scratch)
        install_package(blender, package, profile, env)
        wrong = stale_addon_files(package, profile / "extension-repo" / EXTENSION_ID)
        if wrong:
            print(f"error: the installed add-on does not match this checkout: {wrong[:5]}",
                  file=sys.stderr)
            return 2
        report = args.report.resolve() if args.report else (profile / "live_status.json")
        report.parent.mkdir(parents=True, exist_ok=True)
        # A saved profile keeps the last run's status; never let it pass for this one.
        report.write_text(json.dumps({"stage": "launching", "ok": False}), encoding="utf-8")
        write_config(profile / "config.json", demo=args.demo, report=report, profile=profile,
                     shading=args.shading, camera_view=not args.no_camera_view,
                     warp_path=runtime.site, warp_version=runtime.full_version,
                     quit_after=args.quit_after, quality=args.quality)
        print(f"profile: {profile}\nstatus file: {report}", flush=True)
        if args.prepare_only:
            args.keep_profile = True
            return 0
        started = time.time()
        result = subprocess.run(blender_command(blender, blend, BOOT_SCRIPT, runtime.site),
                                env=env, cwd=REPO, check=False)
        print(f"Blender closed after {time.time() - started:.0f} s", flush=True)
        return result.returncode
    finally:
        try:
            if args.keep_profile and profile == scratch:
                print(f"kept temporary profile: {scratch}")
            else:
                shutil.rmtree(scratch, ignore_errors=True)
        finally:
            if lock is not None:
                lock.close()


if __name__ == "__main__":
    raise SystemExit(main())
