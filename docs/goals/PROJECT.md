# Open Knowledge working agreements

The [brief](../BRIEF.md) and [roadmap](../../MILESTONES.md) define M1. The
[goal index](INDEX.md) records acceptance and work points. This project
uses the Goals 1.4.0 process with project-specific public records.
Acceptance requires a fresh independent audit of the exact pushed revision.
If behavior or criteria change, repeat the affected checks and audit again.
The integration review follows the four sub-goals. It carries no extra points.

## Verification

From the project root run `make verify` in a clean checkout. Use Python 3.12,
the development requirements and Chromium as in the [README](../../README.md).
The [project checker](../../tools/check_project.py) checks documentation links
and agreement between the roadmap, goals and recorded approvals. The next
steps validate the example and run the full test suite. Check that
`git status --porcelain` is still empty afterward. Keep generated files in
temporary or ignored directories. The [verification guide](../verification.md)
describes repeatable entry points and the remaining human work.

## Implications the auditor always looks for

- Open each published depth, including later steps and term links, with no
  account, progress or usable history. Check that deleting history changes
  neither access nor the catalog. A visit is never evidence of mastery.
- Exercise keyboard navigation, focus, accessible names, clear inline meanings,
  exact return anchors, homonyms, aliases, language changes, original text
  without English, visible fallbacks, RTL and mixed-script text.
- Verify failures for malformed data, missing or mistyped references, stale
  or insufficient review, rights, inappropriate safety tiers and hidden gates.
  Inspect the sources and distinguish illustration from supported claims.
- Check that generated output and logs omit private information. No example
  should claim human review, coverage of an entire subject, publication
  authorization, language certification or an educational outcome.

## Standing project decisions

- All published knowledge and depth levels are freely reachable at all times.
  No test, advisory link, completion, account, payment or history is an access
  condition. Exploration and representation choices belong to the learner.
- Preserve explicit language choices. Start the development view in English.
  Treat Brazilian Portuguese as a launch language in its own right.
- Maintain a growing curriculum plan and a portable guest catalog. Keep
  deployment, hosting and licensing decisions separate from development.
- Build on the accepted M1 contracts within the assigned
  [ownership boundaries](../integration.md#file-ownership). The public repository
  contains original project examples and technical evidence. Keep private process tools, raw
  feedback, real names, unapproved submissions, credentials, private data and
  internal review drafts out of commits, CI, bundles and distribution.
- Local review notes under `docs/releases/drafts/` are for internal checks
  only. The public [human check list](../verification.md) is sufficient to
  understand the outstanding work. No playtesters are assigned. Do not send
  review requests, publish a release, buy services or deploy a site.
