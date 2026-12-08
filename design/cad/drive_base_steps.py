"""Assembly sequence and callouts for the instructional drawings."""


def make_steps():
    steps = []

    def step(title, instruction, ids, focus=None, direction=None, marks=(), view=None):
        steps.append(dict(title=title, instruction=instruction, ids=ids,
                          focus=focus or ids, direction=direction, marks=marks, view=view))

    for side, s, name in [('L',1,'left'), ('R',-1,'right')]:
        view = (21, 77*s)
        outward = [0,s,0]
        inward = [0,-s,0]
        rail = f'RAIL-{side}'
        step(f'Start the {name} lower rail',
             'Lay one 15-hole beam on its edge so you can see through the holes. Keep the marked rear end toward the caster. Count holes from that end. Hole 15 is at the front.',
             [rail], marks=[(x,44*s,28,str(i)) for i,x in enumerate(range(-96,17,8),1)], view=view)
        for x, hole in [(-88,2),(-48,7)]:
            tower=f'TOWER-{side}-{x}'
            corner=f'CORNER-{side}-{x}'
            step(f'Fit the {name} {"rear" if x==-88 else "front"} upright',
                 f'Put a 9-hole beam outside the rail, with its bottom hole lined up with rail hole {hole}. Put a 3 × 5 bent beam outside the upright. Its corner shares the same hole, its five-hole leg points forward, and its short leg points up. Push a black 2L pin from outside through the top hole of the short leg into hole 3 of the upright, counting up from its bottom. '
                 + ('Leave the two lower caster holes open.' if x==-88 else 'Hold the corner in position for the next step.'),
                 [tower,corner,f'CORNER-PIN-{side}-{x}'],[rail,tower,corner],
                 inward,[(x,60*s,44,'↑ 3'),(x,60*s,28,f'#{hole}')],view)
            if x==-48:
                step(f'Lock the {name} front corner',
                     'At hole 7 insert a blue 3L pin from outside. Its short section sits in the rail and its long section spans the upright and brace. At hole 8 put a full bush in the gap between rail and brace. Thread a gray 5L cross axle through the brace, bush and rail. Fit another full bush at each end.',
                     [f'BASE-PIN-{side}-{x}-{x}',f'FRONT-CORNER-AXLE-{side}',f'FRONT-CORNER-SPACER-{side}',f'FRONT-CORNER-STOP-{side}-36',f'FRONT-CORNER-STOP-{side}-68'], [rail,tower,corner],
                     inward,[(xx,60*s,28,f'#{h}') for xx,h in [(x,7),(x+8,8)]],view)
        upper=f'BRICK-RAIL-{side}'
        step(f'Attach the {name} upper rail',
             'Place a 15-hole beam on the inside of the two uprights. Count from the rear end of this upper beam. Align its holes 9 and 14 with hole 7 of the rear and front upright respectively. Press two black 2L pins in from outside. The upper beam extends farther back than the lower beam.',
             [upper,f'TOP-PIN-{side}--88',f'TOP-PIN-{side}--48'],
             [upper,f'TOWER-{side}--88',f'TOWER-{side}--48',rail],inward,
             [(-88,52*s,76,'#9'),(-48,52*s,76,'#14')],view)
        step(f'Attach the {name} drive motor',
             'Line up the two round holes in the motor’s lower rear flange with lower rail holes 12 and 14. The round wheel output faces out and sits ahead of the rail. Push two black 2L pins from the outside through the rail and into the motor flange. Check that the flange sits flush against the rail.',
             [f'DRIVE-{side}',f'DRIVE-PIN-{side}--8',f'DRIVE-PIN-{side}-8'],[rail],inward,
             [(-8,44*s,28,'#12'),(8,44*s,28,'#14')],view)

    step('Prepare the rear ball caster',
         'Seat the steel ball in the caster socket. The ball faces down and the two round mounting holes face sideways. Set the caster between the rail assemblies with its holes aligned with lower rail holes 2 and 4.',
         ['CASTER-SOCKET','CASTER-BALL'],direction=[0,0,1],view=(12,-67))
    for x, number in [(-88,2),(-72,4)]:
        tags=lambda y:[f'CASTER-{x}-{s}-{y}' for s in ('L','R')]
        axis=f'CASTER-CENTER-{x}'
        step(f'Build rear cross shaft {number}',
             f'Use one 8L axle through the caster hole that lines up with lower rail hole {number}. From the socket outward on each side, slide on a full bush, a half bush, a full bush, then a red 2L axle joiner. Match the stacks on both sides and push the center axle fully into both joiners.',
             [axis,*tags(8),*tags(14),*tags(20),*tags(32)],['CASTER-SOCKET'],
             marks=[(x,y,28,n) for y,n in [(8,'1'),(14,'2'),(20,'3'),(32,'4')]],view=(33,-18))
        for side,s,name in [('L',1,'left'),('R',-1,'right')]:
            ids=[f'CASTER-{x}-{side}-OUTER',f'CASTER-{x}-{side}-68']
            if x==-72:ids+=[f'CASTER-{x}-{side}-52']
            step(f'Lock shaft {number} at the {name} rail',
                 ('Insert a 5L axle from outside through the bent brace, upright and lower rail.' if x==-88 else
                  'Put a full bush between the brace and lower rail, in the gap beside the upright. Insert a 5L axle from outside through the brace, this bush and the rail.')
                 + f' Use lower rail hole {number}. Push the axle into the red joiner until it stops, then slide a full bush onto the exposed end against the brace.',
                 ids,[f'RAIL-{side}',f'CORNER-{side}--88',f'CASTER-{x}-{side}-32'],
                 [0,-s,0],[(x,60*s,28,f'#{number}')],(25,57*s))
    step('Fit the EV3 brick and four spacers',
         'Use the flat-bottom EV3 configuration shown. Hold the EV3 between the upper rails with the display and buttons facing up. At upper-rail holes 4 and 12 on both sides, slide a thin triangle into the 4 mm gap. The middle hole of its five-hole edge lies on the pin axis. Keep that edge horizontal and the triangular point up. Align the EV3 side holes with these four stacks.',
         ['EV3',*[f'BRICK-SHIM-{s}-{x}' for s in ('L','R') for x in (-128,-64)]],
         ['BRICK-RAIL-L','BRICK-RAIL-R'],[0,0,-1],
         [(-128,-44,76,'#4'),(-64,-44,76,'#12')],(33,-63))
    for side,s,name in [('L',1,'left'),('R',-1,'right')]:
        step(f'Lock the EV3 on the {name}',
             'Press two blue 3L pins into holes 4 and 12 from outside, short end first. The short section seats in the EV3. The long section crosses the thin spacer and rail, with about 4 mm left visible outside the rail. Check that the spacer sits flat and the EV3 does not rock.',
             [f'BRICK-PIN-{side}-{x}' for x in (-128,-64)],
             ['EV3',f'BRICK-RAIL-{side}',*[f'BRICK-SHIM-{side}-{x}' for x in (-128,-64)]],
             [0,-s,0],[(-128,44*s,76,'#4'),(-64,44*s,76,'#12')],(33,65*s))
    for side,s,name in [('L',1,'left'),('R',-1,'right')]:
        step(f'Build the {name} wheel',
             'Stretch a 56 mm tire over its rim. Seat both rubber beads evenly in the rim grooves. Push a 9L cross axle into the motor’s cross-shaped output and slide the wheel onto the exposed axle. The wheel must clear the motor housing. Push a full bush onto the axle from outside to retain it. Leave just enough freedom for the wheel to turn without rubbing.',
             [f'TIRE-{side}',f'HUB-{side}',f'DRIVE-AXLE-{side}',f'WHEEL-BUSH-{side}'],
             [f'DRIVE-{side}'],[0,-s,0],[(64,64*s,28,'W')],(27,55*s))
    return steps
