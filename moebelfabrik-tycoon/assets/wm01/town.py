"""WM-01 roadside architecture. Local metres, south-facing, flat lot."""
from math import cos, sin, tau
from random import Random


def town(box, post, poly, kind, seed):
    rng = Random(seed)
    group = kind.title()
    ivory, stone, slate, dark = 'FFF2D7', 'B5B4AA', '485767', '273946'
    timber, oak, copper, gold = '714734', 'BA8050', '458C83', 'EEB14A'
    red, tile, blue, glass = 'BE493B', '9D4834', '346F9F', '699CB2'
    hedge, metal = '587D46', 'D5DDD8'
    wall = rng.choice([ivory, 'E5B68F', 'B4CBBB', 'F3D28C', 'CED8DD'])
    accent = rng.choice([copper, red, blue, timber])
    roof = rng.choice([slate, tile, '844039'])

    def b(col, *args):
        box(group, col, *args)

    def p(col, *args):
        post(group, col, *args)

    def loft(col, layers):
        # Equally sized CCW rings viewed from the last layer.
        n = len(layers[0])
        end = (len(layers)-1)*n
        faces = [tuple(reversed(range(n))), tuple(range(end, end+n))]
        for i in range(0, end, n):
            for j in range(n):
                a, c = i+j, i+(j+1)%n
                faces.append((a, c, c+n, a+n))
        poly(group, col, [v for ring in layers for v in ring], faces)

    def prism(col, y, depth, shape):
        loft(col, [[(x, yy, z) for x,z in shape] for yy in (y+depth/2,y-depth/2)])

    def roundwork(col, x, y, profile, n=16):
        loft(col, [[(x+r*cos(tau*i/n), y+r*sin(tau*i/n), z)
                    for i in range(n)] for z,r in profile])

    def gable(x, y, w, d, z, rise, paint, top):
        a = w/2
        prism(paint, y, d, [(x-a,z-.01),(x+a,z-.01),(x,z+rise)])
        end = z-rise*.65/a
        for side in (-1,1):
            e = x+side*(a+.65)
            path = [(x,z+rise-.08),(e,end-.08),(e,end+.18),(x,z+rise+.18)]
            prism(top, y, d+1.24, path if side>0 else path[::-1])
            b(dark, e,y,end-.01,.16,d+1.3,.19)
        b(top,x,y,z+rise+.16,.32,d+1.34,.22)

    def pane(x, y, z, w, h):
        b(ivory,x,y,z,w+.22,.15,h+.24)
        b(glass,x,y-.09,z,w,.08,h)
        b(dark,x,y-.14,z,.09,.04,h)
        b(stone,x,y-.1,z-h/2-.12,w+.35,.36,.15)

    if kind in ('home','shop'):
        shop = kind=='shop'
        floors = rng.choice([2,2,3]) if shop else rng.choice([1,2,2])
        w, d = rng.choice([12,14,16]), rng.choice([10,12])
        h = floors*3.1+.4
        b(wall,0,0,h/2,w,d,h)
        b(stone,0,0,.24,w+.14,d+.14,.48)
        b(timber,0,0,h-.23,w+.17,d+.17,.39)
        gable(0,0,w,d,h,3.3, timber if not shop else wall, roof)
        b(stone,w*.24,1,h+1.67,.88,1.02,4.2)
        b(slate,w*.24,1,h+3.81,1.14,1.3,.18)
        for sign in (-1,1):
            b(dark,0,sign*(d/2+.03),h+1.1,1.22,.13,1.34)
            b(oak,0,sign*(d/2+.12),h+1.1,.12,.08,1.35)
        front = -d/2
        b(timber,0,front-.09,1.27,1.8,.26,2.54)
        b(glass,0,front-.24,1.67,1.22,.09,1.25)
        b(stone,0,front-.56,.1,2.38,1.05,.2)
        for level in range(floors):
            z = 1.77+3.1*level
            for s in (-1,1):
                x = s*w*.29
                if level==0 and shop:
                    pane(x, front, 1.55, w*.34, 2.28)
                else:
                    pane(x, front, z, 1.69, 1.58)
                    for t in (-1,1):
                        b(accent,x+t*1.22,front-.08,z,.53,.2,1.77)
                b(dark,x,d/2+.02,z,2,.14,1.62)
                b(glass,x,d/2+.11,z,1.74,.07,1.43)
                for t in (-1,1):
                    b(dark,s*w/2,t*d*.27,z,.16,2,1.62)
                    b(glass,s*(w/2+.1),t*d*.27,z,.07,1.76,1.42)
            if level:
                pane(0,front,z,1.54,1.87)
        if shop:
            for i in range(-6,7):
                x = i*(w-.6)/13
                col = ivory if i%2 else accent
                b(col,x,front-.85,3.07,(w-.6)/13,1.75,.18)
                b(col,x,front-1.68,2.84,(w-.6)/13,.18,.32)
        elif floors>1:
            b(timber,0,front-.74,3.31,w-.8,1.62,.24)
            b(oak,0,front-1.48,4.33,w-.8,.17,.14)
            for j in range(-8,9):
                b(timber,j*(w-1.1)/16,front-1.48,3.85,.17,.14,.95)
            for s in (-1,1):
                b(timber,s*(w/2-.53),front-.77,3.87,.17,1.42,.97)
                b(hedge,s*w*.28,front-1.68,4.25,2.5,.4,.36)
                b(oak,s*w*.28,front-1.68,4,2.62,.48,.29)
        else:
            b(timber,0,front-.86,2.83,3.5,1.81,.26)
            for s in (-1,1):
                b(oak,s*1.5,front-1.51,1.4,.15,.15,2.8)
        for s in (-1,1):
            b(stone,s*6,-8.69,.25,6,1.05,.5)
            b(hedge,s*6,-8.69,.79,5.86,.94,.71)

    elif kind=='factory':
        # Three sawtooth roof monitors or a seam roof with exhaust stacks.
        h = rng.choice([7,9,10])
        b(metal,-3,4,h/2,36,26,h)
        b(slate,-3,4,.54,36.16,26.16,1.08)
        b(accent,-3,4,h-.52,36.34,26.34,.86)
        for j in range(4):
            x = -16.5+9*j
            if seed%2:
                prism(slate,4,26.2,[(x-4.5,h-.05),(x+4.5,h-.05),(x+4.5,h+3)])
                b(glass,x+4.51,4,h+1.69,.1,25.9,2.3)
                b(dark,x+4.45,4,h+3,.27,26.5,.23)
            else:
                b(slate,x,4,h+.14,9,26.57,.29)
                b(glass,x,4,h+.41,3,17,.26)
                for t in range(-2,3):
                    b(metal,x,4+4*t,h+.56,3.08,.12,.14)
            # Loading doors sit west of the projecting office wing.
            gate = -17+8.5*j
            b(dark,gate,-9.12,2.85,6.53,.39,5.7)
            b(stone,gate,-9.34,2.62,5.88,.17,5.24)
            for i in range(4):
                b(slate,gate,-9.44,.95+i,5.9,.05,.09)
                b(glass,gate+1.39*(i-1.5),-9.45,3.45,1.19,.06,.57)
            b(accent,gate,-9.87,5.76,7.1,2.26,.28)
            b(glass,x,17.05,h-2,8.48,.19,1.67)
            for s in (-1,1):
                p(gold,gate+s*3.4,-9.92,.56,.14,1.12,8)
                b(glass,-3+s*18,4+(j-1.5)*6.32,h-2,.22,5.82,1.66)
        b(wall,19,-6,3.3,13,16,6.6)
        b(dark,19,-6,6.64,13.7,16.7,.34)
        for i in range(2):
            for j in range(3):
                pane(15+4*j,-14,1.7+3*i,3.23,1.96)
            for j in range(4):
                b(glass,25.51,-12+4*j,1.7+3*i,.2,3.56,2)
        b(accent,19,-15,3.1,13.2,2.19,.33)
        b(dark,19,-14.29,1.41,2.9,.3,2.82)
        b(glass,19,-14.47,1.5,2.54,.12,2.31)
        for i in range(2):
            x = 18.5+5*i
            if seed%3==0:
                p(stone,x,11,9,1.51,18)
                for j in range(3):
                    p(red,x,11,12+j*2,1.55,1)
                p(dark,x,11,18,1.69,.47)
            else:
                roundwork(metal,x,11,[(0,1.31),(2,2.28),(12,2.28),(13,.57)])
                for z in [2,6,11.93]:
                    p(accent,x,11,z,2.33,.36,16)

    elif kind=='church':
        b(ivory,0,1,4.12,12,14,8.24)
        gable(0,1,12,14,8.24,4.52,ivory,tile)
        b(stone,0,1,.48,12.33,14.22,.96)
        for s in (-1,1):
            for j in range(4):
                y = -4.25+3.5*j
                b(stone,s*6,y,4.4,.36,1.81,4.92)
                b(glass,s*6.2,y,4.4,.12,1.44,4.56)
                b(ivory,s*6.28,y,4.4,.1,.14,4.62)
        b(wall,0,-6,7.79,5,5,15.58)
        for z in (.54,10.3,15.54):
            b(stone,0,-6,z,5.48,5.48,.44)
        b(timber,0,-8.56,1.75,2.81,.21,3.5)
        b(gold,0,-8.68,1.73,.09,.11,3.46)
        for s in (-1,1):
            b(dark,s*2.52,-6,12.9,.12,2.1,3.25)
            for i in range(7):
                b(timber,s*2.65,-6,11.64+i*.41,.24,2.21,.18)
        for col,r,y in [(gold,1.82,-8.56),(ivory,1.6,-8.69)]:
            prism(col,y,.16,[(r*cos(i*tau/20),12.93+r*sin(i*tau/20)) for i in range(20)])
        b(dark,0,-8.8,13.52,.14,.12,1.29)
        b(dark,.44,-8.81,12.93,1,.16,.15)
        roundwork(copper,0,-6,[(15.66,3.55),(17,2.16),(18.42,2.81),
                               (19.69,2.39),(21.05,.68),(24.5,.15)],8)
        p(gold,0,-6,25,.1,1.87)
        b(gold,0,-6,25.38,1.04,.16,.14)

    elif kind=='tower':
        p(stone,0,0,.38,5.38,.76,16)
        roundwork(metal,0,0,[(.72,3.6),(3,2.6),(14,2.6),(18,6),(23,6)])
        p(blue,0,0,20.72,6.06,2.22,16)
        for z in [18,23]:
            p(dark,0,0,z,6.28,.29,16)
        roundwork(copper,0,0,[(23.1,6.19),(25.12,.8)])
        p(dark,0,0,25.36,.83,.5)
        p(red,0,0,25.93,.21,.76)
        b(dark,0,-3,.99,1.52,1.11,1.98)
        for j in range(16):
            a = tau*j/16
            b(ivory,6*cos(a),6*sin(a),20.55,.28,.18,4.82,a)
            b(dark,2.61*cos(a),2.61*sin(a),8.69,.12,.48,1.61,a)
    else:
        raise ValueError(kind)
