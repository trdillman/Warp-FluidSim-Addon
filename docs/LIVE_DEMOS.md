# Show any demo live

One command opens a demo the way an artist would see it: the latest add-on from
this checkout, installed into the demo's own saved Blender profile, Live
Simulation on, cache playback off, the Liquid Deck on, and Play pressed in the
3D Viewport. The solver steps as the timeline plays. Nothing is baked or
replayed. Your normal Blender profile is never touched. The demo's separate
saved profile retains settings across launches. Use `--fresh-profile` for one
run with a new profile.

```powershell
python tools/demos/live_demo.py --list
python tools/demos/live_demo.py --blender "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --demo dam_break
```

Demos: `dam_break`, `crown_splash`, `paddle_stir`, `chromatic_vortex`,
`buoyancy_ladder`, `water_wheel`, `viscosity_race`, `deep_plunge`,
`capillary_droplet` and `nets_showcase` (the 2 mm draft), all tracked in `demos/`, and
the opt-in `tsunami_parthenon` and `upres_cove`. The shipped ten are also in the
add-on's Demo Gallery and the Liquid Deck's demo palette, which load them the same
way (the gallery switches the Surface Nets mesh on for the Nets Showcase).

## The reusable Warp runtime

Launching never downloads Warp. Warp 1.20 (default) and 1.19 (legacy) live side by
side in `.runtime/` at the root of the main checkout (git-ignored, shared by every
worktree), with the Warp kernel cache in `.runtime/kc`. Build it once:

```powershell
python tools/runtime/setup_warp_runtime.py --from-site <venv>\Lib\site-packages --wheel <wheel>
```

Both options may be repeated, once per version. Add `--download` only when a version
exists nowhere on the machine. A launcher whose runtime or version is missing stops
and prints that command.

A separate clone (not a worktree of the one holding `.runtime/`) uses the same
runtime through a git-ignored `.runtime-path` file at its root, holding one line:
the folder path. Its code must include this runtime support.

### Saved Blender profile

The live demo keeps one Blender profile in `<runtime>/blender-profile`, so Blender
settings persist between launches. The add-on in it is removed, rebuilt from the
checkout you launch from, reinstalled and compared file by file every time, so a
stale copy cannot run. `--fresh-profile` uses a throwaway temporary profile instead,
and so does a second demo started while one is open.

Pick the legacy release with `--warp 1.19` on the live demo, or
`$env:FLUIDSIM_WARP_RUNTIME = '1.19'` for it, the demo build and render scripts and
pytest. `FLUIDSIM_WARP_RUNTIME_DIR` points at a runtime somewhere else. The release
smoke test and the production gate always use the certified 1.19. Machines without a
`.runtime` folder (CI, cloud nodes) run tests and builders with their installed Warp.

## Opt-in demos and the 1 mm hero

`tsunami_parthenon`, `upres_cove` and the 1 mm hero of `nets_showcase` are not
tracked `.blend` files. Add `--build` to author the scene first, or leave it off
when it is already there.

```powershell
python tools/demos/live_demo.py --blender ... --demo upres_cove --build
python tools/demos/live_demo.py --blender ... --demo nets_showcase --preset hero --build
```

`nets_showcase` needs the Surface Nets backend. The launcher sets
`FLUIDSIM_SURFACE_BACKEND=nets` for you and the in-Blender script refuses to
start the demo without it. **Speed:** the 1 mm hero takes about 0.75 s per step on
a 4080 SUPER, so live it plays at roughly one frame a second. The tracked 2 mm draft
is the one to show at a comfortable pace.

## What it does, in order

1. Builds the extension zip from this checkout (`tools/release/build_extension.py`,
   Python checks skipped).
2. Installs the zip into the saved profile (below). Warp and its kernel
   cache come from the reusable runtime (above) and survive closing Blender.
3. Starts Blender on the demo. A small script (`live_demo_boot.py`) checks the
   add-on that loaded is the one in that profile, turns on Live, turns off
   cache writing and playback, shows the Liquid Deck, switches the viewport to
   Material Preview through the camera, and presses Play.
4. Every five seconds it writes `live_status.json` (frame, particles, step time,
   Live and Deck state, add-on path) into the profile, or to `--report`, so a run can
   be checked without watching the window.

Options: `--shading SOLID` for a lighter viewport, `--no-camera-view`,
`--fresh-profile`, `--keep-profile`, `--quit-after SECONDS`, `--prepare-only` (build and install, do not open Blender).
It needs a CUDA GPU, like every FluidSim run.
