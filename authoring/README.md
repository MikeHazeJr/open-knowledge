# Open Knowledge editorial desk

Use this local workbench to inspect, edit and compare **v1 drafts**. An author
can trace a question to its claims and sources. A reviewer can return a
specific revision for correction, check wording and evidence independently,
and examine an earlier version. There is no posting endpoint, user account,
network fetch, automatic license grant or public build.

Run commands from the repository root with [the project's Python 3.12
environment](../README.md#verify). No additional dependency is needed.

## Try the private desk

~~~sh
python3 -m authoring --help
python3 -m authoring inspect content/example --target concept:cotyledon@pt-BR --plan content/inventory.json
python3 -m authoring library --catalog content/example
python3 -m authoring coverage --catalog content/example

umask 077
work=$(mktemp -d)
store="$work/editor"
python3 -m authoring start "$store" content/example
python3 -m authoring desk "$store" "$work/desk.html" --examples
python3 -m authoring desk "$store" "$work/mesa.html" --locale pt-BR
~~~

Open the generated HTML locally in a browser that allows local files.
Use a private directory you control for ongoing work. A temporary directory
is suitable for this exercise only. Keep downloaded forms private too.
The CLI refuses outputs in this repository and existing destination files.
The example and default author can never approve an edition. For real work
read [Roles and review](GOVERNANCE.md) before creating a journal.

1. Find `question:first-leaves`. **Displayed text** starts in the desk language
   when available. Switch to Portuguese or Arabic. The desk remembers your
   choice across records. If a record has no draft in that language, a
   notice identifies the original now on screen. Editing that original
   changes the source. A partial translation marks absent fields separately.
   Compare the wording with the original.
   Use **Inspect claim** and **Inspect source**. **Return** twice restores
   the previous controls, query, language and scroll position.
2. Choose **New record**. Supply a durable slug, public author alias and
   a specific rights entry. The form can start a concept, claim, source,
   skill or text learning object. Add an association with a reason.
   The browser checks basic fields. The CLI checks the complete v1 graph.
3. **References** lists the actual v1 source IDs and their evidence. Use
   **Citation evidence** to record a specific edition, credit and rights
   notice on a link. Final review requires an explicit entry for every source.
   With `--examples`, six separate [intake exercises](REFERENCES.md) are available
   at the end. **Draft a citation** requires a new ID, your own summary,
   a checked date and separate authored rights. It never copies the work
   or asserts a supporting claim.
4. Edit an original or a translation. **Translate passage** retains the
   permanent anchors. **Catalog text** covers taxonomy and link explanations.
   **Review queue** lists the native language gaps. Choose **Save changes**, explain why,
   then save the private JSON file. The browser does not write to the journal.
   Keep the tab open until the new form passes validation. Reopen a fresh desk
   after committing an edit. The journal's queue and counts reflect that
   saved version.

~~~sh
python3 -m authoring edit "$store" "$work/edit.json"
python3 -m authoring status "$store" --queue
python3 -m authoring compare "$store" 1 2 --target question:first-leaves
python3 -m authoring history "$store" --version 1 --target question:first-leaves
python3 -m authoring export "$store" "$work/draft.json"
python3 -m knowledge check "$work/draft.json"
python3 -m knowledge compare content/example "$work/draft.json"
~~~

Use the actual path of the downloaded file. `export` always writes just the
unapproved v1 material with the original draft or example mode. The ordinary
guest path `python3 -m knowledge read --catalog "$work/draft.json" which-leaves`
must refuse it. A local editor may explicitly use `--preview` in the reference
CLI. Do not transfer preview files to readers, search, caches or offline
packages.

## Text-only workflow

~~~sh
python3 -m authoring checkout "$store" "$work/change.json"
python3 -m authoring status "$store" --target claim:interval
~~~

Edit `catalog` in that form using the [v1 contract](../docs/contract.md).
All v1 fields are available, including tables, inline anchors, skills,
projects, pathways, vocabulary, translation provenance and rights. Use
`references` only for [private item evidence](REFERENCES.md) and
`components` for [connected activities and media](COMPONENTS.md). Set a
nonpersonal `reason` and keep the base `snapshot`. Use `edit` as above.
To start with an original in a different language, first declare its
autonym and direction in `locales`. Use its tag on every required field.
The development display default does not set the original language.

For a new concept, submit its record, claim, evidence edge, source, own
rights and locator rights in one complete valid draft. Reuse existing
records where appropriate. Only the six fixed names or a single bundle
are read at import. Adjacent files and history are never catalog inputs.

A second valid draft can replace the current material using the snapshot
returned by `status`. Capture it once when starting an edit. A stale form
will be refused. Use the same stored snapshot for one operation only.

~~~sh
snapshot=$(python3 -m authoring status "$store" | python3 -c 'import json,sys; print(json.load(sys.stdin)["snapshot"])')
python3 -m authoring import "$store" NEW_DRAFT --snapshot "$snapshot" --reason "Check corrected sources"
~~~

A material edit starts a fresh review round. The tool advances changed
revisions, runs `revisions.compare`, protects old destinations and reports
dependent reviews. This includes changed claim locators, citation rights,
terminology and translated links. It clears **all** decisions on each
new selection as a conservative local policy, even if only a few entries
were affected. It never rebases language approvals on its own.

Use `compare STORE BEFORE [AFTER]` to compare saved versions. Omit the last
number to use the current selection. The summary separates shared v1 impact
from changed private rights evidence and component inventories. With `--target ID` it shows exact
before and after values for the target and its citation trail, including
translations and references. Paths refer to this trace. Ordered lists are
compared by position. A null side means the item was absent. Keep this
output private too. Review notes and role assignments stay in the journal.

## Stale translations and restore

- Compare the whole translation with the new original. Update
  `sourceRevision`, translator, method, wording and permissions as needed.
  **Update translation basis** records the current original revision after
  comparison. Save and apply the original edit first. Both the new text and
  the new basis require fresh review.
- To advance the original independently, omit a translation with
  `python3 -m authoring omit "$store" 'concept:cotyledon@pt-BR' --snapshot "$snapshot" --reason "Await language review"`.
  Use `all` to prepare an originals-only selection. This detaches the
  corresponding fields and ledger entries together. Earlier versions retain
  the text privately. This workflow is for private review and preview only.
  Omitting English or Brazilian Portuguese prevents publication.
- Use `history` to inspect earlier versions. To recover their material, run
  `python3 -m authoring restore "$store" 1 --snapshot "$snapshot" --reason "Reconsider earlier wording"`.
  Supply a fresh snapshot after any intervening edit. A restore is a new
  draft. It cannot copy approvals, demote revisions, erase a permanent route
  or restore a withdrawn version. For an incompatible rollback, carry the
  safe wording into a forward correction that preserves destinations.
- Keep `head` separately to detect unanticipated history changes. `snapshot`
  identifies a selection. `head` also advances for decisions on that selection.
  See [audit and recovery](GOVERNANCE.md#audit-and-recovery).

## Verification and scope

Every published lesson must have complete, separately reviewed native
English and Brazilian Portuguese editions. See [the launch gate](GOVERNANCE.md#native-editions).
Use `python3 -m authoring coverage --store "$store" --require-complete`
before requesting a distribution decision. It deliberately fails on this
example and any selection relying on fallback. This differs from the
inventory check, which tracks a plan and its representative slots.

~~~sh
python3 -m authoring verify
make verify
~~~

The first command runs this lane's offline tests, including Chromium and
ordinary CLI round trips. The second remains the integration owner's M1
suite. With a trusted M2 checkout, also run the [Atlas exchange test](HANDOFF.md#verify-the-atlas-handoff).
[Goals and results](GOALS.md) distinguish the tested behaviors from
human decisions. [The handoff](HANDOFF.md) describes the existing source
interface and the proposed extension for optional further reading.
