# Open Knowledge goals

[M1](../../MILESTONES.md) has a provisional 18 WP within the 220 WP baseline.
Count each sub-goal only on independent approval. G1 adds no points and gates
the next lanes. This index is the status record.

| ID | Goal | Status | Depends on | Evidence commit | Summary |
|---|---|---|---|---|---|
| G0 | [Roadmap](G0-roadmap.md) | baseline | none | ae05393 | Planning only, no implementation credit |
| G1 | [M1 integration](G1-foundation.md) | done | G0 | d9068ff (audit APPROVE 2026-12-28) | 18 of 18 provisional WP from G1a–G1d. M1 integration passed. No release |
| G1a | [M1.1 Knowledge and private state](G1a-contracts.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 5 WP. Direct guest access, stable meanings and independent opt-in history |
| G1b | [M1.2 Taxonomy and links](G1b-graph.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 4 WP. Ten overlapping families, advisory links and an evolving inventory |
| G1c | [M1.3 Editorial integrity](G1c-editorial.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 5 WP. Traceable claims, rights and independent review decisions |
| G1d | [M1.4 Reproducibility](G1d-integration.md) | done | G0 | 26f80e8 (audit APPROVE 2026-12-28, second audit) | 4 WP. Reproducible CLI, offline editions, public CI and ownership boundaries |

The evolving curriculum inventory is a planning artifact. It earns no credit for unwritten material.

## Foundation checkpoints on 2026-12-28

**18 of 220 provisional WP earned.** M2–M7 remain open at zero earned WP.
Each merge adds only the named component. The linked CI runs cover the 83
shared tests. The component records and merge messages describe separate
local checks, their limits and the remaining acceptance criteria.

| Component | Candidate | Main checkpoint | Evidence and next check |
| --- | --- | --- | --- |
| [M2 Atlas](../../reader/GOALS.md) | [5dd37ce](https://github.com/MikeHazeJr/open-knowledge/commit/5dd37ce696349f201b0129352bea37bbec645df7) | [1b2d10b](https://github.com/MikeHazeJr/open-knowledge/commit/1b2d10b9cf26195fe6595930ed63a34f5f3b5785) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52269966156) | 34 distinct tests passed across Chromium 151 and 156, including 196 guest routes. Neither full run passed alone. Recheck the initial offline notice, timeouts and the pt-BR search hint after resizing. |
| [M3 Pilot](../../content/pilot/EVIDENCE.md) | [73bc7e1](https://github.com/MikeHazeJr/open-knowledge/commit/73bc7e194fd36d3ffbe41cb03a33c37ca81fe006) | [560e955](https://github.com/MikeHazeJr/open-knowledge/commit/560e9554063b5b566e0dc3df772882dfb67469f2) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52273965985) | 19 tests passed. Each edition preserved 620 addresses including aliases. Keep 58 proposed coverage entries separate. Recheck `source:esoil` and resolve seven alphabetic row codes. |
| [M4 Activities](../../activities/GOALS.md) | [642b58a](https://github.com/MikeHazeJr/open-knowledge/commit/642b58ac927d113fadaed6f13833e1a1c2625986) | [b4e98e1](https://github.com/MikeHazeJr/open-knowledge/commit/b4e98e1fb44b037f84d3dcd889fec3982ab87258) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52252713558) | 19 Node and 24 Python tests passed with longer browser waits. Both languages matched 329 settings. Preserve inputs on language change and reconcile the pilot’s proposed 2 m case with the model’s 1 m limit. |
| [M5 Studio](../../studio/GOALS.md) | [04b811a](https://github.com/MikeHazeJr/open-knowledge/commit/04b811af79d5120ba2ac5adb705b44ceaf76aaed) | [7ada028](https://github.com/MikeHazeJr/open-knowledge/commit/7ada0284f940e4f79d4e9891cff7a28ee1a25b63) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52288666507) | 42 Studio tests and seven offline checks passed. One of six guest tests needed a longer navigation wait for the 196 routes. The first visit and Resume reappear after clearing filtered history in both languages. A test host connects the reader, activities and offline edition. The shared interface and device review remain open. |
| [M6 Access and offline use](../../accessibility/GOALS.md) | [c7dab0f](https://github.com/MikeHazeJr/open-knowledge/commit/c7dab0fdf16ff560b46f4c9fed45ab0faee4750e) | [60e2419](https://github.com/MikeHazeJr/open-knowledge/commit/60e2419a0fb56bdd96e19e7cbfbed55bc5923639) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52273744586) | 43 checks and three reader tests passed. The example archive reproduced exactly with 2,328 local links. Supply 13 missing English and 99 missing pt-BR fields. Keep the pilot and four-language example separate. |
| [M7 Authoring](../../authoring/GOALS.md) | [8bb7a23](https://github.com/MikeHazeJr/open-knowledge/commit/8bb7a231cbd589d624b6af42e22bab81c60aede3) | [c58525c](https://github.com/MikeHazeJr/open-knowledge/commit/c58525c69b7701362725eb3ad8d530b177973d76) · [CI](https://github.com/MikeHazeJr/open-knowledge/actions/runs/52274191152) | 61 tests and two atlas checks passed. The desk exported the draft unchanged. Only fictional approvals were exercised. Verify reviewer authority and rights for each source and original. |

The bilingual pilot is an inspection copy. Its 6,872 local links resolved.
The reader builder refused the draft. A temporary copy used numeric row
codes with keys in both languages for `stage-data`, `signal-map` and
`tone-data`. M6 and M7 then cleared all seven flags and still detected an
untranslated word. The pilot remains unchanged, with 163 targets awaiting
review in each language.

English and Brazilian Portuguese need independent subject and language
review, rights checks and complete accessible media.
Real devices, assistive technology and a consented learner study remain open.
No release is authorized. Published reading remains independent of accounts,
progress and local history.

## Open for the user

- Credentials for qualified subject and language reviewers, and consent for a future learner pilot. No reviewer appointments or trials in M1.
- Separate software and content licenses, permission to distribute, domain, independent hosting and long-term release channel. These remain open.
- Re-estimate after contract and pilot evidence. Planned curriculum growth continues independently of release numbering.

## Procedure

Use the [project agreements](PROJECT.md), the [verification guide](../verification.md)
and each goal’s evidence. Only an independent reviewer can approve a pushed
candidate. The four sub-goals carry M1's provisional points. G1 checks that
they work together. G1 passed. Use the [integration record](../integration.md#file-ownership)
for the common base and the M2–M7 ownership boundaries. The
[shared checks](../integration.md#shared-acceptance-checks) apply when those
lanes come together.

For future goal reviews, attach [lesson and simulation evidence](PROJECT.md#acceptance-evidence-after-m1)
to each affected candidate revision. The M1 approvals and earned points remain unchanged.
