# M5 studio goals

**Status** · Active local proposal. No M5 acceptance or work points claimed.

**Base** · `1422ee06655041d7c6c023522f31c4341f6bd27b` on `main`. The
accepted G1 revision `d9068ff312063fd0b01be09f1cfd72c2164c68c0` is its
ancestor. Only two goal records changed between them. The later shared
ownership and navigation guidance at
`6afe5c5e1614d8519e10d9e140feff2eff729e93` was read separately.

**Scope** · `studio/` on `m5/studio-local` only. Keep the
[roadmap](../MILESTONES.md), [shared contracts](../docs/contract.md),
example, inventory, shared goals, build, CI and other lanes unchanged.
See the [entry point](README.md) and [interface proposal](design.md).

## Acceptance work

| Roadmap goal | Local behavior to verify | Evidence | Still needed |
| --- | --- | --- | --- |
| M5.1 · 7 planned WP | Private questions, hypotheses, notes, sources and artifact references. Ordered collections, bookmarks, opt-in history, local dates, chronological and subject filters, optional resume, deletion, recovery and portable files | [Session tests](tests/session.test.mjs), [wire checks](tests/test_snapshot.py), [browser checks](tests/test_browser.py) | Agreed M2 routes and installed-edition lookup. Check shared-device behavior and storage limits on supported browsers |
| M5.2 · 7 planned WP | Free project, timeline and two-meaning prompts, optional hints and extensions, reversible stage choices and explicit artifact references. Opening an activity project draft makes no save | [Editors](editors.mjs), [passage checks](tests/passages.test.mjs), [project journeys](tests/test_browser.py) | Actual M4 project action and M2 return route on the combined build. Review project copy and alternatives |
| M5.3 · 6 planned WP | Distinct visits, self-reports and unverified demonstrations. Require a criterion, activity and evidence. Offer explained connections and user-chosen review intervals without grades or access consequences | [Private transitions](learner.mjs), [search and review](find.mjs), [negative cases](tests/test_snapshot.py) | Recheck against reviewed activities. Any judgment of learning or transfer requires separate evidence |
| M5.4 · 4 planned WP | Compare all example destinations, term meanings, returns and pathway references with storage absent, refused, malformed, saved or erased. Verify independent reader access and English and pt-BR controls | [Example checks](tests/test_fixture.py), [access matrix](tests/passages.test.mjs), [offline browser journeys](tests/test_browser.py) | Repeat on reviewed content in M2, M4 and M6, with real devices, assistive technology and qualified language review |

## Pending combined checks

- M2 resolves and renders the guest route before any private callback.
  Repeat two detours from search with the same selected term, visible
  focus, query, scroll, network or list state and language. Test direct
  entry and the final pathway step with the studio absent.
- M4 offers the project and exact source passage only. Exercise both
  activity formats, reject a mismatched source, cancel back to the
  activity and save a project independently of evidence.
- M6 checks shared UI wording, actual fallback announcements, touch,
  keyboard, screen readers, zoom, slow connections and offline updates.
  The automatic checks cannot establish usability or translation quality.
- The integration owner must retest the exact combined revision and obtain
  independent review. No human trials, rights clearance, distribution,
  moderation, synchronization or public posting are part of this proposal.

## Verification receipt

2026-12-28 · Implementation `d6d350a58d34c929106a009485eebd99c14d1845`.
A fresh detached checkout used Python 3.12.14, jsonschema 4.26.0,
Playwright 1.62.0, headless Chromium 156.0.8078.79, Node 24.22.3 and
npm 11.19.1. The locked packages were already cached.

```sh
npm --prefix studio ci --offline --ignore-scripts --no-audit --no-fund
npm --prefix studio test
make verify
git status --porcelain
```

The studio passed 19 Node tests and 19 Python tests, including 12 offline
browser journeys. The shared suite passed 83 tests. Its project and catalog
checks covered six goal records, 256 links, 31 records and 14 relationships.
Both commands left the checkout clean. All 32 local links in the studio
documentation were checked separately.

- **Portability.** In addition to boundary cases, 160 deterministic
  fictional learner files round-tripped byte for byte between the Python
  and JavaScript implementations. The two visible-text checks agreed for
  all 1,114,112 Unicode code points. Tests reject duplicate keys, invalid UTF-8,
  malformed instants, blank or invisible evidence and proposed extra fields.
  Browser downloads restored the learner file and notebook independently.
  Corrupt storage, unavailable storage, failed writes, changed copies and
  deletion failures were exercised separately.
- **Guest equivalence.** The isolated adapter exercised 57 canonical
  destinations in each of four editions, including 19 levels and seven
  inline anchors. The built M1 proof retained all 98 IDs including aliases
  per edition before saving, with storage attached and after erasure.
  Separate checks on the generated example resolved 392 direct requests,
  64 term detours and returns, 20 pathway-step reads, 576 same-file links
  and 684 cross-edition links. With storage refused, two keyboard detours
  and Back returned to the selected Portuguese term with visible focus.
  Closing the guest tab preserved the studio query, language, focus
  and scroll.
- **Access and layout.** Chromium checked 320, 375, 768 and 1280 CSS pixels,
  a simulated touch path with doubled root text, reduced motion and forced
  colors, English and pt-BR controls, local dates in São Paulo, accentless
  search, Arabic text direction and identified fallback. The selected
  axe-core rules reported no violations on the tested views. These results
  cannot certify accessibility or the language drafts.
- **Scale and build.** The 1,000-visit case searches the whole list and
  presents 12 entries at once. The clean and working builds matched byte
  for byte across 11 generated files totaling 824,706 bytes. The original
  50,924-byte example catalog was unchanged.
- **Search timing.** A separate offline Chromium check used 1,000 visits
  alternating between two terms at one fictional instant. Reusing comparisons
  within a search reduced the median time for `algebra` from 80 to 24 ms
  at 375 CSS pixels and from 65 to 24 ms at 1280. Each median covers
  five runs including layout. The baseline was `5949da5`.
  All 720 search result comparisons matched across four editions, three
  record groups, three subject filters and 20 queries. These observations
  give no performance guarantee for different histories or devices.
- **Limits.** Managed Chromium refused direct `file:` navigation. All
  browser checks used an in-memory route with networking off. M1 example
  pages and callback fixtures were used throughout. Neither a real M2/M4
  integration nor a published learning journey was exercised. No release,
  deployment, participation or rights decision is implied.
