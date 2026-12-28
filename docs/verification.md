# How to verify M1

Work in a clean checkout at one revision. Follow the [README](../README.md)
for installation, the CLI walkthrough and local export. Run `make verify`.
The suite checks project links offline, validates the authoring example and
runs the actual CLI and library contracts. No external content service,
credentials or learner profile are needed. The [example](../content/example/)
is deliberately unapproved. Only isolated tests simulate a published package
with fictional metadata.

## Repeatable scenarios

| Check | What to inspect |
| --- | --- |
| [Guest](../tests/test_reader.py) and [local data](../tests/test_learner.py) | Enumerate canonical IDs, aliases, depths and terms. Open the last step first. Remove advisory links for every route across nine language requests. Check each inline definition, deeper destination and exact return in each request. Compare content before and after clearing visits. Reject unusable private state independently |
| [Language](../tests/test_languages.py) | Check composed and combining accents, mixed-case regional tags, homonyms, visible fallback, stale language metadata and an original lesson before and after adding English |
| [Offline browser](../tests/test_browser.py) | Load the CLI output through an in-memory document route in offline Chromium. Use keyboard disclosures, follow a definition, return twice to the exact occurrences without scripts, and check the target after two Back actions. Check automatic Back focus separately with the linked editions’ local script enabled. Test language, direction and accessible names at 320 CSS pixels |
| [Browser locale adapter](../knowledge/intl.mjs) | A separate offline test enables scripts only for this optional module. Check dates, decimal separators, units and vocabulary matches with the browser's locale data |
| [Graph](../tests/test_graph.py) and [inventory](../tests/test_inventory.py) | Try malformed relationships, unsupported causation, missing IDs, structural cycles, extra domains and inconsistent planning evidence. Compare the linked subject map against every proposal. Rename Brazilian cluster and subdomain labels, reorder the plan and compare IDs, references and evidence |
| [Editorial](../tests/test_editorial.py) and [revisions](../tests/test_revisions.py) | Change a source, translated wording, citation rights, approval or stable alias. Try a canonically equivalent reviewer name, an invisible qualification and an approval before the evidence check. Inspect refusals and affected reviews. A valid JSON structure cannot prove a citation supports a statement |
| [Portability](../tests/test_bundle.py) | Restore the six source files in a fresh directory, re-export and compare bytes. Check language fragments and switch links against local edition files. Verify a broken history file cannot change guest reading or the export |

For a manual cycle check, use a disposable copy of the example. In
`links.json`, keep the hard recommendation from `concept:true-leaf` to
`concept:cotyledon`. Add a second copy with those endpoints reversed and
the same advisory flag. Running `python3 -m knowledge check` on the copy
must report a hard prerequisite cycle. Changing only the new edge to
`soft-foundation` should make that check pass. Neither edge can restrict
what a visitor reads.

After verification, `git status --porcelain` should print nothing. The tests
use temporary paths. The walkthrough writes to ignored `dist/` directories.
Choose fresh paths when repeating commands that create new directories.
Do not commit generated packages, test histories, logs, permissions or submitted
content.

## Public CI boundary

The [verification workflow](../.github/workflows/verify.yml) runs one ordinary Ubuntu 24.04 job on pushes to main
and the M1 working branches, and pull requests targeting main. Use only
read access to repository contents. Cancel superseded runs. Limit a job to
15 minutes, skip private repositories and upload no artifacts. Never pass
secrets or use a privileged fork event. Pin checkout and Python setup by
commit. The [CI dependencies](../requirements-ci.txt) pin the wheels for
CPython 3.12 on x86-64 Linux. Review new versions and hashes before replacing
them. The Playwright package selects its matching Chromium headless shell.
An empty `CHROMIUM_PATH` selects that browser even if a system copy exists.
After installation all contract checks run locally. A CI result cannot
authorize distribution.

## Human checks still open

1. **Access and languages, M2 and M6.** Try the same passages on a keyboard,
   mobile device and screen reader with competent English and Brazilian
   Portuguese speakers. Include headsets or other devices people actually use.
   Test announced names and expansion, language changes at a word, explicit
   returns and Back, punctuation, Arabic direction, text zoom and reflow.
   Repeat with storage denied, absent, corrupt and cleared. Qualify low
   bandwidth, static mirrors and local file readers. The managed browser here
   disallowed direct file URLs. The in-memory route checks document behavior.
2. **Subject matter, M3 and M7.** Verify each primary citation, locator, date,
   author, revision, scope and permitted use. Distinguish suggestions from
   causes and observed intervals from invented values. Use qualified safety
   and clinical reviewers for relevant subjects. Confirm actual rights and
   qualifications outside the catalog. Have competent Brazilian Portuguese
   reviewers assess original wording, search terms, UI and learning activities.
3. **Participation, M3, M4 and M9.** With consent, observe whether learners
   can explain and apply ideas in a new situation through different formats.
   Record build, platform, input method and number and nature of blocked tasks
   without identifying participants. Human understanding, language quality,
   assistive technology compatibility and conformance are unverified.

## Review findings carried into the contract

The multilingual and graph reviews both identified spelling and Back focus
problems. The language and browser checks now exercise canonical spellings,
`PT-br` matching, Brazilian navigation controls, repeated-term context and
visible return focus. Revision comparison covers alias reassignment, term
swaps, translated wording, changed support and downstream approval impact.
The structured inventory links every subject proposal without counting
planned translations as available content.

The [editorial guide](editorial.md) covers factual review. In particular,
no checker can infer from a valid source ID that a passage supports a
causal claim. V1 allows one stance per claim and source pair. Record ambiguity
and resolve conflicting passages before sign-off. The [integration plan](integration.md)
assigns full-text discovery, network interaction, independent language review,
corrections and real-device qualification to future work.
