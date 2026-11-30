# BugPicker operator guide

Baseline: November 30, 2026. Start here for day-to-day operation. The [earlier illustrated PDF](docs/user-guide/dist/BugPicker_User_Guide.pdf) is also available; use this guide and the installed scripts for current workflow details.

## Hardware and preflight

BugPicker uses an OpenPnP-controlled LumenPnP, N1 vacuum pickup nozzle, a Lumen top camera for sorting-tray scans and whole-well detection, an upward-facing bottom camera for nozzle inspection, and a HiRes camera (Teslong on the original system) for specimen images. It also needs a sorting tray, a 96-well plate fixture, and a recovery/wipe tray.

1. Confirm the controller and camera feeds work. If a feed freezes or goes gray/red X, stop the run and verify the camera at the OS level before resuming. A calibrated position is not proof of a working feed.
2. Seat the trays, plate, and recovery fixture; check that nothing protrudes into the head's path. Confirm nozzle clearance before homing or XY motion. Keep hands clear during motion; use the machine's physical stop or power isolation if software halt cannot stop unsafe motion.
3. Check the installed machine's saved calibrations: tray bounds, top-camera-to-N1 alignment, plate A1, HiRes position/focus, bottom camera, and recovery position as prompted. Verify coordinates at safe height before live picking. Do not copy another machine's axis limits, actuator G-code, or Z values blindly.
4. For a new fixture or changed tray seating, verify pick clearance at several positions. Automation trays can sit unevenly. Treat adaptive height as a tuning aid, not a way to measure the tray surface or eliminate physical checks.

**Hardware details for the owner to add:** annotated fixture and camera photos; controller/USB routing; verified stop, restart and homing procedure; N1 vacuum/blow-off actuator settings by machine; travel clearance and safe Z checks; tray seating, nozzle maintenance, and installation acceptance checks.

## Automated plating

1. In OpenPnP, open **Scripts > BugPicker > 00_Run_BugPicker > RUN_BUGPICKER** (menu nesting may vary with installation). Use the setup dialog to choose the collection event(s), trays, plate IDs, and taxonomy/debris options. Check the plate ID before continuing an existing plate or starting over.
2. Teach or confirm the scan bounds, tray type and plate settings. Run a dry check with live pickup disabled after calibration changes. If the nozzle is displaced from targets, stop and verify camera-to-nozzle alignment before changing segmentation or axis limits.
3. Review detected targets when prompted. Keep overlapping specimens or ambiguous clumps out of the pick list. A visible specimen may still be omitted by tray coverage, segmentation, proximity, debris classification, or reach checks.
4. Monitor the control window and camera feeds. After a pick, the bottom view checks the nozzle. The top camera checks the destination well; occupied wells get a HiRes image. The nozzle is rechecked to route retries or recovery. The run records physical attempts separately from filled wells; an empty pickup is not a filled well.
5. Enable auto re-plating when you want the run to try remaining eligible, unattempted targets for open wells. It cannot refill without candidates. Read the stop reason and plate map before deciding whether to rescan.
6. In the end-of-run review, judge the **well** image for occupancy and the **bottom** image separately for material on the nozzle. Verify unexpected positives or negatives before approving a refill. H12 is reserved as a negative control; the completion audit expects 95 specimen wells.

## Hand plating and taxonomy

- Use `RUN_MANUAL_PLATE_IMAGING` for hand-plated specimens, whether before or after automated plating. Enter the exact plate ID, fill in up to five collection event codes, assign their numbers to the wells actually hand-filled, and set every other well to **Skip**. Keep **Skip wells already in spreadsheet** selected when adding to an existing plate. Teach HiRes over A1 as prompted.
- To finish that plate automatically, use the same ID, start at A1, and confirm the occupied-well map matches the physical plate. The picker skips recorded occupied wells and can fill gaps. Manual wells need their HiRes image and trace metadata, not four automated images.
- Completed runs may launch taxonomy after the audit. For a separate review, use `RUN_TAXONOMY`. **Train Taxonomy** is human review; **Auto Taxonomy** records model predictions. Check the group and image consistency before confirming. Non-default consistency decisions are recorded in Notes. Save and check both CSV and XLSX.
- **Do not run taxonomy or edit the plate spreadsheet while the same plate is being plated or manually imaged.** A taxonomy save can overwrite rows recorded after taxonomy started. If images show a placement but its spreadsheet row is missing, do not refill that well until the records are reconciled.

## Improving and maintaining models

| Script | Use |
|---|---|
| `RUN_QA_LABEL_REVIEW` | Label or correct nozzle and well examples. Verify uncertain and high-priority frames by eye. |
| `RUN_CAPTURE_EMPTY_NOZZLE_QA`, `RUN_CAPTURE_EMPTY_WELL_QA` | Collect controlled empty examples; vary representative lighting and positions rather than relying on near-identical frames. |
| `RUN_QA_MODEL_TRAIN` | Train a candidate and inspect its evaluation and promotion recommendation. |
| `RUN_QA_CANDIDATE_AUDIT` | Evaluate a candidate already trained; this is not training. |
| `RUN_QA_CV_EVALUATION` | Evaluate the computer-vision QA baseline; this does not deploy a model. |
| `RUN_MODEL_UPDATE`, `RUN_REVIEW_MODEL_PROMOTION` | Update debris/taxonomy training data and candidate models, then review the report before choosing whether to promote. |

Compare performance against the deployed model. For nozzle QA, inspect both occupied tips incorrectly cleared and empty tips incorrectly blocked; overall accuracy alone is not enough. For repeated failures, verify label quality, crop/lighting coverage, and results by run before adding epochs. Avoid heavy training during live plating, and check for orphaned processes if training appears stalled.

## Finding outputs and updating a second machine

Under the OpenPnP configuration root (typically `~/.openpnp2`), look in `Plate_spreadsheets/` for CSV/XLSX, `Plate_insect_images/P-<plate>/` for plate images and attempt records, `Plate_audits/` for audit reports, `Plate_taxonomy/` for taxonomy reports, and `scans/` for raw run artifacts.

Keep the checkout in `~/.openpnp2/scripts/BugPicker`; see the [second-machine setup guide](BioKEA_BugPicker_Second_Computer_Setup.pdf) and [GitHub guide](BioKEA_BugPicker_GitHub_Push_Guide.pdf). Review staged changes before uploading and keep credentials, local run data, and machine-specific configuration out of routine pushes. On a second machine, validate its calibration and hardware before live operation.

**Maintenance:** Update this guide in the same change as operator-facing behavior, menu, calibration or hardware changes. Update the [AI handoff](BUGPICKER_AI_HANDOFF.md) with the technical impact and verification status.
