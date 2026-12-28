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

## Check every rendered depth

1. For **each** canonical `ID/level`, build its expected component list from the
   lesson plan and media inventory independently of the rendered page.
   `required_parts` accepts named navigation actions, examples, activities, tables,
   figures, videos, audio and simulations. Give every prompt, step, branch, cue,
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

The [browser test](test_browser.py) reads the actual headings, bodies,
connection controls and tables for the example's 19 depths in both required
languages. Its expected outcome includes detecting fallback. It does not claim
coverage of the future combined reader, media, personal projects or every state.

## Reproduce the activity gap

Use a trusted M4 component checkout with the [integration interface](../docs/integration.md).

```sh
python3 -m accessibility.check_activity activities
python3 -m accessibility.check_activity activities --require-native
```

On the [sampled M4 revision](https://github.com/MikeHazeJr/open-knowledge/commit/19a45aab3d49e4119c03c1cdff21134f521de440)
the Portuguese `learning-object:two-checks/predict` prompt, caption and table are
available. `skill:bound-an-event` still supplies an English label and criterion.
The first command reports the gap. The second exits 1. The content owner should
supply and independently review these fields. The host should keep the selected
language visible. Recheck both UI and content after integration.

## Try the simulation fixture

```sh
work=$(mktemp -d)
python3 -m accessibility.simulation "$work/grid.html"
python3 -m unittest accessibility.test_simulation -v
```

The original [grid example](simulation.py) is a draft accessibility fixture
outside the catalog. Use Tab and arrow keys to change the two labeled selectors.
The text result, diagram and marked data cell must agree. Switch to Português
do Brasil, keep the same settings and passage, then use Recomeçar. Try touch,
enlarged type and reduced motion. With scripts unavailable the full table and
description remain readable in each language. The display uses no animation,
audio, account, storage or remote asset. The [test](test_simulation.py) exercises
all 25 input pairs in each language. Use its assertions on actual M4 simulations.
A lab still needs its own model, limits, content review and assistive-technology evidence.
