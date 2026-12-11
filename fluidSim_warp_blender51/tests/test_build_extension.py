from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import pytest
from tools.release import build_extension

LINUX_WHEEL = "warp_lang-1.19.0-py3-none-manylinux_2_28_x86_64.whl"
WINDOWS_WHEEL = "warp_lang-1.19.0-py3-none-win_amd64.whl"
WHEELS = {
    "linux-x64": (LINUX_WHEEL, b"linux-wheel-payload"),
    "windows-x64": (WINDOWS_WHEEL, b"windows-wheel-payload"),
}
STALE_OWNER_PAYLOAD = b"stale candidate owner\n"
RETIRED_OWNER = "sim/custom.py"
VERSION = "1.0.255"


def _manifest() -> str:
    return f'''schema_version = "1.0.0"
id = "fluidsim_warp"
name = "FluidSim Warp"
version = "{VERSION}"
tagline = "Interactive CUDA liquid simulation for Blender"
maintainer = "FluidSim"
type = "add-on"
blender_version_min = "5.2.0"
license = ["SPDX:GPL-3.0-or-later"]
platforms = ["windows-x64", "linux-x64"]
tags = ["Physics"]

[permissions]
files = "Read and write simulation caches, exports, and presets"
network = "Download the certified NVIDIA Warp build from PyPI"

[build]
paths_exclude_pattern = [
  "__pycache__/",
  ".*",
  "*.zip",
  "*.whl",
  "wheels/",
  "tests/",
  "demo_outputs/",
  "artifacts/",
  "pyproject.toml",
  "requirements-dev.txt",
  "build/",
  "dist/",
]
'''


def _write_project(root: Path) -> None:
    (root / "release").mkdir(parents=True)
    tool_root = root.parent / "tools" / "release"
    tool_root.mkdir(parents=True, exist_ok=True)
    (root / "wheels").mkdir()
    (root / "blender_manifest.toml").write_text(_manifest(), encoding="utf-8")
    (root / "version.py").write_text(
        'VERSION = (1, 0, 255)\nEXTENSION_ID = "fluidsim_warp"\n'
        'BLENDER_MIN_VERSION = (5, 2, 0)\nCERTIFIED_WARP_VERSION = "1.19.0"\n'
        'CERTIFIED_WARP_DISTRIBUTION = "1.19.0+cu13"\n',
        encoding="utf-8",
    )
    (root / "__init__.py").write_text(
        "def register():\n    pass\n\ndef unregister():\n    pass\n",
        encoding="utf-8",
    )
    (root / "LICENSE").write_text("GPL-3.0-or-later\n", encoding="utf-8")
    (root / "THIRD_PARTY_NOTICES.md").write_text(
        "NVIDIA Warp 1.19.0 — Apache License, Version 2.0 — "
        "libmathdx-LICENSE.txt — nvrtc-LICENSE.txt\n",
        encoding="utf-8",
    )
    (root / "sim").mkdir()
    (root / "sim" / "surface_tension.py").write_text("# surface tension\n", encoding="utf-8")
    (root / "sim" / "surface_tension_math.py").write_text(
        "# surface tension math\n", encoding="utf-8")
    effect_sim = root / "sim" / "effects"
    effect_sim.mkdir()
    for name in ("schema.py", "runtime.py", "package.py", "templates.py"):
        (effect_sim / name).write_text(f"# custom effect {name}\n", encoding="utf-8")
    blender_dir = root / "blender"
    blender_dir.mkdir(exist_ok=True)
    for name in ("effects.py", "effect_ui.py", "effect_workspace.py"):
        (blender_dir / name).write_text(f"# custom effect {name}\n", encoding="utf-8")
    preset_dir = root / "resources" / "presets"
    preset_dir.mkdir(parents=True)
    (preset_dir / "water_surface_tension.json").write_text("{}\n", encoding="utf-8")
    (preset_dir / "stylized_high_tension.json").write_text("{}\n", encoding="utf-8")
    render_dir = root / "resources" / "geometry_nodes"
    render_dir.mkdir(parents=True)
    (render_dir / "fluidsim_render_nodes.blend").write_bytes(
        b"BLENDER" + b"\0" * 50_001
    )
    (tool_root / "wheels.lock.json").write_text(
        json.dumps(
            {
                "warp_version": "1.19.0",
                "distribution_version": "1.19.0+cu13",
                "files": {
                    name: {
                        "platform": platform,
                        "sha256": hashlib.sha256(payload).hexdigest(),
                        "size": len(payload),
                        "source": "pypi",
                    }
                    for platform, (name, payload) in WHEELS.items()
                },
            }
        ),
        encoding="utf-8",
    )
    (tool_root / "candidate_collision_guard_1_0_253.json").write_text(
        json.dumps(
            {
                "candidate_sha256": "0" * 64,
                "forbidden_sha256": {
                    "sim/surface_tension.py": hashlib.sha256(
                        STALE_OWNER_PAYLOAD
                    ).hexdigest(),
                    RETIRED_OWNER: hashlib.sha256(STALE_OWNER_PAYLOAD).hexdigest(),
                },
                "retired_owners": [RETIRED_OWNER],
            }
        ),
        encoding="utf-8",
    )
    effects_dir = root / "resources" / "effects"
    sources_dir = effects_dir / "sources"
    sources_dir.mkdir(parents=True)
    for index, effect_id in enumerate((
        "vortex_force", "curl_turbulence", "radial_pulse", "planar_split",
        "velocity_damping", "temperature_lift", "particle_speed_limit", "voxel_cooling",
    )):
        (effects_dir / f"{effect_id}.json").write_text("{}\n", encoding="utf-8")
        (sources_dir / f"{effect_id}.py").write_text(f"# effect {index}\n", encoding="utf-8")
    examples = root / "resources" / "examples"
    renders = examples / "custom_effects" / "renders"
    renders.mkdir(parents=True)
    for stem in (
        "05_custom_effects_vortex", "06_custom_effects_stack", "07_warp_code_authoring",
    ):
        (examples / f"{stem}.blend").write_bytes(b"BLENDER" + b"\0" * 50_001)
        (renders / f"{stem}.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0" * 1_024)
    for relative, payload in {
        "release/__init__.py": b"\n",
        "release/run_headless_bake.py": b"# installed CLI entry point\n",
        "blender/setup_wizard.py": b"# guided setup\n",
        "blender/geometry_nodes.py": b"# render nodes\n",
        "sim/attributes.py": b"# attribute schema\n",
        "presets/schema.py": b"# strict preset schema\n",
        "resources/presets/preview_water.json": b"{}\n",
        **{f"resources/demos/{demo_id}.blend": b"BLENDER-demo"
           for demo_id in build_extension.DEMO_IDS},
    }.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)


