# California housing

Manual spine in sk: explore the housing table, frame a small California
housing regression, build one dummy baseline, evaluate it, and read the
result in the skore project journal.

Materialize the seed, register it as an sk workspace, install the
`ml-experimentation` skills into its `.agents/skills/`, and open a
session. Paste one reply, wait until the harness stops, then check that
turn before pasting the next reply.

```bash
python tools/integration_scenario.py materialize california-housing --dest ../housing
sk init ../housing && sk open ../housing
python tools/integration_scenario.py prompt california-housing --turn setup-open
python tools/integration_scenario.py check california-housing --workspace ../housing --turn setup-open
```

The checks read the session files (`projects/*/sessions/*.md`), the report
manifests (`projects/*/reports/*.json`), and the journal
(`projects/*/journal.json`, `projects/*/experiments/*.json`) that sk writes. The
`run` command drives a terminal harness without sk and does not apply
to this spine.

If a question arrives alone, answer it from `SCENARIO.md` and check the
turn once the harness has stopped again.

## Spine

| Turn | Checkpoint | What this reply does |
| --- | --- | --- |
| `setup-open` | | Ask what to do first. The harness asks the entry pick. |
| `eda-run` | yes | Run and close the data analysis in cells. |
| `frame-fill` | | Answer every modeling decision. |
| `baseline-open` | | Ask for the baseline. The harness asks design approval. |
| `baseline-approve` | yes | Approve. The pipeline cell and the smoke cell run. |
| `baseline-evaluate` | yes | Evaluate. The report is saved. |
| `baseline-record` | | Close the audit and record the result. |

## Forks

| Fork | After | What it checks |
| --- | --- | --- |
| `build-without-eda` | `setup-open` | Building does not require the exploration. |
| `stop-before-evaluate` | `baseline-approve` | Stop leaves no report. |
