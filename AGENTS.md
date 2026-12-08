# EV3 G1 project instructions

Read [local setup and regeneration](docs/LOCAL_SETUP.md) before changing generated files. Read [the engineering handoff](docs/ENGINEERING_HANDOFF.md) before changing the mechanism, inventory, or build instructions.

## Project and current state

- This is a LEGO Mindstorms EV3 semester project. The current G1 concept uses two driven wheels and a rear ball caster, a straight carriage lift, and a pair of motorized rubber-faced jaws for an approximately 1 cm cube. Cube mass is unknown.
- The rolling drive base has its own released CAD and 24-step construction guide. Use this revision for the lab build. It has 83 modeled LEGO pieces and 30 passing targeted CAD checks. Battery fit and the actual drive test still need a physical check.
- The whole-robot G1 model is an engineering draft. It depicts the previous chassis. Its lift-drive brackets and sensor mounts still need work, and the sampled worm/gear sections flagged overlap. Confirm the NXTCam5 mounting dimensions directly on the hardware.
- The public repository landing page and GitHub Pages in `jonaprojects/roboticsModel` feature G1. Keep earlier revisions as engineering references and leave them out of the Pages artifact.
- The assignment for G1 is two large and two medium motors. Outputs A/B/C/D are lift/left drive/right drive/gripper. Inputs S1/S2/S3/S4 are NXTCam5/gyro/touch/ultrasonic. No color sensor or line following is specified for G1.

## Source map

| Change | Edit here | Generated outputs |
|---|---|---|
| Current rolling chassis | `design/cad/drive_base.py` | `design/drive_base/assembly.json`, LDraw files, base BOM and checks |
| Step order, part IDs, hole numbers and arrows | `design/cad/drive_base_steps.py` | `steps.json`, illustrated guide and drawings |
| Illustrated guide and base CAD exports | `design/cad/make_drive_base_guide.py` | `design/drive_base/index.html` and `drawings/` |
| Interactive guide and part inspector | `design/cad/interactive-drive-base.html`, `make_interactive_drive_base.py` | `design/drive_base/interactive.html` |
| Combined now/later parts page | `scripts/make_g1_parts_page.py` | `design/drive_base/all-parts.html` and `all-parts.csv` |
| Full G1 placement and motion | `design/cad/gripper_g1.py`, `gripper-template.html` | `design/gripper_g1/` assembly, viewer and LDraw |
| Full G1 checks and packaging | `verify_gripper_g1.py`, `audit_gripper_g1.py`, `export_gripper_g1.py`, `review_gripper_g1.py`, `package_gripper_g1.py` in `design/cad/` | Engineering review, JSON evidence, GLB and ZIP |

## Model and content rules

- Preserve persistent instance IDs. Every base part must appear exactly once in the build steps. Distinguish a design ID, which may recur across the model, from an instance ID. Keep geometry, captions, part counts and exports in agreement.
- Base instructions and numbered marks use the unpitched construction coordinates. X is forward, Y left, and Z up, in millimeters. The standalone CAD applies the tire/caster stance transform. Keep the coordinate conversions consistent across drawings and the interactive viewer.
- For beginner instructions, name the receiving part, which end to count from, hole number, insertion direction and final pin or axle seating. Keep the parts list per step, color highlighting, numbered callouts and cumulative assembly view.
- In the interactive guide keep the controls accessible by keyboard. A part card isolates its actual LDraw mesh in modeled colors. Returning to the step should restore the assembly and callouts. Thumbnails are orthographic and share a relative scale. Screen size depends on the display and zoom. Millimeter dimensions come from the bounding mesh.
- Use the current base BOM plus the remaining full-draft modules to produce the project-wide BOM. In G1's old `01 Chassis` group, the `MAST-*` and `UPPER-BRIDGE-*` pieces belong to later work. The combined tally is 83 now and 200 later, for 283 modeled LEGO pieces. It excludes the camera, leads, battery setup and test cube. The count of unresolved bracket parts can change.
- The reference kit tally has a known two-piece shortfall of 8L axles (3707). The base uses two and the remaining modules call for three, against a combined reference allowance of three. Update this explicitly if future redesigns remove the shortfall.
- Reuse official LDraw geometry in `design/cad/library/subset/`. Preserve source headers and attribution. Treat the orange camera box and test cube as envelopes or fixtures. Keep hardware assumptions visible.
- Update templates or generators before regenerating HTML or CAD artifacts. The read-only side of a viewer can run offline with WebGL. Avoid adding a CDN or runtime build dependency for a guide feature.

## Verify before finishing

- Follow the regeneration order in the setup guide. After base geometry edits, rerun the base CAD checks and inspect all affected assembly drawings. Reconcile IDs and quantities between the base assembly, steps, and BOM.
- Test viewer changes in a WebGL browser. Check first and last steps, left and right assemblies, step navigation, orbit/zoom, numbered callouts, and selecting and returning from a small part and a larger part. Check the updated HTML is inside the offline ZIP.
- For G1 mechanism changes, compare review output with the current geometry and inspect any collision flags. Keep sampled overlaps, assembly access, fit, strength, powered holding and bench tests distinct. CAD checks do not establish physical payload capability.
- Keep ZIP contents, embedded CAD references and browser/geometry evidence in sync. Git attributes preserve bytes for files used in the current SHA-256 checks. Do not normalize them without refreshing the related evidence.
- Keep local browser profiles, raw DOM dumps and caches out of Git and release ZIPs. Use relative paths in docs and generated site links. Inspect the full diff before staging. The independent `cartesian-ppp.html` demo has its own entry point.
