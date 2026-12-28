# Motion workshop

**Private draft for inspection.** The two questions connect animation,
elementary mechanics and the [pilot](../content/pilot/README.md). Each
has one independent control. There is no account, saved trial, required
prediction or completion step. The existing workshop, guest reader and
offline distribution commands do not include these studies.

## Open a local inspection copy

From the repository root use the [project setup](../README.md) and Node.js
with English and Brazilian Portuguese locale data. Choose a new directory.

```sh
python3 -m activities.motion NEW_PRIVATE_DIRECTORY
```

Keep the two generated files together when moving the inspection copy.
Use a local environment that permits the documents. Each file includes
both drawings, the controller, the complete tables and transcripts, four
resolved pilot passages, and the other language as compressed inert markup.
Only the two optional source links leave the document.

| Question | English | Português do Brasil |
| --- | --- | --- |
| How does timing change the movement? | `index.html#timing-model` | `pt-BR.html#timing-model` |
| How does a wheel move a toy sideways? | `index.html#automaton-model` | `pt-BR.html#automaton-model` |

After following a model link, Tab moves from the question to the slider.
Use the arrow keys, Home and End, or tap the two step buttons. Play moves
from the current mark to the end. Play again starts at zero. While playing,
the drawing follows the continuous model and the caption, result and table
identify the nearest mark. Pause settles on that still. Only one model can
play at a time. Changing languages, leaving the page or preferring reduced
motion stops playback. The text option and reduced motion both leave the
step controls available.

With scripts disabled, expand the table, description, transcript, assumptions,
hints and worked comparison in any order. The two static editions retain all
18 settings, their effects and units. The four concept passages have native
fragment links, language links and returns. These are excerpts resolved by
`Reader.read`. The build joins the actual term text into the prose. The full
reader retains the glossary detours and deeper levels.

### Try the timing study

Predict the leader at 3 s. The pilot supplies a fixed camera axis, 2 m at
0 s and 14 m at 4 s. Compare the two tracks at each second. Equal spacing
on the first track and closer marks near the ends on the second explain how
the slower start is recovered without a longer trip.

| Scene time | Steady A | Eased B | Comparison |
| --- | --- | --- | --- |
| 0 s | 2 m | 2 m | Same starting position |
| 1 s, also Reset | 5 m | 3.875 m | B trails by 1.125 m |
| 2 s | 8 m | 8 m | B catches A |
| 3 s | 11 m | 12.125 m | B leads by 1.125 m |
| 4 s | 14 m | 14 m | Same finish |

With elapsed time fraction `u = t / 4 s`, the first position is
`2 m + 12 m × u`. The second replaces `u` with `u²(3 − 2u)`.
[Khronos, SmoothStep, instruction 49](https://registry.khronos.org/SPIR-V/specs/unified1/GLSL.std.450.pdf#page=19)
gives this polynomial on the unit interval. The screen uses 32 drawing units
per metre. The illustrated window centres carry the positions. The ships
and sky are fictional. This is an editing rule with no flight dynamics.

### Try the mechanical bird

Start at the top of the wheel and turn by 30° at a time. The pin can move
vertically inside the slot. The carriage and the pin always share their
horizontal coordinate. Predict whether equal turns produce equal sideways
steps. Compare 0° to 30° with 60° to 90°.

| Clockwise from top | Elapsed time | Position from centre | What changes |
| --- | --- | --- | --- |
| 0° | 0 s | 0 cm | Pin above the axle |
| 30°, also Reset | 0.5 s | 2 cm | First 2 cm to the right |
| 60° | 1 s | 3.464 cm | Next 1.464 cm to the right |
| 90° | 1.5 s | 4 cm | Only 0.536 cm farther, then reversal |
| 150° | 2.5 s | 2 cm | Same position as at 30°, pin below the axle |
| 270° | 4.5 s | −4 cm | Reversal at the other end |
| 360° | 6 s | 0 cm | Same position and orientation as at 0° |

[Oregon State University, Relationship to Circular Motion](https://lipa.physics.oregonstate.edu/sec_circularHM.html)
derives a projection on a fixed axis. Our angle θ runs clockwise from the
top, so `cos(90° − θ) = sin(θ)` gives the horizontal fraction. The pin's
coordinates in centimetres are `(4 sin θ, 4 cos θ)`, positive right and up.
The wheel turns uniformly at 60° per second. Both axes use 18 drawing units
per centimetre. The pin radius, timing, rigid carriage and frictionless
slot are invented assumptions. No forces, drive system, manufacturing
specifications or safe operating limits follow from the drawing.

## Reader handoff

M2 can link to the local filenames above **only in an explicit inspection**.
The [motionPaths](motion-labs.mjs) export identifies the related passages.

| Study | Related pilot passages |
| --- | --- |
| `timing` | `concept:keyframe/idea` and `concept:interpolation/idea` |
| `automaton` | `concept:period/idea` and `concept:displacement/idea` |

The [builder](motion.py) requires the existing draft catalog whose canonical
export SHA-256 is `b1f2351a2be0e8ad55236528f392180aea099648291967dde10f7d40855aa7b0`.
It refuses another revision or missing native passage. The standalone
[host](motion-preview.mjs) shares the [inspection shell](inspection.mjs),
[history controller](preview-controls.mjs), activity labels, hints, table
and styles with the first workshop. The guest adapter is unchanged.

For an optional future embedded inspection load `activities/activities.css`
and `activities/motion.css`. Mount in an empty element.

```js
import { mountMotionLab, motionPaths } from './activities/motion-labs.mjs'

const trial = mountMotionLab(container, { model: 'timing', locale: 'en' })
const related = motionPaths.timing
trial.setLocale('pt-BR')
// On departure
trial.destroy()
```

Use `timing` or `automaton` and `en` or `pt-BR`. Omission of the locale
selects English. An unsupported model or edition cannot mount. The embedded
card has no documentary fragment IDs, history writes or navigation links.
The reader supplies any routes, labels and returns to exact source passages.
`setLocale` keeps the setting, text choice, disclosures and corresponding
focused control. It returns false for an unsupported edition or after
`destroy`. Destroy is repeatable. Each fresh mount starts at its default.

In the standalone copy, language changes focus the same passage. Browser
history holds only the public edition and fragment. Trial values stay in the
document and reset independently. Refused history writes may leave the
filename unchanged. A browser lacking `DecompressionStream` gets a warning
and an ordinary link to a fresh edition. A separate tab or reload also
starts fresh. No trial values enter links, requests, storage or a host callback.

## Reproduce the technical checks

```sh
node --test activities/tests/*.mjs
python3 -m activities.tests.test_motion chromium
python3 -m activities.tests.test_motion webkit
python3 -m activities.tests.check_switch chromium
python3 -m activities.tests.check_switch webkit
python3 -m unittest discover -s activities/tests -v
make verify
```

The [numerical checks](tests/motion.mjs) compare 401 times with independent
cubic Bézier interpolation, all 13 wheel settings with exact triangle values,
and 721 angles with the shared slot and circle constraints. The 1e−10
absolute tolerance covers arithmetic noise. The [browser checks](tests/test_motion.py)
compare every displayed row with an independently written table. Values
round to at most three decimal places. For the pin the comparison allows
0.0005 cm of rounding and 0.000001 cm of SVG coordinate precision. Both
editions show the same calculated positions, with a decimal comma in pt-BR.

See the [review record](GOALS.md#motion-studies) for the tested conditions
and [visual ledger](ASSETS.md#motion-studies) for the rights holds.
