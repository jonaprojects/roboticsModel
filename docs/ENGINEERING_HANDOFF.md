# G1 engineering handoff

## What to build first

Start with the [released drive-base instructions](../design/drive_base/interactive.html). The rolling chassis has two independent EV3 large motors, 56 mm tires, a passive rear caster and a rear-mounted EV3 brick. It uses retained rear cross shafts, braces between rail and upright, and thin triangular spacers in the EV3 side stacks.

The guide assumes the modeled flat battery-lid configuration. Check your physical battery, motor port access and cable routes before securing the brick. Complete the guide's unloaded drive test before attaching a lift. The 30 recorded base CAD checks include alignment, floor contact and tire sweep clearance. The build has not been verified on the lab hardware.

## Project inputs and inventory

| Item | Current design basis |
|---|---|
| Kits | One 45544 EV3 Education Core Set and one 45560 EV3 Expansion Set |
| Electronics | One EV3 brick, two large motors, two medium motors including one extra, and eight compatible connection leads |
| Sensors | NXTCam5, EV3 gyro, touch and ultrasonic |
| Target | Estimated 10 × 10 × 10 mm cube. Measure actual dimensions and mass |
| Modeled materials | 83 base parts now and 200 later, for 283 LEGO parts overall |
| Known stock gap | Two 8L axles, design 3707, for later stages after allocating two to the caster |

Use the [current parts comparison](../design/drive_base/all-parts.html) and count the actual lab bins. The earlier full G1 model's 257-piece BOM describes its own draft chassis plus later modules. Its chassis differs from the one in the released guide. The shopping list still needs any parts added when completing the mount designs. The seventh and eighth leads must both be available when integrating all four motors and four sensors. The core survey lists seven total.

## What the full draft does

The [G1 viewer](../design/gripper_g1/Gripper-G1.html) has independent lift and jaw positions. Its axle-guided carriage has a proposed 20 mm operating stroke and 24 mm hard stroke. The lift candidate is a single-start 4716 worm driving a 24T wheel and 8T pinion on rack 64781. Its nominal reduction is 24:1. The jaws use a synchronized pair of 24T gears and 45590 rubber joiners for contact. The modeled target dimensions drive the closed jaw position.

The [engineering review](../design/gripper_g1/REVIEW.html) records 52 targeted passes, three rendered browser cases and three worm/24T contact flags in the sampled audit. The motion is a kinematic preview. It does not establish loaded rigidity, friction, reliable grip, no-power holding or a usable payload.

## Next mechanical work

1. **Check the base at the bench.** Fit the battery, verify all three supports contact the floor and exercise both wheels. Record the actual rail, motor and battery fit.
2. **Integrate the corrected chassis.** Replace the earlier rolling chassis in the full draft with the released model, and fit the mast bridge to its actual rails and available holes. Run the combined collision and connector checks again. Review the 8L axle allocation as part of this integration.
3. **Resolve the transmission.** Confirm the team has the single-start worm variant. Complete the output-bearing anchors, worm supports, and fixed lift-motor attachment. Confirm shaft retention and inspect the sampled worm tooth overlap. Test the unloaded assembly for binding and measure power-off holding with support under the carriage.
4. **Finish the carriage and jaws.** Check slider motion and stop clearance through the full stroke. Confirm the lower touch switch trips before the mechanical stop under hand movement. Test the jaws on a measured cube before programming a grip routine.
5. **Finish sensor mounting.** Check NXTCam5 housing dimensions, mounting-hole spacing, lens location and connector clearance with the cable attached. Complete the EV3 gyro, touch and ultrasonic brackets and verify lead routing. Test what the ultrasonic sensor actually sees at its height.
6. **Verify loaded behavior.** Check tipping margin, grip/release, alignment and repeated low-speed cycles in the lab. Record measured results before assigning a payload or releasing full-robot construction instructions.

Use A for the lift, B/C for left/right drive, and D for the gripper. Use S1 for the camera, S2 for the gyro, S3 for the touch sensor and S4 for the ultrasonic sensor. RobotC mission code, driver compilation, and a full navigation or physics simulator remain outside the current CAD deliverables.

## Historical assets

The B0.1 fork prototype and I0.3 preservation archive document earlier mechanisms. The GitHub Pages deployment in `jonaprojects/roboticsModel` publishes the G1 model and its drive-base guides. The root `cartesian-ppp.html` is a separate Cartesian robot simulation and does not feed the EV3 CAD or parts list.
