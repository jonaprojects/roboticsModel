# EV3 G1 gripper robot

[Open the live G1 demo](https://jonaprojects.github.io/roboticsModel/).

G1 is a LEGO Mindstorms EV3 semester project with a straight lift and motorized rubber-faced jaws designed around an estimated 1 cm cube. The standalone rolling chassis is the version to build and bench test.

- [Interactive 24-step drive-base guide](design/drive_base/interactive.html) with clickable parts, hole numbers, and insertion arrows.
- [Printable drive-base guide](design/drive_base/index.html) and [offline guide ZIP](design/EV3-G1-Drive-Base-Guide.zip).
- [Parts list](design/drive_base/all-parts.html) separating the drive base from the remaining G1 modules.
- [Full gripper model](design/gripper_g1/Gripper-G1.html), [engineering review](design/gripper_g1/REVIEW.html), and [CAD package](design/EV3-Gripper-G1-Engineering-Draft.zip).

The whole-robot model is an engineering draft and still shows an earlier chassis layout. Use the drive-base guide for the current build. The lift-drive and sensor brackets need completion, and the worm contact and power-off holding need further verification.

For local work, follow [setup and regeneration](docs/LOCAL_SETUP.md) and the [engineering handoff](docs/ENGINEERING_HANDOFF.md). [AGENTS.md](AGENTS.md) maps the sources and checks for coding agents.

Run `python scripts/prepare_pages.py` to stage the G1 site and validate its relative links. Preview it with `python -m http.server 8000 --directory _site`. The `main` branch in `jonaprojects/roboticsModel` deploys through GitHub Actions.
