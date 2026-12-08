# EV3 G1 gripper redesign — engineering draft

Open Gripper-G1.html in a browser for the self-contained 3D model. Drag to orbit, scroll to zoom, and Shift-drag to pan. Lift (A) and jaws (D) have independent sliders. Use the module selector to inspect individual subsystems. The interface starts in Hebrew, with English control labels available.

Read REVIEW.html before construction. G1 is a mechanical design draft, not a completed build-ready robot. Stationary lift-drive bearing/motor brackets and actual sensor/camera mounts remain open. The section checks found no external structural clash flags in the sampled poses, but the intended worm contact is still under review. Power-off holding, sliding friction, cube gripping and loaded stability require physical tests.

The model uses 257 physical LEGO pieces plus a camera allowance envelope and a 10 mm cube. Cube mass is unknown. parts.csv counts placed parts; inventory-check.csv compares them with the stated reference-kit allowances. The extra medium motor is included. Unmodeled bracket completion parts are not counted, so this is not a final shopping list.

gripper-g1.mpd contains embedded LDraw source geometry. gripper-g1.glb is a binary glTF rest-pose export in meters with Y up. assembly.json, configuration.json and connections.json provide machine-readable design data. The viewer animates straight guide translation and synchronized jaws; it does not simulate contact forces or gravity.

Verification: verification.json, structural-sections.json, browser-checks.json and export-checks.json describe the actual scope. The larger reference brief's RobotC, mission simulator and pin-by-pin printed manual are not part of this mechanical-model handoff. Original B0.1 assets are preserved separately in the project workspace.

Source geometry authors and licenses are in ATTRIBUTION.html and the MPD headers. This is an unofficial custom assembly.

Regeneration from the extracted package root requires Python with numpy and matplotlib:
1. python design/cad/gripper_g1.py
2. python design/cad/verify_gripper_g1.py
3. python design/cad/audit_gripper_g1.py
4. python design/cad/export_gripper_g1.py
5. Run design/gripper_g1/verify_viewer.ps1 using PowerShell/Chrome on Windows.
6. python design/cad/review_gripper_g1.py
