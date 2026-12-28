# Integrated pilot checks at catalog revision 5

**Draft only.** This update starts from integrated revision
`3e9ac2e5549fc0544bdc1b75c2d01d14fa8f07b4`. It supersedes the affected
examples in the [first checkpoint](EVIDENCE.md). No content has been
approved or published. The [review plan](review.md) still applies.

## Reproduce the three table comparisons

Match the numbers on each card or diagram to the first column of the table.
The first column contains labels. The remaining cells retain their original
values. Units stay in localized headers. Read the caption for the key in
either language.

| Table and paired text | Localized key · Legenda | Independent check |
| --- | --- | --- |
| `stage-data` and `stage-cards` | Plant code · Código da planta | 101 has 48 mg and the window (5, 6]. 102 has 36 mg and the window (3, 4]. The 12 mg difference cannot determine the order. The checks put 102 first. |
| `signal-map` and `signal-sketch` | Route code · Código do caminho | 201 passes through the soundboard (tampo). 202 uses a magnetic pickup (captador magnético). Codes 1–7 identify steps. The missing step is 5, the amplifier. The shorter route ends with a dash. |
| `tone-data` and `tone-cards` | Profile code · Código do perfil | 301 and 303 share the three amplitudes but differ in attack by 20 ms. 302 and 303 have a 30 ms attack and exchange the amplitudes at 200 and 300 Hz. |

The tables, paired text, `question:more-mass`, `question:higher-note` and
`source:esoil` move to original revision 2. Each translation moves to
revision 2 based on that original. The catalog translation moves to
revision 3 against catalog revision 5. All translations retain machine-draft
provenance. The signal material keeps its safety review requirement.
The [edition inventory](checks/edition_inventory.py) lists individual
depths, locales and versions. Use `knowledge compare` to inspect 19 changed
entries and the separate 61 entries flagged for review impact.

## String comparison

Try [the workshop example](handoff.md#ideal-string-reference-for-the-workshop)
in English and Brazilian Portuguese. Halving and doubling a **0.5 m**
starting length lets the learner change just one control and compare the
period to the frequency within the model's limits. The pilot checks the
actual model, result and table at 40 N, 4 g/m and mode 1. The expected and
observed results agree at 0.25 m (5 ms, 200 Hz), 0.5 m (10 ms, 100 Hz) and
1 m (20 ms, 50 Hz). The earlier proposed 2 m setting is unsupported.
Reset values are 0.5 m, 100 Hz and 10 ms. At 0.5 m in mode 2 there is a
third node. The 0.25 m string in mode 1 has two nodes at the same 200 Hz.
These are idealized calculations. No sound, measured instrument performance
or listening outcome is implied.

## Evidence check on 2026-12-28

The [primary PNAS article](https://www.pnas.org/doi/10.1073/pnas.2304135120)
by Oikonomou et al. appeared online 2023-12-26 in advance of the 2024 issue,
volume 121(2), e2304135120. The Results and figure 3E compare barley
dry mass at day 15, including whole plant, shoot and main root. The reported
group difference supports the scoped observation in `claim:barley-mass`.
Figure 4C tracks dry mass at days 5, 10 and 15. Neither panel supplies first
leaf dates. `claim:mass-and-stage` is the separate inference about what
these measurements can establish. The pilot's day 9 cards are fictional.

The [PubMed locator](https://pubmed.ncbi.nlm.nih.gov/38147542/) presented a
verification challenge and remains unconfirmed on this pass. The address
is unchanged. Both source summaries include the DOI for direct lookup at
the publisher. PNAS identifies the article as CC BY-NC-ND 4.0. Project use
remains citation-only. No third-party figure, data, procedure or article
text was added. Recheck the resource, locator and applicable terms before
any publication decision.

## Tests at the implementation revision

The clean checkout at `3174335571e2e89b76f30e12b66058c9b9a8ff6d`
used Python 3.12.14, Node 24.22.3, Playwright 1.62.0 and Chromium
156.0.8078.79 on Linux. The [pilot commands](README.md#inspect-a-local-copy)
run the first two rows. The remaining commands use the same repository root.

| Check | Observed result |
| --- | --- |
| Pilot Python suite | 23 passed, including five offline browser tests. Both 320 CSS pixel editions showed the revised text, captions, headers and values. Keyboard returns, switching at a term, touch navigation, the source locator and draft refusal passed. |
| Pilot and workshop Node tests | 11 passed. The new tests matched the English and Brazilian Portuguese examples to the actual settings and table. The workshop suite covered all 320 string settings. |
| `python3 -m unittest -v accessibility.test_publication authoring.tests.test_native` | 17 passed. Pilot tests restored the seven letters in memory. Another test inserted a word and a unit. Both tools flagged the expected cells in both languages. |
| `python3 -m reader "$work/reader" --catalog content/pilot` and `python3 -m offline plan --catalog content/pilot` | Both rejected the unpublished input. The reader produced no output directory. The editorial inspection path worked with explicit preview. |

To repeat the keyboard comparison, run `python3 -m activities.preview "$work/workshop"`.
Open the local `index.html#string` and `pt-BR.html#string` in text mode.
Check the selected table row and status at the initial length, press Home
on length, reset, press End on length and reset. Select mode 2 with Down
Arrow and reset again. Offline Chromium matched all seven readings in each
language with motion reduced and storage refused. The 1 m string has
wavelength 2 m in mode 1. All three resets restored the initial reading.
The workshop and draft lesson are separate inspection copies.

## Checks for the integration owner

From the repository root, follow [the pilot instructions](README.md) and
run the two language diagnostics on both the base and this draft.

```sh
work=$(mktemp -d)
git archive 3e9ac2e5549fc0544bdc1b75c2d01d14fa8f07b4 content/pilot | tar -x -C "$work"
python3 -m knowledge compare "$work/content/pilot" content/pilot
for path in "$work/content/pilot" content/pilot
do
  python3 -m accessibility.publication --catalog "$path" --preview
  python3 -m authoring coverage --catalog "$path"
done
python3 -m authoring inspect content/pilot --target source:esoil
```

| Diagnostic per language | Base | Revised pilot |
| --- | --- | --- |
| M6 shared text cells / lessons with text gaps | 7 / 3 | 0 / 0 |
| M6 direct fields / unavailable fields / vocabulary fallbacks | 1,001 / 0 / 0 | 1,001 / 0 / 0 |
| M7 missing / unreviewed targets | 3 / 160 | 0 / 163 |
| M7 complete fields / completed native reviews | No / No | Yes / No |

Both languages cover 80 lesson records and 174 depths in these checks.
Adding `--require-ready` to M6 and `--require-complete` to M7 still yields
exit 1 in both revisions. The original rights decision is pending. All
163 targets per language await independent review. Automated checks cannot
establish fluency, factual accuracy, accessibility or learning outcomes.

Comparing the two catalogs preserved all 620 addresses in each language,
including aliases, level IDs and individual terms with their original
destinations. Links, rights and taxonomy files are byte-identical. The
offline plan checked 6,872 local links and listed 45 citations. Both
languages had zero fallbacks. Distribution remained unauthorized.

```sh
python3 -m offline plan --preview --catalog content/pilot --previous "$work/content/pilot"
```

Keep the 58 proposed draft inventory entries separate from the shared plan.
The integration owner should recheck the combined reader, workshop and offline
editions, then obtain independent subject, safety, native-language and
rights review. Real-device, assistive technology and consented learner
checks remain open. Published access must stay independent of prior activity,
identity, progress and learning history.
