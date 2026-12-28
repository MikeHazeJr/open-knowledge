# Visuals and teaching material for inspection

All five assets are original AI-assisted work for **Open Knowledge**. Each
has revision 1, a draft review state and **pending** rights. There is no
distribution decision. The local markup records `data-asset`, `data-origin`,
`data-revision` and `data-rights` for inspection. The [asset check](tests/test_contract.py)
enumerates every visual instance, including both occurrences of the seedling
pair. These are implementation identifiers. They add nothing to catalog v1.

| Asset | Creation and scope | Alternative in both activity languages |
| --- | --- | --- |
| `seedling-pair` | Original paths in [leafPair](figures.mjs), two fictional checks, no photographic reference or tracing | A and B label the cotyledons and separate true leaf. The adjacent description and the first observation chapter state the differences in words. Both original records remain available |
| `event-window` | [Timeline](figures.mjs) with model-derived coordinates for open and closed bounds. The additional check is hypothetical | Output sentence, SVG description, detailed description, all three table rows at each time, paper method and worked interval |
| `string-modes` | [Original diagram](figures.mjs) with [calculated positions](simulations.mjs) for a transverse standing mode. One metre always spans 344 drawing units. Vertical motion is exaggerated | Mode, frequency, period, nodes, extremes, fixed ends, scale limits and formulas in text or tables. No reliance on pitch recognition |
| `interval-chapters` | [Four scenes](interval-lesson.mjs) using the pair and timeline. The animated marks draw attention to the limits. No unseen plant growth is depicted as measured | Four directly selectable chapters, matching visible captions and transcript with visual descriptions |
| `string-chapters` | [Four scenes](string-lesson.mjs) using calculated shapes. A 100 Hz cycle takes 3.2 s on screen and a 200 Hz cycle takes 1.6 s | Static extrema, captioned comparisons, text transcript and the numerical model. Reduced motion leaves all numbers and descriptions available |

The diagrams, UI, original English teaching scripts, exercises, fictional
examples and Brazilian Portuguese wording are unreviewed. The Portuguese
activity text is a machine translation of English revision 1 at translation
revision 1. Treat edits to labels, tips, measurements, chapter sequence,
captions or calculations as review changes. Recheck alternatives and every
translation after edits. The small leaf ornament in the inspection header
is an original CSS shape with no instructional meaning.

The [player](player.mjs) offers speech from a matching on-device voice only
on explicit selection. It uses the displayed caption as the entire script.
The app neither bundles a voice nor records audio. The browser reports
local availability through [localService](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisVoice/localService).
No music, external media, remote fonts, downloaded models, voice files, logos
or participant contributions are included. A local voice may be missing.

## What the sources support

Reviewed here as engineering source leads on 2026-12-28. All links are
citation pointers. Subject experts must assess the scope and wording
independently. The reader and pilot owners maintain the shared source records.

- The [example](../content/example/) supplies the two learning objects, their
  criteria, table and project. Follow `claim:leaf-stages` to `source:wisconsin`
  for the distinct stages in that account. Follow `claim:interval` to
  `source:nist` for elapsed time. The example days, spacecraft signal and
  camera frames are invented. The interval rule follows from the stated
  assumptions about observation and persistence. No actual growth times,
  species identification or plant-handling procedures are supplied.
- [OpenStax, University Physics Volume 1, chapter 16, Key equations](https://openstax.org/books/university-physics-volume-1/pages/16-key-equations)
  gives the wave speed relation and fixed-end mode frequencies.
  [UNSW, Strings, standing waves and harmonics](https://www.phys.unsw.edu.au/jw/strings.html)
  discusses nodes, wavelength, harmonics and limitations of ideal strings.
  The examples and code use invented parameters. No source diagram, wording,
  recording or data table is reproduced. The string activity is a development
  example pending a scoped M3 objective, evidence and review.
- A real instrument has other relevant properties. Do not infer its timbre
  from a single predicted mode. The example compares model predictions,
  without prescribing physical changes to an instrument.

## Before adding any external component

Prefer a new original when it can illustrate the idea directly. No third-party
assets have been admitted. For future proposals, supply a persistent object
and file URL, exact file revision and digest, creator, attribution, date of
check, rights basis and terms URL, required notices, changes, clearance of
each embedded component and language-specific alternatives. Hold any uncertain
item for M7. Give each material change fresh review.

- Check the specific asset's CC0 mark using the
  [Smithsonian Open Access FAQ](https://www.si.edu/openaccess/faq).
  [Smithsonian developer information](https://www.si.edu/openaccess/devtools)
  distinguishes metadata access from availability of a reusable media file.
- Check the exact file page and terms under
  [Wikimedia Commons reuse guidance](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia).
  Limit this proposal to individually verified CC0, CC BY or public-domain
  material. Preserve credit and change notices. Leave other terms out of the
  package.
- Apply [NASA image and media guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/)
  to the particular work and use. Check third-party credits, identifiers,
  people and endorsement constraints before determining eligibility. NASA
  hosting alone cannot establish a public-domain basis.
- A citation-only entry cannot authorize copying, translating or bundling
  the referenced work. Follow [the editorial policy](../docs/editorial.md)
  and the [integration process](../docs/integration.md) before adding fields.
