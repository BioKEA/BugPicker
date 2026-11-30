# BugPicker AI handoff

Baseline: November 30, 2026. In a new session, open the BugPicker checkout and ask the assistant to read this file and the [operator guide](BUGPICKER_USER_GUIDE.md) before making changes. This is a working summary, not a transcript. Inspect the installed code, configuration and latest artifacts before treating historical observations as current.

## Project and working conventions

- BioKEA/BugPicker is a Linux/OpenPnP insect sorting and imaging system. On the primary workstation the checkout is `~/.openpnp2/scripts/BugPicker`. A second machine uses the same repo with independent hardware calibration.
- Operators launch named `RUN_*.js` entries in `00_Run_BugPicker`. JavaScript runs inside OpenPnP with Java interop; use explicit `Packages.java.lang.ProcessBuilder` and verify class imports (past failures included undefined `ProcessBuilder`, `StringBuilder` and `UiUtils`).
- Python launchers prefer the repo's `.venv/bin/python` where present. Use it when testing ML or XLSX code; system Python may lack dependencies. Do not run live motion just to verify code.
- Check the working tree before editing; local model files and unrelated changes may be present. Do not commit, push, alter machine XML, or deploy models as incidental cleanup.

## Code and data map

| Area | Start here |
|---|---|
| Run setup, tray/plate calibration, motion, attempts, recovery, manual imaging, inline audit | `01_Scan_TopCamera_Rectangle.js` and its launchers |
| Scan-to-target conversion and debris | `02_Segment_Scan_Objects.py`, `05_Classify_Review_Targets.py`, `insect_debris_classifier.py` |
| Live nozzle and well QA | `03_QA_Inspect_Image.py`; `runQaInspection` in the main script |
| Standalone plate audit and taxonomy | `07_Audit_Completed_Plate.py`, `08_Classify_Plate_Taxonomy.py`, `taxonomy_classifier.py`, `taxonomy_groups.py` |
| Formatted spreadsheets | `plate_xlsx_export.py`, `Data/plate_spreadsheet_template.xlsx` |
| Data update, training and promotion | `06_*`, `09_*` through `16_*`, and model-update/promotion/QA launchers |
| Pause/resume/halt and GitHub sync | `halt_control_gui.py`, `00_Halt_Control.py`, `github_sync.py` |

Evidence is usually outside git under `~/.openpnp2`: `log/OpenPnP.log`; `scans/<run>/` (manifest, detections, status, QA output and summaries when available); `Plate_insect_images/P-<plate>/plate_attempts.jsonl`; `Plate_spreadsheets/<plate>.{csv,xlsx}`; `Plate_audits/P-<plate>/plate_audit_latest.json`; and `Plate_taxonomy/P-<plate>/` (prediction history, review records and stdout/stderr). Check timestamps, run IDs, plate IDs and well names together. A UI that's still showing “Running…” is not proof of a live process.

## Behavioral contracts and regression traps

- **Motion:** Camera coordinates, N1 coordinates and raw axis limits are not interchangeable. Diagnose shifted picks from saved frames/calibration first; inspect proximity and reach exclusions separately. Maintain travel height before lateral moves. Automation-tray geometry can change with seating, even in the same fixture slot. Inspect the current size/height and bounded adaptive retry logic before tuning; do not treat recorded values as universal safe settings. Vacuum touch-off did not reliably register on tested surfaces and is not a supported calibration method.
- **Placement:** No confirmed pick means the destination well has not been attempted and should stay available. If a well is empty but the nozzle still carries a specimen, the placement retry is distinct from a re-pick or rescan. Recovery is conditional on inspection. Preserve audit images and keep success denominators based on actual attempts. Auto re-plating is bounded by available wells and remaining candidates; do not let an adaptive rescan become an endless loop.
- **QA:** Top-camera well detection sees the full well; HiRes supplies specimen detail. The top detection frame is a run artifact, not an extra canonical plate image. The promoted nozzle model uses a conservative confidence gate; small specimens fully inside the nozzle silhouette and empty-tip false positives are known failure modes. Keep nozzle and well decisions separate. Use representative run-grouped validation and compare candidate against active model before promotion.
- **QA latency:** The main script now attempts a run-scoped CPU worker with cached checkpoints and one-shot fallback. Cold startup still costs time. Saved-image comparison on one nozzle and one well frame matched one-shot results (warm about 0.04 s and 0.18 s vs roughly 2 s one-shot); no hardware-wide speed or equivalence claim. Check the first scan's `qa/qa_worker.log`, result JSON and child process lifecycle. Preserve timeouts, cleanup, and conservative QA on errors.
- **Mixed plates:** H12 is reserved. Manual imaging assigns up to five events by well; only assigned occupied wells should be imaged. Automated wells require scan/HiRes/bottom/well images; hand-plated wells require HiRes and manual trace. AA0088 exposed both a four-image audit assumption and an older CSV column shift that put `manual plating HiRes` under `Top Well Image`. Both audits accept that legacy marker when the confirmation field is blank. Test mixed plates and old/new row layouts when changing schemas.
- **Taxonomy:** Use `Taxonomic Group` rather than `Order`, retaining compatibility with old CSV/XLSX headers. Intended groups: insect orders, Collembola, Diplura, Protura, Myriapoda, Crustacea and Arachnida; inspect `taxonomy_groups.py` for exact labels and aliases. Review consistency notes belong in Notes. CSV is the pipeline record; XLSX is the formatted companion. Preserve template formatting and verify reviewed values and AI fields in the actual workbook.
- **Concurrent writes (known issue):** AA0090 had confirmed G12/H1 placements and four images each, but an overlapping taxonomy save appears to have restored its earlier 83-row snapshot. Later plating/taxonomy left 93 rows. The prior investigation did not repair either spreadsheet. Recheck current files before assuming it remains open. Recover only verified rows from attempt records, preserve other review data, re-export XLSX, and re-audit; do not physically refill missing rows without verification. A durable fix needs coordination between writers or a conflict-aware commit, not just atomic file replacement.

## Maintenance and verification

For every change, decide whether the operator guide, this handoff, or both need an update. Include the docs in the same Git change as affected behavior. Record the change in the relevant section with the observed behavior, artifact or test used to verify it, and any remaining limitation. Retire obsolete workarounds rather than accumulating contradictory notes. Keep secrets, exact local machine settings, raw conversations and private plate data out of the docs.

Before handing off a change: check diffs; test with saved artifacts or a temporary root; distinguish offline verification from live OpenPnP testing; and call out any deployment, re-calibration or model promotion still required. Where possible exercise failure paths, not just clean runs.
