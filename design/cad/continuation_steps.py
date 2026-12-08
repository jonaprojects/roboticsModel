"""Bench sequence. IDs in pick are allocated once; context is already on the bench."""
from fnmatch import fnmatchcase

GUIDES = [
 ('mast','Mast and bridge','Build two mirrored sides on the table. Leave them off the robot until the last guide.'),
 ('carriage','Carriage, guides and lift link','Join the two moving beams with one cross axle. Fit the guide rods after the cross axle is in place.'),
 ('frame','Gripper frame','Build the frame that carries the two jaws. The short angled beams point back toward the carriage.'),
 ('jaws','Rubber-faced jaws and motor D','Start with the motor unplugged. Build and test the fingers before engaging the motor.'),
 ('lift','Crank lift and motor A','Fit the second medium motor to the left mast. It drives the carriage through a 16 mm crank and a 64 mm connecting rod.'),
 ('camera','Mindsensors NXTCam-v5','Build the rigid overhead mount and fit the camera to its front plate. Reserve the two exposed blue pins on the right for the ultrasonic bracket.'),
 ('sensors','EV3 sensor mounts','Mount the ultrasonic sensor, gyro and lower switch. Test each one before moving the lift.'),
 ('combine','Fit the modules to your base','Start here only after the loose modules are checked. Switch the EV3 off, unplug A and D and support the mast throughout the trial.'),
]


