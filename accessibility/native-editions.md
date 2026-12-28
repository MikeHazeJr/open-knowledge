# Require complete native editions

English and Brazilian Portuguese are both required. Arabic exercises right-to-left
layout. Arabic and Spanish are test editions in this example. A catalog language
declaration alone cannot add a supported launch language. Apply the same checks
to every additional official language. Show the current selection in words in
the reader, guide and pre-save report. A language switch keeps the same passage.

A draft may label and display a fallback. A fallback, partial translation,
unreviewed output or missing alternative cannot be counted as complete.
Run the checks below separately. Passing one cannot stand in for any other.

## Check the catalog

```sh
python3 -m accessibility.publication --preview
python3 -m accessibility.publication --preview --require-ready
python3 -m accessibility.publication --preview --support ar --require-ready
```

The first command reads the local example. **Both strict commands should exit
with status 1** on this incomplete fixture. The last command demonstrates a
possible additional requirement without changing the launch set. For a candidate
use `--catalog PATH --require-ready` without preview. An author can inspect a
draft separately. These commands do not grant approval, publish or change access.

[publication.py](publication.py) looks for an exact-language value for every
required v1 field, including headings, bodies, examples inside prose, hints,
objectives, reasons, table captions and headings. It checks the configured
default, UI direction, original and translation review metadata, stale
translations, literal words in shared table cells and embedded language changes.
Review foreign names and quotations in context. Preserve original bibliographic
and legal identities, language names and deliberately isolated math. Never use
such an exception to substitute source-language teaching or navigation.
Check the language of optional synonyms when presented. Their presence is
independent of the required field denominator.

For each depth the `editions` rows record the original language, current
source revision, translation basis, edition revision, method, rights reference
and editorial state. A missing row in the underlying translation inventory
produces a missing state. Confirm the exact source and edition with the editorial
owner. No split between the original author and a translator is assumed for
Brazilian originals. A pending right, stale translation or missing independent
language qualification blocks the candidate.

## Check every rendered depth

1. For **each** canonical `ID/level`, build its expected component list from the
   lesson plan and media inventory independently of the rendered page.
   `required_parts` accepts named navigation actions, examples, activities, tables,
   figures, videos, audio and simulations. The five shared simulation slots
   cover instructions, controls, result, description and data. Include the
   prediction, assumptions and model limitations in this inventory. Use
   `separate_model_text=True` when the prediction and model have their own
   visible blocks. Give every prompt, step, branch, cue,
   hint and feedback variant a stable check key. Extend the set for other visible
   or announced text, errors and names. Omitting an expected part from the
   inventory makes it impossible to detect its absence.
2. In every required language, enter the exact depth directly. Record the visible
   selected language, actual destination and actual text of each part. Use
   [visible_parts](browser.py) with owner-provided selectors for visible DOM
   content. Inspect accessible names, states and live announcements separately.
   Trigger hidden steps, captions and feedback before observing them. Replay the
   same route in the downloaded copy. Never fill missing observations from the model.
3. Use `check_rendered` for a view. Use `check_matrix` to reject an omitted
   language or depth across the catalog. It takes in-memory assertions only.
   `inventories[path]` is the expected set of slots and
   `renderings[language, path]` contains `selected`, `destination` and `parts`.
   Each observed part carries `text`, actual `lang`, a `fallback` flag and any
   embedded language tags. Add newly official languages to both checks. Compare
   heading, body, navigation, examples, controls, feedback, table, caption,
   description and transcript. Never advertise a draft as an available native lesson.
4. Compare every text against the independently reviewed revision and verify
   terminology, formatting, comprehension and pronunciation with competent speakers.
   A correct tag on copied English cannot prove native Portuguese. Complete the
   [human and device checks](reader-checks.md) and rights review before any sign-off.

## Check the portable reader

Use a fresh temporary directory and the same Chromium setup as the
[browser scenarios](reader-checks.md).

```sh
work=$(mktemp -d)
python3 -m offline pack "$work/edition.zip" --preview
python3 -m accessibility.check_reader --preview --archive "$work/edition.zip" --require-native
```

The [reader check](check_reader.py) compares the exact ZIP bytes with a fresh
build, then opens that build offline with page scripts disabled. It checks
every reading depth, including the selected language, summary, headings,
body, table, inline definitions, hints, skill, claim labels, connections and
return links where present. It reports route IDs and slots without copying
the lesson text. Independently, the displayed title, heading, summary, body,
caption, column headings and table rows must agree with the same v1 revision.
The comparison folds whitespace and omits interface notices from authored
prose. A correct language tag on a different heading or a changed table
value fails this check. Agreement alone cannot detect a poor translation
in the source material. The [browser test](test_browser.py) uses the same check
after a restore to a new directory. This covers the reading view only.
The combined reader, search, activities, media and projects need their own
expected inventories.

