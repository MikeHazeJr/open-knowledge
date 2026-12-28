# Learning studio

This M5 development preview pairs a local notebook with the unreviewed
[M1 example](../content/example/). Use fictional work only. You can open
Studio in a local copy of the Atlas or try the standalone notebook. The
ordinary reader command includes the notebook when built with `--studio`.
Both previews work without an account, browser storage or recorded history.

## Run the checks

Use the [root development setup](../README.md#verify) with Python 3.12,
Playwright and Chromium. The studio also uses Node 24 and npm. Run from
the repository root.

```sh
npm --prefix studio ci --ignore-scripts --no-audit --no-fund
npm --prefix studio test
make verify
git status --porcelain
```

If the normal npm cache is unavailable, set
```sh
export npm_config_cache="$PWD/studio/dist/npm-cache"
```
before the npm commands. Installation uses the locked development packages.
After setup the build and tests work offline. The lane test command builds
the actual entry point, runs Node tests and checks the same files with Python
and headless Chromium. It runs the [Atlas journeys](tests/test_atlas.py)
and the [separate component checks](tests/test_combined.py) with the
reader, activity and offline modules from the same checkout.
The shared verification command is unchanged and runs separately.

## Try Studio inside the Atlas

After setup, build into a fresh folder. Use the same checkout for both
commands. The [integration notes](design.md#atlas-integration) describe
the limited information that Atlas shares with Studio.

```sh
npm --prefix studio run build
python3 -B -m reader --studio --example studio/dist/atlas
```

The former `studio.atlas --example` command delegates to this builder.
For a reviewed catalog, the [reader instructions](../reader/README.md)
explain input checks and the separate text edition. Neither command grants
permission to distribute a catalog or the tools.

Open `studio/dist/atlas/index.html` in a browser that permits local files.
Choose **Studio** or **Ateliê** in the reader menu. Try opening it from the
home screen, then from a word in a passage. Only the passage offers a
bookmark. **Return to passage** takes you back to the exact word.
Escape returns to the control that opened Studio.

1. From `#question:which-root/context`, enable **Record visits** and return
   to the passage. Open the algebra meaning of “root” and follow its link.
2. Switch to **Português do Brasil** in Studio. Under **Histórico**, try
   **Pausar histórico** and **Retomar**. Returning and switching languages
   preserve the passage without adding visits.
3. At `#learning-object:two-checks/predict`, expand the activity and try the
   project. Cancel to keep reading, or explicitly save a fictional title.
   Export both files, clear the tab and import them again. Recording stays
   paused until you choose it again.

**Visited** means you opened a passage while recording was on. **Saved**
confirms an explicit action such as adding a bookmark. Neither reports
what you understood or marks a lesson complete. Clearing history removes
Resume points and leaves bookmarks and the original lesson links intact.

**Visitado** indica que você abriu um trecho com o histórico ativado.
**Registro salvo** confirma uma ação sua, como adicionar um favorito.
Esses registros não avaliam o que você aprendeu nem marcam a aula como
concluída. Limpar o histórico mantém os favoritos e o acesso aos trechos.

## Try the standalone notebook

The same npm build creates `studio/dist/preview/index.html`.
Keep the directory together. Local file storage rules vary by browser.
The automated browser checks serve these same bytes entirely from memory
at a nested path with networking disabled. They require no listening port.
All generated files stay under ignored `studio/dist/`.

1. Choose a passage. Search for `root` and compare the plant and algebra
   meanings by subject. Open one word. Bookmark it, switch to Português
   do Brasil, then follow the full passage into the separate reader.
2. Start with a blank note or one of two project prompts. A project can
   start at any stage. Keep a question, a hypothesis, sources and a
   description of a sketch. Group selected passages into an ordered
   collection. Try filtering and editing the result.
3. Switch to English and turn on **Record visits**. Choose the algebra
   meaning of root at `question:which-root/context/algebra`. In
   **History**, search for `algebra` and clear history. Stay in this section.
   Open `learning-object:two-checks/predict`. Its visit and **Resume** should
   appear together.
   Pause history, choose a different passage and resume the table. Clearing
   visits leaves bookmarks, notes, reflections and evidence in place.
4. Choose the fictional table or the corresponding text activity. Open
   the linked project or use the activity criterion to start a draft.
   An explanation, application or creation needs your own evidence.
   The studio makes no assessment of it.

## Privacy and portability

**This tab only** is the default. Reloading or closing can discard the
work. In **Privacy & files**, choose whether to open or save a browser
copy. That copy belongs to this browser profile at this origin. Anyone
with access to the profile may see it. Keep it off on a shared device.
Recording visits is a separate decision.

For a complete backup, download **both** unencrypted UTF-8 files.

| File | Contents |
| --- | --- |
| `records.learner.json` | [Learner v1](../schemas/learner.schema.json) visits, bookmarks, reflections, demonstrations and the portable history flag |
| `notebook.md` | Editable Markdown pages for notes, collections and projects, with literal text, references and stages |

Opening a browser copy or importing learner JSON starts with recording
paused here, even if the file preserves a previous opt-in. An import
replaces only the selected part after validation and confirmation.
You can clear the tab, remove a browser copy or erase both. Downloaded
files and other tabs need separate handling. Never commit personal exports.

See the [design and handoff](design.md) and [goals and evidence](GOALS.md).
The example and interface drafts still need independent review. No release
authorization or earned M5 points are claimed.
