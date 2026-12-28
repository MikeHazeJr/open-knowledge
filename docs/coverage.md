# Living curriculum inventory

This is an evolving editorial plan for people at any education level. It is
separate from the guest catalog, the [milestone ledger](goals/INDEX.md) and
each person's private history. None of its counts measure anyone's ability or
block a reading path. A stable platform can ship with gaps in the inventory.
The requested topics are a starting map, with no claim of exhaustive coverage.

## Inspect the plan

From the repository root, use the current [plan](../content/inventory.json)
and [example](../content/example/), or name a separate plan and catalog.
The JSON report includes every language, target, gap and recorded source ID.
The text view selects one language. Both are editorial tools. Browse the
[linked curriculum map](curriculum.md) to compare questions, activity choices,
source leads and proposed cross-domain links. Its 34 topic groups organize the
page. The more detailed subdomains in the structured plan can overlap.

```sh
python3 -m knowledge coverage
python3 -m knowledge coverage --locale pt-BR
mkdir -p dist
python3 -m knowledge coverage content/inventory.json --catalog content/example --json > dist/coverage.json
```

Revision 3 keeps all 780 slots and all 15 draft evidence entries from revision 2.
It adds 498 slots across 28 new clusters plus 12 table slots in the existing
astronomy and quantum theory clusters. Each language gains 255 planned slots.
Across 69 subdomains and 91 clusters, the example now gives **1,275 planned,
15 draft, 0 reviewed and 0 published**. The 510 additions include 170 slots
at each depth. Each slot counts once, even when several subjects share it.

The [quantum paths](curriculum.md#quantum-paths) and other links are optional
ways to explore the plan. The map retains all 63 original pairs of linked
proposals and adds 81 more. Return links support navigation in either direction.
They add no lesson evidence or access requirements.
The [pilot inspection](../content/pilot/README.md) substitutes a separate
draft catalog and plan for comparison. Its totals stay separate.

The format is [inventory v1](../schemas/inventory.schema.json). Use
[`inventory.report(plan, catalog)`](../knowledge/inventory.py) after loading
both files. The returned `open-knowledge.coverage/1` object is a derived report.
Regenerate after edits. The plan's revision, the catalog revision, its mode,
draft label provenance, definitions, selected evidence and totals travel with
it. Keep the original plan and matching catalog revision for reproducibility.
An invalid or missing plan cannot affect a guest read or content export.

## Extend the map

- Domain IDs belong to the catalog's extensible taxonomy. A subdomain has a
  stable, language-independent key and can belong to several families.
  Oceanography links physical and life sciences. Scientific imaging connects
  technology and the visual arts. Preserve the keys across label changes.
- A cluster gathers related questions or project ideas across subdomains.
  Each mapped row has a unique `proposal` key that resolves to an anchor in
  the subject map. Publish planning changes to both files together.
  Each cluster names the desired explanation depths and representations. First look,
  explanation and advanced inquiry describe approaches to a subject. People
  can start with any of them. Keep an accessible text route, optional
  alternative representations and active investigation where appropriate.
- Add a subdomain or cluster to the corresponding array. Add localized labels
  for each planned language and advance the plan revision. The initial labels
  are AI-assisted drafts with machine translations and pending rights. Never
  publish the plan as reviewed knowledge. Move candidate language into the
  normal source and translation workflow before publication.
- Each cluster's selected depths × representations × languages define the
  slots a team wants to track. Change these deliberately and record why in
  version history. A slot is a representative example, not a full course.
  More detail can become another cluster. Never interpret the fraction of
  slots filled as a percentage of human knowledge or educational attainment.
- `risk` records the planned review tier. Health and veterinary material need
  appropriately qualified clinicians. Lab equipment, fabrication, electronics
  and personal safety require safety specialists where indicated. Keep personal
  safety centered on avoiding harm, de-escalation, boundaries and seeking help.
  Treat competing historical interpretations, beliefs and schools of thought
  with attribution. Check claims and evidence on their merits. Help people
  identify bias and bad-faith tactics without teaching manipulation.

## Record evidence

Add one representative per slot to `evidence`. Use a canonical record ID and
level, an exact record revision and, for a translation, its independent
`translationRevision`. For example, the Portuguese activity supplies one slot.

```json
{
  "cluster": "seed-growth",
  "depth": "explanation",
  "representation": "text",
  "locale": "pt-BR",
  "target": "learning-object:seedling-stages/compare",
  "revision": 1
}
```

The target must have a relevant domain and compatible representation. Its
title, summary, level label, body and applicable hints, criterion or table
headings must exist in the claimed language. A fallback to Portuguese can keep
an English reader moving without earning English coverage. V1 verifies text,
tables and projects. Other planned formats require M4 contracts and tests
before they can receive credit. Do not attach a media claim to a text link.

| Status | Evidence rule |
| --- | --- |
| Planned | No material attached to that exact combination |
| Draft | A valid example or incomplete review or rights along the evidence trail |
| Reviewed | A non-example package, material, related claims, evidence sources and applicable translation have approval metadata and cleared rights for the recorded uses |
| Published | Reviewed evidence in a validated `published` catalog. This describes the selected catalog, never a live hosting or launch check |

The [validator](../knowledge/inventory.py) rejects duplicate slots, unsupported
states, wrong revisions, missing references, withdrawn evidence and risk
downgrades. Inspect `claims`, `sources`, `rights`, `reviewsComplete` and
`rightsCleared` in the report against the matching catalog, which carries
locators, actual review metadata and credits. A link-only citation gives no
right to redistribute the linked work. Reviewers must still assess fit to
the proposed depth, disciplinary accuracy, language quality, all linked
resources and the adequacy of a path. The representative slot does not
certify an entire pathway, the domain map, a whole translation or an outcome.
Before publication, [check every lesson revision](integration.md#published-lesson-checks)
in every official language. A missing or stale edition cannot earn completion
credit even if a different edition has reviewed evidence.
