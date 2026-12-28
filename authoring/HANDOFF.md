# Handoff to the integrator, M2, M3, M4 and M6

The common base is `1422ee06655041d7c6c023522f31c4341f6bd27b`.
This lane also checked the shared navigation and reference requirements in
[the later documentation-only update](https://github.com/MikeHazeJr/open-knowledge/blob/6afe5c5e1614d8519e10d9e140feff2eff729e93/docs/integration.md#shared-acceptance-checks).
The [complete lesson checks](https://github.com/MikeHazeJr/open-knowledge/blob/6ef9feaeddb4323cff4e74c9b56d622414dad300/docs/integration.md#published-lesson-checks)
also apply here.
Integration owns changes to the [closed v1 contract](../docs/contract.md).
No new reader dependency, source registry or wire format is required here.
The desk uses M1's internal `knowledge.languages._fields` and
`knowledge.revisions._versions` to keep language and revision projections
consistent. Please coordinate changes to those helpers with the checks in
`authoring/tests/`. Stable public equivalents would allow the desk to stop
depending on private helpers.

## Exchange today

M3 chooses a source and reuses its canonical `source:slug` through the
six files. Supply the exact title, edition where known, publisher, HTTPS
URL and checked date. Put limitations and why it helps in original prose.
A source record's `sourceLocale` describes that prose. State the linked
work's actual language explicitly when they differ. Keep a dedicated
`locatorRights` for the pointer. The original explanation has independent
authored rights. M7 requires an explicit [evidence entry](REFERENCES.md#private-evidence-form)
per source before final approval, including a checked edition, work language,
specific credit, rights evidence and intended use. The ledger stays private.

Use one `evidence` edge per claim and source pair with an exact locator,
stance and localized reason. Include qualifications and contrary evidence.
For example, inspect the actual v1 records and reader result together.

~~~sh
python3 -m authoring inspect content/example --target claim:interval
python3 -m authoring library --catalog content/example
python3 -m knowledge read --preview claim:interval
python3 -m knowledge read --preview source:nist
~~~

The M1 example's interval claim cites the NIST explanation of the second.
The time bounds are inferences under stated assumptions. The citation
does not turn fictional observations into measurements. Confirm the source
and assumptions independently. To check the pilot, substitute its directory
and actual claim IDs. To assess the impact of a correction, pass
`--previous PREVIOUS` and optionally `--plan PLAN` to `inspect`. A plan can
legitimately need new evidence revisions after an edit. The integration
owner updates it separately.

M2 can follow `claim → evidence → source` and derive a list from the same
source records and revisions. Show the title, edition and language if
known, locator, original direction, stance and reason. Keep the URL as
an explicit external action with a connection notice. Never prefetch it,
frame the work or substitute it for a core explanation. The authoring
`library` command is a **private inspection view**. Do not feed its output,
the local work folder, a proof, an intake exercise or a downloaded form
to a guest. Only the integration owner's validated public bundle belongs
in reader ingestion. Public access still requires an actual distribution
decision. A catalog flag alone proves nothing.

The integrator should run `python3 -m authoring coverage --store STORE
--require-complete` against the private selection before any publication
decision, with `preflight` against the separate retained head afterward.
Every English and Brazilian Portuguese text map needs direct coverage
and independent subject and language checks. Arabic remains a fixture.
A selected language should show its native
text at every depth. Fallback is useful in drafts and for unsupported
requests and explicitly labeled legacy gaps. M4 and M6 must separately verify every connected activity,
interface string, label, caption and alternative on the assembled edition.
Never make an editorial gate a learner prerequisite.

A text or image offered as an optional resource does not establish
evidence. An unused v1 source can appear in a general reference list after
review. v1 cannot bind optional further reading to a particular concept.
Do not manufacture a claim, supportive stance or association just to
make the link appear. The source record's own review and rights are
required even if no claim points at it.

M4 retains its own original or separately cleared media and equivalent
text. For review only, pin the exact file digest, credit, rights evidence,
intended use and alternatives in the private form. M7 will hold binary
distribution. M6 should verify source labels and fallback with English
and Brazilian Portuguese readers. Starting at a deep question, follow a
term and a source. Return twice with focus, search, scroll and language
unchanged. Test with keyboard, touch and screen reader. Repeat offline
and with storage refused. A broken external link needs a visible
explanation and must leave the core text readable.

The M4 [draft field report](https://github.com/MikeHazeJr/open-knowledge/blob/cfae7272f576f136512e89d5b045904b2e412aeb/activities/language_review.py)
lists material outside the catalog. M7 offers a private [component checklist](COMPONENTS.md)
for these items. It requires explicit version and credit checks. The
integrator must reconcile the complete activity inventory, model outputs,
locale, dependencies and guest delivery against the actual combined build.
No producer or consumer has adopted a new shared contract through this lane.

### Check the common example across lanes

These are M7 findings on the unreviewed base example for the five
[M4 preview targets](https://github.com/MikeHazeJr/open-knowledge/blob/cfae7272f576f136512e89d5b045904b2e412aeb/activities/preview.py).
Every original is at revision 1. Counts are missing direct fields across
each entire owner. A zero still needs independent approval.

| Target | English gaps | Brazilian Portuguese gaps |
| --- | ---: | ---: |
| `learning-object:two-notes/reason` | 0 | 4 |
| `learning-object:two-checks/predict` | 0 | 0 |
| `learning-object:seedling-stages/compare` | 5 | 0 |
| `skill:bound-an-event` | 0 | 5 |
| `project:leaf-story` | 0 | 6 |

The table's Portuguese translation at revision 1 matches its source revision,
but the related skill still needs its own edition. See the [M6 rendered
checks](https://github.com/MikeHazeJr/open-knowledge/blob/85c27dc4d4c234f7242056d9f81d872518c5750c/accessibility/native-editions.md).
M7 includes vocabulary maps whenever supplied. M6 tracks optional synonyms
separately. Compare the underlying fields before comparing totals. Resolve
every embedded language change with fluent reviewers. M6 checks observed
rendering, navigation and offline parity independently. M7's private
`alternative` and `data` entries must be matched to the actual descriptions,
controls and accessible tables. Never infer rendered coverage from the form.

## Check the M3 draft

Use the six files from the [M3 pilot](https://github.com/MikeHazeJr/open-knowledge/tree/73bc7e194fd36d3ffbe41cb03a33c37ca81fe006/content/pilot)
in an isolated checkout. Keep the pilot's draft state and pending permission.

~~~sh
python3 -m authoring inspect content/pilot --previous content/example --target question:more-mass
python3 -m authoring library --catalog content/pilot
python3 -m authoring coverage --catalog content/pilot --require-complete
~~~

The last command must exit 1 on the unreviewed selection. Follow
`question:more-mass` to `claim:barley-mass`, then `source:esoil`. Inspect
the stance, locator, localized reason and reference credit together.
Retain qualifying and conflicting sources. The suggested further reading
in the pilot's prose adds no machine-readable evidence or permission.
The source-specific permission review still requires exact editions,
work languages, credit, notices and intended use in private working files.

## Verify the Atlas handoff

Run `python3 -m authoring.tests.check_atlas` in a trusted integrated checkout
with [the M2 reader](https://github.com/MikeHazeJr/open-knowledge/blob/5dd37ce696349f201b0129352bea37bbec645df7/reader/INTEGRATION.md)
on the same base. This optional test is separate from the M7 suite because
the reader belongs to another lane. It invokes the actual `python3 -m reader`
entry point with disposable material. Draft and reviewed-draft inputs must
produce no build. The complete fictional selection must preserve catalog
bytes and both language levels. In offline Chromium the test enters the
lesson directly at 320 CSS pixels in each launch language, checks the
actual passage and evidence locator, follows the source link by keyboard
and verifies the source language, focus and absence of storage use. The
page bytes are intercepted at a test origin. No service is started and
no publication file is retained.

M2 and M7 both include supplied vocabulary in their checks. The current
reader also requires an English default and holds embedded language
changes in either official edition. M7 preserves legitimate names in
the draft, requires contextual review and holds the owner form pending
resolution with the integration owner. These are build checks only.
They must never restrict guest access to an already published lesson.

## Narrow proposal for future integration review

The following two fragments intentionally fail v1. See
[the compatibility test](tests/test_library.py). They are examples for the
single contract owner, without any producer or consumer switch.

~~~json
{"edition":"Second edition","resourceLocale":"pt-BR"}
~~~

These follow the proposed M2 names for optional properties of an existing
source in a future version. `resourceLocale` would identify the linked edition, independently of
the original language of the citation. Do not infer it from a hostname,
an author or a search result. The private form's `resource.locale` and
`resource.edition` are candidates for human verification. Never transfer
the private record wholesale. Verify `resourceKind`, `resourceFormat`
and the exact `resourceRights` reference separately if adopted.
M3's proposed `resourceLicense` also fails v1 on a pointer grant. Keep
that grant at `citation-only`. Any new representation of a work's terms
must bind its own scope, dated evidence and exceptions. The two proposals
need one coordinated decision before implementation.

~~~json
{
  "from":"concept:marker",
  "type":"further-reading",
  "to":"source:card",
  "locator":"Test row 1",
  "why":{"en":"Compare another fictional mark.","pt-BR":"Compare outra marca fictícia."}
}
~~~

A future learning-record-to-source edge could carry a localized reason
and precise locator without a stance. It must never count toward claim
support. Keep canonical IDs and revision impact across changes. Any
richer media proposal must also bind the exact component, permitted
operations, credit, notices, alternatives, language, withdrawal and
redistribution evidence. Version that proposal together with M4. Do not
extend v1 approval semantics by silently mapping incompatible licenses.

If adopted, start with a versioned schema and dual validation in an
isolated copy. Preserve all v1 IDs, routes, ordered bodies, grants,
translation bases and claims. Add new information only after human
inspection and invalidate affected decisions. Test a missing edition,
a stale translation, a new optional edge without supporting evidence,
a removed source and an offline reader. Old readers must reject an
unsupported version and retain the last independently cleared copy,
unless withdrawn. For rollback, restore that copy and its prior reader
together. Never strip unfamiliar rights or evidence just to load a newer
package into v1.