def _write_package(
    path: Path,
    *,
    platform: str = "linux-x64",
    surface_tension_payload: bytes | None = None,
    extra: dict[str, bytes] | None = None,
    omit: tuple[str, ...] = (),
    source_root: Path | None = None,
    wheel_platform: str | None = None,
    wheel_payload: bytes | None = None,
    include_wheel: bool = False,
) -> None:
    """Write known fixture files without consulting production inventory code."""
    root = source_root or path.parent
    payloads = {name: (root / name).read_bytes() for name in (
        "__init__.py", "version.py", "LICENSE", "THIRD_PARTY_NOTICES.md")}
    for folder in ("release", "blender", "sim", "presets", "resources"):
        for source in (root / folder).rglob("*"):
            if source.is_file():
                payloads[source.relative_to(root).as_posix()] = source.read_bytes()
    generated = f'\n[build.generated]\nplatforms = ["{platform}"]\nwheels = []\n'
    payloads["blender_manifest.toml"] = (root / "blender_manifest.toml").read_bytes() + generated.encode()
    if surface_tension_payload is not None:
        payloads["sim/surface_tension.py"] = surface_tension_payload
    if include_wheel:
        wheel_name, payload = WHEELS[wheel_platform or platform]
        payloads[f"wheels/{wheel_name}"] = wheel_payload or payload
    payloads.update(extra or {})
    for name in omit:
        payloads.pop(name)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, payload in sorted(payloads.items()):
            archive.writestr(name, payload)


def test_verify_source_tree_reports_one_locked_wheel_per_platform(tmp_path: Path):
    _write_project(tmp_path)
    result = build_extension.verify_source_tree(tmp_path)
    assert result.platforms == ("windows-x64", "linux-x64")
    assert result.release_ready is True
    assert result.locked_warp_wheels == (LINUX_WHEEL, WINDOWS_WHEEL)
    assert result.wheel_for_platform("linux-x64") == LINUX_WHEEL
    assert result.wheel_for_platform("windows-x64") == WINDOWS_WHEEL


