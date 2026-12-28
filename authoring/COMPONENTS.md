# Check activities, media and every language outcome

A v1 lesson may connect to text, controls or media outside the catalog.
Use `components` in the **private checkout** to review first-party surfaces
that share a lesson's authors, language methods, permissions, risk and
reviewers. The list starts empty. Verify that it covers the complete build
before review. The desk cannot discover a missing activity from a catalog.
The shared owner must decide how a combined release proves completeness.

## Record what people actually encounter

1. Identify the canonical lesson and exact level. List every connected
   activity or medium with a stable, unique lower-case ID. Keep a separate
   copy of the actual material on authorized private storage.
2. For every language, record the exact v1 original or translation revision
   and corresponding authored rights ID. Pin the exact component file or
   deterministic package bytes with its lowercase SHA-256 digest. For
   translations, pin `sourceDigest` to the original component. Check both
   digests independently against the actual files.
3. Walk the entire experience and inventory every distinct field. Use
   stable paths such as `controls/length`, `feedback/retry`, `hints/second`,
   `result/boundary` and `captions/intro`. Each value is a short first-party
   string or an exact locator within the pinned edition. Keep private
   information, third-party text, file paths and work files out of the form.
4. Use the same field paths for each edition, even for optional depths,
   errors and less frequent outcomes. Include diagrams, chapter titles,
   transcripts, descriptions, credits and every accessible alternative.
   Markup, a successful download or identical placeholder text does not
   prove equivalence. Review the rendered result in context.
5. If the activity needs a different author, risk level, translation method,
   permission, reviewer or use of external material, hold it for the shared
   contract owner. Use [item evidence](REFERENCES.md) for external sources.
   Never assign the lesson's authorship or license to someone else's work.

This fictitious fragment illustrates the shape only. The repeated digits
are placeholders. It confers no permission or review.

~~~json
{
  "id": "practice",
  "target": "concept:marker",
  "level": "spot",
  "kind": "activity",
  "editions": {
    "en": {
      "revision": 1,
      "rights": "local",
      "sha256": "1111111111111111111111111111111111111111111111111111111111111111",
      "fields": {
        "instructions": "Draw a mark.",
        "controls/draw": "Draw",
        "feedback/retry": "Try again.",
        "feedback/complete": "One mark.",
        "alternative": "Describe a mark."
      }
    },
    "pt-BR": {
      "revision": 1,
      "rights": "local",
      "sha256": "2222222222222222222222222222222222222222222222222222222222222222",
      "sourceDigest": "1111111111111111111111111111111111111111111111111111111111111111",
      "fields": {
        "instructions": "Desenhe uma marca.",
        "controls/draw": "Desenhar",
        "feedback/retry": "Tente novamente.",
        "feedback/complete": "Uma marca.",
        "alternative": "Descreva uma marca."
      }
    }
  }
}
~~~

## Review the combined selection

| Kind | Minimum field groups |
| --- | --- |
| `activity` | `instructions`, `controls`, `feedback`, `alternative` |
| `simulation` | `instructions`, `controls`, `limits`, `units`, `result`, `reset`, `alternative`, `data` |
| `image` | `caption`, `alternative` |
| `model` | `alternative` |
| `audio` | `controls`, `alternative`, `transcript` |
| `video` | `controls`, `alternative`, `transcript`, `captions` |

Use `alternative` for the equivalent accessible description or interaction.
Use `data` for the corresponding accessible data or table. Add individual
keys for each value, heading and unit that a learner needs to compare.
For an instructional figure, check its caption separately from its description.

Use `edit` and then `coverage --store STORE`. The report checks the union of
listed fields across editions and all mandatory groups. It flags stale
record revisions, old source digests and missing paths. For example, removing
just `feedback/retry` in Brazilian Portuguese must stop completion.
The [negative cases](tests/test_components.py) also check captions, missing
rights, changed originals and incomplete language review separately.

Changing a private inventory invalidates every decision on the proposal.
Use `compare` with the lesson ID to inspect changes. Each relevant subject,
language and rights worksheet pins the component. Verify every credit, file,
translated interface and outcome. For a simulation, compare a prediction,
a one-variable change, a boundary and reset against independent source-based
calculations in both languages. Check units and tolerances. Confirm that
text and tables convey equivalent results without graphics or sound.
Request corrections on the exact lesson or translated revision.

A selection with components shows `requiresComponentContract`. It can
complete private review. The proof and distribution decision remain
unavailable because v1 cannot express these files and dependencies.
`export` always contains the raw v1 draft only. Never count dropped
components, partial previews or local decisions as a reviewed combined
release. Keep the last independently authorized edition available unless
withdrawn.
