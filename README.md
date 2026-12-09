# EV3 G1 gripper robot

[Open the live G1 demo](https://jonaprojects.github.io/roboticsModel/).

Build the EV3 G1 gripper robot around the released rolling base. The [integrated model](design/continuation/model.html) shows the crank-driven carriage, motorized jaws, Mindsensors NXTCam-v5 and three EV3 sensors. Move the lift and jaws independently or isolate a module.

- [Drive base](design/drive_base/interactive.html) · [Printable guide](design/drive_base/index.html) · [Base ZIP](design/EV3-G1-Drive-Base-Guide.zip)
- [Continue from the finished base](design/continuation/index.html) · [Camera mount](design/continuation/camera.html) · [Final assembly and wiring](design/continuation/combine.html)
- [Offline instructions and model](design/EV3-G1-Continuation-Guide.zip) · [Inventory](design/continuation/parts.html) · [LDraw](design/continuation/gripper-g1.mpd) · [GLB](design/continuation/gripper-g1.glb) · [Checks](design/continuation/checks.json)

The 83-piece base plus 246 additional pieces fit the reference kits and approved extra motor. Bring the camera, battery, eight EV3 leads and test cube separately. Confirm the modeled camera fit before inserting axles. This crank can back-drive. Support the carriage whenever power is off. No physical load rating has been established.

The [former rack-drive draft](design/gripper_g1/REVIEW.html) and [earlier combined inventory](design/drive_base/all-parts.html) remain available for engineering comparisons. Use the integrated inventory for the current build.

For local work, follow [setup and regeneration](docs/LOCAL_SETUP.md) and the [engineering handoff](docs/ENGINEERING_HANDOFF.md). [AGENTS.md](AGENTS.md) maps the sources and checks for coding agents.

Run `python scripts/prepare_pages.py` to stage the G1 site and validate its relative links. Preview it with `python -m http.server 8000 --directory _site`. The `main` branch in `jonaprojects/roboticsModel` deploys through GitHub Actions.
