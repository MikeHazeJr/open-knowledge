# Integration examples for the draft pilot

Use this as input for review with the integration owner. It changes no shared
contract, release requirement, learner state or other lane implementation.

## Reader and inclusion

- Start with `question:first-leaves/compare/next-leaf`. Open the definition,
  dive to `concept:true-leaf/distinguish`, then use `/pair` on that level to
  reach `concept:cotyledon/inside`. Return first to `/pair`, then to
  `/next-leaf`. Preserve the exact occurrence, language, viewport and visible
  focus. Also try `question:two-voices/notice/quality` and
  `question:draw-a-flight/compare/rule`. Try the aliases and both senses of
  *root* and *raiz*. Show the domain and connection reason in a list and in
  the network. A prerequisite is advice even when its type says hard.
- Test the claims route `question:more-mass` → `claim:barley-mass` →
  `source:esoil` and compare `claim:mass-and-stage`. Render the localized
  summary, then the source's original title in its language alongside any
  reading aid. Display the primary locator in its original language, the
  localized reason, checked date, attribution, version if known, and link-only
  status. Allow inspection of the credit offline. The v1 inspection HTML leaves
  some of this metadata in the accompanying JSON. No automatic publisher fetch.
- Try the three routes in both languages, without history, on a real phone and
  with keyboard, touch, screen reader, zoom, reduced motion and poor connectivity.
  Ask independent native reviewers whether *cotilédone*, *folha verdadeira*,
  *estádio*, *tampo*, *altura musical*, *envoltória*, *ataque*, *referencial*
  and *quadro-chave* fit the learner's context. Check localized units and
  decimal punctuation, scientific names, formula direction, domain labels,
  alternative text, focus announcements and feedback. Review English with
  the same care, including examples originally written in Portuguese.

## Activity proposals for M4

These are candidate interactions with exact checks. All work with paper or
the existing bilingual text and table. No live renderer, simulation credit
or new media field is included. Keep every other explanation one action away.
Offer keyboard and pointer controls, visible focus and a text result for
each change. Allow reset and stepping. Avoid autoplay, forced motion, color
alone, sound-only distinctions, tracking, required answers and scores.

| Concept and existing inputs | One change to try | Expected outcome and equivalent text |
| --- | --- | --- |
| `skill:bound-an-event` with `learning-object:two-checks` and `learning-object:two-notes` | Select one day 5 status. Use **Absent / Ausente**, **Visible / Visível** or **Unclear / Sem nitidez**. Begin with day 4 absent and day 6 visible. | Last reliable absence excluded, first reliable presence included. Absent gives (5, 6], visible gives (4, 5], unclear restores (4, 6]. Announce “After day 4 and by day 6” or “Depois do dia 4 e até o dia 6, inclusive” for unclear. State the persistence assumption. Show changed limits in a sentence and a table. |
| `skill:compare-timbre` with `learning-object:tone-data` and `learning-object:tone-cards` | Switch between profiles 301, 302 and 303, keeping frequency labels in hertz. Mark the two rows being compared. | Profiles 301 and 303 share 6, 3, 1 and differ by 20 ms in attack. Profiles 302 and 303 share a 30 ms attack and swap amplitudes at 200 and 300 Hz. Read the numbers and changes aloud on request. Leave perceived quality an open question. No audio is necessary. |
| `skill:model-flight` with `learning-object:flight-data` and `learning-object:flight-notes` | Step through integer seconds 0 to 4. Choose **Steady / Uniforme** or **Pause / Pausa**. As a separate choice move the camera right at 3 m/s from 0. | Fixed view A gives 2, 5, 8, 11, 14 m. B gives 2, 2, 2, 8, 14 m. Subtract 3t m from each position for the moving view with t in seconds. A then stays at 2 m and B gives 2, −1, −4, −1, 2 m. Display the clock, position, units, reference frame and equivalent list. Label the drawing as a timing choice. It cannot predict an orbit. |

### Ideal string reference for the workshop

