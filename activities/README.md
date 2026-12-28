# Activity workshop

An offline development example for [M4](GOALS.md). Read two fictional
observations in a notebook or a table, compare a third check, or jump
straight to the physics of an ideal string. No link, explanation, example,
transcript or project requires an answer.

For two more private draft activities, see the [motion workshop](MOTION.md).
Use `python3 -m activities.motion NEW_PRIVATE_DIRECTORY` to compare
animation timing or turn the wheel of a mechanical bird. The motion studies
use the draft pilot. The original workshop below uses the M1 example.

## Try it locally

From the repository root use the [project setup](../README.md) and Node.js
with ES modules, the built-in test runner and English and Brazilian Portuguese
locale data. This lane adds no package dependencies. The inspection build
uses the validated, unapproved example and a new output directory.

```sh
mkdir -p dist
python3 -m activities.preview dist/workshop
```

Open `dist/workshop/index.html` in a browser that permits local HTML.
Keep the directory together when moving it. The English, Brazilian Portuguese
and Arabic inspection files are `index.html`, `pt-BR.html` and `ar.html`.
The Arabic view demonstrates direction, mixed scripts and explicit English
fallback for the example lessons. The first two lessons have separate draft
text, instructions, alternatives and feedback in English and Brazilian
Portuguese. Beyond them, the original catalog records have partial
translations. These drafts still need independent language review and
rights clearance.

| Start at this fragment | Try this |
| --- | --- |
| `#interval` | Open the notebook and table. Check that seed leaves and true leaves have separate counts. Try the same task with the illustrations hidden |
| `#learning-object:two-notes/reason` or `#learning-object:two-checks/predict` | Read the actual v1 passages. In the table, open the linear row descriptions. Compare the same two observations in words |
| `#interval-model` | Change the extra check to day 4.5. Select a visible leaf. The possible window becomes after day 4 through day 4.5. Compare 4.25 and 4.5, then change the finding. Reset clears the two guesses |
| `#learning-object:seedling-stages/compare/folha` | Switch to Brazilian Portuguese, open the definition with Space and follow the deeper link with Tab and Enter. Explore the next term and return twice with Back |
| `#project:leaf-story` | Read the original creative brief. Open either project hint in any order |
| `#interval-explain` | Try a two-voice notebook. Distinguish recorded observations from guesses. In the second example decide whether 2.5 cm can date the appearance of a leaf |
| `#string-chapters` | Start on any chapter, play, pause, jump and replay. Read the entire transcript. Narration appears only if a matching on-device voice is available |
| `#string-model` | Double the initial length to 1 m. The first mode drops from 100 to 50 Hz. Reset and try 0.25 m. The frequency rises to 200 Hz. Compare the supports and period with the original second mode. Reset, open the tension and mass controls and quadruple the tension |
| `#string-worked` | Open any of the three hints or read the whole calculation. Check the period and revise your prediction |
| `#string-explain` | Compare a spoken explanation, drawing or calculation with a worked case. Try the fixed-rate camera question |
| `#sources` | Follow the observation evidence into the inspection catalog. External reading needs a connection |

The two models have a text-and-data switch. Native controls work with a
keyboard and touch. Open the assumptions to inspect every allowed value,
what stays fixed, how to calculate the result and where the model fails.

To compare languages, change the length to 1 m. Press Shift+Tab from that
control and choose **Read in Brazilian Portuguese**. The model still shows
50 Hz and 20 ms. Check the Portuguese explanation of the drop from 100 Hz,
then try Back or **English**.
Each model keeps its own settings, open guidance and text-only choice.
The notebook also keeps any optional guesses and translates feedback if you
asked for it. A chapter stays selected and waits for Play. **Reset model**
or **Restaurar valores iniciais** clears that model's trial.

The workshop keeps a trial in memory. A fresh load or separate tab starts
at the defaults. In-tab switching between the two launch languages uses
JavaScript and the browser's built-in gzip decoder (`DecompressionStream`).
Without that decoder a notice explains that the ordinary language links
open a fresh copy. The Arabic test file and the separate data and catalog
files also use normal links. No account, saved progress or additional
download is needed to try the models.

With scripts off the worked calculations, feedback,
static chapter illustrations and descriptions remain available. The
`data-*.html` editions are script-free, with all nine observation settings
and 320 string settings. Use the length and tension index to find a table.
The `catalog/` directory contains the M1 inspection editions, including
their original rights and review records. Keep all generated copies out of
commits and release packages.

## Verify

```sh
python3 -m activities.language_review
node --test activities/tests/*.mjs
python3 -m unittest discover -s activities/tests -v
make verify
git status --porcelain
```

The [language report](language_review.py) lists fallback and review gaps
in the catalog fields shown by these activities. It omits learner information
and the passage text itself. The teaching scripts, controls and diagrams also
need a separate review. A draft, a fallback or a passing test cannot count
as complete launch coverage.

The [browser suite](tests/test_workshop.py) uses the ordinary build and actual
module imports, intercepting the exact bytes in offline Chromium. The same
`CHROMIUM_PATH` convention as M1 applies. It tests refusal of private storage,
keyboard and text paths, feedback, two Back actions, reflow, print, source
links, motion, captions and a simulated on-device speech interface. The
tests neither record speech nor verify how real voices sound. A sweep through
all 329 settings in both languages compares the selected browser rows with
their offline counterparts and checks the plotted bounds, nodes, frequencies
and descriptions. Numerical tests independently check the equations.

The [switch tests](tests/test_language_state.py) compare all 329 settings
after a switch in each direction with the M6 calculations and script-free
tables. They also exercise the M3 draft table through the v1 mount. The
[integration notes](INTEGRATION.md) cover the reader interface, additional
checks and limits of this inspection build.

With each matching Playwright browser installed, repeat the
[offline language walkthrough](tests/check_switch.py) on that engine.
It uses the reader's temporary loopback mirror for the first document and
turns the browser offline before changing any controls.

```sh
python3 -m activities.tests.check_switch chromium
python3 -m activities.tests.check_switch firefox
python3 -m activities.tests.check_switch webkit
```

For a separate [timing check](tests/measure.py), run
`python3 -m activities.tests.measure`. It briefly serves exactly two compressed
pages on a loopback-only socket, uses fresh mobile Chromium contexts and
checks touch navigation and reset. It leaves no process or generated files
behind. Treat timings as observations on the test host.

See [integration interfaces and proposed changes](INTEGRATION.md),
[asset evidence](ASSETS.md) and the [review record](GOALS.md). This is a
review branch. The catalog, reader, shared UI, studio, editorial pipeline,
build and release decisions remain with their owners.