def sequence(p):
    steps = {slug:[] for slug,_,_ in GUIDES}
    def expand(patterns):
        ids = []
        for pattern in patterns.split():
            found = [n for n in p if fnmatchcase(n,pattern)]
            assert found, pattern
            ids.extend(found)
        return ids
    def step(title, pick, actions, check, context='', marks=(), view=(20,-62), status='Bench build'):
        steps[g].append(dict(title=title, ids=expand(pick), context=expand(context), actions=actions.split('|'),
                             check=check, marks=marks, view=view, status=status))

    g='mast'
    step('Lay out the two side bridges','MAST-SIDE-BRIDGE-* MAST-BRIDGE-TIE-?-* MAST-BRIDGE-TIE-PIN-*',
         'For each side lay two 11-hole beams parallel, one above the other. Leave one empty hole height between their centerlines.|Stand a 3-hole tie on the outside at hole 6, counting both beams from the rear. Push a black 2L pin through each end of the tie into its matching rail. Seat both pins flush.|Repeat at hole 9. Flip the layout for the other side so its ties also face out.',
         'Both bridges have open holes 3, 5 and 11. These holes must stay free for the extension and mast.',
         marks=[(64,-68,92,'6'),(88,-68,92,'9')],view=(12,-79))
    step('Add the two 15-hole extensions','UPPER-BRIDGE-L UPPER-BRIDGE-R MAST-BRIDGE-REAR-PIN-*',
         'Place a 15-hole beam against the inside of each lower 11-hole rail. The long extension points back toward the caster.|Count both from their rear ends. Match extension holes 13 and 15 to lower rail holes 3 and 5. Push two black pins through the rail into the extension until flush.',
         'The first three extension holes at the rear are still accessible. Both extensions point the same way.',
         'MAST-SIDE-BRIDGE-*',[(40,-68,76,'3'),(56,-68,76,'5')])
    step('Fit the mast uprights','MAST-L MAST-R MAST-BRIDGE-AXLE-* MAST-BRIDGE-TUBE-* MAST-BRIDGE-HALF-* MAST-BRIDGE-BUSH-*',
         'Count each upright from the bottom. Align holes 5 and 7 with the front end holes (11) of the lower and upper rails.|Work one shaft at a time. Start a 9L axle from outside through rail hole 11. Between rail and upright thread a half bush and the round 2L tube, in that order. Pass through the upright.|Fit a full bush inside the upright and one outside the rail. Set the inner axle tip flush with the inner bush. About 20 mm of axle remains outside the outer bush. Repeat for all four shafts.',
         'Compare both inner tips with a fingertip. Neither should project toward the moving carriage. Gently tug both rails and keep the mast supported.',
         'MAST-SIDE-BRIDGE-*',[(104,-40,76,'5'),(104,-40,92,'7')],(16,-42))

    g='carriage'
    step('Pin the fixed guide blocks','GUIDE-ANCHOR-* ANCHOR-PACKER-*',
         'On the inside of each mast upright place two vertical 3-hole packing beams. Count from the mast bottom. Pin the top of the lower packer to mast hole 4. Pin the bottom of the upper packer to mast hole 9. Use black 2L pins. The free ends now line up with mast holes 2 and 11.|From the inside fit the long end of a blue 3L pin through each free packer end and its mast hole. Press the round hole of a 6536 block onto the short end. Point its cross hole upward, one pitch behind the mast.',
         'Look down through both cross holes. You should see a straight path for one axle.','MAST-L MAST-R',[(104,-40,52,'2'),(104,-40,124,'11')])
    step('Fit the moving blocks','CARRIAGE-L CARRIAGE-R SLIDER-* SLIDE-LOCK-*',
         'Stand the two 9-hole beams upright. The wheel end is forward. Count holes 4 and 6 from the bottom.|At each hole put a 6536 block outside the beam. Turn its round hole upward and one pitch behind the beam. Its cross hole faces sideways.|Push a 3L axle from outside through the block’s cross hole and the beam. Fit a full bush inside, flush with the tip. Repeat on the other side.',
         'The fixed blocks have vertical cross holes. The moving blocks have vertical round holes, so the rods can slide freely.',marks=[(104,-16,68,'4'),(104,-16,84,'6')])
    step('Capture the connecting rod','LIFT-CROSS LIFT-CROSS-BUSH-* LIFT-LINK',
         'Do this before fitting the guide rods. Stand the two 9-hole beams parallel with their sliders on the outside. Take a third 9-hole beam for the center connecting rod.|Feed a 7L axle through hole 5 of the right beam. Working toward the left, add a full bush, the bottom hole of the connecting rod, another full bush and hole 5 of the left beam.|Add a full bush at each outer end. Center the shaft so the tips are flush. Leave just enough play for the central rod to pivot.',
         'Swing the rod upward between the two beams. Both ends of the cross axle must be retained and the rod must turn freely.',
         'CARRIAGE-?',[(104,-16,76,'5'),(104,16,76,'5')],(18,-35))
    step('Thread both guides','GUIDE-L GUIDE-R GUIDE-RETAINER-* LOWER-STOP-*',
         'Support the mast sides on the table. Place each pair of moving blocks between its fixed anchors. Keep the connecting rod pointing up.|From below pass a 12L axle through the lower fixed block, a full bush, both moving round holes and the upper fixed block. Put a half bush immediately below the bottom anchor. Leave about 4 mm showing below it. Repeat on the opposite side.',
         'Support both sides, slide the empty carriage 20 mm and lower it again. Stop if either slider binds. Leave the upper clearance unused.',
         'MAST-? GUIDE-ANCHOR-?-48 GUIDE-ANCHOR-?-112 CARRIAGE-? SLIDER-?-64 SLIDER-?-80 LIFT-CROSS',[(96,-24,60,'stop')])

    g='frame'
    step('Join each lower rail to a bent beam','GRIP-BRIDGE-L-? GRIP-BRIDGE-BEAM-?-48 GRIP-L-* GRIP-TIE-?-128',
         'On each side lay a 9-hole rail beside the long leg of a 3 × 5 bent beam. Its corner is at the rear and the short leg points up.|Counting along the bent beam from its corner, line up holes 3 and 5 with rail holes 1 and 3 from the rear. At each joint feed a 6L axle from inside through the bent beam, the spacer stack, then the rail. Fill the gap at rail hole 1 with two full bushes. At rail hole 3 use one round 2L tube instead.|At rail hole 1 add a full bush outside the rail. At rail hole 3 use the bottom hole of a 3-hole upright tie instead. At hole 3 cap both ends with half bushes. At hole 1 cap the outside only and set the inner tip flush with the bent beam. This leaves the middle clear. Repeat mirrored.',
         'The tubes and paired bushes give equal spacing. Check that the fully retained forward shafts hold the bent beams and that no rear axle tip sticks into the center gap.',marks=[(120,-32,44,'1'),(136,-32,44,'3')])
    step('Fasten the upper rails and switch lever','GRIP-BRIDGE-BEAM-?-56 GRIP-TIE-?-160 GRIP-TIE-PIN-* SWITCH-CAM SWITCH-CAM-PIN-* CAM-PACKER',
         'Place a second 9-hole rail directly above each lower rail. Its rear end lines up with the lower rail. At rail hole 7 join both rails to a vertical 3-hole tie using two black pins in its bottom and middle holes.|At rail hole 3 pin the left upper rail to the existing tie. On the right insert a blue pin’s long end from outside through the tie and upper rail hole 3. Leave its short end facing out for lever hole 4, counting from the rear.|Put the second blue pin’s long end through the spacer’s round hole and upper rail hole 1. Point its spare cross hole rearward. Press lever holes 2 and 4 onto the two short ends.',
         'All tie pins sit flush. The right-hand lever is rigid and travels with the frame. Its two fastening points are two holes apart.',
         'GRIP-BRIDGE-BEAM-?-48 GRIP-TIE-?-128',[(120,-48,52,'2'),(136,-48,52,'4')])
    step('Connect the left and right frames','GRIP-CROSSBLOCK-? GRIP-CROSSBLOCK-PIN-* GRIP-CROSSBLOCK-AXLE-* GRIP-CROSSBLOCK-HALF-* JAW-BEARING-* GRIP-MOTOR-CARRIER',
         'At hole 5 from the rear of each upper rail, pin a 6536 block on the inside with a black pin. Point its cross hole up and one pitch forward.|Center a 5-hole beam under a 7-hole beam, both running left to right with holes vertical. Counting the top beam from the robot’s right, pin its holes 2 and 4 to lower holes 1 and 3. Push both 2L pins flush.|Place this pair under the cross blocks, 7-hole beam against them. Place another 7-hole beam above the blocks. At each end thread a 4L axle vertically through the two 7-hole end holes and the cross block. Fit a half bush at top and bottom.',
         'The lower 5-hole beam ends short of the side axles. Right-to-left holes 2 and 5 of this lower beam remain free for the jaws.',
         'GRIP-BRIDGE-BEAM-?-56',[(160,-24,60,'1'),(160,24,60,'7')],(32,-43))

    g='jaws'
    step('Build the two fingers','JAW-L JAW-R JAW-KEY-? JAW-KEY-PIN-* RUBBER-*',
         'Lay a 5-hole beam flat. Count from the pivot end. Place a 2-hole liftarm above it with its cross hole over hole 1 and its round hole over hole 2. Pin hole 2 with a black 2L pin, flush on both faces.|Under the beam place a flexible rubber joiner at holes 3 and 4. Push a 2L notched axle up through each rubber bore and its beam hole until the ends are flush. Leave hole 5 empty. Make two matching fingers.',
         'Rubber sits below both tips. Hold the key and tug each pad gently to check that it stays on.',marks=[(160,16,10,'1'),(176,14,10,'3')],view=(34,-48))
    step('Mesh the two jaw gears','JAW-AXLE-* JAW-GEAR-* JAW-LOWER-RETAINER-* JAW-PASSIVE-UPPER-BUSH',
         'Count across the lower 5-hole bearing beam from the robot’s right. Use hole 2 for the right 9L axle and hole 5 for the left 10L axle. On the 7-hole beams above these are holes 3 and 6.|Start each shaft from below through a finger’s pivot hole and keyed liftarm, then a 24-tooth gear and the aligned bearing holes. The rubber faces down and both fingers point forward. Retain each finger with a half bush underneath. Fit a full bush above the top beam on the right shaft.|Bring the gears into mesh so the fingers approach the center together. If one finger leads, disengage one gear and turn that finger, axle and gear together by one tooth before meshing again.',
         'With motor D off the frame, turn the left shaft gently. Both fingers must move oppositely without a tight spot. Try the measured cube on the table and check release without squeezing the gears together.',
         'JAW-BEARING-40 JAW-BEARING-48 GRIP-MOTOR-CARRIER JAW-L JAW-R JAW-KEY-? RUBBER-L RUBBER-R',[(160,-8,36,'2'),(160,16,36,'5')],(15,-55))
    step('Fit the gripper motor','GRIP-MOTOR GRIP-MOTOR-PLATE GRIP-MOTOR-LONG-PIN GRIP-MOTOR-SECOND-PIN GRIP-MOTOR-PLATE-PIN',
         'Lay the bent motor plate over the left pivot. Its corner goes over the 10L axle, its long leg points forward and its short leg toward the robot’s right. Pin the end of the short leg to the center of the top 7-hole beam with a black pin.|At the middle of the short leg insert the long end of the blue 3L pin downward through plate and carrier. Seat a black 2L pin halfway into the first hole forward of the corner. Lower the unplugged motor’s cross socket onto the left shaft and press its two flange holes onto the exposed pins.',
         'The right shaft’s full bush stays uncovered. The motor must sit flat without pushing the jaws down. Leave D unplugged until the fingers pass the hand test.','GRIP-MOTOR-CARRIER JAW-AXLE-* JAW-PASSIVE-UPPER-BUSH',[(160,8,68,'3L'),(168,16,68,'2L')],(32,-45))

    step('Test the gripper on the table','',
         'Support the finished gripper by its frame with the jaws clear of the table. With the brick off, plug only this medium motor into D for this test. Leave A disconnected.|Keep fingers clear and jog D briefly at the lowest setting that turns the jaws. Start with no cube. Check that one direction opens both fingers and the other closes them. Release the control before either end stop.|Try a measured cube resting on the table. Stop as soon as both pads touch, then open and check that it releases. Switch off and unplug D before docking.',
         'Stop immediately if a gear skips, one finger jams or the shaft shifts. This checks grip and release only. It does not establish lifting capacity.',status='Bench test')
    g='lift'
    step('Mount motor A on the left','LIFT-BRACKET LIFT-BRACKET-PIN-* LIFT-MOTOR LIFT-MOTOR-PIN-*',
         'Count from the bottom of the left 15-hole mast. Place the bent beam inside the mast with its corner at hole 14 and the end of the short leg at hole 12. Its long leg points back toward the caster. Join both holes with black 2L pins.|Count backward from the corner along the long leg. Put pins halfway into holes 2 and 4 on the outside. Point the motor socket inward through hole 3 and the cable end outward. Align the motor’s two side flange holes with the pins and press it flush.',
         'The motor is fixed at two flange holes and the center is free for the output shaft. Keep A unplugged.',
         'MAST-L',[(104,40,132,'12'),(104,40,148,'14'),(88,32,148,'3')],(19,65))
    step('Make the keyed crank','LIFT-CRANK LIFT-KEY LIFT-KEY-PIN',
         'Lay a 3-hole beam flat. Call the motor end hole 1. On the motor side lay a short 60483 liftarm with its cross hole over hole 1 and round hole over hole 2. Join hole 2 with a black pin.|Check that the two holes at the motor end coincide. Leave the shaft out until you attach the rod.',
         'The short key and the long arm share their middle pin. Hole 3 remains open for the smooth pin.',marks=[(88,8,148,'1'),(102,8,140,'3')],view=(26,-62))
    step('Connect the crank to the lift link','LIFT-PIVOT LIFT-OUTPUT LIFT-SPACER LIFT-BUSH',
         'Support the carriage at the bottom of its travel. From the left, put a smooth gray 2L pivot pin halfway into the top hole of the central 9-hole connecting rod.|Press the free end into hole 3 of the crank. Its short keyed liftarm faces the left motor. The crank points forward and about 30° down from horizontal at the low position.|From the robot’s right feed the 6L shaft through a full bush, crank hole 1 and the key’s cross hole. Add the second full bush between key and motor bracket. Continue through bracket hole 3 into the motor. Turn the unpowered output gently to align the cross. Seat the shaft one stud into the motor and set the inner bush flush with its tip. Leave the bearing faces free to turn.',
         'The gray pin must pivot freely. With the carriage supported, follow the short rising arc only. The crank approaches 47° above horizontal at 20 mm of lift. Never command a full turn.',
         'LIFT-KEY LIFT-CRANK LIFT-BRACKET LIFT-LINK LIFT-CROSS CARRIAGE-?',[(102,4,140,'3'),(104,0,76,'1')],(14,-76))
    g='camera'
    step('Extend both masts','CAM-POST-L CAM-POST-R CAM-POST-PIN-* SONAR-PIN-104-*',
         'Place a vertical 9-hole post outside each mast. Count upward. Post holes 1 and 3 align with mast holes 13 and 15.|On the left join these two pairs with black 2L pins. On the right put the long ends of two blue 3L pins inward through post and mast. Leave the short ends pointing outside for the sonar bracket.',
         'Both posts extend six pitches above their masts. Keep the two blue tips exposed.',
         'MAST-?',[(104,-48,140,'1'),(104,-48,156,'3')])
    step('Build the overhead arms','CAM-ELBOW-* CAM-ARM-*',
         'On the inside of each new post pin a bent 3 × 5 beam at post holes 6 and 8, counted from below. The corner sits at hole 8 and the long leg points forward.|Attach an 11-hole arm inside each long leg. Match arm holes 1 and 3 from the rear to long-leg holes 3 and 5 from the corner. Seat each pair of black pins halfway into one piece before pressing on the other.',
         'The two arms are level and point toward the jaws. Their front end holes must line up across the robot.',
         'CAM-POST-?',[(104,-48,196,'8'),(120,-32,196,'1'),(136,-32,196,'3')])
    step('Set the camera angle','CAM-DROP CAM-DROP-PIN-* CAM-ANGLE-KEY CAM-BRACE CAM-LOW-PIN CAM-KEY-PIN',
         'On the outside of the left arm place a bent beam with its corner at arm hole 8 from the rear. The short leg runs back to hole 6. Pin both holes. Its long leg hangs down.|Count a 7-hole diagonal brace from the high end. Join hole 6 to the bottom of the hanging leg with a black pin. Swing the top toward the front of the robot.|Place a 60483 liftarm inside the brace. Its cross hole lines up with brace hole 1 and arm hole 11. Pin its round hole to brace hole 2.',
         'Sight through the three aligned holes. The brace fixes the lens angle about 37° below horizontal. Hold the assembly in place for the shaft.',
         'CAM-ARM-L',[(176,48,164,'6'),(200,48,196,'1')],(12,73))
    step('Lock the cross shaft and plate','CAM-SHAFT CAM-HINGE-* CAM-CAP-* CAM-PLATE CAM-PLATE-PIN-*',
         'From the left slide a 12L axle through the diagonal brace, keyed liftarm and left arm. Add two 6536 blocks by their cross bores, then pass through the right arm. Fit a half bush outside each end, flush with the tips.|Place one block just inside each arm. Their round holes must sit above and toward the front of the shaft, opposite the direction of the diagonal brace. Match the same quarter-turn on both blocks.|Pin the ends of a horizontal 7-hole beam to these round holes with two black pins. The beam’s holes face forward and down. Press both pins fully home.',
         'The plate should hold its angle without relying on friction. Its front face points toward the floor ahead of the jaws.',
         'CAM-ARM-? CAM-BRACE CAM-ANGLE-KEY',[(200,-32,196,'11'),(200,32,196,'11')],(32,-18))
    step('Mount the Mindsensors NXTCam-v5','CAM-STUD-* CAM-CLIP-* CAMERA',
         'Keep the lens at the top and the gray socket at the bottom, facing forward. Hold the lower pair of mounting ears against the plate. Count from the robot’s right. The modeled spacing is 32 mm, matching holes 2 and 6. Compare both holes and the thickness with your camera before inserting either axle.|On each 5L axle seat a full bush flush at the rear. Pass the axle from behind through the beam and the matching camera ear. Slide a full bush onto the front until it just touches the ear. Do not squeeze the board or cover the lens, socket or card slot.|Use a standard EV3 sensor lead to S1 with power off. Route the lead over the plate and back along the arm, clear of the crank. Leave slack at the socket. Remove the PC USB cable before running on the brick.',
         'The illustrated housing and hole dimensions are estimates from the vendor photo. If the axles do not slip through freely, stop and measure the actual housing. In NXTCamView5 set the cube color under lab lighting. Check the reported object box moves left and right as you move the cube ahead of the robot.',
         'CAM-PLATE CAM-HINGE-? CAM-SHAFT',[(215,-16,195,'2'),(215,16,195,'6')],(10,-25))

    g='sensors'
    step('Fit the ultrasonic bracket','SONAR-BRACKET SONAR-PIN-120-* SONAR-PIN-136-* ULTRASONIC',
         'On the outside of the right mast count holes 13 and 15 from its bottom. Put the corner of the 3 × 5 bent beam at hole 15. Its short leg points down and its long leg forward. Press the short leg’s end and the corner onto the two exposed blue pin ends outside the camera post.|Face the ultrasonic eyes forward. Put its mounting tab outside the long leg. Pin the two round holes to long-leg holes 3 and 5 counted from the corner. Press both pins flush.',
         'Connect S4 with power off. Later compare a near and a far broad target on the brick. Check separately whether the mounted sensor sees the small cube at floor level.','MAST-R CAM-POST-R SONAR-PIN-104-*',[(104,-40,140,'13'),(104,-40,156,'15')])
    step('Mount the gyro below the brick','GYRO GYRO-PLATE GYRO-PIN-*',
         'Support the base so the caster is off the table. Check the underside of the EV3 at the caster end. Use the transverse row of round pin sockets, with the flat battery lid shown. If your battery covers these sockets, leave the gyro off.|Lay a 7-hole beam across this row. Count from the robot’s right. Put a black 2L pin halfway into holes 2 and 6. Press both protruding ends upward into the matching EV3 sockets. Put pins halfway into beam holes 3 and 5 from below.|Press the gyro’s two round tab holes onto those pins. The body extends toward the rear, below the brick. Plug into S2 with power off.',
         'Check ground clearance, battery removal and lead access. Set it still on the table for startup, then turn the chassis a quarter turn about vertical and check that the heading reading changes.',
         'EV3', [(-144,-16,40,'2'),(-144,16,40,'6')],(-23,-110),status='Trial fit')
    step('Fit the lower switch to the right mast','TOUCH TOUCH-* TRIP-PAD TRIP-PAD-PIN-*',
         'Stand a 7-hole post outside the right mast. Count both from the bottom. Pin post holes 4 and 6 to mast holes 1 and 3 with black 2L pins. The post hangs downward.|At the bottom two post holes put a 2-hole liftarm on the outside, cross hole below round hole. At post hole 2 insert the long section of a blue 3L pin from outside through liftarm and post. Press the upper round tab hole of the switch onto the short end. Its red button faces up and its body points forward.|At post hole 1 thread a 5L axle sideways through switch cross hole, spacer cross hole and post. Fit a full bush on each end. On the moving 5-hole switch lever, pin an extra 3-hole beam on the outside at lever holes 1 and 3 from the rear. Use black 2L pins and keep the pad parallel to the lever.',
         'With A unplugged, connect S3 and manually check released, pressed and released again. In the final assembly guide, support the joined carriage and lower it only until the sensor reads pressed. Stop if it bottoms out, stays pressed on raising or the lever hits the gray housing. The trip point must be measured on your actual switch.',
         'MAST-R SWITCH-CAM',[(104,-48,44,'4'),(104,-48,60,'6'),(120,-56,52,'pad')],(16,-70),status='Trial fit')
    g='combine'
    step('Dock one mast side at a time','BRIDGE-PACKER-* UPPER-BRIDGE-PIN-*',
         'With the brick off, support its upper rail and one mast side. Count the base’s upper rail from the caster. Remove only the black pin at hole 14 (front upright). Keep it for this step. If it will not release with gentle pressure, leave the base intact.|Put the 15-hole extension outside that upright. Match its holes 2 and 3, counted from its rear, to upper rail holes 14 and 15. Place a horizontal 3-hole packing beam in the gap at hole 15, extending forward.|Take the extension aside. Insert a blue 3L pin’s long section from outside through the upright into base rail hole 14. Do the same through the packer into rail hole 15. Seat the removed black pin halfway into the packer’s front hole. Press extension holes 2, 3 and 5 onto the exposed pins. Repeat on the other side.',
         'The brick and uprights must still be rigid. Spin both wheels, check battery and cable access and check both tires and caster contact the table. If it rocks or the pins will not seat, undo one side at a time and restore the original black pins at hole 14.',
         'UPPER-BRIDGE-? BRICK-RAIL-? TOWER-?--48 TOP-PIN-?--48', [(-48,-44,76,'14'),(-40,-44,76,'15')],(19,-70),status='Unloaded trial fit')
    step('Join the gripper frame to the carriage','GRIP-CARRIAGE-PIN-*',
         'On the table support the jaw frame at its front and keep motor D unplugged. Put the short leg of each bent frame beam inside its 9-hole carriage beam. The jaws face away from the caster.|On each side match the corner and the end of the short leg to carriage holes 1 and 3 from the bottom. Push two black 2L pins sideways through the matching round holes until flush.',
         'Both sides must sit flat without twisting the carriage. Support its weight and move only by hand. Stop at the first contact between a slider and a mast collar. Check the central crank pin and both outer bushes on the carriage axle.',
         'GRIP-BRIDGE-L-? CARRIAGE-? GRIP-BRIDGE-BEAM-?-48',[(104,-16,44,'1'),(104,-16,60,'3')])
    step('Check all four motors and four inputs','',
         'Support the carriage on a block before moving cables. With power off, connect all eight leads using the table below. Leave enough slack at D for 20 mm of travel. Turn each wheel by hand and check that no lead can reach a tire or the crank.|With the lift supported, verify that S3 changes from released to pressed just before the lower stop. Raise slightly and verify release. Stop if it bottoms out or rubs the sensor housing.|Check gyro heading, camera object position and ultrasonic distance before running the unloaded tests below.',
         'The direct crank can back-drive with power off. Keep a support under the carriage when setting up or unplugging the motor. Keep fingers clear of the jaws and linkage.',status='Final assembly')
    # Join the two supported mast sides and moving frame on the table before docking.
    steps['combine'][0],steps['combine'][1] = steps['combine'][1],steps['combine'][0]
    return steps
