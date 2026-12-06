"""Contracts for the live demo launcher: every demo is reachable and runs the installed add-on live."""

import ast
import hashlib
import json
import os
import runpy
import sys
import time
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.demos import live_demo as ld
from tools.demos import nets_showcase as ns
from tools.release import build_extension as be

REPO = Path(__file__).resolve().parents[2]


def test_every_shipped_demo_is_launchable_and_on_disk():
    assert set(ld.SHIPPED) == set(be.DEMO_IDS)
    for demo in ld.SHIPPED:
        assert ld.demo_blend(demo).is_file(), demo


def test_opt_in_demos_are_read_from_where_their_builder_saves():
    builder = (REPO / "tools" / "demos" / "build_demo_scenes.py").read_text(encoding="utf-8")
    assert ld.demo_blend("tsunami_parthenon").parent == REPO / "demos"
    assert ld.demo_blend("upres_cove").parent == REPO / "artifacts" / "review_demos"
    # tsunami's builder saves with the default directory (demos/); the others pass REVIEW_DEMOS.
    start = builder.index("def build_tsunami_parthenon")
    end = builder.index("UPRES_COVE_PREVIEW_FRAME")
    assert "REVIEW_DEMOS" not in builder[start:end]


def fake_runtime(tmp_path):
    root = tmp_path / "rt"
    return ld.warp_runtime.WarpRuntime("1.20", "1.20.0", root, root / "warp-1.20")


def test_builder_finds_the_runtime_warp_on_pythonpath(tmp_path):
    runtime = fake_runtime(tmp_path)
    env = ld.builder_environment(tmp_path / "b", {"PYTHONPATH": "C:/dev"}, runtime)
    assert env["PYTHONPATH"].split(os.pathsep)[0] == str(runtime.site)
    assert "C:/dev" in env["PYTHONPATH"]
    assert env["WARP_CACHE_PATH"] == str(runtime.kernel_cache)


def test_runtime_warp_and_kernel_cache_persist_while_settings_stay_temporary(tmp_path):
    runtime = fake_runtime(tmp_path)
    env = ld.launch_environment("dam_break", tmp_path / "p", tmp_path / "c.json",
                                {"PROCESSOR_ARCHITECTURE": "AMD64"}, runtime)
    assert env["WARP_CACHE_PATH"] == str(runtime.kernel_cache)
    assert Path(env["BLENDER_USER_CONFIG"]).is_relative_to(tmp_path / "p")
    command = ld.blender_command(Path("blender"), Path("x.blend"), Path("boot.py"), runtime.site)
    assert command.index("--python-expr") < command.index("x.blend")
    assert repr(str(runtime.site)) in command[command.index("--python-expr") + 1]


