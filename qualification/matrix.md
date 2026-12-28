# Combined qualification checks

Every row is **open**. Use the [receipt rules](README.md#evidence-to-keep-privately)
on the same frozen build. A skipped, unsupported or unobserved case cannot pass.

## M9.1 · Guest to workshop to Studio

### iPhone first

Use a physical iPhone in portrait with Safari and the integrated regular
reader. Start online in a fresh disposable profile with no saved state.
Keep Studio visit recording and browser-copy saving off. Leave Safari’s
native tab history available for the two Forward actions in I9.
Enable Reduce Motion and start in pt-BR. Record iOS, Safari, text setting,
viewport and enabled voices. Use fictional work only. Follow I1–I10 in order.

Run twice, independently. First tap with VoiceOver off. Then use VoiceOver,
swiping to move, double-tapping to activate and using the native picker or
rotor. Keep app narration off. Listen for equivalent meaning in the selected
language. Check the VoiceOver cursor separately from visual or DOM focus.
Mark inaccessible steps failed before trying a workaround.

| ID | Action | Touch and display | VoiceOver |
| --- | --- | --- | --- |
| I1 | Cold-open `index.html?lang=pt-BR#question:higher-note/change/model`. | Português do Brasil, *Mude só o comprimento* and the exact term in view. No account or preceding task. | Hear the Portuguese context and *frequência fundamental* as a definition control with its collapsed state. |
| I2 | Enlarge text to 200% while focused. Separately cold-open at the enlarged setting and continue. | Term stays visible. Read the page without lateral scrolling, clipping or overlapping controls. | Reading position stays on the same term. Next and previous reach its neighbors without a trap. |
| I3 | Expand *frequência fundamental*, read its meaning, then follow *Explorar Série harmônica de uma corda*. | The inline definition precedes the dive. Land at `#concept:harmonic-series/deeper`, *Por que números inteiros?* | Hear expanded state, definition, distinct link and destination heading. |
| I4 | Choose *Experimente o modelo da corda*. Keep mode 1, tension 40 N and mass per length 4 g/m. | `#~workshop/concept:harmonic-series/deeper` opens at the workshop heading. The 0,5 m setting gives 100 Hz and 10 ms. | Hear the workshop heading, *Comprimento vibrante*, 0,5 m and the initial 100 Hz, 10 ms result. |
| I5 | Predict the change if desired. Change only length to 1 m. Compare the result with the selected row. | 50 Hz, 20 ms and 2 m wavelength. No answer or audio needed. | Hear 50 Hz and 20 ms. Reading the row associates each number with its column. No stale result presented as current. |
| I6 | Choose *Usar apenas texto e dados*. Read the exposed description, select chapter three and open its transcript. | Diagram and legend disappear together. Description, result, table and corresponding caption remain. No required motion. | Hear the checked state. Reach description, chapter text and matching transcript in order. No orphaned legend. |
| I7 | Use *Idioma deste trecho* below the model. Switch pt-BR → en → pt-BR. | Both switches focus the result and retain the source, 1 m trial, chapter, transcript and text mode. | Hear each new language and its focused 50 Hz, 20 ms result. The voice changes appropriately. |
| I8 | Use *Voltar a Por que números inteiros?*, then *Voltar a frequência fundamental em Mude só o comprimento*. | Return first to I3's depth and then I1's precise occurrence, fully visible in pt-BR. | Hear the depth heading then the original term and its current state. Continue reading there. |
| I9 | Go Forward twice in the same tab. Return to the concept and reopen the model. Reset. Change to 1 m again, then reload the workshop. | Forward and reopening retain 1 m and 50 Hz. Reset and reload each restore 0,5 m and 100 Hz. No trial value in the URL. | Hear 50 Hz on each return, then 100 Hz after reset and after reload. Focus remains meaningful. |
| I10 | Reopen I1. Open *Ateliê*, bookmark the term and choose *Voltar ao trecho*. | Tab-only work, recording off. Return to the same term, language and depth. | Hear dialog name and privacy state. Bookmark confirmation is perceivable. Closing returns the cursor to the term. |

Test the real size control available. Record the attained scale. If 200% is
unavailable, leave that check open and repeat on a supported setup. Check
width and visible focus through every step. Recheck with the phone rotated.

For I4–I5 use an ideal uniform string with both ends fixed. Wave speed is
`√(40 / 0.004) = 100 m/s`. In mode 1 the wavelength is twice the vibrating
length. Doubling that length halves the frequency. These are model predictions.

### Repeat under independent conditions

Keep touch and speech receipts separate. Repeat in en and pt-BR. For English
use `index.html?lang=en#question:higher-note/change/model`, *fundamental
frequency*, *Why whole numbers?* and *Try the string model*. Reverse the
switches. Use a new profile for each condition. Never clear a person's own
browser data.

| ID | Entry and setting | Interaction | Required observation |
| --- | --- | --- | --- |
| C1 | Online I1, then loaded offline | Let the document load, disconnect Wi-Fi and cellular, confirm disconnection and repeat I3–I9 up to reset. | The loaded trial, caption, language and exact returns work without another fetch. Report reload separately. |
| C2 | Cold offline, actual downloaded package | Close Safari, disconnect, move the extracted folder and open `index.html` from Files. Record the actual handler and scheme. | No service or cache needed. Verify local links and matching revision. If policy prevents opening, record blocked. Check the packaged instructions and try a supported text alternative separately. |
| C3 | Script-free package, `text/catalog-pt-BR.html#question:higher-note/change/model` and `text/index.html#question:higher-note/change/model` | Follow the text workshop link. Compare both lengths, captions, transcript, source return and printed copy. | Static settings give the same values and units. No live control required. Verify every supported package against its online revision, including credit and update notices. |
| C4 | I1 with site storage refused, then separately with browser history writes refused | Read, switch at the term, return and use a temporary note. Try saving a browser copy. Distinguish refusal from an empty store. | Language changes keep the exact term and focus. Reading and in-page returns work. Explain unsaved work. Record whether the address bar changes. No implicit persistence or recording. |
| C5 | I10 with storage available | Opt into visits only, visit a depth, pause, visit another, resume the first, then clear filtered history. Opt in again and visit a new term. | Pausing omits the second visit. Clearing removes visits and Resume while preserving the bookmark. New Resume works. Saving a browser copy remains a separate choice. |

### Complete the combined path

Repeat learner-facing cases on the iPhone and a physical desktop with
keyboard alone and with a named screen reader, such as NVDA in Firefox.
Use both official languages, real versions and each supported delivery channel.
Also check Android with Chrome and TalkBack. Record each platform separately.
Apply the full [lesson and simulation checks](../docs/integration.md#published-lesson-checks)
to every item. Use [the normal guest builder](../reader/README.md) for
eligible catalogs only. Record any changed route against its stable ID.

| ID | Start | Interaction | Required observation |
| --- | --- | --- | --- |
| J1 | Guest `index.html`, then `#~search` | Confirm default English. Search *root*, switch to pt-BR and compare *germinação* with *germinacao*. Search *raiz*, choose the plant meaning, follow the link to the polynomial meaning and return twice. | Both spellings find germinação. Only eligible records appear. Restore query, subject, meaning, language, scroll position and focus. A regional request discloses any fallback. |
| J2 | `#~map/concept:plant-root`, `#~references` and `#~paths` | Expand, pan, zoom, read edge reasons and switch to list only. Open a source and return. Start a path at its last step. | Map and list agree on IDs, direction, reasons and references. Distinguish evidence from further reading and flag online links. No graphics, prerequisite, score or payment gate. |
| J3 | Release manifest, all ten families | Cold-open every ID, alias, depth, term and step with absent, cleared and incomplete history. Compare editions and downloads. Follow one accessible path per family. | Complete reviewed text, vocabulary, examples, activities, feedback, alternatives and sources. Separately check mixed scripts on the Arabic fixture and announced fallback on preview and legacy fixtures. No fallback earns coverage. |
| J4 | I4 and the event-window model (`#interval-model` in the [activity example](../activities/README.md)) | Check assumptions, boundary, one change and reset via keyboard and text. Given reliable checks and a leaf that persists once visible, use absence on day 4 and presence on day 6. Add absence on day 5. | Window changes from (4, 6] to (5, 6]. Text, table, caption and description agree without color or sound. Qualified reviewers verify model limits and units. |
| J5 | Studio, *Privacy & files* | Make a fictional project, link a source and distinguish visit, reflection and demonstration. Export `records.learner.json` and `notebook.md`. Clear the test tab, restore both, then try an invalid import and erase the test copy. | Confirm each replacement. References and stages survive, recording stays paused, invalid input preserves both parts. Erasure scope is clear. Remove test downloads separately. |
| J6 | Private [editorial desk](../authoring/README.md#try-the-private-desk), isolated journal | Author an original, link evidence, request correction, revise and compare. Independently review both editions. In separate copies remove pt-BR feedback or one caption, change a source, omit permission or omit language review. | Each defect blocks the candidate. Prior valid reading stays free unless withdrawn. Restore a safe version under fresh review. Compare exported catalog bytes and keep private decisions outside the guest build. |

## M9.2 · Learner evidence

Use the [separate pilot protocol](pilot.md) only after its prerequisites.
Carry unresolved barriers, omissions and revised tasks into the final record.

## M9.3 · Production readiness

| ID | Owner and entry | Exercise | Evidence required |
| --- | --- | --- | --- |
| O1 | Performance lead, production-sized private mirror | Agree budgets first. Measure cold usable time, bytes and interaction latency across actual devices, ordinary and slow links. Repeat offline. | Record network profile, repeat count, median, tail, errors and budget comparison per route. Explain and retest misses. |
| O2 | Privacy and security reviewers, clean release candidate | Review data flows, dependencies, access boundaries, storage, deletion, consent and logs under normal use. | No unintended tracking, secret, notebook, visit or private review data in public files, requests or logs. Document retention and residual risk. |
| O3 | Operations, isolated backup copy | Set recovery time and data-loss limits first. Restore the allowed catalog and assets, verify digests, links, hold list and prior safe rollback. | Measured recovery meets limits. Restricted records stay separate. No withdrawn material or expired authority returns. |
| O4 | Editorial and rights leads, exact bill of materials | Apply the [role rubric](pilot.md#independent-review). Trace software, fonts, media, translations and each source to edition, permitted use, notices and redistribution terms. | All grants compatible with online, offline and print uses. Citation-only stays link-only. Any unresolved permission holds the item. |
| O5 | Moderator and incident owner, fictional report | Rehearse triage, urgent hold, dependent editions, correction, notice, appeal and re-review on a private copy. | Accountable contacts, response times and offline correction path documented. Keep posting disabled pending consent, moderation, privacy and child safeguards. |
| O6 | Service owner, capacity and cost sheet | Estimate normal and peak storage, transfer, domain, hosting, backup, support and review costs. Exercise a provider exit on paper. | Dated assumptions, currency, recurring and exceptional totals, approved ceiling, fallback and owners. Free reading remains sustainable. No purchase. |

## M9.4 · Release decision

| ID | Start | Exercise | Evidence required |
| --- | --- | --- | --- |
| R1 | Frozen full commit and reviewed inputs | Independently rebuild twice in clean environments with pinned tools. Compare manifests, versions, sizes and file digests. | Reproducible public allowlist, credits, license notices and correction map. Exclude drafts, test approvals, credentials, journals and learner data. |
| R2 | Deployment runbook and isolated rehearsal | Document prerequisites, configuration, domain, mirror, cache invalidation, offline updates, monitoring and rollback. Rehearse against private copies only. | Another operator can reproduce and restore the same approved bytes. Record limitations and ownership without embedding secrets. |
| R3 | Anonymous access rehearsal | On a private replica use a fresh guest profile across devices, editions and mirrors. Repeat J1–J5 with no platform account. | Every public route and download remains free. No private J6 materials in the public package. Live verification remains pending until separately authorized. |
| R4 | User decision packet | Present exact commit, digest, channel, test results, unresolved issues, qualified reviews, ownership, cost and rollback plan. | Require explicit user approval tied to these bytes and channel. Stop on material changes. Launch requires separate authorization. After authorized publication repeat anonymous checks on actual public origins and apply the agreed failure plan. |
