# Private review and correction procedure

This is an offline desk for one trusted custodian. Contributors may decline
to participate. No part of reading depends on an editorial role. The
[editorial policy](../docs/editorial.md) still applies. This tool can check a
recorded workflow. It cannot establish identity, fluency, independence,
consent, copyright, safety, factual truth or the date someone read a source.

## Before opening a review

Use private storage outside version control, web roots, public downloads and
sync shares. Only the custodian has write access. Keep the appointment record,
conflicts check, actual credentials, legal evidence and contact details
outside both the tool and the repository. Ask for consent to a public alias
and a brief public-safe qualification. Real reviewer appointments, approved
content licenses and live distribution arrangements remain open.

The owner must independently verify each person's identity, relevant subject,
language variety, jurisdiction, scope, authority, conflicts and expiry.
Assign one stable ID, one public alias and one role per person. Reserve
`pt-BR` for verified competence in Brazilian Portuguese. `pt` and `pt-PT` do
not qualify. The custodian records only the following allowlist outside the
repository. There is no built-in approval roster.

| Field | Meaning |
| --- | --- |
| Outer JSON object | Keys are the assigned lower-case IDs, such as a local role identifier. Values are the objects below. |
| `alias` | Unique public pseudonym, compared using compatibility normalization, case folding and removal of formatting controls |
| `role` | Exactly one of `author`, `editor`, `specialist`, `clinician`, `language`, `rights`, `moderator`, `owner` |
| `through` | Last effective UTC calendar date in YYYY-MM-DD form |
| `qualification` | Public-safe competence summary, required for every reviewer. Never include certificates or private identifiers. |
| `locales` | For language review only, a nonempty list of exact authorized language tags |

The roster is fixed at creation. Use `--by` to record whose decision the
custodian has independently verified. This is a role lookup. It provides
**no remote authentication, digital signature or proof of who typed the
command**. Never offer the CLI, store or role switch to a submitter. Reject
untrusted rosters, work folders and prefilled decisions. Use a new roster and
fresh review for changed appointments. On revocation or a suspected compromise,
stop distribution, record a hold, preserve the restricted history and
reestablish the roster independently before starting again.

## Review a selection

~~~sh
python3 -m authoring start STORE SOURCE --roster PRIVATE_ROSTER --by AUTHOR
python3 -m authoring status STORE --queue
python3 -m authoring coverage --store STORE
python3 -m authoring submit STORE --snapshot SNAPSHOT --by AUTHOR
python3 -m authoring desk STORE PRIVATE_HTML --reviewer REVIEWER --locale pt-BR
python3 -m authoring worksheet STORE BLANK_JSON --by REVIEWER
python3 -m authoring assess STORE COMPLETED_JSON --by REVIEWER
~~~

Use actual paths and assigned IDs in place of the upper-case placeholders.
The browser worksheet and text-only worksheet are alternatives. Check the
snapshot against the custodian's record. Open the exact material and sources.
Compare versions using `python3 -m authoring compare STORE BEFORE AFTER --target ID`.
Resolve `sourcesAwaitingEvidence` before final review. Even a link needs
a documented edition, credit, rights basis and specific use decision.
Mark each point deliberately and give a short public-safe basis. Submit
only completed rows. Blank forms, incomplete confirmations, duplicates,
altered tasks, expired roles, replay from another journal, and review by
a named author or translator fail. Resolve a wrong name or stale decision
by returning the selection for correction.

