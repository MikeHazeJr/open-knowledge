# Combined starter inspection

Reproduce the local bilingual inspection of the M3 pilot and four starter drafts.
The [manifest](manifest.json) identifies the exact Git commits, input directories,
catalog revisions, pt-BR catalog translation revisions and SHA-256 digests.
Keep this provenance alongside the inspection. The v1 file alone omits the
input list. The tool writes only to stdout and never updates the shared inventory.

## Run from the repository root

Use the [project setup](../../../README.md) and a full Git clone containing
the five pinned commits. Git needs `--no-lazy-fetch` (tested with 2.56.1).
If a shallow or single-branch checkout lacks an input, fetch that exact commit
from the project remote first with `git fetch --no-tags origin <commit>`.
Compilation reads only the specified JSON blobs locally. It ignores moving
branch names, working copies of the catalogs and other files at the pins.
It executes no starter code.

```sh
umask 077
work=$(mktemp -d)
python3 -m content.starter.compilation > "$work/report.json"
python3 -m content.starter.compilation --draft > "$work/draft.json"
python3 -m knowledge check "$work/draft.json"
python3 -m knowledge read learning-object:pcs-headline/check --locale en --preview --catalog "$work/draft.json"
python3 -m knowledge read learning-object:stage-data/compare --locale pt-BR --preview --catalog "$work/draft.json"
python3 -m unittest discover -s content/starter/compilation -v
```

The report includes both IBGE locators, the input pins and the rights holds.
The draft uses canonical v1 JSON. Its 1,278,413 bytes reproduce the earlier
inspection with SHA-256 `fe16b77b1dabfb772eeba9b345155549d824817e47e96506d71049cc265232b2`.
Catalog digests cover the six assembled parts in the project encoding.
Proposal digests cover the exact file bytes. Stop and reconcile any drift.

## What is combined

| Input | Records | Concepts | Added associations to pilot |
| --- | ---: | ---: | ---: |
| Pilot | 162 | 47 | 0 |
| Math, physical science and theory | 92 | 20 | 14 |
| Life, plants and health | 82 | 18 | 9 |
| Technology, arts and music | 77 | 18 | 12 |
| People, culture and skills | 95 | 19 | 7 |
| Total | 508 | 122 | 42 |

All ten pilot domains, ten lenses and the relation definitions stay intact.
The 596 existing links and 42 bilingual associations make 638. The checks
resolve every added association in both directions in both languages.
Four of these associations reuse one fictional table,
`learning-object:stage-data` revision 2.
Only the combined `learning-object:pcs-headline` adds references to three
existing pilot claims. Its Portuguese revision and English translation
both advance from 1 to 2. This affects the review of `project:pcs-bulletin`
and `pathway:pcs-verify` in both languages. The standalone catalogs remain unchanged.

The starters cite 83 distinct URLs in 84 source records. With the pilot the
counts are 128 URLs and 129 records. One IBGE page supports two separate
claims about graphs. The report groups the exact URL while preserving the
two source IDs, locators, claims and citation rights. Each of the 189 unchanged
evidence links joins a claim and a source from the same input. URL counts
do not establish independent evidence or grant rights to text, illustrations
or other resources.

## Holds and further checks

The temporary selection retains catalog revision 8 and machine translation
revision 6 bound to 8. The `trial-compilation` entry tracks original
rights for the selection and link explanations. Its license and
distribution permission remain pending alongside the eight input rights.
All 115 reference rights allow citation only. The catalog carries the medical
review tier. The 26 medical and 32 safety records retain their own review tiers.

Both editions supply 3,017 required fields across 528 depths and 252 lesson
records. Each language still has 509 unreviewed targets including the catalog.
The following commands must fail without creating guest or offline output.

```sh
python3 -m knowledge read question:mpt-stop --catalog "$work/draft.json"
python3 -m reader "$work/guest" --catalog "$work/draft.json"
python3 -m offline pack "$work/edition.zip" --catalog "$work/draft.json"
python3 -m authoring coverage --require-complete --catalog "$work/draft.json" > "$work/languages.json"
python3 -m accessibility.publication --preview --require-ready --catalog "$work/draft.json" > "$work/access.json"
```

This preparation earns no coverage or milestone credit. M3 editorial validation,
independent subject and language reviews, qualified clinical and safety checks,
source verification, rights clearance, accessible rendered checks and the
integration owner's decision remain open. No publishing or deployment is included.
