# FluidSim Warp — Quick Start

Interactive GPU liquid simulation for Blender. Press Play and the liquid
simulates in the viewport while you change settings.

## What you need

- **Windows 10 or 11, 64-bit.**
- **Blender 5.2 LTS** (5.2.0 or any newer 5.2.x).
- **An NVIDIA graphics card** with a recent driver (R580 series or newer,
  which supports CUDA 13). AMD, Intel and Apple GPUs are not supported, and
  there is no CPU fallback.
- **About 150 MB free** for the NVIDIA Warp download, plus room for caches.
- An internet connection once, to download NVIDIA Warp (or the wheel file,
  see step 3).

## 1. Install the add-on

1. In Blender, open **Edit → Preferences → Get Extensions**.
2. Open the menu at the top right (the small arrow) and choose
   **Install from Disk…**.
3. Pick the `fluidsim_warp-4.1.0-windows_x64.zip` file you downloaded.

## 2. Allow online access

FluidSim downloads one file, NVIDIA Warp, the GPU engine it runs on. Blender
blocks downloads until you allow them: **Edit → Preferences → System →
Network → Allow Online Access**.

## 3. Install NVIDIA Warp

1. Open **Edit → Preferences → Add-ons → FluidSim Warp**.
2. Press **Install Warp**. It downloads the exact tested version (about
   135 MB) from PyPI and checks it before installing.
3. Restart Blender when it asks.

No internet on that machine? On another computer, download
`warp_lang-1.19.0-py3-none-win_amd64.whl` from
[pypi.org/project/warp-lang/1.19.0](https://pypi.org/project/warp-lang/1.19.0/#files),
copy it over and press **Install from File**. Only that exact file is
accepted.

## 4. Your first simulation

The fastest way to see it working is a demo:

1. Open the **3D View sidebar** (press **N**) and the **FluidSim** tab.
2. Open **Demo Gallery** and pick **Dam Break**.
3. Press **Space** to play. The liquid simulates live.

To make your own:

1. Add a mesh (for example a cube) where the liquid should start, and select
   it.
2. In **Scene Properties → Setup**, click **Set Up & Play…**, leave the mode
   on **Quick Liquid** and confirm. It uses the fast **Preview Water**
   settings.
3. FluidSim builds a domain around it and starts playing.
4. To add walls or obstacles to that setup, select a mesh, click **Set Up &
   Play…** again, set the mode to **Add Collider** and confirm.

**Quick Container** is a different starting point: select a closed mesh
(a glass, a tank) and it becomes the container, filled with liquid to a
height. Use it instead of Quick Liquid, not after it, because it resizes
the domain and resets the settings.

While it plays you can change most settings and see the result straight
away. Settings that need a fresh start show **Apply Changes**; press it, or
**Restart** to go back to the first frame.

## 5. Make it look good

- In **Surface Reconstruction → Resolution & Cadence**, set **Resolution
  Mode** to **Multiplier** and **Resolution Multiplier** to 2 for a finer
  surface without slowing the simulation much.
- **Surface Reconstruction → Filters → Sharp Surfacing** makes calm water flat and edges
  crisp. **Surface Waves** adds fine ripples. **Sheet Detail** tears
  splashes into lace and drops.
- **Whitewater** adds foam, bubbles and spray.

## 6. Render it

1. Save your .blend file first (the cache goes in a folder next to it), or
   set an absolute cache folder.
2. Open **Bake & Export** in the FluidSim sidebar and press **Production
   Bake**. The bake writes every frame to the cache folder and can be resumed
   if it stops.
3. When the bake has finished, press **Play Cache** so the timeline shows
   the baked frames. Without it
   the render runs the live simulation again.
4. Render as usual in Cycles or Eevee. The surface, particles and whitewater
   are normal Blender objects with materials you can change.
5. **Export Surface as Alembic** writes the baked surface for other programs.

## When something goes wrong

| Problem | Fix |
|---|---|
| FluidSim reports Warp from a path it does not own | Keep the other add-on's Warp in place. Install FluidSim in a separate Blender profile without the conflicting add-on. If Warp is bundled into Blender, use a clean Blender installation for that profile. |
| "Install Warp" is greyed out or says online access is off | Turn on **Allow Online Access** (step 2), or use **Install from File**. |
| It says the driver is too old | Update your NVIDIA driver to R580 or newer. |
| "No CUDA device" | FluidSim needs an NVIDIA GPU. Laptops with two GPUs must run Blender on the NVIDIA one (Windows Settings → Display → Graphics). |
| Play is slow | Use the **Preview Water** preset, raise the voxel size, or turn off whitewater while you block out the shot. |
| It refuses to start and names memory | The scene needs more GPU memory than is free. Follow the recommendation shown in the Simulation panel. |

The full manual is in `docs/user_guide.md` inside the add-on folder.
