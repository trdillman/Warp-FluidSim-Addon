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

The temporary profile is deleted when Blender closes (``--keep-profile`` keeps it).
The extension needs the certified Warp; it is fetched once (checksum locked) into
the temporary profile, the same way the release smoke test does it.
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
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BOOT_SCRIPT = Path(__file__).resolve().with_name("live_demo_boot.py")
EXTENSION_ID = "fluidsim_warp"
REPOSITORY_ID = "fluidsim_live"

SHIPPED = (
    "dam_break", "crown_splash", "paddle_stir", "chromatic_vortex",
    "buoyancy_ladder", "water_wheel", "viscosity_race", "deep_plunge",
    "capillary_droplet", "nets_showcase",
)
OPT_IN = ("tsunami_parthenon", "upres_cove")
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


def blender_command(blender: Path, blend: Path, boot: Path) -> list[str]:
    """Normal interactive start, offline. No --factory-startup: it would ignore the
    profile's preferences, which is where the installed extension is switched on."""
    return [str(blender), "--offline-mode", str(blend), "--python", str(boot)]


def warp_first_expression(warp_site: Path) -> str:
    """Python that puts the launcher's Warp ahead of anything else Blender can import.

    A Blender install can carry its own (older) Warp in its site-packages, and the
    add-on only appends its certified copy to the search path, so the older one wins
    unless ours is put in front. PYTHONPATH alone is not enough.
    """
    return f"import sys; sys.path.insert(0, {str(warp_site)!r})"


def warp_site_for(profile: Path) -> Path:
    """Where the installed extension keeps its Warp inside the temporary profile."""
    return profile / "extensions" / ".user" / REPOSITORY_ID / EXTENSION_ID / ".local"


def build_builder_command(blender: Path, demo: str, warp_site: Path) -> list[str]:
    # --python-use-system-env also lets Blender's Python see PYTHONPATH.
    return [str(blender), "--python-use-system-env", "--background", "--factory-startup",
            "--offline-mode", "--python-expr", warp_first_expression(warp_site),
            "--python", str(REPO / "tools" / "demos" / "build_demo_scenes.py"), "--", demo]


def provision_warp(target: Path, attempts: int = 3, pause: float = 5.0) -> None:
    """Unpack the locked Warp, retrying: the ~135 MB download can time out near the end."""
    sys.path.insert(0, str(REPO))
    try:
        from tools.release import build_extension as be
    finally:
        sys.path.pop(0)
    sys.path.insert(0, str(be.TOOL_ROOT))
    try:
        import fetch_warp_wheels
    finally:
        sys.path.pop(0)
    for attempt in range(1, attempts + 1):
        try:
            be._provision_smoke_warp(target)
            return
        except Exception as exc:  # noqa: BLE001
            # A half-finished download leaves a .part file that blocks the next try.
            for leftover in fetch_warp_wheels.WHEEL_DIR.glob("*.part"):
                try:
                    leftover.unlink()
                except OSError:
                    pass
            if attempt == attempts:
                raise
            print(f"Warp download failed ({exc!r}); retrying {attempt}/{attempts - 1}...",
                  flush=True)
            time.sleep(pause)


def launch_environment(demo: str, profile: Path, config: Path, base=None) -> dict[str, str]:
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
    return env


def builder_environment(build_profile: Path, base: dict[str, str]) -> dict[str, str]:
    """Environment for the scene builder. It loads the add-on from source, which only
    finds Warp on PYTHONPATH, so the locked Warp is unpacked there (not into an extension)."""
    sys.path.insert(0, str(REPO))
    try:
        from tools.release import build_extension as be
    finally:
        sys.path.pop(0)
    build_profile.mkdir(parents=True, exist_ok=True)
    env = be._blender_process_environment(
        base, profile_dir=build_profile, allow_source_imports=True)
    warp_site = build_profile / "warp-site"
    provision_warp(warp_site)
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(warp_site) + (os.pathsep + existing if existing else "")
    return env


