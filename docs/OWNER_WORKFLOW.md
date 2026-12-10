# Using the autonomous Blender workflow

For the actual artist steps in this add-on, see [Your first FluidSim authoring session](FIRST_AUTHORING_JOURNEY.md).

You describe the product and judge whether it is useful. Agents derive engineering
requirements, run the tools, maintain project state and explain what you can try.
You do not calculate hashes, run release scripts or relay evidence between agents.

## Start or continue an existing add-on

Open a Codex chat in the project and say:

> Use agentic-spec-os and auto. Act as Master Agent for this add-on. My intended
> result is: [describe what an artist should be able to make and how it should feel].
> Inspect the existing work, derive missing Blender and user-workflow requirements,
> maintain the shared delivery state, and deliver the first complete usable journey.
> Run and review it yourself before asking me to try it. Preserve current holds.

For this FluidSim pilot you can simply say:

> Continue FluidSim using the shared delivery workflow. Show me what I can do now,
> demonstrate the installed authoring/edit/undo/save/reopen journey, and explain any
> remaining gaps in normal user language.

## Start a new project

Use a project folder and the same prompt, replacing the vision. Describe a result,
an example starting scene and any constraints you care about. You need not supply
an engineering checklist. MA inspects/infer safely, asks only consequential product
questions, proposes ordinary user journeys and starts the smallest complete one.

## Work with MA and OA

MA owns product meaning, missing requirements and scope decisions. OA builds,
integrates and proves complete journeys. Both read the same project contract and
`.agent/delivery/state.json`; evidence links and handoff are files, not owner memory.
If you want separate long-running MA and OA chats, ask for them explicitly; agents
must use available chat tools only within that authority. A single MA can instead
delegate bounded OA execution without creating a new user-owned chat.

The MA runs `scripts/delivery_workflow.py` to initialize, update, inspect, hand off
and resume. Commands and hashes are the agents' responsibility. This adapter is
durable process state, not a scheduler or promise of unattended future execution.
An active autonomous loop continues work now; a stopped chat resumes when asked.

## See useful progress

Ask: "Show me what an artist can now do, what you actually tested, and what is
still missing." Expect a short user journey, visible proof and concrete gaps.
Task counts, passing unit tests and prepared demos alone are insufficient.
Ask "Show the actual controls" when reviewing a milestone; agents should already
have checked them before handoff. Your artistic feedback informs the next slice.

## Resume after interruption

Say: "Resume the shared delivery workflow and continue until the current user
journey is proven." A fresh agent reads the state/handoff, checks that it is current,
inspects changed source and verifies affected evidence before continuing. If a
handoff or evidence is stale, the agent repairs/retests it instead of asking you
to reconstruct the conversation. If something is truly blocked it explains the
specific missing dependency or decision and completes independent work first.

## Release and holds

"Ready for me to try" means the named journey was tested. It does not mean every
supported platform and feature is release qualified. Agents run release machinery
and explain failures; a missing mandatory journey prevents qualification. Your
existing owner review, merge and publishing holds stay in effect. You may pause,
cancel or change the direction at any time.