| Responsibility | Required evidence |
| --- | --- |
| Author | Originality, assistance, stable routes, source checks, scope, risk, attribution, alternatives and a reason for each change. Can edit, submit or recover earlier material. |
| Editor | Open every source and exact edition, check reachability, locator, corrections and retractions. Verify standard claims and records in context, including conflicting evidence. |
| Specialist or clinician | Check safety or medical content respectively, including translations. Withhold material outside verified expertise. Where multiple specialties are necessary, require all reports privately and hold if v1 cannot convey the decision. |
| Language reviewer | Check every original and translation in context against the exact source revision. Verify meaning, native usage, vocabulary, examples, numbers, dates, links, alternatives and presentation. Explicitly compare machine or assisted text with the original. |
| Rights reviewer | Check each grant, citation and selected component independently. Verify authority, notices and compatibility using the [item procedure](REFERENCES.md). |
| Moderator | Verify consent, independence, assistance, attribution, age suitability, bias, abuse, privacy and the correction history. Hold urgent concerns immediately. |
| Final subject reviewer | Request another worksheet once all preceding checks pass. Review the exact assembly, links, duplicates, disclosures, native editions, controls and connected media. |
| Owner | Examine the approved draft, exact commit, external evidence and release scope separately. Can record a local decision or stop distribution. |

Subject and language reviewers are different people. The role list cannot
distinguish one person using different aliases. The moderator must do that
outside the tool. Confirm each supporting passage and any material limitations.
A reviewer who cannot open a source or verify a claim should request changes.
Never approve based on link status alone.

## Native editions

Initial launch requires **English and Brazilian Portuguese** for every
lesson. Both must work directly through language selection. The source can
originate in any language. Other fixture languages, including Arabic, do
not create additional launch obligations. Every included translation still
needs its own valid v1 review.

~~~sh
python3 -m authoring coverage --catalog content/example
python3 -m authoring coverage --store STORE --require-complete
~~~

The report reads the actual maps without applying a language fallback. It
includes every original and translated target, the package, vocabulary,
level titles and bodies, criteria, hints, table captions and headings,
claims, scopes, source descriptions, taxonomy and edge explanations.
It lists missing paths, methods and stale source revisions. Shared table
cells containing letters are held for localization. Keep numeric data
language-neutral and words and units in localized headings. Check the
actual formatting, isolated expressions, structured term runs and meaning
with fluent reviewers. A matching pair of keys cannot prove writing quality.

The desk checks direction for both official languages. A passage containing
only explicitly foreign-language prose lacks native coverage. Deliberate
embedded names or expressions with native surrounding text appear separately
in the report and trigger an explicit language review. Use `zxx` only for
non-linguistic material. Untagged prose, names, quotations and formulas
still need inspection. Resolve all flagged text with the rendered-language
reviewer before a combined release.

Local media descriptors require both launch languages for text alternatives,
transcripts and captions as applicable. v1 cannot admit binary distribution.
Use the [private component checklist](COMPONENTS.md) to bind activity
controls, feedback, captions, transcripts and other surfaces to exact
lesson and file revisions. Distribution of those surfaces remains on hold.
Linked activity controls, external media and alternative equivalence require
M4/M6 verification on the combined build. The final reviewer must inspect
them explicitly. This desk cannot discover external assets from the six files.
A human review of each publication target and separate subject and language
decisions remain mandatory, even when every field is present.

`--require-complete` exits 1 for incomplete language work and 2 for invalid
input. An otherwise valid raw import has no trusted decisions. Omission of
a stale translation keeps the original available in private editing and
preview. Omitting a required language **cannot qualify the package**.
Missing native fields prevent final assembly. Authorization is checked
separately. No field in this report becomes a condition for any guest.
Keep the last valid publication freely available at every level unless
withdrawn. Preserve that selection independently of the candidate journal.
Never replace it with a draft, a partial translation or a fallback.

## Approval and distribution

~~~sh
python3 -m authoring proof STORE PRIVATE_REVIEWED_JSON --by OWNER
python3 -m authoring receipt STORE UNSIGNED_JSON --by OWNER
python3 -m authoring authorize STORE SIGNED_DECISION_JSON --by OWNER
python3 -m authoring preflight STORE --expected INDEPENDENTLY_RETAINED_HEAD
~~~

The owner may inspect the exact public-safe v1 approvals in a **draft**
proof. The v1 subject decision carries the actual subject role and reviewer,
and `languageQualification` records the separate language reviewer and tag.
The full individual decisions and permission evidence remain private.
Inspection exports and proofs are never guest bundles.

