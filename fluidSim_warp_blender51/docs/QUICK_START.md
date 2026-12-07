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

No internet on that machine? Download the wheel named in the preferences on
another computer and press **Install from File** instead.

## 4. Your first simulation

The fastest way to see it working is a demo:

1. Open the **3D View sidebar** (press **N**) and the **FluidSim** tab.
2. Open **Demo Gallery** and pick **Dam Break**.
3. Press **Space** to play. The liquid simulates live.

To make your own:

1. Add a mesh (for example a cube) where the liquid should start, and select
   it.
2. In **Scene Properties → Setup**, click **Set Up & Play…**, choose
   **Quick Liquid**, pick the **Preview Water** preset and confirm.
3. FluidSim builds a domain around it and starts playing.
4. To add walls or a container, select a mesh and use **Add Collider** or
   **Quick Container** in the same menu.

While it plays you can change most settings and see the result straight
away. Settings that need a fresh start show **Apply Changes**; press it, or
**Restart** to go back to the first frame.

## 5. Make it look good

- **Surface Resolution → Resolution Multiplier 2** gives a finer surface
  without slowing the simulation much.
- **Surface → Filters → Sharp Surfacing** makes calm water flat and edges
  crisp. **Surface Waves** adds fine ripples. **Sheet Detail** tears
  splashes into lace and drops.
- **Whitewater** adds foam, bubbles and spray.

## 6. Render it

1. Open **Bake & Export** in the FluidSim sidebar, check the cache folder and
   press **Production Bake**. The bake writes every frame to that folder and
   can be resumed if it stops.
2. Render as usual in Cycles or Eevee. The surface, particles and whitewater
   are normal Blender objects with materials you can change.
3. **Export Surface as Alembic** writes the baked surface for other programs.

## When something goes wrong

| Problem | Fix |
|---|---|
| "Install Warp" is greyed out or says online access is off | Turn on **Allow Online Access** (step 2), or use **Install from File**. |
| It says the driver is too old | Update your NVIDIA driver to R580 or newer. |
| "No CUDA device" | FluidSim needs an NVIDIA GPU. Laptops with two GPUs must run Blender on the NVIDIA one (Windows Settings → Display → Graphics). |
| Play is slow | Use the **Preview Water** preset, raise the voxel size, or turn off whitewater while you block out the shot. |
| It refuses to start and names memory | The scene needs more GPU memory than is free. Follow the recommendation shown in the Simulation panel. |

The full manual is in `docs/user_guide.md` inside the add-on folder.
