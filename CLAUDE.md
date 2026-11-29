# SecretGuard — BİL420 project instructions

This folder contains the user's SecretGuard university cybersecurity project.
Start with `docs/claude/CLAUDE_HANDOFF.md`, then `docs/claude/FINAL_WORK_PLAN.md`.
Communicate in Turkish. User wants a finished, tested application, final demo/slides,
and the required 8–10-page report, within the approved scope.

## Project boundaries

- Active project: `secretguard/`, `app.py`, `tests/`, `scripts/`, `examples/`,
  `experiments/`, relevant `docs/` and masked `results/`.
- `arXivisual-main/`, `arXivisual-pdf.zip`, and `NVIDIA Corporation/` are unrelated.
  Do not inspect, edit, include in Git, or package them for this task.
- Never scan the entire workspace or CredData tree to discover candidate secrets.
  That would expose unused evaluation data. Use explicit development manifests.

## Instructor's latest feedback — preserve verbatim

“Merhaba Samet,

CredData ile test etmen, aynı dosyalarda gitleaks ve detect-secrets'ı da çalıştırman
ve kuralları ölçümden önce sabitlemen doğru bir yöntem. Bundan sonraki değişiklikleri
de yine yeni ayrılmış veride ölçme kuralına sadık kal.

Kolay gelsin.”

## Evaluation rules

- Preserve all existing manifests, frozen source snapshots, freeze records, labels,
  original outputs, and reported results. Do not overwrite them or remove run guards.
- Current motor: v0.4.0. Its 172-file test has already been inspected. Any rule,
  entropy threshold, filter, parser, or scan-coverage change needs a NEW reserved
  evaluation split before a new independent performance claim.
- Exclude ALL previously observed repository IDs from a new final split. Their
  union is in `experiments/creddata_manifest.json`,
  `experiments/creddata_v0_3_manifest.json`, and
  `experiments/creddata_v0_4_manifest.json` (40 distinct repos as of handoff).
- Reserve a deterministic new split before inspecting its code/predictions;
  check exact duplicates against all observed files. Do not select by score.
- Tune on declared development data only. Finish changes and tests, freeze code,
  settings and tool versions, then run SecretGuard's three modes and both external
  scanners on identical new file inputs. Do not tune on the opened final test.
- Preserve failures/low scores. No repeated test selection until favorable scores.
- UI-only changes do not by themselves require a new detection benchmark. Verify
  that the presentation still represents the exact frozen detector and saved data.
- Metrics: unique (file,line), T/F only; X/conflicts excluded; unlabeled findings
  separate; skipped files remain in denominators. Keep non-PEM/block views.

## Application and data

- Python 3.11+, local Streamlit UI; no paid service needed for scanning.
- Findings/exports contain masked values, not raw source lines, credentials or
  reversible hashes. Do not print raw CredData values while diagnosing.
- Never execute AI-generated samples or CredData source code.
- Existing Groq experiment is complete. Do not request/store a new API key or make
  fresh paid/API calls just to finish the project. 5/5 on known AI outputs is a
  development remeasurement, not an independent model/security claim.
- User explicitly removed a separate human-approval workflow. Do not recreate it.
  Describe the actual assistant-assisted labeling and its limits accurately.
- No online credential validation, full repository-history scanner, cloud upload,
  LLM-based detection engine, or wholesale frontend rewrite is required.

## Commands — native Windows PowerShell from this folder

```powershell
.\.venv\Scripts\python.exe -m secretguard examples/demo --mode filtered
python scripts/run_app.py
.\.venv\Scripts\python.exe -m unittest tests.test_scanner tests.test_refinement tests.test_formats_v04 tests.test_benchmark tests.test_compare tests.test_heldout tests.test_supplement tests.test_ai_compare tests.test_ai_experiment tests.test_ui_support -q
```

47 non-UI tests passed again on 29 Nov 2026. `tests/test_app.py` previously timed
out here; do not claim it passed or run it unbounded. Browser/export checks from
17 Nov are recorded under `results/ui_checks/`; recheck the final UI.

## Historical runner traps

- Legacy experiment runners embed version names and sometimes default to old
  output paths. Do not rerun them with a changed scanner and relabel/overwrite a
  historical result. Implement a separately named final experiment runner/output.
- `error_analysis.py` and `supplement.py` can reject a changed detector hash.
  This is provenance protection, not a check to disable.
- Root Git repository is not initialized as of handoff. Before a local commit,
  audit exact staged files and ignore unrelated folders/data/tool environments.
  A remote push needs the user's chosen repository; do not invent a destination.

## Completion and communication

Work through the final plan; do not stop after an audit/plan if implementation is
authorized. Explain actual code/quality improvements, not only how to defend weak
results. Do not promise a grade or fabricate test results. Report blockers plainly.
Keep a current `docs/FINAL_PROGRESS.md` with completed work, commands, results,
decisions, artifact paths and the next action so the user can resume later.
