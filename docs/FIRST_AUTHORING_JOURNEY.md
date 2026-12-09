# Your first FluidSim authoring session

Ask the Master Agent: "Open the tested isolated FluidSim tutorial session and
walk me through creating, changing, undoing and reopening my own simulation."
The agent handles package installation, dependencies and test setup. Your usual
Blender profile and projects should stay untouched during this introduction.

1. On a fresh Blender profile, keep the Quick Setup defaults and click **Continue**,
   then dismiss the splash. Start with a new General scene and select the cube.
   Hover over the 3D viewport.
2. Press Ctrl+K to open FluidSim's command palette, type **guided setup**, press
   Enter, keep **Quick Liquid**, leave
   **Start Playback** off, and confirm. The cube is your fluid source and a domain
   surrounds it. This is an authored setup you can edit, not a prebuilt demo.
3. Select the source cube. Press G, X, 1, Enter to move it. Ctrl+Z restores its
   position; Shift+Ctrl+Z redoes the move. Blender's normal undo should preserve
   a coherent FluidSim setup too. If you undo the setup itself, redo restores it.
4. With the viewport active, Space starts timeline playback. You should see real
   fluid output changing. Space pauses. Shift+Left Arrow returns to the start.
5. Press N to show the sidebar and choose the **FluidSim** tab. Its numbered
   stages organize setup, simulation, appearance and baking. Ask the agent to
   explain and demonstrate one parameter at a time using the actual controls.
6. Save your `.blend` under a new name, reopen it, and check that the source,
   domain and authored settings remain. A saved scene preserves authoring; do
   not assume it also contains a production simulation cache.

Tell the MA the result you want to create, or point out anything confusing.
The MA turns that into engineering decisions and tests. You should not need
internal Python commands, hash values or cache surgery to perform ordinary work.

This is the representative journey under automated GUI verification for the
workflow pilot. Its report determines which steps are proven; this tutorial is
not a declaration that every FluidSim feature or supported platform is qualified.