def test_verify_source_tree_rejects_invalid_render_asset(tmp_path: Path):
    _write_project(tmp_path)
    asset = tmp_path / "resources" / "geometry_nodes" / "fluidsim_render_nodes.blend"
    asset.write_bytes(b"not-a-blend")
    with pytest.raises(RuntimeError, match="Geometry Nodes asset"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_requires_custom_effect_product_shell(tmp_path: Path):
    _write_project(tmp_path)
    (tmp_path / "sim" / "effects" / "runtime.py").unlink()
    with pytest.raises(RuntimeError, match="custom effect"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_accepts_fetched_locked_wheels(tmp_path: Path):
    _write_project(tmp_path)
    for name, payload in WHEELS.values():
        (tmp_path / "wheels" / name).write_bytes(payload)
    assert build_extension.verify_source_tree(tmp_path).locked_warp_wheels


@pytest.mark.parametrize(
    "stray",
    ["wheels/warp_lang-1.16.0+cu12-py3-none-win_amd64.whl", "vendor/numpy.whl"],
)
def test_verify_source_tree_rejects_unlocked_wheels_in_source_tree(
    tmp_path: Path, stray: str
):
    _write_project(tmp_path)
    target = tmp_path / stray
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"stray")
    with pytest.raises(RuntimeError, match="only the locked Warp wheels"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_rejects_warp_identity_drift(tmp_path: Path):
    _write_project(tmp_path)
    version = tmp_path / "version.py"
    version.write_text(
        version.read_text(encoding="utf-8").replace('"1.19.0"', '"1.16.0"'),
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="CERTIFIED_WARP_VERSION"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_rejects_stale_candidate_owner_payload(tmp_path: Path):
    _write_project(tmp_path)
    (tmp_path / "sim" / "surface_tension.py").write_bytes(STALE_OWNER_PAYLOAD)

    with pytest.raises(RuntimeError, match="stale candidate implementation"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_rejects_a_retired_owner_that_reappears(tmp_path: Path):
    _write_project(tmp_path)
    (tmp_path / RETIRED_OWNER).write_bytes(b"# any payload\n")

    with pytest.raises(RuntimeError, match="retired integration owner reappeared"):
        build_extension.verify_source_tree(tmp_path)


def test_collision_guard_retired_owners_must_be_protected(tmp_path: Path):
    _write_project(tmp_path)
    guard_path = tmp_path.parent / "tools" / "release" / "candidate_collision_guard_1_0_253.json"
    guard = json.loads(guard_path.read_text(encoding="utf-8"))
    guard["retired_owners"] = ["sim/unknown.py"]
    guard_path.write_text(json.dumps(guard), encoding="utf-8")

    with pytest.raises(RuntimeError, match="retired_owners"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_rejects_manifest_wheels(tmp_path: Path):
    _write_project(tmp_path)
    manifest = (tmp_path / "blender_manifest.toml").read_text(encoding="utf-8")
    manifest = manifest.replace(
        "[permissions]",
        f'wheels = [\n  "./wheels/{LINUX_WHEEL}",\n]\n\n[permissions]',
    )
    (tmp_path / "blender_manifest.toml").write_text(manifest, encoding="utf-8")
    with pytest.raises(RuntimeError, match="must be empty"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_rejects_permission_reasons_over_64_characters(tmp_path: Path):
    _write_project(tmp_path)
    manifest = (tmp_path / "blender_manifest.toml").read_text(encoding="utf-8")
    manifest = manifest.replace(
        'network = "Download the certified NVIDIA Warp build from PyPI"',
        'network = "' + ("x" * 65) + '"',
    )
    (tmp_path / "blender_manifest.toml").write_text(manifest, encoding="utf-8")
    with pytest.raises(RuntimeError, match="64"):
        build_extension.verify_source_tree(tmp_path)


def test_verify_source_tree_requires_network_permission(tmp_path: Path):
    _write_project(tmp_path)
    manifest = (tmp_path / "blender_manifest.toml").read_text(encoding="utf-8")
    manifest = manifest.replace(
        'network = "Download the certified NVIDIA Warp build from PyPI"\n',
        "",
    )
    (tmp_path / "blender_manifest.toml").write_text(manifest, encoding="utf-8")
    with pytest.raises(RuntimeError, match="network"):
        build_extension.verify_source_tree(tmp_path)


@pytest.mark.parametrize("platform", ["windows-x64", "linux-x64"])
def test_inspect_packages_accepts_archive_without_a_warp_wheel(
    tmp_path: Path,
    platform: str,
):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-{platform.replace('-', '_')}.zip"
    _write_package(package, platform=platform)
    records = build_extension.inspect_packages(tmp_path, [package])
    assert [record.platform for record in records] == [platform]
    assert records[0].runtime_dependency == "user-install"
    assert records[0].sha256


def test_inspect_packages_rejects_a_bundled_wheel(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, platform="linux-x64", include_wheel=True)
    with pytest.raises(RuntimeError, match="should not contain bundled wheels"):
        build_extension.inspect_packages(tmp_path, [package])


def test_inspect_packages_keeps_sorted_artifact_records_for_valid_archives(
    tmp_path: Path,
):
    _write_project(tmp_path)
    windows = tmp_path / f"fluidsim_warp-{VERSION}-windows_x64.zip"
    linux = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(windows, platform="windows-x64")
    _write_package(linux, platform="linux-x64")

    records = build_extension.inspect_packages(tmp_path, [windows, linux])

    assert [record.path for record in records] == [linux.resolve(), windows.resolve()]
    assert [record.platform for record in records] == ["linux-x64", "windows-x64"]
    assert [record.runtime_dependency for record in records] == [
        "user-install",
        "user-install",
    ]
    assert [record.size for record in records] == [
        linux.stat().st_size,
        windows.stat().st_size,
    ]
    assert [record.sha256 for record in records] == [
        hashlib.sha256(linux.read_bytes()).hexdigest(),
        hashlib.sha256(windows.read_bytes()).hexdigest(),
    ]


def test_inspect_packages_rejects_platform_payload_drift(tmp_path: Path):
    _write_project(tmp_path)
    windows = tmp_path / f"fluidsim_warp-{VERSION}-windows_x64.zip"
    linux = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(windows, platform="windows-x64")
    _write_package(
        linux,
        platform="linux-x64",
        extra={"sim/platform_drift.py": b"linux-only payload\n"},
    )

    with pytest.raises(RuntimeError, match="split-platform payloads differ"):
        build_extension.inspect_packages(tmp_path, [windows, linux])


def test_inspect_packages_rejects_stale_candidate_owner_payload(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-windows_x64.zip"
    _write_package(
        package,
        platform="windows-x64",
        surface_tension_payload=STALE_OWNER_PAYLOAD,
    )

    with pytest.raises(RuntimeError, match="stale candidate implementation"):
        build_extension.inspect_packages(tmp_path, [package])


def test_inspect_packages_rejects_a_retired_owner(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-windows_x64.zip"
    _write_package(
        package, platform="windows-x64", extra={RETIRED_OWNER: b"# any payload\n"})

    with pytest.raises(RuntimeError, match="contains retired integration owner"):
        build_extension.inspect_packages(tmp_path, [package])


@pytest.mark.parametrize(
    "name",
    [
        LINUX_WHEEL,
        "vendor/blender-5.2.0-linux-x64.tar.xz",
        "vendor/blender-5.2.0-linux-x64.zip",
        "vendor/warp/bin/warp.so",
        "vendor/warp_lang-1.16.0.dist-info/METADATA",
    ],
)
def test_inspect_packages_rejects_packaged_blender_or_warp_runtime(tmp_path: Path, name: str):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, extra={name: b"forbidden"})
    with pytest.raises(RuntimeError, match="forbidden bundled runtime payload"):
        build_extension.inspect_packages(tmp_path, [package])


def test_inspect_packages_preserves_addon_blender_integration_source(tmp_path: Path):
    _write_project(tmp_path)
    (tmp_path / "blender/scene_bridge.py").write_bytes(b"# addon integration source\n")
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, extra={"blender/scene_bridge.py": b"# addon integration source\n"})
    records = build_extension.inspect_packages(tmp_path, [package])
    assert records[0].platform == "linux-x64"


def test_inspect_packages_rejects_release_only_content(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, extra={"tests/test_leak.py": b"pass\n"})
    with pytest.raises(RuntimeError, match="release-only path"):
        build_extension.inspect_packages(tmp_path, [package])


def test_inspect_packages_rejects_compiled_python_artifacts(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, extra={"sim/kernel.pyc": b"compiled bytecode"})

    with pytest.raises(
        RuntimeError,
        match=r"compiled Python artifact leaked into package: sim/kernel\.pyc",
    ):
        build_extension.inspect_packages(tmp_path, [package])


def _write_demo_sources(source: Path) -> Path:
    source.mkdir(parents=True, exist_ok=True)
    for demo_id in build_extension.DEMO_IDS:
        (source / f"{demo_id}.blend").write_bytes(b"BLENDER-v500" + demo_id.encode())
        # Untracked local leftovers that must not ride along.
        (source / f"{demo_id}.blend1").write_bytes(b"BLENDER-backup")
        (source / f"{demo_id}_preview.png").write_bytes(b"\x89PNG")
    return source


def test_stage_demo_assets_copies_only_the_demo_blends(tmp_path: Path):
    root = tmp_path / "addon"
    stale = root / "resources" / "demos" / "retired_demo.blend"
    stale.parent.mkdir(parents=True)
    stale.write_bytes(b"BLENDER-old")
    source = _write_demo_sources(tmp_path / "demos")

    staged = build_extension.stage_demo_assets(root, source)

    target = root / "resources" / "demos"
    assert sorted(path.name for path in target.iterdir()) == sorted(
        f"{demo_id}.blend" for demo_id in build_extension.DEMO_IDS)
    assert staged == [target / f"{demo_id}.blend" for demo_id in build_extension.DEMO_IDS]
    assert (target / "dam_break.blend").read_bytes() == (source / "dam_break.blend").read_bytes()


def test_stage_demo_assets_defaults_to_the_repo_demos_directory(tmp_path: Path):
    root = tmp_path / "addon"
    _write_demo_sources(tmp_path / "demos")
    build_extension.stage_demo_assets(root)
    assert (root / "resources" / "demos" / "crown_splash.blend").is_file()


def test_stage_demo_assets_rejects_a_missing_demo(tmp_path: Path):
    source = _write_demo_sources(tmp_path / "demos")
    (source / "paddle_stir.blend").unlink()
    with pytest.raises(RuntimeError, match="paddle_stir.blend"):
        build_extension.stage_demo_assets(tmp_path / "addon", source)
    assert not (tmp_path / "addon" / "resources" / "demos").exists()


def test_stage_demo_assets_rejects_a_non_blender_file(tmp_path: Path):
    source = _write_demo_sources(tmp_path / "demos")
    (source / "chromatic_vortex.blend").write_bytes(b"version https://git-lfs")
    with pytest.raises(RuntimeError, match="not a Blender file"):
        build_extension.stage_demo_assets(tmp_path / "addon", source)


def test_inspect_packages_rejects_a_package_without_a_demo(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    with zipfile.ZipFile(package) as archive:
        kept = {
            name: archive.read(name) for name in archive.namelist()
            if name != "resources/demos/dam_break.blend"
        }
    with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, value in kept.items():
            archive.writestr(name, value)
    with pytest.raises(RuntimeError, match="resources/demos/dam_break.blend"):
        build_extension.inspect_packages(tmp_path, [package])


def test_inspect_packages_rejects_a_corrupt_demo(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, extra={"resources/demos/crown_splash.blend": b"not-a-blend"})
    with pytest.raises(RuntimeError, match="invalid demo crown_splash.blend"):
        build_extension.inspect_packages(tmp_path, [package])


def test_bundled_demo_ids_match_the_gallery_catalog_and_smoke_test(demo_gallery_module):
    DEMO_CATALOG = demo_gallery_module.DEMO_CATALOG

    assert build_extension.DEMO_IDS == tuple(DEMO_CATALOG)
    assert all(
        DEMO_CATALOG[demo_id]["blend_filename"] == f"{demo_id}.blend"
        for demo_id in build_extension.DEMO_IDS
    )
    smoke = build_extension.TOOL_ROOT / "smoke_test_blender.py"
    assert tuple(build_extension._assigned_literal(smoke, "DEMO_IDS")) == (
        build_extension.DEMO_IDS)


def test_build_runs_all_gates_and_emits_checksums(tmp_path: Path):
    root = tmp_path / "addon"
    _write_project(root)
    output = tmp_path / "dist"
    commands: list[list[str]] = []
    environments = []

    def fake_run(command: list[str], cwd: Path, *, env=None):
        commands.append(command)
        if "--command" in command:
            environments.append(dict(env or {}))
        if "--command" in command and command[
            command.index("--command") + 1 : command.index("--command") + 3
        ] == ["extension", "build"]:
            _write_package(
                output / f"fluidsim_warp-{VERSION}-windows_x64.zip",
                platform="windows-x64", source_root=root,
            )
            _write_package(
                output / f"fluidsim_warp-{VERSION}-linux_x64.zip",
                platform="linux-x64", source_root=root,
            )

    fetched: list[Path] = []
    demo_source = _write_demo_sources(tmp_path / "repo_demos")
    packages = build_extension.build(
        root, Path("/opt/blender"), output, runner=fake_run, fetcher=fetched.append,
        demo_source=demo_source)
    assert fetched == []
    assert sorted(path.name for path in (root / "resources" / "demos").iterdir()) == sorted(
        f"{demo_id}.blend" for demo_id in build_extension.DEMO_IDS)
    flattened = [" ".join(command) for command in commands]
    assert any("-m ruff check" in command for command in flattened)
    assert any("-m pytest" in command for command in flattened)
    assert any("-m compileall" in command for command in flattened)
    assert any("extension validate" in command for command in flattened)
    assert any("extension build --split-platforms" in command for command in flattened)
    package_commands = [command for command in commands if "--command" in command]
    assert len(package_commands) == 2
    assert len(environments) == 2
    assert environments[0] == environments[1]
    for key in ("BLENDER_USER_CONFIG", "BLENDER_USER_SCRIPTS",
                "BLENDER_USER_EXTENSIONS", "BLENDER_USER_DATAFILES",
                "PYTHONUSERBASE", "WARP_CACHE_PATH", "TEMP", "TMP", "TMPDIR",
                "XDG_CACHE_HOME"):
        assert Path(environments[0][key]).is_absolute()
        assert not Path(environments[0][key]).exists()  # owned build profile cleaned
    assert "PYTHONPATH" not in environments[0]
    assert "PYTHONHOME" not in environments[0]
    assert all("--factory-startup" in command for command in package_commands)
    assert all("--background" in command for command in package_commands)
    assert all("--offline-mode" in command for command in package_commands)
    assert [path.name for path in packages] == [
        f"fluidsim_warp-{VERSION}-linux_x64.zip",
        f"fluidsim_warp-{VERSION}-windows_x64.zip",
    ]
    assert f"fluidsim_warp-{VERSION}-linux_x64.zip" in (output / "SHA256SUMS.txt").read_text()
    assert f"fluidsim_warp-{VERSION}-windows_x64.zip" in (
        output / "SHA256SUMS.txt"
    ).read_text()


def _runtime_site(root: Path, short: str, marker: str) -> Path:
    site = root / f"warp-{short}"
    (site / "warp").mkdir(parents=True)
    (site / "warp" / "__init__.py").write_text(marker, encoding="utf-8")
    return site


def _write_runtime_manifest(root: Path, versions: dict) -> None:
    (root / "manifest.json").write_text(
        json.dumps({"versions": versions}), encoding="utf-8")


def _write_smoke_wheel(wheel: Path, marker: str) -> str:
    wheel.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr("warp/__init__.py", marker)
    return hashlib.sha256(wheel.read_bytes()).hexdigest()


def test_smoke_extracts_the_cached_locked_wheel_without_using_the_shared_site(
        tmp_path: Path, monkeypatch):
    from tools.runtime import warp_runtime

    wheel_name = LINUX_WHEEL
    root = tmp_path / "runtime"
    site = _runtime_site(root, "1.19", "LOCAL_REBUILD = True\n")
    wheel_file = root / "wheels" / wheel_name
    digest = _write_smoke_wheel(wheel_file, "FROM_LOCK = True\n")
    _write_runtime_manifest(root, {
        "1.19": {"version": "1.19.0", "wheel": wheel_name, "wheel_sha256": digest},
    })
    monkeypatch.setenv(warp_runtime.DIR_ENV, str(root))
    monkeypatch.setattr(
        build_extension, "_host_locked_wheel",
        lambda: (wheel_name, {"sha256": digest, "platform": "linux-x64"}))
    fetched: list[str] = []
    monkeypatch.setattr(
        build_extension, "_fetch_host_wheel",
        lambda platform: fetched.append(platform))

    target = tmp_path / "profile" / "extensions" / ".user" / "ext" / ".local"
    build_extension._provision_smoke_warp(target)

    assert fetched == []
    assert (target / "warp" / "__init__.py").read_text(encoding="utf-8") == "FROM_LOCK = True\n"
    assert (site / "warp" / "__init__.py").read_text(encoding="utf-8") == "LOCAL_REBUILD = True\n"
    assert warp_runtime.resolve("1.19").site == site.resolve()


def test_smoke_keeps_the_checksummed_wheel_for_a_site_only_runtime(
        tmp_path: Path, monkeypatch):
    from tools.runtime import warp_runtime

    root = tmp_path / "runtime"
    _runtime_site(root, "1.19", "LOCAL_REBUILD = True\n")
    _write_runtime_manifest(root, {
        "1.19": {"version": "1.19.0", "wheel": None, "wheel_sha256": None},
    })
    monkeypatch.setenv(warp_runtime.DIR_ENV, str(root))
    wheel_name = LINUX_WHEEL
    wheel = tmp_path / "locked.whl"
    digest = _write_smoke_wheel(wheel, "FROM_LOCK = True\n")
    monkeypatch.setattr(
        build_extension, "_host_locked_wheel",
        lambda: (wheel_name, {"sha256": digest, "platform": "linux-x64"}))
    fetched: list[str] = []

    def fake_fetch(platform: str) -> list[Path]:
        fetched.append(platform)
        return [wheel]

    monkeypatch.setattr(build_extension, "_fetch_host_wheel", fake_fetch)
    target = tmp_path / "smoke" / ".local"
    build_extension._provision_smoke_warp(target)

    assert fetched == ["linux-x64"]
    assert (target / "warp" / "__init__.py").read_text(encoding="utf-8") == "FROM_LOCK = True\n"
    # The rebuilt copy is untouched and still resolves for local tests.
    assert warp_runtime.resolve("1.19").full_version == "1.19.0"
    assert "LOCAL_REBUILD" in (root / "warp-1.19" / "warp" / "__init__.py").read_text(
        encoding="utf-8")


@pytest.mark.parametrize("download_matches_lock", [True, False])
def test_smoke_rechecks_archive_bytes_after_a_corrupt_cache(
        tmp_path: Path, monkeypatch, download_matches_lock):
    from tools.runtime import warp_runtime

    root = tmp_path / "runtime"
    _runtime_site(root, "1.19", "TAMPERED = True\n")
    wheel_name = LINUX_WHEEL
    wheel = tmp_path / "locked.whl"
    digest = _write_smoke_wheel(wheel, "FROM_LOCK = True\n")
    wheel_file = root / "wheels" / wheel_name
    _write_smoke_wheel(wheel_file, "TAMPERED = True\n")
    _write_runtime_manifest(root, {
        "1.19": {"version": "1.19.0", "wheel": wheel_name, "wheel_sha256": digest},
    })
    monkeypatch.setenv(warp_runtime.DIR_ENV, str(root))
    monkeypatch.setattr(
        build_extension, "_host_locked_wheel",
        lambda: (wheel_name, {"sha256": digest, "platform": "linux-x64"}))
    monkeypatch.setattr(build_extension, "_fetch_host_wheel", lambda _platform: [wheel])

    target = tmp_path / "smoke" / ".local"
    if not download_matches_lock:
        _write_smoke_wheel(wheel, "CORRUPT_DOWNLOAD = True\n")
        with pytest.raises(RuntimeError, match="locked Warp wheel checksum mismatch"):
            build_extension._provision_smoke_warp(target)
        assert not target.exists()
        return

    build_extension._provision_smoke_warp(target)

    assert (target / "warp" / "__init__.py").read_text(encoding="utf-8") == "FROM_LOCK = True\n"


def test_host_locked_wheel_is_the_platform_entry(monkeypatch):
    import sys

    sys.path.insert(0, str(build_extension.TOOL_ROOT))
    try:
        import fetch_warp_wheels
    finally:
        sys.path.pop(0)
    # The helper imports this top-level module, the same object smoke uses.
    monkeypatch.setattr(fetch_warp_wheels, "host_platform", lambda: "windows-x64")
    name, meta = build_extension._host_locked_wheel()
    assert name == WINDOWS_WHEEL
    assert meta["platform"] == "windows-x64"
    assert len(meta["sha256"]) == 64


def test_installed_smoke_runs_like_an_artist_launch_and_uninstalls(tmp_path: Path, monkeypatch):
    artist_site = tmp_path / "artist-python"
    artist_site.mkdir()
    sentinel = artist_site / "keep.txt"
    sentinel.write_text("preserve")
    monkeypatch.setenv("PYTHONUSERBASE", str(artist_site))
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    package.write_bytes(b"zip")
    script = tmp_path / "smoke_test_blender.py"
    script.write_text("print('smoke')\n", encoding="utf-8")
    commands: list[list[str]] = []
    environments: list[dict[str, str]] = []

    def fake_run(command: list[str], cwd: Path, *, env=None):
        commands.append(command)
        environments.append(dict(env or {}))

    build_extension.run_installed_smoke(
        Path("/opt/blender"),
        package,
        tmp_path / "repo",
        script,
        runner=fake_run,
        extra_env={"PYTHONPATH": "/validation/warp-site",
                   "PYTHONHOME": "/developer/python",
                   "BLENDER_USER_EXTENSIONS": str(tmp_path / "foreign")},
    )
    background = [command for command in commands if "--background" in command]
    assert len(background) == 2
    # No --python-use-system-env: Blender does not load Warp from PYTHONPATH.
    # Smoke setup places the locked wheel in this extension's owned directory
    # inside the isolated profile.
    assert all("--python-use-system-env" not in command for command in background)
    assert all("PYTHONPATH" not in env for env in environments)
    assert all("PYTHONHOME" not in env for env in environments)
    for suffix, relative in (("CONFIG", "config"), ("SCRIPTS", "scripts"),
                             ("EXTENSIONS", "extensions"), ("DATAFILES", "datafiles")):
        expected = str(tmp_path / "repo-profile" / relative)
        assert all(env[f"BLENDER_USER_{suffix}"] == expected for env in environments)
    expected_cache = str(tmp_path / "repo-profile" / "warp-cache")
    assert all(env.get("WARP_CACHE_PATH") == expected_cache for env in environments)
    assert (tmp_path / "repo-profile" / "warp-cache").is_dir()
    expected_temp = str(tmp_path / "repo-profile" / "temp")
    assert all(env.get("TEMP") == expected_temp for env in environments)
    assert all(env.get("TMP") == expected_temp for env in environments)
    assert (tmp_path / "repo-profile" / "temp").is_dir()
    expected_user_base = str(tmp_path / "repo-profile" / "python-user-base")
    assert all(env.get("PYTHONUSERBASE") == expected_user_base for env in environments)
    assert (tmp_path / "repo-profile" / "python-user-base").is_dir()
    assert sentinel.read_text() == "preserve"
    flattened = [" ".join(command) for command in commands]
    assert any("extension remove fluidsim_ci.fluidsim_warp" in command for command in flattened)


def test_blender_process_environment_recovers_missing_windows_architecture():
    source = {"PATH": "C:/tools"}

    recovered = build_extension._blender_process_environment(
        source, os_name="nt", compiled_platform="win-amd64")
    explicit = build_extension._blender_process_environment(
        {"PROCESSOR_ARCHITECTURE": "ARM64"},
        os_name="nt",
        compiled_platform="win-amd64",
    )

    assert recovered["PROCESSOR_ARCHITECTURE"] == "AMD64"
    assert source == {"PATH": "C:/tools"}
    assert explicit["PROCESSOR_ARCHITECTURE"] == "ARM64"


def test_verify_only_is_successful_without_runtime_binary_payloads(tmp_path: Path):
    _write_project(tmp_path)
    report = tmp_path / "metadata-report.json"
    exit_code = build_extension.main(
        ["--root", str(tmp_path), "--verify-only", "--json-report", str(report)]
    )
    payload = json.loads(report.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert payload["release_ready"] is True
    assert payload["source"]["locked_warp_wheels"] == [LINUX_WHEEL, WINDOWS_WHEEL]


def test_release_metadata_writes_are_atomic_and_strict(tmp_path: Path):
    output = tmp_path / "nested" / "dist"
    package = output / "fluidsim_warp-1.0.255-linux_x64.zip"
    record = build_extension.ArtifactRecord(
        path=package,
        platform="linux-x64",
        runtime_dependency="bundled",
        size=123,
        sha256="a" * 64,
    )

    checksum_path = build_extension._write_checksums(output, [record])
    report_path = output / "build-report.json"
    build_extension._write_json_report(report_path, {"status": "passed", "count": 1})

    assert checksum_path.read_text(encoding="utf-8") == (
        f"{'a' * 64}  {package.name}\n"
    )
    assert json.loads(report_path.read_text(encoding="utf-8")) == {
        "count": 1,
        "status": "passed",
    }
    assert list(output.glob(".*.tmp")) == []

    with pytest.raises(ValueError, match="Out of range float values"):
        build_extension._write_json_report(report_path, {"invalid": float("nan")})
    assert json.loads(report_path.read_text(encoding="utf-8"))["status"] == "passed"
    assert list(output.glob(".*.tmp")) == []


def test_profile_environment_scrubs_imports_and_allows_explicit_source_lane(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source = {"PYTHONPATH": "/developer/warp", "PYTHONHOME": "/developer/python"}
    installed = build_extension._blender_process_environment(source, profile_dir=Path("profile"))
    source_lane = build_extension._blender_process_environment(
        source, profile_dir=Path("source-profile"), allow_source_imports=True)
    assert "PYTHONPATH" not in installed and "PYTHONHOME" not in installed
    assert source_lane["PYTHONPATH"] == source["PYTHONPATH"]
    assert source_lane["PYTHONHOME"] == source["PYTHONHOME"]
    assert Path(installed["BLENDER_USER_CONFIG"]).is_absolute()
    assert source == {"PYTHONPATH": "/developer/warp", "PYTHONHOME": "/developer/python"}


@pytest.mark.parametrize("fail_at", [None, "validate", "build"])
def test_build_preserves_consumer_inventory_and_cleans_only_owned_profile(tmp_path, monkeypatch, fail_at):
    import subprocess

    root = tmp_path / "addon"
    _write_project(root)
    output = tmp_path / "dist"
    consumer = tmp_path / "consumer"
    sentinel = consumer / "extensions" / ".local" / "lib" / "sentinel.whl"
    sentinel.parent.mkdir(parents=True)
    sentinel.write_bytes(b"consumer-wheel")
    for key in ("CONFIG", "SCRIPTS", "EXTENSIONS", "DATAFILES"):
        monkeypatch.setenv(f"BLENDER_USER_{key}", str(consumer / key.lower()))
    monkeypatch.setenv("PYTHONPATH", "/developer/warp")
    before = {p.relative_to(consumer): p.read_bytes() for p in consumer.rglob("*") if p.is_file()}
    profiles = []

    def runner(command, cwd, *, env=None):
        profiles.append(Path(env["BLENDER_USER_EXTENSIONS"]).parent)
        assert profiles[-1].is_dir()
        assert profiles[-1] != consumer
        assert "PYTHONPATH" not in env
        if fail_at in command:
            raise subprocess.CalledProcessError(19, command)
        if "build" in command:
            for platform in ("linux-x64", "windows-x64"):
                _write_package(output / f"fluidsim_warp-{VERSION}-{platform.replace('-', '_')}.zip",
                               platform=platform, source_root=root)

    kwargs = dict(runner=runner, run_python_checks=False,
                  demo_source=_write_demo_sources(tmp_path / "demos"))
    if fail_at:
        with pytest.raises(subprocess.CalledProcessError):
            build_extension.build(root, Path("blender"), output, **kwargs)
    else:
        build_extension.build(root, Path("blender"), output, **kwargs)
    assert profiles and len(set(profiles)) == 1
    assert all(not profile.exists() for profile in profiles)
    assert before == {p.relative_to(consumer): p.read_bytes() for p in consumer.rglob("*") if p.is_file()}


def test_source_parity_rejects_identically_stale_platform_archives(tmp_path: Path):
    _write_project(tmp_path)
    packages = [tmp_path / f"fluidsim_warp-{VERSION}-{platform.replace('-', '_')}.zip"
                for platform in ("windows-x64", "linux-x64")]
    for package, platform in zip(packages, ("windows-x64", "linux-x64"), strict=True):
        _write_package(package, platform=platform)
    (tmp_path / "sim/surface_tension.py").write_bytes(b"# current reviewed source\n")

    with pytest.raises(RuntimeError, match="staged source"):
        build_extension.inspect_packages(tmp_path, packages)


def test_source_parity_rejects_missing_python_module(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, omit=("version.py",))
    with pytest.raises(RuntimeError, match="staged source"):
        build_extension.inspect_packages(tmp_path, [package])


def test_source_parity_rejects_new_source_module_absent_from_archive(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    (tmp_path / "sim/new_feature.py").write_bytes(b"NEW_FEATURE = True\n")
    with pytest.raises(RuntimeError, match="staged source"):
        build_extension.inspect_packages(tmp_path, [package])


@pytest.mark.parametrize("relative", [
    "resources/demos/dam_break.blend",
    "resources/geometry_nodes/fluidsim_render_nodes.blend",
    "resources/effects/vortex_force.json",
])
def test_source_parity_rejects_changed_staged_demo_or_asset(tmp_path: Path, relative: str):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    source = tmp_path / relative
    source.write_bytes(source.read_bytes() + b" ")
    with pytest.raises(RuntimeError, match="staged source"):
        build_extension.inspect_packages(tmp_path, [package])


@pytest.mark.parametrize("relative", ["sim/extra.py", "resources/extra.png"])
def test_source_parity_rejects_extra_archive_payload(tmp_path: Path, relative: str):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, extra={relative: b"archive-only payload\n"})
    with pytest.raises(RuntimeError, match="staged source"):
        build_extension.inspect_packages(tmp_path, [package])


@pytest.mark.parametrize("duplicate", ["sim/surface_tension.py", "sim/./surface_tension.py"])
def test_source_parity_rejects_duplicate_normalized_members(tmp_path: Path, duplicate: str):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    with zipfile.ZipFile(package, "a") as archive:
        if duplicate == "sim/surface_tension.py":
            with pytest.warns(UserWarning, match="Duplicate name"):
                archive.writestr(duplicate, (tmp_path / "sim/surface_tension.py").read_bytes())
        else:
            archive.writestr(duplicate, (tmp_path / "sim/surface_tension.py").read_bytes())
    with pytest.raises(RuntimeError, match="duplicate.*archive"):
        build_extension.inspect_packages(tmp_path, [package])


def test_source_parity_compares_python_bytes_without_newline_normalization(tmp_path: Path):
    _write_project(tmp_path)
    source = tmp_path / "sim/newlines.py"
    source.write_bytes(b"VALUE = 1\n")
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    source.write_bytes(b"VALUE = 1\r\n")
    with pytest.raises(RuntimeError, match="staged source"):
        build_extension.inspect_packages(tmp_path, [package])


def test_source_parity_preserves_platform_generated_metadata_and_root_prefix(tmp_path: Path):
    _write_project(tmp_path)
    packages = []
    for platform in ("windows-x64", "linux-x64"):
        package = tmp_path / f"fluidsim_warp-{VERSION}-{platform.replace('-', '_')}.zip"
        _write_package(package, platform=platform)
        with zipfile.ZipFile(package) as archive:
            contents = {name: archive.read(name) for name in archive.namelist()}
        with zipfile.ZipFile(package, "w") as archive:
            for name, payload in contents.items():
                archive.writestr("fluidsim_warp/" + name, payload)
        packages.append(package)
    records = build_extension.inspect_packages(tmp_path, packages)
    assert {item.platform for item in records} == {"windows-x64", "linux-x64"}


def test_source_parity_rejects_manifest_drift_outside_generated_metadata(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    generated = b'\n[build.generated]\nplatforms = ["linux-x64"]\nwheels = []\n'
    altered = (tmp_path / "blender_manifest.toml").read_bytes().replace(
        b'name = "FluidSim Warp"', b'name = "Different product"')
    _write_package(package, extra={"blender_manifest.toml": altered + generated})
    with pytest.raises(RuntimeError, match="source manifest"):
        build_extension.inspect_packages(tmp_path, [package])


@pytest.mark.parametrize("pattern", ["!resources/keep.png", "resources/**", "**.py", "sim\\\\cache", 7])
def test_source_parity_rejects_unsupported_exclusion_patterns(tmp_path: Path, pattern: str | int):
    _write_project(tmp_path)
    manifest = tmp_path / "blender_manifest.toml"
    manifest.write_text(manifest.read_text().replace(
        "paths_exclude_pattern = [", "paths_exclude_pattern = [\n  " + json.dumps(pattern) + ","),
        encoding="utf8")
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    with pytest.raises(RuntimeError, match="unsupported.*exclusion"):
        build_extension.inspect_packages(tmp_path, [package])


def test_source_parity_applies_supported_exclusions_at_every_depth(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    for relative in ("sim/tests/test_local.py", "resources/.preview/image.png",
                     "sim/__pycache__/local.pyc", "resources/nested/wheels/extra.txt",
                     "sim/local.zip", "resources/nested/pyproject.toml"):
        ignored = tmp_path / relative
        ignored.parent.mkdir(parents=True, exist_ok=True)
        ignored.write_bytes(b"excluded local file")
    records = build_extension.inspect_packages(tmp_path, [package])
    assert len(records) == 1


def test_source_parity_rejects_explicit_build_paths_mode(tmp_path: Path):
    _write_project(tmp_path)
    manifest = tmp_path / "blender_manifest.toml"
    manifest.write_text(manifest.read_text().replace(
        "[build]\n", '[build]\npaths = ["__init__.py"]\n'), encoding="utf8")
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    with pytest.raises(RuntimeError, match="unsupported.*exclusion"):
        build_extension.inspect_packages(tmp_path, [package])


def test_source_parity_exclusions_are_case_sensitive(tmp_path: Path):
    _write_project(tmp_path)
    source = tmp_path / "sim/Tests/runtime.py"
    source.parent.mkdir()
    source.write_bytes(b"RUNTIME = True\n")
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package, omit=("sim/Tests/runtime.py",))
    with pytest.raises(RuntimeError, match="staged source"):
        build_extension.inspect_packages(tmp_path, [package])


def test_source_parity_ignores_source_symlinks_like_blender(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    link = tmp_path / "resources/linked_asset.json"
    try:
        link.symlink_to(tmp_path / "resources/effects/vortex_force.json")
    except OSError as exc:
        pytest.skip(f"Host cannot create the symlink contrast: {exc}")
    records = build_extension.inspect_packages(tmp_path, [package])
    assert len(records) == 1


def test_source_parity_requires_staged_demos_without_mutating_source(tmp_path: Path):
    _write_project(tmp_path)
    package = tmp_path / f"fluidsim_warp-{VERSION}-linux_x64.zip"
    _write_package(package)
    missing = tmp_path / "resources/demos/dam_break.blend"
    missing.unlink()
    with pytest.raises(RuntimeError, match="staged demo"):
        build_extension.inspect_packages(tmp_path, [package])
    assert not missing.exists()
