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
