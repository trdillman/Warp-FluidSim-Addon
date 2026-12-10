# Host runtime adapter

BDK scripts validate project files and evidence. The executing agent connects the
installed candidate to the host's actual Blender tools. Every Blender launch,
including headless tests and GUI journeys, must go through blender-gate with
automatic routing. Declare workflow requirements, input files, an owned session
and bounded kill time. Omit node pins, pool-kind filters and forced local/offload
options. The gate chooses a destination satisfying the declared requirements.

## Required adapter behavior

Allocate a fresh run directory and a separately owned gate run/session for each submission.
Keep that run's copied inputs, isolated profile, outputs and receipts in its own
directory. Bind the submitted candidate and script copies in the freeze manifest.
Concurrent jobs and retries must use distinct directories and sessions. Retrieve
outputs by that submission's job ID. A shared `latest` location cannot identify
which run produced the evidence.

Use the genuine caller-provided or autodetected chat identity when submitting.
Never invent a resumable chat ID, including a fabricated `codex:` session string.
For an actively supervised pilot, select synchronous execution or a documented
no-auto-resume mode when supported. Attach using the exact gate-issued run/session
identifier. Run/session allocation does not authorize creating another chat.
Keep automatic destination routing throughout.

1. Freeze the candidate archive, acceptance contract and test inputs before launch.
2. Submit the frozen inputs with the required Blender version, GUI/headless surface,
   GPU requirements when genuinely needed, isolated profile and bounded run time.
3. Install or enable the exact frozen archive in that isolated profile. Record the
   archive SHA-256 inside the runtime and compare installed module files with the
   archive entries. Record loaded module path and relevant source hashes. Failed
   identity checks must fail semantic assertions.
4. Drive the public journey. GUI evidence must open the actual relevant controls
   and inspect their visible state. Operator tests can assert resulting data but
   cannot establish panel layout or discoverability. Avoid changing user profiles.
5. Write an assertion receipt containing the archive hash, actual surface and
   environment, and named Boolean
   assertions. Preserve log, screenshots and resulting data files where relevant.
   A failed assertion remains a failure even if Blender exits zero.
6. Collect the gate job ID, assigned node, OS/GPU, Blender version, add-on module,
   optional Warp/dependency versions, exit status and returned logs. Capture the
   gate receipt and verify the submitted script and candidate identities for that
   job before interpreting its outputs. Inspect both
   process and semantic outcomes. Populate results `run` metadata and hash the
   returned receipt from the actual run. Review the content before `verify`.

Use available purpose-built gate/MCP tools. A host without an accessible gate
should probe the configured route once and report the specific connection or
capability error. Complete independent package/discovery work while resolving it.
Do not substitute another project or fabricated receipt for the target runtime.

The adapter is project-specific because UI paths and assertions differ. Register
its script in the freeze manifest. Gate command syntax belongs to the installed
host tool documentation. BDK does not hardcode a workstation or require a paid
remote service. On a different host, configure a compatible auto-routing gate
adapter before running Blender proof.
