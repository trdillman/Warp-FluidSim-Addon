"""FSPT real-time renderer (spec v2).

Milestone M1: the water tracer. It ray-marches FluidSim's narrow-band render
SDF in place on the GPU, traces static scene objects through one Warp mesh
BVH, and lights the result with a water-aware integrator (deterministic
Fresnel split for the first specular events, Beer-Lambert absorption, and
next-event estimation with MIS for the world and lamps).

Kernel modules here never import bpy. ``scene`` reads Blender data and is
imported lazily by callers that run inside Blender.
"""

SPEC_VERSION = "fspt-rt-v2"
MILESTONE = "M1"
