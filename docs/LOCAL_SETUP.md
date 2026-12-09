# Local setup and regeneration

## Open a guide

Work from a complete checkout or an extracted copy of the drive-base ZIP. Open [the interactive guide](../design/drive_base/interactive.html) in a WebGL browser such as Chrome or Edge. It embeds the geometry and the part pictures. Python is needed only for regeneration.

1. Pick a step with **Next step**, **Previous**, or the selector. The first view zooms in on the parts and connections relevant to that step.
2. Drag the view to turn the model. Scroll or use the zoom buttons to zoom. Shift-drag to pan. With the canvas focused, the arrow keys rotate it and plus or minus zooms.
3. Click a part card to inspect the part by itself, with its design ID and dimensions. Click **Back to assembly step** to restore the view.
4. Turn on **Show the assembly so far** for cumulative context. Toggle **Show hole numbers and arrows** if labels hide a detail.
5. Use **View finished base** for the final assembly and drive-test instructions.

The [illustrated guide](../design/drive_base/index.html) works without WebGL. The [project parts list](../design/drive_base/all-parts.html) separates current and later work. The [drive-base ZIP](../design/EV3-G1-Drive-Base-Guide.zip) includes both guides, the lists and the model. Extract the entire archive before opening the HTML if you want the cross-links to work.

For an HTTP preview, run this from the repository root and open `http://localhost:8000/design/drive_base/interactive.html`.

```text
python -m http.server 8000
```

## Python setup

Python 3.12 was used for the existing build. Use a virtual environment. On Windows and Linux/macOS, respectively:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
```

Use the environment's Python executable for the commands below. All checked-in part meshes are available locally. The fetch script is only needed to add new LDraw geometry.

## Rebuild the rolling drive base

Run from the repository root, in this order:

```text
python design/cad/make_drive_base_guide.py
python scripts/make_g1_parts_page.py
python design/cad/make_interactive_drive_base.py
python design/cad/make_drive_base_guide.py --reuse-drawings
```

The first command checks geometry, renders the drawings and exports the base assembly. The parts-page and interactive scripts consume the exported model. The final pass refreshes the guide links and offline ZIP after the other outputs exist. Use `--reuse-drawings` only when the existing images still match the geometry and diagram annotations.

For a change confined to the interactive viewer, run the last two commands. For inventory changes, regenerate the parts page too. During verification, compare `parts.csv`, `steps.json` and `assembly.json` and check the interactive HTML from the extracted archive as well as from the checkout.

## Rebuild the integrated G1 and guides

For the current [integrated build guides](../design/continuation/index.html), run `python design/cad/make_continuation_guide.py` from the repository root. It reads the released base, earlier draft and combined kit ledger. It creates nominal camera geometry with `nxtcam_v5.py`, applies the current placements in `continuation_model.py` and `integrated_g1.py`, allocates the steps in `continuation_steps.py`, runs `verify_continuation.py` and verifies the offline ZIP against the generated files. The diagrams defined in `make_continuation_3d.py` supply parts, angles and callouts to both the interactive 3D views and the printable drawings. Edit `continuation-step-viewer.js` for the step viewer controls. The publisher in `publish_integrated_g1.py` writes the animated viewer, GLB, installed assembly and MPD to `design/continuation/`. The companion placements and callouts are in unpitched construction coordinates. Open `index.html` after extracting the entire continuation ZIP.

After generation, run `python design/cad/check_integrated_browser.py` with Chrome and the Python package `websocket-client` installed. Set `CHROME` to the executable if it is outside the default Windows location. The test opens a temporary profile and an extracted copy of the ZIP. It checks every page at 390 and 1280 pixels, saves preview screenshots in the system temporary directory and adds `browser-checks.json` with the tested file hashes to the guide and ZIP. Regeneration clears this evidence until the next browser test.

## Rebuild the historical full G1 draft

Only use this workflow when changing the full model or its engineering review. The current base has a separate generator.

```text
python design/cad/gripper_g1.py
python design/cad/verify_gripper_g1.py
python design/cad/audit_gripper_g1.py
python design/cad/export_gripper_g1.py
```

For browser evidence, run `design/gripper_g1/verify_viewer.ps1` in PowerShell. The existing script defaults to the Windows Chrome installation at `C:\Program Files\Google\Chrome\Application\chrome.exe`. It samples lift and jaw states and writes browser results and screenshots. On another system, use Chrome with the guide's `lift` and `jaw` query parameters or adapt the script. The review generator checks the viewer hash against the browser evidence. Refresh that evidence after regenerating the HTML.

```text
python design/cad/review_gripper_g1.py
python design/cad/package_gripper_g1.py
```

If the full draft's assembly or stock changes, regenerate the combined parts page and run the final rolling-base packaging pass. The G1 ZIP includes source files. Open the drive-base guide ZIP for the released base.

## Git and site

Use the repository copy as the handoff when your peer needs to edit generators or CAD. It includes geometry, browser guides, reference documents and earlier generations. For the G1 Pages preview run `python scripts/prepare_pages.py` and then `python -m http.server 8000 --directory _site`. Pushing to `main` triggers the existing Pages workflow. A local commit stays in this checkout until you explicitly share or push it.