The receipt starts unsigned. The custodian must confirm the actual reviewed
40-character commit, the channel, the rationale and separate affirmative
owner permission. A commit's format is checked locally. Its relationship
to a release must be established independently. The local preflight checks
the retained journal head, snapshot, reviewed bytes, decision, role currency,
language coverage and the ordinary v1 validator, export and guest constructor
in memory. It returns only a digest. There is no publish, upload or deploy
operation here. A future integrator would separately match that exact digest,
content, licenses, commit, channel and authorization after M9 qualification.

Look at `atlasHolds` in `status` before asking for a receipt. The current
Atlas builder requires English as the initial language and flags explicitly
embedded foreign language runs, even after private editorial review. The
owner form waits for resolution. Keep legitimate names and expressions
intact. Discuss those cases with the integration owner. Do not relabel
prose as `zxx`, change a learner's language or remove an edition to pass a
build. Private review and draft inspection remain available.

## Corrections, withdrawals and appeals

1. Record only a stable target, affected revision, category, concise issue
   and supporting evidence. Keep raw reports elsewhere. A reviewer can
   select **Request changes** or supply a private JSON object with
   `snapshot`, `target`, `revision`, `category` and `basis` to
   `python3 -m authoring request STORE FORM --by REVIEWER`. Categories are
   `evidence`, `rights`, `safety`, `language`, `links`, `privacy` and `other`.
   Use `catalog` for assembly and rights issues and `target@locale` for
   translated text. A reviewer may propose a precise correction in the
   request. The author applies it in a fresh checkout. Anyone who becomes
   an author of the revised material must be credited and recused from
   approval. Assign the decision to an independent qualified reviewer.
2. For urgent risk or an already authorized version, stop distribution.
   A moderator or owner uses `python3 -m authoring withdraw STORE FORM --by MODERATOR`
   with numeric `version`, `target`, numeric `revision`, `category`, a
   public-safe `notice` and a different canonical `replacement` record ID
   or JSON null. Confirm replacements manually. The journal holds matching
   material and blocks restoring withdrawn versions. It cannot retract
   copies already held by readers. Plan a visible notice, correction map
   and offline update with the integration owner. Do not redirect to a
   different meaning or silently reuse a retired ID.
3. Trace sources, claims, inline terms, dependent records and translations.
   Correct the affected material, explain the change, compare versions
   and repeat all reviews. Inspect external dependencies and test prior
   routes, corrected bytes and a safe rollback. Never restart distribution
   from an old authorization.
4. For a disputed decision, retain the previous findings and request a
   different qualified, conflict-free review through the custodian. No
   automatic reinstatement. A new roster requires a new private journal
   and a separate restricted record of prior notices and holds.

## Contribution and safeguarding

Public posting, uploads, learner submissions, contact features and open
moderation queues are disabled. Before any community feature is considered,
define jurisdiction-specific age and consent rules, private reporting,
role separation, abuse response, retention, appeal rights and emergency
ownership with qualified people. A child should never need to disclose an
identity, create an account, communicate with adults or share work to read.
Keep submission intake separate from private learning history.

For a future restricted intake, quarantine reports, minimize personal data,
limit access and check consent, plagiarism, attribution, bias, harassment,
unsafe instructions and age suitability. Escalate credible safety or privacy
incidents to the designated qualified steward through an approved private
process. Avoid forwarding harmful details. Preserve only necessary evidence,
define deletion and backup expiry before collection and review unresolved
holds regularly. No participants, channels or response commitments are
assumed by this implementation.

## Audit and recovery

Journal files are unencrypted and custodian-only. Each entry links to the
preceding digest, records a UTC date and operation, and is installed without
overwriting an existing entry. Reopening replays decisions against their
specific tasks. Keep the latest `head` independently in restricted storage
and use `history STORE --expected HEAD` after recovery. Hashes without a
trusted comparison record cannot prove that a log was never rewritten or
truncated. Preserve an intact private backup, verify it in isolation and
compare any withdrawal notices before using it. If the result is uncertain,
keep distribution on hold. Test restore without touching the original store.
Keep private notes, forms and credentials out of Git, CI and guest paths.
