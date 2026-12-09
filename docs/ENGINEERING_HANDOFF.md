# G1 engineering handoff

## What to build first

Start with the [released drive-base instructions](../design/drive_base/interactive.html). The rolling chassis has two independent EV3 large motors, 56 mm tires, a passive rear caster and a rear-mounted EV3 brick. It uses retained rear cross shafts, braces between rail and upright, and thin triangular spacers in the EV3 side stacks.

The guide assumes the modeled flat battery-lid configuration. Check your physical battery, motor port access and cable routes before securing the brick. Complete the guide's unloaded drive test before attaching a lift. The 30 recorded base CAD checks include alignment, floor contact and tire sweep clearance. The build has not been verified on the lab hardware.

## Integrated G1 build

Start with the [eight continuation guides](../design/continuation/index.html), [integrated viewer](../design/continuation/model.html) and [illustrated parts catalog](../design/continuation/parts.html). The 83 pieces in the shared base and 246 more LEGO pieces are counted once. The 329-piece build fits one 45544 core kit, one 45560 expansion kit and the agreed additional medium motor. Colors are pooled by design. Bring the Mindsensors NXTCam-v5, eight EV3 leads (the core reference lists seven), battery setup and measured test cube separately.

A fixed medium motor turns a 16 mm crank through approximately 77.6° on the forward branch. A 64 mm link drives a centered cross axle between the moving beams. The upper drive axle stays above the 12L guides. The stationary blocks grip the guides. The moving blocks run on round bores. Do not reuse the old rack, worm, crossed shaft or its bearings. There is no self-locking reduction. A powered-off motor may let the carriage fall.

The camera mount locks a 3–4–5 triangle to a keyed shaft. A 7-hole plate accepts the modeled lower ears on holes 2 and 6. The [Mindsensors guide](https://mindsensors.com/pdfs/NXTCam5-User-Guide.pdf) informs the appearance and sensor connection. The 32 × 8 mm pattern, 5.1 mm bores and 12 mm body depth are estimates. Check the hardware, including clearance for the modular plug, before fitting. Confirm that the object box can be acquired at approach distance.

Use A for lift, B/C for left/right drive and D for jaws. Use S1 for camera, S2 for gyro, S3 for lower limit and S4 for ultrasonic. The [assembly and startup sequence](../design/continuation/combine.html) covers cabling, safe limits and staged tests. No powered holding, grip, payload, stability, battery fit or actual sensing performance has been demonstrated on hardware.

The continuation model uses yellow half bushes throughout. The parts catalog shows the modeled color quantities, and step thumbnails show the colors used in that step.

## Engineering evidence

[Targeted checks](../design/continuation/checks.json) cover stock, selected joins, 41 crank positions, five sampled lift heights and floor clearance. They do not establish insertion access or strength. The viewer uses a 7 × 9 state grid. Camera shape is project-authored. LEGO meshes retain their original headers in the MPD. Lead routes are described in the instructions. The wiring, batteries and test cube are outside the part count.

The [old G1 viewer](../design/gripper_g1/Gripper-G1.html), [review](../design/gripper_g1/REVIEW.html) and [historical 83 + 200 comparison](../design/drive_base/all-parts.html) document the previous mechanism. Its two-piece 8L shortage is resolved here by keeping both caster shafts and using 9L shafts at the mast. One 8L remains unused. The earlier worm interference findings do not apply to the replacement crank.

## Historical assets

The B0.1 fork prototype and I0.3 preservation archive document earlier mechanisms. The GitHub Pages deployment in `jonaprojects/roboticsModel` publishes the integrated G1 model and its guides. The root `cartesian-ppp.html` is a separate Cartesian robot simulation and does not feed the EV3 CAD or parts list.