def test_a_missing_runtime_stops_with_one_line_and_no_download(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv(ld.warp_runtime.DIR_ENV, str(tmp_path / "none"))
    monkeypatch.setattr(ld, "build_package", lambda *a: pytest.fail("must stop first"))
    assert ld.main(["--blender", str(tmp_path / "blender"), "--demo", "dam_break"]) == 2
    message = capsys.readouterr().err.strip()
    assert "\n" not in message and "setup_warp_runtime.py" in message
    source = (REPO / "tools" / "demos" / "live_demo.py").read_text(encoding="utf-8")
    assert "_provision_smoke_warp" not in source and "fetch_wheels" not in source


def test_nets_showcase_is_tracked_as_the_draft_and_the_hero_is_built_aside():
    assert "nets_showcase" in ld.SHIPPED and "nets_showcase" not in ld.OPT_IN
    assert ld.demo_blend("nets_showcase").parent == REPO / "demos"
    assert ld.demo_blend("nets_showcase", preset="hero").parent == (
        REPO / "artifacts" / "review_demos")


def test_unknown_demo_is_refused():
    with pytest.raises(ValueError):
        ld.demo_blend("not_a_demo")


def test_blender_starts_normally_so_the_installed_extension_is_on():
    command = ld.blender_command(Path("blender"), Path("x.blend"), Path("boot.py"))
    assert "--factory-startup" not in command
    assert "--background" not in command and "-b" not in command
    assert command[-2:] == ["--python", "boot.py"]


def test_builder_command_lets_blender_see_pythonpath():
    command = ld.build_builder_command(Path("blender"), "upres_cove", Path("warp-site"))
    assert "--python-use-system-env" in command
    assert command.index("--python-use-system-env") < command.index("--python")
    # Warp goes first on the search path before the builder script runs.
    assert command.index("--python-expr") < command.index("--python")
    assert "sys.path.insert(0," in command[command.index("--python-expr") + 1]


def test_glass_walls_are_drawn_as_wire_so_the_liquid_shows():
    assert ld.VIEWPORT_WIRE["nets_showcase"] == ns.GLASS_WALLS


def test_nets_showcase_switches_the_surface_backend_on():
    assert ld.DEMO_ENV["nets_showcase"] == {ns.BACKEND_ENV: ns.BACKEND}


def test_environment_is_isolated_and_drops_developer_imports(tmp_path):
    base = {"PYTHONPATH": "C:/dev/warp", "PYTHONHOME": "x", "HOME": "h",
            "PROCESSOR_ARCHITECTURE": "AMD64"}
    env = ld.launch_environment("nets_showcase", tmp_path, tmp_path / "c.json", base=base)
    assert "PYTHONPATH" not in env and "PYTHONHOME" not in env
    assert Path(env["BLENDER_USER_EXTENSIONS"]).is_relative_to(tmp_path)
    assert Path(env["BLENDER_USER_CONFIG"]).is_relative_to(tmp_path)
    assert env[ns.BACKEND_ENV] == ns.BACKEND
    assert env["FLUIDSIM_LIVE_DEMO_CONFIG"] == str(tmp_path / "c.json")
    plain = ld.launch_environment("dam_break", tmp_path, tmp_path / "c.json", base=base)
    assert ns.BACKEND_ENV not in plain


def test_config_round_trip(tmp_path):
    path = tmp_path / "config.json"
    ld.write_config(path, demo="dam_break", report=tmp_path / "r.json", profile=tmp_path,
                    shading="MATERIAL", camera_view=True, warp_path=tmp_path / "w")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["demo"] == "dam_break" and data["camera_view"] is True
    assert data["expected_env"] == {}


def test_arguments():
    assert ld.parse_args(["--list"]).list
    with pytest.raises(SystemExit):
        ld.parse_args(["--demo", "dam_break"])  # no --blender
    with pytest.raises(SystemExit):
        ld.parse_args(["--blender", "b", "--demo", "dam_break", "--preset", "draft"])
    args = ld.parse_args(["--blender", "b", "--demo", "nets_showcase", "--preset", "draft"])
    assert args.preset == "draft"


def test_boot_script_forces_live_realtime_playback_with_the_deck_on():
    source = (REPO / "tools" / "demos" / "live_demo_boot.py").read_text(encoding="utf-8")
    ast.parse(source)
    for needle in ("fs.live = True", "cache_playback_enabled = False",
                   "cache_enabled = False", "deck_shown = True", "animation_play",
                   "addon_in_temp_profile", "live_stopped", "os.replace",
                   "SURFACE_NETS_AVAILABLE", "Live Simulation did not start",
                   "pick_shading", "check_warp", "display_type", "sys.path.insert(0, str(WARP_PATH))"):
        assert needle in source, needle


@pytest.mark.parametrize("cache_playback,deck_shown", [
    (False, True), (True, True), (False, False), (True, False),
])
@pytest.mark.parametrize("live,is_playing", [(True, True), (True, False), (False, True)])
def test_heartbeat_report_refreshes_current_configuration(
    tmp_path, monkeypatch, cache_playback, deck_shown, live, is_playing
):
    settings = SimpleNamespace(
        live=live, cache_playback_enabled=cache_playback, deck_shown=deck_shown,
        stat_particles=123, stat_step_ms=2.5, status="Ready",
    )
    report = tmp_path / "live_status.json"
    config = tmp_path / "config.json"
    ld.write_config(config, demo="dam_break", report=report, profile=tmp_path,
                    shading="MATERIAL", camera_view=True, warp_path=tmp_path / "warp")
    monkeypatch.setenv("FLUIDSIM_LIVE_DEMO_CONFIG", str(config))
    # Load the real bootstrap, keeping Blender's timer registration inert on the host.
    monkeypatch.setitem(sys.modules, "addon_utils", SimpleNamespace(modules_refresh=lambda: None))
    monkeypatch.setitem(sys.modules, "bpy", SimpleNamespace(
        context=SimpleNamespace(
            scene=SimpleNamespace(fluidsim=settings, frame_current=7),
            screen=SimpleNamespace(is_animation_playing=is_playing),
        ),
        app=SimpleNamespace(timers=SimpleNamespace(register=lambda *args, **kwargs: None)),
    ))
    namespace = runpy.run_path(str(ld.BOOT_SCRIPT))
    namespace["status"].update({
        "ok": True, "stage": "playing",
        "cache_playback_enabled": not cache_playback, "deck_shown": not deck_shown,
    })
    namespace["heartbeat"]()
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["cache_playback_enabled"] is cache_playback
    assert data["deck_shown"] is deck_shown
    assert data["live"] is live
    assert data["ok"] is (live and not cache_playback and deck_shown)
    assert data["stage"] == ("live_stopped" if not live else (
        "playing" if is_playing else "paused"))
    assert data["frame_current"] == 7
    assert data["heartbeats"] == 1


def test_boot_script_properties_exist_on_the_add_on():
    props = (REPO / "fluidSim_warp_blender51" / "properties.py").read_text(encoding="utf-8")
    for name in ("live:", "cache_playback_enabled:", "cache_enabled:", "deck_shown:",
                 "stat_particles:", "stat_step_ms:"):
        assert name in props, name
    assert os.path.isfile(ld.BOOT_SCRIPT)


@pytest.mark.parametrize(("preset", "inherited", "expected"), [
    ("hero", "1", "0"), ("draft", "0", "1"),
])
def test_the_ship_switch_is_set_both_ways_for_the_nets_showcase_build(
    monkeypatch, tmp_path, preset, inherited, expected
):
    monkeypatch.setenv("NETS_SHOWCASE_SHIP", inherited)
    monkeypatch.setattr(ld.warp_runtime, "resolve", lambda requested=None: fake_runtime(tmp_path))
    monkeypatch.setattr(ld, "launch_environment", lambda *a: {})
    monkeypatch.setattr(ld, "builder_environment", lambda profile, env, runtime: env)
    seen = []

    def stop_after_builder(command, env):
        seen.append(env)
        raise RuntimeError("builder captured")

    monkeypatch.setattr(ld, "_run", stop_after_builder)
    with pytest.raises(RuntimeError, match="builder captured"):
        ld.main(["--blender", str(tmp_path / "blender"), "--demo", "nets_showcase",
                 "--preset", preset, "--build"])
    assert seen[0]["NETS_SHOWCASE_SHIP"] == expected
    assert seen[0]["NETS_SHOWCASE_PRESET"] == preset


def test_only_one_launcher_holds_the_saved_profile(tmp_path):
    first = ld.lock_profile(tmp_path / "p.lock")
    assert first is not None
    assert ld.lock_profile(tmp_path / "p.lock") is None
    first.close()
    again = ld.lock_profile(tmp_path / "p.lock")
    assert again is not None
    again.close()


def test_launcher_releases_saved_profile_if_scratch_cleanup_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(ld.warp_runtime, "resolve", lambda requested=None: fake_runtime(tmp_path))
    monkeypatch.setattr(ld, "launch_environment", lambda *args: {})
    monkeypatch.setattr(ld, "build_package", lambda *args: tmp_path / "invalid.zip")
    monkeypatch.setattr(ld, "install_package", lambda *args: None)
    monkeypatch.setattr(ld, "stale_addon_files", lambda *args: ["stale"])
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(ld.tempfile, "mkdtemp", lambda **kwargs: str(scratch))

    def fail_cleanup(*args, **kwargs):
        raise RuntimeError("cleanup interrupted")

    monkeypatch.setattr(ld.shutil, "rmtree", fail_cleanup)
    with pytest.raises(RuntimeError, match="cleanup interrupted"):
        ld.main(["--blender", str(tmp_path / "blender"), "--demo", "dam_break"])
    lock = ld.lock_profile(tmp_path / f"{ld.SAVED_PROFILE_NAME}.lock")
    assert lock is not None
    lock.close()


@pytest.mark.parametrize("valid_cache", [True, False])
def test_smoke_provisions_from_the_locked_wheel_even_after_a_partial_rebuild(
    tmp_path, monkeypatch, valid_cache
):
    runtime = tmp_path / "runtime"
    installed = runtime / "warp-1.19" / "warp"
    installed.mkdir(parents=True)
    (installed / "__init__.py").write_bytes(b"unverified replacement site")
    wheel_name = "warp_lang-1.19.0-py3-none-win_amd64.whl"
    fresh = tmp_path / wheel_name
    with zipfile.ZipFile(fresh, "w") as archive:
        archive.writestr("warp/__init__.py", b"locked wheel")
    digest = hashlib.sha256(fresh.read_bytes()).hexdigest()
    cached = runtime / "wheels" / wheel_name
    cached.parent.mkdir()
    cached.write_bytes(fresh.read_bytes() if valid_cache else b"corrupt archive")
    (runtime / "manifest.json").write_text(json.dumps({
        "versions": {"1.19": {"wheel": wheel_name, "wheel_sha256": digest}}
    }), encoding="utf-8")
    monkeypatch.setenv(ld.warp_runtime.DIR_ENV, str(runtime))
    monkeypatch.setattr(be, "_host_locked_wheel", lambda: (wheel_name, {"sha256": digest, "platform": "windows"}))
    fetches = []

    def fetch(platform):
        fetches.append(platform)
        return [fresh]

    monkeypatch.setattr(be, "_fetch_host_wheel", fetch)
    target = tmp_path / "smoke"
    be._provision_smoke_warp(target)
    assert (target / "warp" / "__init__.py").read_bytes() == b"locked wheel"
    assert fetches == ([] if valid_cache else ["windows"])


def test_a_stale_or_changed_installed_add_on_is_detected(tmp_path):
    package = tmp_path / "p.zip"
    with zipfile.ZipFile(package, "w") as archive:
        archive.writestr("__init__.py", "new")
        archive.writestr("sim/solver.py", "s")
    installed = tmp_path / "installed"
    (installed / "sim" / "__pycache__").mkdir(parents=True)
    (installed / "__init__.py").write_text("new")
    (installed / "sim" / "solver.py").write_text("s")
    assert ld.stale_addon_files(package, installed) == []
    (installed / "__init__.py").write_text("old")
    (installed / "sim" / "removed_module.py").write_text("x")
    assert ld.stale_addon_files(package, installed) == ["__init__.py", "sim/removed_module.py"]


def test_install_removes_the_previous_copy_first(tmp_path, monkeypatch):
    old = tmp_path / "extension-repo" / ld.EXTENSION_ID / "gone.py"
    old.parent.mkdir(parents=True)
    old.write_text("x")
    monkeypatch.setattr(ld, "_run", lambda command, env: None)
    ld.install_package(Path("blender"), tmp_path / "p.zip", tmp_path, {})
    assert not old.exists()


def test_profile_and_quit_options(tmp_path):
    args = ld.parse_args(["--blender", "b", "--demo", "dam_break"])
    assert not args.fresh_profile and args.quit_after is None
    args = ld.parse_args(["--blender", "b", "--demo", "dam_break", "--fresh-profile",
                          "--quit-after", "30"])
    assert args.fresh_profile and args.quit_after == 30


@pytest.mark.parametrize("heartbeat_fails", [False, True])
def test_boot_quit_timer_handles_running_and_paused_playback(tmp_path, monkeypatch, heartbeat_fails):
    config, report = tmp_path / "config.json", tmp_path / "report.json"
    ld.write_config(config, demo="dam_break", report=report, profile=tmp_path,
                    shading="SOLID", camera_view=False, warp_path=tmp_path / "no-warp", quit_after=30)
    monkeypatch.setenv("FLUIDSIM_LIVE_DEMO_CONFIG", str(config))
    monkeypatch.setitem(sys.modules, "addon_utils", SimpleNamespace(modules_refresh=lambda: None))
    quits = []
    monkeypatch.setitem(sys.modules, "bpy", SimpleNamespace(
        app=SimpleNamespace(timers=SimpleNamespace(register=lambda *args, **kwargs: None)),
        ops=SimpleNamespace(wm=SimpleNamespace(quit_blender=lambda: quits.append(True))),
    ))
    tick = runpy.run_path(str(ld.BOOT_SCRIPT))["tick"]
    clock = [100]
    tick.__globals__["time"] = SimpleNamespace(time=lambda: clock[0], strftime=time.strftime)
    tick.__globals__["state"].update(playing=True, playing_since=100)

    def paused_heartbeat():
        if heartbeat_fails:
            raise RuntimeError("timeline status unavailable")
        tick.__globals__["status"].update(stage="paused", ok=True)

    tick.__globals__["heartbeat"] = paused_heartbeat
    clock[0] = 129
    if heartbeat_fails:
        assert tick() is None
        assert json.loads(report.read_text())["stage"] == "error"
        assert not quits
    else:
        assert tick() == tick.__globals__["HEARTBEAT_SECONDS"]
        assert not quits
        clock[0] = 130
        assert tick() is None and quits == [True]


def test_leftover_wheels_in_the_checkout_are_left_out_of_the_demo_build(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    addon = repo / "fluidSim_warp_blender51"
    (addon / "wheels").mkdir(parents=True)
    (addon / "wheels" / "warp_lang-1.18.0.whl").write_text("old")
    (addon / "__init__.py").write_text("x")
    (repo / "tools" / "release").mkdir(parents=True)
    (repo / "tools" / "release" / "wheels.lock.json").write_text("{}")
    monkeypatch.setattr(ld, "REPO", repo)
    staged = ld.stage_addon(tmp_path / "work")
    assert (staged / "__init__.py").is_file() and not (staged / "wheels").exists()
    assert (staged.parent / "tools" / "release" / "wheels.lock.json").is_file()
    assert (addon / "wheels" / "warp_lang-1.18.0.whl").is_file()  # the original stays