Use `question:higher-note/change` and `question:higher-note/check` with the
[workshop model](../../activities/simulations.mjs). The [UNSW string
model](https://www.phys.unsw.edu.au/jw/strings.html) is `source:strings` via
`claim:ideal-harmonics` and `claim:tuning`. Assume an ideal uniform, flexible
string fixed at both ends. At 40 N tension and 4 g/m (0.004 kg/m) the wave
speed is √(40 / 0.004) = 100 m/s. Choose mode 1. Vary only the vibrating
length L. One round trip spans 2L and takes 2L / 100 seconds for L in metres.
The fundamental frequency in hertz is the reciprocal of that time.

| Choice · Escolha | Length · Comprimento | Period · Período | Fundamental frequency · Frequência fundamental |
| --- | --- | --- | --- |
| Initial · Inicial | 0.5 m / 0,5 m | 10 ms | 100 Hz |
| Halve · Reduzir à metade | 0.25 m / 0,25 m | 5 ms | 200 Hz |
| Double the initial length · Dobrar o comprimento inicial | 1 m | 20 ms | 50 Hz |
| Reset · Recomeçar | 0.5 m / 0,5 m | 10 ms | 100 Hz |

Compare each limit to the initial length, returning to the initial value
between trials. The workshop also offers 0.75 m. One metre is the longest
selectable length. A wave goes twice that far on a round trip at this limit.
Compare each exact reading with the result text and table. Reset should
restore the initial controls and values.

“At the same wave speed, doubling the length from 0.5 m to 1 m halves the
frequency from 100 Hz to 50 Hz.” In Portuguese, “Com a mesma velocidade de
propagação, dobrar o comprimento de 0,5 m para 1 m reduz a frequência de
100 Hz para 50 Hz.”

For a separate investigation try `question:higher-note/deeper`. Compare
mode 2 at 0.5 m with mode 1 at 0.25 m. Both give 200 Hz, but only the longer
string has a stationary point in the middle. Count three nodes versus two,
including both fixed ends. Real strings and listener judgments need their
own evidence. The [pilot check](checks/string-workshop.mjs) reads the
localized draft and runs the actual model and table output. The activity
remains separate from the pilot catalog.

The event window uses `claim:event-window` with `source:interval-data`,
applied to a persistent visible change. The tone case uses
`claim:spectral-shape` and `claim:timbre-cues`. The positions use
`claim:numeric-blend` with `source:css-values` and the moving frame uses
`claim:view-frame` with `source:relative-motion`. All three are discrete
examples. Reset day 5 to unclear and the tone portrait to 301. For flight start
at 0 s with the camera fixed and the steady rule. Compare the listed numbers
exactly. Keep units intact and distinguish model values from observations.

The next representation should have its own source and rights, localized
control names, descriptions, feedback and alternatives. Agree the shared
version and review process first. A descriptive paragraph does not authorize
a claim that a simulation or accessible media asset has been delivered.

## Source and editorial proposal for M7

Reuse v1 by joining `record.claims` to `links[type=evidence]`, then `to`
to the source record and `locatorRights` to the reference credit. A source
can have different locators and evidentiary roles for different claims.
Use `stance` for the role. The ten optional reading suggestions are human
guidance inside the bilingual source summaries. They add a question a reader
can pursue. Do not parse them into permissions or extra evidence.

The inventory can validate a single localized level without checking every
other part of a lesson. A translation can be a draft while the original exists.
The M3 checks remove a single Brazilian caption and a feedback passage
separately in memory. They also change an original while keeping an old
translation and check for missing rights and language approval. Require complete, independently approved
editions and dependencies before publishing any lesson. Recheck originals
as well as translations on each relevant revision. No fallback, language
label, automated test or previous approval of different wording suffices.

A future structured extension would help distinguish the project’s use from
an external work’s license, identify exact edition and language, separate
primary citation from optional reading, and identify exceptions per component.
Discuss new fields on the existing records and evidence links, including a
localized reason and a verification date. Keep third-party grants separate
from project authorization. For a minimal v1 failure, try this in memory
from the repository root.

```sh
python3 - <<'PY'
from knowledge import bundle
from knowledge.formats import Invalid, check_schema
pilot = bundle.load("content/pilot")
entry = next(r for r in pilot["rights"] if r["id"] == "cite-violoes")
entry["resourceLicense"] = "CC-BY-4.0"
try:
    check_schema("catalog", pilot)
except Invalid as issue:
    print(issue)
else:
    raise AssertionError("Revisit this example for the updated schema")
PY
```

The reference entry must still have `license: citation-only`. A future
reader should show the grant with its scope and component exclusions.
For migration, first preserve all v1 credits and links, then add only
individually verified structured fields. Treat a missing grant as unknown.
Reject an unsupported new bundle version. Keep the last validated six-file
input for rollback and offer the unchanged v1 citation-only view where
needed. Recheck revision impact and approvals on any migration. No second
source registry is proposed.
