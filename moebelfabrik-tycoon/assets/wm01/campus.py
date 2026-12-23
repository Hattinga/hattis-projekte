"""WM-01. AS-06 campus in metres. Call with the map's local-space emitters.
Only the yard slab is external. Remove each Reserve* group for its upgrade.
Roof* is removable as one unit. Paint* is the changeable brand channel.
"""

EXPANSION = {
    'NorthWest': (-23, 29, 32, 20),
    'NorthEast': (20, 29, 32, 20),
    'East': (20, 2, 32, 20),
    'Office': (-10, -24, 12, 10),
    'Market': (-32, -24, 18, 12),
    'Store': (24, -20.5, 26, 13),
}


def campus(box, post):
    panel, steel, glass = 'EBECE4', '263745', '749DAC'
    zinc, blue, wood = '819298', '185ACE', 'BE8452'
    white, amber = 'FCF6DA', 'F3B62F'
    b = box
    # Long elevations, full-height columns and clerestory bands.
    for side in (-1, 1):
        x = -23 + side * 15.88
        b('Hall', panel, x, 2, 1.57, .24, 26, 3.14)
        b('Hall', steel, x, 2, .22, .30, 26, .44)
        b('Hall', steel, x, 2, 3.16, .28, 26, .16)
        b('Glass', glass, x, 2, 4.12, .13, 26, 1.76)
        b('Hall', panel, x, 2, 5.48, .24, 26, .96)
        b('Paint', blue, x, 2, 5.13, .27, 26, .26)
        for i in range(7):
            y = -10.84 + 4.28*i
            b('Hall', steel, x, y, 2.98, .36, .29, 5.96)
            if i < 6:
                b('Hall', steel, x, y+2.14, 4.12, .16, .11, 1.76)
        for y in (-10.45, 14.45):
            post('Hall', zinc, x+side*.31, y, 2.93, .091, 5.76)
            for z in (.5, 3, 5.5):
                b('Hall', steel, x+side*.255, y, z, .32, .23, .105)

    b('Hall', panel, -23, 14.87, 1.66, 31.52, .26, 3.32)
    b('Glass', glass, -23, 14.87, 4.16, 31.52, .15, 1.68)
    b('Hall', panel, -23, 14.87, 5.48, 31.52, .26, .96)
    b('Hall', steel, -23, 14.87, 3.32, 31.52, .32, .15)
    for i in range(9):
        b('Hall', steel, -38.64+3.91*i, 14.87, 2.98, .21, .34, 5.96)
    # Front elevation. Large blue portal, timber screen and blank signboard.
    for l, r in [(-38.76,-14.5),(-9.5,-7.24)]:
        x = (l+r)*.5
        b('Hall', panel, x, -10.87, 2.98, r-l, .26, 5.96)
        b('Hall', steel, x, -10.87, .22, r-l, .32, .44)
    for i in range(18):
        b('Hall', wood, -38.36+i*.31, -11.11, 2.87, .185, .24, 4.86)
    for i in range(4):
        x = -30.4+4.19*i
        b('Hall', steel, x, -11.07, 2.46, 3.82, .17, 2.46)
        for j in (-1, 1):
            b('Glass', glass, x+j*.9, -11.168, 2.46, 1.71, .06, 2.19)
        b('Hall', zinc, x, -11.205, 1.23, 3.97, .41, .105)
    b('Hall', panel, -12, -10.87, 5.305, 5, .26, 1.31)
    b('Paint', blue, -23, -11.06, 5.45, 32, .31, .75)
    b('Sign', panel, -24.4, -11.25, 5.06, 9.2, .19, 1.28)
    for i in range(3):
        b('Paint', blue, -28.35+i*.09, -11.36, 4.81+.25*i, .64, .06, .16)
    for s in (-1, 1):
        x = -12 + s*2.7
        b('Paint', blue, x, -11.28, 2.34, .4, .94, 4.68)
        b('Hall', steel, x, -11.33, .57, .45, .99, 1.14)
        post('Hall', amber, x, -12.21, .58, .139, 1.16)
        post('Hall', steel, x, -12.21, .87, .145, .16)
    b('Hall', steel, -12, -11.55, 4.91, 6.38, 2.41, .52)
    b('Paint', blue, -12, -12.78, 4.94, 6.42, .16, .49)
    b('Hall', white, -12, -12.22, 4.61, 4, .18, .08)

    # Vierendeel trusses spanning the shop, with suspended luminaires.
    for i in range(7):
        y = -10.84+4.28*i
        for z in (5.16, 5.84):
            b('Roof', steel, -23, y, z, 31.6, .24, .2)
        for j in range(15):
            b('Roof', steel, -37+j*2, y, 5.5, .12, .145, .48)
        if i % 2:
            for x in (-34,-27,-20,-13):
                b('Roof', zinc, x, y, 4.98, 3, .46, .16)
                b('Roof', white, x, y, 4.87, 2.85, .36, .08)
    b('Roof', zinc, -23, 2, 6.08, 32.65, 26.72, .24)
    for y in (-11.34,15.34):
        b('Roof', steel, -23, y, 6.12, 32.89, .22, .44)
    for x in (-39.34,-6.66):
        b('Roof', steel, x, 2, 5.99, .28, 26.67, .32)
    for x in (-33,-23,-13):
        for y in (-4.2,5.25):
            b('Roof', steel, x, y, 6.36, 3.4, 7.72, .32)
            b('Roof', glass, x, y, 6.55, 3.08, 7.4, .12)
            for j in (-1,0,1):
                b('Roof', panel, x, y+1.85*j, 6.62, 3.26, .12, .1)
        for dx in (-1.12,1.12):
            post('Roof', steel, x+dx, 12, 6.53, .78, .66, 12)
            post('Roof', zinc, x+dx, 12, 6.92, .91, .16, 12)
            post('Roof', steel, x+dx, 12, 7.01, .66, .05, 12)
            for dy in (-.32,0,.32):
                b('Roof', zinc, x+dx, 12+dy, 7.06, 1.17, .082, .07)

    # Mown expansion reserves. Each pad is removable independently.
    for key, (x,y,w,d) in EXPANSION.items():
        name = 'Reserve'+key
        b(name, '819E55', x,y,.0175,w,d,.035)
        for i in range(1,8,2):
            b(name, '89A65A', x-w*.5+w*(i+.5)/8,y,.032,w/8,d,.024)
        for s in (-1,1):
            for t in (-1,1):
                b(name, white, x+s*(w/2-.65),y+t*(d/2-.13),.055,1.3,.16,.03)
                b(name, white, x+s*(w/2-.13),y+t*(d/2-.76),.055,.16,1.1,.03)

    # Open entrance from x=20 to 28. Perimeter railing and hedge.
    for x,y,w,d in [(0,44.6,99.2,.12),(-49.6,0,.12,89.2),(49.6,0,.12,89.2),
                    (-14.8,-44.6,69.6,.12),(38.8,-44.6,21.6,.12)]:
        horizontal = w>d
        count = round(max(w,d)/5)
        for z in (.37,1.13,1.65):
            b('Fence', steel,x,y,z,w,d,.11)
        for i in range(count+1):
            u = (i/count-.5)*(max(w,d)-.22)
            b('Fence', steel,x+(u if horizontal else 0),y+(0 if horizontal else u),.9,.2,.2,1.8)
    for side in (-1,1):
        x = 24+4.45*side
        b('Entry', steel,x,-44.36,1.36,.9,1.25,2.72)
        b('Paint', blue,x,-44.36,2.84,.90,1.26,.24)
        b('Entry', white,x,-44.986,2.29,.62,.026,.24)
        b('Yard', white,24+3*side,-37,.011,.13,15.9,.022)
        for j in range(5):
            y = -34+17*j
            b('Plant', '688647',side*47.5,y,.13,3.8,16,.26)
            b('Plant', '456C45',side*48.5,y,.62,1.39,15.5,.72)
            b('Plant', '587F44',side*48.5,y,1.11,1.14,15.3,.26)
            post('Yard', steel,side*46.55,y,3.8,.115,7.6)
            b('Yard', steel,side*45.9,y,7.6,1.58,.29,.21)
            b('Yard', white,side*45.52,y,7.45,.76,.25,.12)
    b('Sign', steel, 14.8,-44.32,1.47,6.6,.53,2.94)
    b('Sign', panel, 14.8,-44.61,1.76,6.24,.1,1.98)
    b('Paint', blue, 14.8,-44.63,.52,6.24,.12,.19)
    for i in range(7):
        b('Yard', white, -38+i*3,-38,.01,.095,6,.02)
        if i<6:
            b('Yard', amber, -36.5+i*3,-40.54,.08,1.82,.21,.16)
    b('Yard', white,-29,-41,.011,18,.1,.022)
    for x in (21.5,26.5):
        b('Yard', amber,x,-30.99,.012,.16,1.88,.024)
        b('Yard', amber,x+(1 if x<24 else -1)*.52,-30.13,.012,1.05,.16,.024)

