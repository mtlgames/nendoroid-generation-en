# Playtester brief - Nendoroid Generation

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (build under test), a session dir of your own, and a goal ("play through Chapter 1 through the first battle"). Optional:
  `--sav` (a stage save; preferred, it survives rebuilds) or `--state` to start near the scene. A savestate from an
  older build can show stale or garbled text: when the first screens of a `--state` start look wrong, say so
  instead of filing them.
- Turn budget (default 60 calls). Stop at the goal or the budget, whichever comes first.
- Genre notes from this file's last section, and `glossary.md` for names.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom ROM --wait 900             # once: cold boot, step 0000
python -X utf8 tools/skill.py play.py SESSION --rom ROM --state FILE --wait 60 # once: start from a state
python -X utf8 tools/skill.py play.py SESSION circle                           # press Circle, wait 60 frames
python -X utf8 tools/skill.py play.py SESSION "aup*45"                         # hold analog up 45 frames (walk)
python -X utf8 tools/skill.py play.py SESSION circle circle circle --gap 150 --every 45  # dialogue: pages, sheets
python -X utf8 tools/skill.py play.py SESSION --back 2                         # undo 2 steps (wrong choice, stuck)
```
Each call prints one PNG path. Read that PNG, then decide the next press. Never read a PNG in the same batch of tool
calls as the command that makes it. PSP buttons: `circle`, `cross`, `square`, `triangle`, `ltrigger`, `rtrigger`, `start`, `select`,
`up`, `down`, `left`, `right` (D-pad for menus/wheels), and `aup`, `adown`, `aleft`, `aright` (left analog stick — **required for walking on 3D field maps**; diagonals work like `aup+aright*40`).
- **Controls (Nendoroid Generation, PSP):**
  - `aup` / `adown` / `aleft` / `aright`: walk on 3D field maps (D-pad does NOT move the character on maps!).
  - `up` / `down` / `left` / `right`: navigate menus, command wheels, and area selection.
  - `circle`: confirm / advance dialogue / talk / examine / interact.
  - `cross`: cancel / back out of menus.
  - `triangle`: open the field Main Menu (Status, Items, Mission, Options, Save, etc.).
  - `start`: skip opening logos/movie on boot; pause during Dance minigame.
  - `ltrigger` / `rtrigger`: switch tabs or party members in menus; rotate camera/character where shown.
  - Fresh memstick cold boot opens on a PSP system dialog ("Create system data?") with the cursor on **No** — press `left` then `circle` to select **Yes**, then wait and press `circle` on completion.
  - On the Title screen ("PRESS START BUTTON"), press `start`, then `left`/`right` + `circle` (New Game / Continue / Options / Data Install / Downloadable Content).
- One to four presses per call. Batch presses only on a screen you understand (the 3rd item in a known menu); on a
  new screen, press once and look.
- Typed text: if a box is still filling, call again with `--wait 60`. A press while text types often completes
  the page instead of advancing; check the next shot before pressing again.
- Long dialogue and cutscenes: batch `circle` presses with a `--gap` long enough for a page to type out, plus `--every`
  so no page goes unread (sheets of 12 frames each; read all of them). Size the batch to end inside the scene:
  extra presses run on into the next menu and pick its default. Every page must be read in some shot; when one
  fell between shots, `--back 1` and replay with a smaller `--every`.
- Walking: hold a direction with `*FRAMES` and measure the speed on the first walk (pixels moved per frame), then
  size later walks from it.
- `--back` then a replay reuses the step numbers and overwrites that step's shot: note an issue before undoing.
- Stuck (same screen 3 calls in a row after different inputs): try `cross`, `start`, `triangle`, then `--back` and take another path.
  Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen (note: the title logo `ねんどろいど じぇねれ～しょん` and Nendoroid encounter brand logo are intentionally kept Japanese per D5/A7; stat abbreviations like ATK/DEF/STR on cramped panels are intentional per A2);
- garbage or missing glyphs; text clipped by or spilling out of its box; a line cut
  mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Genre notes
- **Nendoroid Generation (JRPG + Nendoroid Communication):**
  - Intermission / Nendoro Manor hub lets you talk to the Maid (accept Main/Sub Missions), manage Party/Gear/Shop/Save, visit Nendoroid Communication (NDCH room & minigames) or Dance mode, and depart to unlocked areas.
  - On field maps, D-pad walks, `circle` talks/examines/uses stairs when a prompt appears, `triangle` opens the Main Menu.
  - In battles, select Fight (`circle`), choose attacks/skills/Performer actions, and confirm targets. On high-level playtest saves, normal attacks finish fights quickly; check battle menus, skill descriptions, damage/status popups, and the Victory results screen!
  - Once per new menu, open each entry and back out; read every dialogue page.

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.ppst`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned (which button confirms, how to reach each area/mission), for the next playtester.
