# Inclusion checks for a connected reader

The target is [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/).
This checklist separates reproducible checks from observations that require real people,
devices or a combined build. An automated pass cannot establish conformance.
Use [native edition checks](native-editions.md) for the complete publication requirement,
the bilingual grid example and the strict activity check.

## Reproduce the fixture

Run from the repository root using the same Python, Playwright and Chromium setup as
[project verification](../docs/verification.md).

```sh
make verify
python3 -m unittest discover -s accessibility -v
```

The [offline walkthrough](../offline/edition-checks.md) uses the normal local author
commands. The fixture uses those restored bytes at a new nested path, intercepts only
exact local resources and disables network access and service workers. No site or
background service is needed. The real guest command must refuse the unpublished
example. Never enable preview on a public route.

For a trusted M4 checkout run the following command with its `activities/` path.

```sh
python3 -m accessibility.check_activity activities
```

This exercises the real component entry point and its scoped dictionaries. It reads
the M1 example independently. It does not introduce a cross-lane build dependency.
See [native editions](native-editions.md) for the portable reader and both workshop
models, including independent calculations with page scripts disabled.

## Paths and expected results

| Action | Expected result |
| --- | --- |
| Start in a fresh session, repeat with refused or damaged storage | English by default. Explicit language wins. Direct record, level, term and alias URLs work without account, completion, prior visit, enrollment or permission to save. Both kinds of prerequisite remain suggestions. Leave unrelated storage unchanged. |
| Search for `root` or `raiz`. Pick the plant sense and then the algebra sense | Their distinct domain names are visible and announced in context. Resolve to `concept:plant-root/functions` and `concept:polynomial-root/substitute` from the inline terms. Back preserves the query and the selected sense. |
| Type `COTILÉDONE`, decomposed `cotilédone`, `cotiledone`, `germinacao` and `cotiledône` | Preserve “Cotilédone” and “germinação”. Prefer exact matches. Only accentless input expands. The wrong accent does not silently merge senses. Keep `pt-PT` distinct from `pt-BR`. |
| Switch at `learning-object:seedling-stages/compare/folha` from English to pt-BR, Arabic and back | Same term and target throughout. The original paragraph stays in Brazilian Portuguese. Spanish has a translated title and a Portuguese body. Show both actual language and review status. The Arabic view uses RTL and isolates the LTR expression `x − 3`. |
| Start at `question:first-leaves/compare/next-leaf`. Use Space, Tab, Enter, then Tab to the next term and repeat | Reach `concept:true-leaf/distinguish`, then `concept:cotyledon/inside`. Choose the exact return to `distinguish/pair`, then the original `next-leaf`. Check visible focus and two Back actions separately. Without scripts the native browser may restore the target without keyboard focus. Explicit Return must restore focus. |
| Open a connection in the network and in its list, expand, zoom and go Back twice | Same target, domain, direction, explanation, advisory status and evidence. Keep the chosen language, passage, focus, viewport and expansion context. Expose every hidden neighbor without requiring drag or visual line tracing. |
| Inspect `learning-object:two-checks/predict` in the reader, activity, guide and print | Caption, prose, column and row headers and exact values agree. Day 4 has counts 2 and 0. Day 6 has counts 2 and 1. Suppress duplicate decorative bars from speech. Do not infer when the actual change occurred. |
| Open a source, then a project or activity, then return | Keep evidence separate from further reading. Name the source, language, edition when known, locator and reason. Warn before external activation. Retain the local explanation, credits and machine-review notice without connectivity. |

## Reusable checks and boundaries

- [contracts.py](contracts.py) exposes `routes(catalog)` and
  `check_connections(reader, target, locale, linear, graph)`. For M2, collect the actual
  exposed rows of both views, ordered by the reader's logical traversal, over all pages.
  Use the shape returned by `connection(item)`. Reading the same model into both inputs
  would miss hidden controls. [browser.py](browser.py) extracts the visible guide list.
  The graph parameter is optional only when checking a standalone list.
- [surface.js](surface.js) and [browser.py](browser.py) check accessible names by role,
  document language, reflow, selected controls, measured colors on simple opaque surfaces,
  and motion when reduction is requested. Tests double root type and apply text spacing at
  320 CSS pixels. Check normal text at 4.5 to 1, large text and meaningful non-text contrast at
  3 to 1, and standalone targets at 24 CSS pixels. Record [inline exceptions](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
  separately. Verify focus visually at each step. The fixture's 2-pixel outline check is a local
  design check. The scanner cannot qualify complex backgrounds, canvas, transitions during
  interaction, actual pronunciation, overlapping elements or screen-reader behavior.
- [Browser scenarios](test_browser.py) check programmatic roles and names, keyboard and touch
  emulation, language switching, forced colors, reduced motion, print, selector parity and local
  request counts. Two 100 ms response delays exercise initial navigation. Elapsed time is an
  observation from this host. Recheck on constrained mobile hardware and real connections.
- For every new diagram or simulation follow [WAI complex image guidance](https://www.w3.org/WAI/tutorials/images/complex/).
  Supply a brief description, relationships and limits in prose, underlying data where appropriate
  and a non-visual way to change each input and hear the result. Use [captions and transcripts](https://www.w3.org/WAI/media/av/)
  in each supported language and preserve meaningful sounds and visual changes.
  The [language contract](../docs/languages.md), [Unicode locale data](https://unicode.org/reports/tr35/)
  and [bidirectional markup guidance](https://www.w3.org/International/questions/qa-html-dir)
  apply to the passage and each embedded language separately.

## Required combined and human checks

- [ ] On the exact combined build, replay every path by keyboard, touch and with scripts or
      storage unavailable. Include labels, skip links, Escape or Back, browser history, short and
      long translated text, zoom to 400%, landscape and portrait. Test dragging alternatives and
      focus obscured by sticky controls. Preserve optional state without writing new state by default.
- [ ] With authorized assistive-technology users, test real screen readers with supported voices
      on desktop and mobile. Check headings, terms and sense distinctions, names and states,
      updates, link destinations, pronunciation, mixed direction and announced fallback.
- [ ] Have competent Brazilian Portuguese speakers check the full pilot on their devices.
      Review original writing and translations separately, including navigation, glossary,
      activities, feedback, examples and credits. Check `1.234,5`, `2,5 cm` and `28/12/2026`.
      Require equivalent English review and fluent review of representative Arabic paths.
- [ ] Test silent playback, captions, transcript, reduced motion, pause, reset, full keyboard
      simulation and an equivalent text path with media absent. Confirm the conclusion and
      limitations are the same. Check offline links and pre-download gaps in the combined UI.
- [ ] Record only safe aggregate evidence with build, setup, route, expected result, observed
      failure, severity, owner, correction and retest. Keep consent, participant notes and reviewer
      credentials in the authorized private process. No human trials or approvals are claimed.