The example should exit 1. Inspect `languages.pt-BR.gaps` for
`learning-object:two-checks/predict`. Its table is in Portuguese.
The linked skill and claims use English. A shared label can therefore flag
several routes. Count flagged views separately from missing catalog fields.
Use `--support ar` to exercise an additional edition without changing the
launch set. For an actual candidate supply the same `--catalog PATH` to
both commands and omit `--preview`.

## Reproduce the activity gap

Use a trusted M4 component checkout with the [integration interface](../docs/integration.md).

```sh
python3 -m accessibility.check_activity activities
python3 -m accessibility.check_activity activities --require-native
```

On the [sampled M4 revision](https://github.com/MikeHazeJr/open-knowledge/commit/642b58ac927d113fadaed6f13833e1a1c2625986)
the Portuguese `learning-object:two-checks/predict` prompt, caption and table are
available. `skill:bound-an-event` still supplies an English label and criterion.
The first command reports the gap. The second exits 1. The content owner should
supply and independently review these fields. The host should keep the selected
language visible. Recheck both UI and content after integration.

## Check both workshop models

With that trusted M4 `activities/` folder available at the project root,
build a new inspection copy. Keep this unapproved copy out of downloads.

```sh
work=$(mktemp -d)
python3 -m activities.preview "$work/workshop"
python3 -m activities.tests.inclusion
python3 -m accessibility.check_workshop "$work/workshop"
```

The [workshop check](check_workshop.py) uses both required languages and
blocks persistence. It directly opens each model, follows Tab and keyboard
changes, reads the active table row, checks the named live result, figure,
caption, detailed description and plotted value, then resets by touch.
At enlarged type it switches languages, verifies the heading, focus and
current language, and goes Back. The sampled workshop resets the chosen
value on a language switch. This is expected in the separate inspection
files. M4 and M2 should preserve the in-session model settings across a
switch in the integrated reader, without persisting responses.

In each edition the check opens eight chapter captions and their descriptions,
17 answer disclosures, six hints and two worked solutions with page scripts
disabled. The live pass checks keyboard play, pause, chapter choice and a
text-only view. It samples four frames with reduced motion enabled.
Narration stays off. Check all states and actual announcements independently
with assistive technology. The separate M4 inclusion command also observes
each of the four chapters against the expected component inventory.

For the [ideal string fixed at both ends](https://www.phys.unsw.edu.au/jw/strings.html)
hold tension at 40 N, mass per length at 4 g/m and mode at 1. The wave speed
is 100 m/s. At 0.50 m the frequency is 100 Hz and the period is 10 ms.
Shorten to 0.25 m for 200 Hz or lengthen to 1 m for 50 Hz. Reset to 100 Hz.
The model omits stiffness, damping and loudness. With scripts disabled the
check computes each of 320 frequency, period and wavelength rows per language
from its inputs. Allow half of 0.001 in each displayed unit, plus 0.000000000001
for floating-point arithmetic. A decimal comma in pt-BR represents the same
quantity as a decimal point in English.

For a leaf that remains visible once it appears, assume reliable observations.
Absence on day 4 and presence on day 6 leave two days of uncertainty.
An extra check on day 4.5 narrows the window to 1.5 days if still absent or
0.5 days if present. Check the excluded start and included end. All nine
rows per language use exact day values. These are model results. Neither
example supplies observations about learners or evidence of human review.

## Try the simulation fixture

```sh
work=$(mktemp -d)
python3 -m accessibility.simulation "$work/grid.html"
python3 -m unittest accessibility.test_simulation -v
```

The original [grid example](simulation.py) is a draft accessibility fixture
outside the catalog. Use Tab and arrow keys to change the two labeled selectors.
Hold two rows fixed and predict the change from three columns to four.
Expect six squares, then eight. The extremes are four squares at two by two
and 36 at six by six. Count each equal square once, with no gaps or overlaps.
The check uses integer counts with zero tolerance. Reset to six.
The text result, diagram and marked data cell must agree. Switch to Português
do Brasil, keep the same settings and passage, then use Recomeçar. Try touch,
enlarged type and reduced motion. With scripts unavailable the full table and
description remain readable in each language. The display uses no animation,
audio, account, storage or remote asset. The [test](test_simulation.py) exercises
all 25 input pairs in each language.
A lab still needs its own model, limits, content review and assistive-technology evidence.
