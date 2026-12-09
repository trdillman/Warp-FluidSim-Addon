# Evolve the private collection

The core registry is `.blender-delivery/collection.json`. It identifies package and
schema versions and the owned core skills/references. Add a new domain collection
by placing a manifest under `.blender-delivery/collections/*.json`. Core skills
discover these files through `bdk.py collections` without requiring edits.

An extension manifest follows this shape.

```json
{
  "schema_version": 1,
  "collections": [{
    "id": "studio-camera",
    "version": "1.0.0",
    "priority": 100,
    "applies_to": ["camera authoring and animation"],
    "skills": [".agents/skills/studio-camera"],
    "references": [".blender-delivery/references/studio-camera.md"]
  }]
}
```

Reference-only collections may use an empty skills list. Skill names must match
their namespaced folder. Keep references project-local and record source/license
provenance for imported material. Use `applies_to` to describe relevance. Agents
select matching collections from the actual product rather than loading every file.

The discovery command validates every manifest, skill and reference. It returns
collections in ascending priority then ID order. Priority is a reading order and
does not supersede owner/project instructions. Duplicate collection IDs and
duplicate skill registrations are errors. Resolve an intentional replacement
through an explicit versioned update of its owning manifest. A reference conflict
must be reconciled against the owner vision and current primary evidence, with the
decision recorded in project state.

Package versions use semantic versioning. A compatible additive skill/reference
uses a minor version. Compatible corrections use a patch version. Changed evidence
schemas or command meanings require a major version and migration instructions.
Project contracts, state, findings and evidence are project-owned and excluded
from package replacement. Installation upgrades compare owned file hashes and
preserve local modifications for explicit reconciliation. Keep old evidence and
rerun only checks whose semantics or inputs changed.

Validate changes with `bdk.py check-package`, skill frontmatter validation and
`python -m unittest discover -s .blender-delivery/tests`. Tests include adding a
reference-only collection without editing the central skills and rejecting a
conflicting extension. Pilot meaningful new guidance against a real project.
