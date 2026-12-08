"""Parametric NXTCam-v5 reference mesh, in its mounting frame.

Photo reference: https://mindsensors.com/pdfs/NXTCam5-User-Guide.pdf p. 1.
The photo is not a dimensioned drawing. All dimensions here are nominal.
The four through-bores are modeled as open holes, not printed dots.
"""
from math import cos,sin,pi
from ldraw_geometry import LIB

def make_camera():
    path=LIB/'parts'/'mindsensors-nxtcam-v5.dat'
    lines=['0 Mindsensors NXTCam-v5 - external device, approximate fit model',
           '0 Name: mindsensors-nxtcam-v5.dat','0 Author: EV3 G1 project',
           '0 !LICENSE CC BY 4.0 for original reference geometry',
           '0 // Based on NXTCam5 User Guide p.1. Verify real housing, holes and connector.',
           '0 // Nominal 32 x 8 mm mount pattern, 12 mm thick. Not manufacturer CAD.']
    def face(c,*pts):
        lines.append(f'{len(pts)} {c} '+' '.join(f'{x*2.5:.6g}' for pt in pts for x in pt))
    def prism(c,x1,x2,outline):
        for a,b in zip(outline,outline[1:]+outline[:1]):
            face(c,(x1,*a),(x1,*b),(x2,*b),(x2,*a))
        for i in range(1,len(outline)-1):
            for x in [x1,x2]:face(c,(x,*outline[0]),(x,*outline[i]),(x,*outline[i+1]))
    def box(c,x1,x2,y1,y2,z1,z2):
        prism(c,x1,x2,[(y1,z1),(y2,z1),(y2,z2),(y1,z2)])
    def ring(x,y,z,r,square=False):
        def uv(t):
            a,b=cos(t),sin(t);d=r/max(abs(a),abs(b)) if square else r
            return (x,y+d*a,z+d*b)
        return [uv(i*pi/16) for i in range(32)]
    def join(c,r1,r2):
        for i in range(32):face(c,r1[i-1],r1[i],r2[i],r2[i-1])
    def disc(c,x1,x2,y,z,r):
        a,b=ring(x1,y,z,r),ring(x2,y,z,r)
        join(c,a,b)
        for i in range(32):face(c,(x2,y,z),b[i-1],b[i])
    # Pale shell, dark PCB, rounded shoulders, four mounting ears.
    for x1,x2,c in [(0,10.4,15),(10.4,12,0)]:
        box(c,x1,x2,-12,12,-4,12)
        for y in [-16,16]:
            for z in [0,8]:
                for x in [x1,x2]:join(c,ring(x,y,z,2.55),ring(x,y,z,4,True))
                join(71,ring(x1,y,z,2.55),ring(x2,y,z,2.55))
                join(c,ring(x1,y,z,4,True),ring(x2,y,z,4,True))
        box(c,x1,x2,-16,16,12,24)
        prism(c,x1,x2,[(-16,24),(16,24),(20,29),(20,48),(12,55),(-12,55),(-20,48),(-20,29)])
    box(72,12,15,-6,6,38,50)
    disc(0,15,18,0,44,5.3);disc(72,18,19,0,44,4.2)
    disc(1,19,19.4,0,44,3.4);disc(15,19.4,19.6,1.2,45,0.8)
    box(71,12,13.4,-13,-1,14,30)
    box(0,13.4,13.8,-12,-2,28,30)
    # The modular socket opens upward. Keep its mouth and the SD slot free.
    box(71,12,27,-7,7,-4,4)
    for y in [-7,5.5]:box(71,12,27,y,y+1.5,4,12)
    box(71,25,27,-6,6,4,12);box(0,13,25,-5,5,4,4.2)
    for y in [-4,-2,0,2,4]:box(14,15,21,y,y+.65,4.2,4.6)
    for z in [16,23,31]:box(15,12,12.7,9,11,z,z+1.5)
    for y in [-10,10]:disc(14,12,12.6,y,46,0.9)
    path.write_bytes(('\n'.join(lines)+'\n').encode())
if __name__=='__main__':make_camera()
