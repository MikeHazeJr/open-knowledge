# Activity workshop

An offline development example for [M4](GOALS.md). Start with two readings
of the same fictional observations, compare a third check, or jump straight
to the physics of an ideal string. None of the links, explanations, examples,
transcripts or projects require an answer.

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
fallback for the example lessons. The original catalog has partial translations.
No reviewed language coverage or distribution permission is implied.

| Start at this fragment | Try this |
| --- | --- |
| `#learning-object:two-notes/reason` or `#learning-object:two-checks/predict` | Read the actual v1 passages. In the table, open the linear row descriptions. Compare the same two observations in words |
| `#interval-model` | Change the extra check to day 4.5. Select a visible leaf. The possible window becomes after day 4 through day 4.5. Compare 4.25 and 4.5, then change the finding. Reset clears the two guesses |
| `#learning-object:seedling-stages/compare/folha` | Switch to Brazilian Portuguese, open the definition with Space and follow the deeper link with Tab and Enter. Explore the next term and return twice with Back |
| `#project:leaf-story` | Read the original creative brief. Open either project hint in any order |
| `#string-chapters` | Start on any chapter, play, pause, jump and replay. Read the entire transcript. Narration appears only if a matching on-device voice is available |
| `#string-model` | Halve the initial length to 0.25 m. The first mode doubles from 100 to 200 Hz. Compare its period with the original second mode. Reset and try quadrupling the tension |
| `#string-explain` | Compare a spoken explanation, drawing or calculation with a worked case. Try the fixed-rate camera question |
| `#sources` | Follow the observation evidence into the inspection catalog. External reading needs a connection |

The two models have a text-and-data switch. Native controls work with a
keyboard and touch. With scripts off the worked calculations, feedback,
static chapter illustrations and descriptions remain available. The
`data-*.html` editions are script-free, with all nine observation settings
and 320 string settings. Use the length and tension index to find a table.
The `catalog/` directory contains the M1 inspection editions, including
their original rights and review records. Keep all generated copies out of
commits and release packages.

## Verify

```sh
node --test activities/tests/*.mjs
python3 -m unittest discover -s activities/tests -v
make verify
git status --porcelain
```

The [browser suite](tests/test_workshop.py) uses the ordinary build and actual
module imports, intercepting the exact bytes in offline Chromium. The same
`CHROMIUM_PATH` convention as M1 applies. It tests refusal of private storage,
keyboard and text paths, feedback, two Back actions, reflow, print, source
links, motion, captions and a simulated on-device speech interface. The
tests neither record speech nor verify how real voices sound.

For a separate [timing check](tests/measure.py), run
`python3 -m activities.tests.measure`. It briefly serves exactly two compressed
pages on a loopback-only socket, uses fresh mobile Chromium contexts and
checks touch navigation and reset. It leaves no process or generated files
behind. Treat timings as observations on the test host.

See [integration interfaces and proposed changes](INTEGRATION.md),
[asset evidence](ASSETS.md) and the [review record](GOALS.md). This is a
review branch. The catalog, reader, shared UI, studio, editorial pipeline,
build and release decisions remain with their owners.