def write_config(path: Path, *, demo: str, report: Path, profile: Path,
                 shading: str, camera_view: bool, warp_path: Path | None = None) -> None:
    path.write_text(json.dumps({
        "demo": demo,
        "report": str(report),
        "profile": str(profile),
        "extension_id": EXTENSION_ID,
        "repository_id": REPOSITORY_ID,
        "shading": shading,
        "camera_view": camera_view,
        "warp_path": str(warp_path or warp_site_for(profile)),
        "viewport_wire": list(VIEWPORT_WIRE.get(demo, ())),
        "expected_env": DEMO_ENV.get(demo, {}),
    }, indent=2), encoding="utf-8")


def _run(command: list[str], env: dict[str, str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, env=env, check=True, cwd=REPO)


def build_package(blender: Path, work: Path) -> Path:
    sys.path.insert(0, str(REPO))
    try:
        from tools.release import build_extension as be
    finally:
        sys.path.pop(0)
    packages = be.build(be.ROOT, blender, work / "dist", run_python_checks=False)
    wanted = f"-{host_platform_suffix()}.zip"
    for package in packages:
        if str(package).endswith(wanted):
            return Path(package)
    raise RuntimeError(f"no {wanted} package among {[str(p) for p in packages]}")


def install_package(blender: Path, package: Path, profile: Path, env: dict[str, str]) -> None:
    """Install the zip into the temp profile's own extension repository and switch it on."""
    repo_dir = profile / "extension-repo"
    repo_dir.mkdir(parents=True, exist_ok=True)
    provision_warp(
        Path(env["BLENDER_USER_EXTENSIONS"]) / ".user" / REPOSITORY_ID / EXTENSION_ID / ".local")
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
    parser.add_argument("--build", action="store_true",
                        help="build the opt-in demo's .blend first (or rebuild it)")
    parser.add_argument("--preset", choices=("hero", "draft"),
                        help="nets_showcase only: the 2 mm draft (default, tracked) or the "
                             "1 mm hero (built into artifacts/review_demos; ~1 frame a second)")
    parser.add_argument("--shading", choices=("MATERIAL", "SOLID", "RENDERED"),
                        default="MATERIAL",
                        help="viewport shading; falls back to RENDERED then SOLID when this "
                             "Blender does not offer it (default MATERIAL)")
    parser.add_argument("--no-camera-view", action="store_true",
                        help="stay in the free viewport instead of looking through the camera")
    parser.add_argument("--keep-profile", action="store_true",
                        help="do not delete the temporary profile when Blender closes")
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
    # Short path: Blender's Python on Windows struggles beyond MAX_PATH.
    profile = Path(tempfile.mkdtemp(prefix="fsl-")).resolve()
    try:
        env = launch_environment(args.demo, profile, profile / "config.json")
        if args.build or (args.demo in OPT_IN and not blend.is_file()):
            build_env = dict(os.environ)
            build_env.update(DEMO_ENV.get(args.demo, {}))
            if args.demo == "nets_showcase":
                build_env["NETS_SHOWCASE_PRESET"] = args.preset or "draft"
                # The tracked copy is the draft; the hero is built beside it, untracked.
                # Set both ways so a value inherited from the shell cannot mismatch the preset.
                build_env["NETS_SHOWCASE_SHIP"] = "1" if (args.preset or "draft") == "draft" else "0"
            builder_env = builder_environment(profile / "build", build_env)
            _run(build_builder_command(blender, args.demo, profile / "build" / "warp-site"),
                 builder_env)
        if not blend.is_file():
            print(f"error: {blend} does not exist. "
                  f"Run again with --build to create it.", file=sys.stderr)
            return 2
        package = build_package(blender, profile)
        install_package(blender, package, profile, env)
        report = args.report.resolve() if args.report else (profile / "live_status.json")
        report.parent.mkdir(parents=True, exist_ok=True)
        write_config(profile / "config.json", demo=args.demo, report=report, profile=profile,
                     shading=args.shading, camera_view=not args.no_camera_view)
        print(f"profile: {profile}\nstatus file: {report}", flush=True)
        if args.prepare_only:
            args.keep_profile = True
            return 0
        started = time.time()
        result = subprocess.run(blender_command(blender, blend, BOOT_SCRIPT), env=env, cwd=REPO,
                                check=False)
        print(f"Blender closed after {time.time() - started:.0f} s", flush=True)
        return result.returncode
    finally:
        if args.keep_profile:
            print(f"kept temporary profile: {profile}")
        else:
            shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
