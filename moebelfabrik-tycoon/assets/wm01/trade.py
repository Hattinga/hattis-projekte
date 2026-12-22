"""WM-01 trade lots. Metres, street to the south. No lettering baked in."""


def trade(box, post, kind):
    if kind not in ("Market", "Dealer"):
        raise ValueError(kind)
    timber = kind == "Market"
    steel, seal, zinc = "374853", "202D38", "91A1A7"
    white, wall, glass = "F8F3DE", "DAE1DD", "56849A"
    oak, grain, yellow = "E3B372", "AB6F41", "FFC132"
    accent = "E36124" if timber else "077E82"
    green, foliage = "56864B", "8FB956"
    hall, shop, yard = kind+"Hall", kind+"Shop", kind+"Yard"
    sign = 1 if timber else -1
    depot = -12*sign
    shop_x = 25*sign
    bays = [(depot+i, 0) for i in (-15, -5, 5, 15)]

    def icon(g, x, y, z, scale):
        # Stacked lumber with two straps, or the silhouette of a lounge chair.
        def part(dx, dz, w, h):
            box(g, white, x+dx*scale, y, z+dz*scale, w*scale, .12, h*scale)
        if timber:
            for dz in (-.62, 0, .62):
                part(0, dz, 2.8, .44)
            for dx in (-.82, .82):
                box(g, steel, x+dx*scale, y-.08, z, .16*scale, .08, 1.8*scale)
        else:
            part(0, .47, 1.95, .96)
            part(0, -.33, 2.68, .47)
            for side in (-1, 1):
                part(side*1.17, .18, .34, .54)
                part(side*.91, -.75, .24, .37)

    # High bay warehouse with clerestories, roof monitors and edge flashing.
    h = 11 if timber else 8.6
    box(hall, wall, depot, 24, h/2, 44, 30, h)
    box(hall, steel, depot, 24, h+.16, 44.8, 30.8, .32)
    box(hall, zinc, depot, 24, h+.36, 44, 30, .08)
    for i in range(-2, 3):
        x = depot+i*10
        box(hall, steel, x, 8.82, h*.5, .45, .4, h)
        if abs(i) < 2:
            for y in (17, 30):
                box(hall, steel, x, y, h+.66, 4.2, 9.2, .54)
                box(hall, "A5DAE0", x, y, h+.97, 3.8, 8.8, .14)
                for dy in (-2.2, 0, 2.2):
                    box(hall, zinc, x, y+dy, h+1.05, 4.1, .14, .09)
    for side in (-1, 1):
        for i in range(7):
            box(hall, steel, depot+side*22, 9.4+4.85*i, h/2, .36, .34, h)
        box(hall, glass, depot+side*22, 24, h-2.2, .14, 29, 1.6)
    box(hall, accent, depot, 8.51, h-.56, 44.3, .64, 1.12)
    box(hall, steel, depot, 6.7, 5.74, 44.3, 5, .27)
    box(hall, accent, depot, 4.22, 5.8, 44.4, .18, .41)

    for x, _ in bays:
        box(hall, glass, x, 8.91, h-2, 8.7, .2, 1.22)
        box(hall, steel, x, 8.78, h-2, .18, .1, 1.23)
        box(hall, seal, x, 8.66, 2.58, 5.66, .72, 5.16)
        box(hall, zinc, x, 8.29, 2.48, 5.04, .1, 4.94)
        for i in range(1, 8):
            box(hall, steel, x, 8.22, .61*i, 5.05, .06, .04)
        for dx in (-1.62, 0, 1.62):
            box(hall, seal, x+dx, 8.16, 2.14, 1.42, .1, .42)
            box(hall, glass, x+dx, 8.096, 2.14, 1.27, .05, .32)
        box(hall, white, x, 6.2, 5.55, 2, .35, .14)
        for side in (-1, 1):
            post(yard, yellow, x+side*3.23, 7.3, .55, .16, 1.1)
            post(yard, seal, x+side*3.23, 7.3, .84, .17, .18)
            box(yard, yellow, x+side*3.15, 0, .012, .15, 12, .024)
            box(yard, seal, x+side*1.55, 5.85, .09, 1.65, .34, .18)
            box(yard, yellow, x+side*1.55, 5.85, .195, .93, .26, .032)
            box(yard, white, x+side*.48, -7, .012, 1.45, .24, .024, -.74*side)

    # Recessed showroom glazing, timber brise-soleil and an oversailing roof.
    sh = 7.4 if timber else 11.6
    box(shop, steel, shop_x, 20, sh/2, 29, 32, sh)
    box(shop, glass, shop_x, 3.88, sh*.41, 28.7, .26, sh*.79)
    for i in range(-6, 7):
        box(shop, seal, shop_x+2.36*i, 3.68, sh*.41, .15, .29, sh*.82)
    for z in (.22, 2.95, sh*.8):
        box(shop, zinc, shop_x, 3.6, z, 28.8, .2, .16)
    box(shop, accent, shop_x, 3.54, sh*.91, 29, .96, sh*.18)
    box(shop, white, shop_x, 19, sh+.21, 30.5, 35, .42)
    for i in range(11):
        x = shop_x+sign*(6+i*.8)
        box(shop, grain if timber else oak, x, 3.19, sh*.4, .32, .94, sh*.8)
    for side in (-1, 1):
        box(shop, seal, shop_x+side*.93, 3.39, 1.45, 1.83, .34, 2.9)
        box(shop, glass, shop_x+side*.93, 3.19, 1.45, 1.61, .09, 2.56)
        box(shop, white, shop_x+side*.18, 3.1, 1.18, .06, .15, .82)
        post(shop, steel, shop_x+side*3.4, .15, 1.73, .14, 3.46)
    box(shop, accent, shop_x, 1.9, 3.58, 8.4, 4.68, .4)
    box(shop, accent, shop_x, 2.25, sh-1, 7.2, .62, 5.2)
    icon(shop, shop_x, 1.89, sh-1, 1.88)
    if not timber:
        for i in range(9):
            box(shop, glass, shop_x-14.56, 6+i*3.5, 4.6, .18, 3.2, 8.6)
        # Two rooftop air handling units.
        for x in (shop_x-6, shop_x+6):
            box(shop, zinc, x, 25, sh+1.25, 6, 4, 1.66)
            for dx in (-1.42, 1.42):
                post(shop, seal, x+dx, 25, sh+2.11, 1.15, .12, 12)
                post(shop, zinc, x+dx, 25, sh+2.22, .32, .16)
    else:
        # Banded timber bundles in the open side store.
        box(yard, steel, 42, -10, 5.5, 10.6, 25, .35)
        box(yard, accent, 42, -10, 5.73, 10.7, 25.1, .2)
        for i in range(5):
            for x in (37.5, 46.5):
                box(yard, steel, x, -22+i*6, 2.7, .32, .32, 5.4)
        for i in range(4):
            y = -19+i*6
            for j in range((3, 2, 3, 1)[i]):
                z = j*1.3
                for dx in (-2.6, 2.6):
                    box(yard, grain, 42+dx, y, z+.1, .22, 3.4, .2)
                for k in range(5):
                    box(yard, oak if k%2 else "D39C5E", 42, y, z+.31+.22*k, 7, 3.3, .21)
                for dx in (-2, 2):
                    box(yard, steel, 42+dx, y, z+.75, .1, 3.34, 1.11)

    # Independent visitor parking and planted islands outside the manoeuvring area.
    for i in range(9):
        box(yard, white, sign*(12+i*3), -37, .011, .1, 6, .022)
    for i in range(8):
        box(yard, steel, sign*(13.5+i*3), -39.6, .08, 1.86, .24, .16)
    for x, y in ((-42*sign, -31), (-42*sign, -6), (43*sign, -34)):
        box(yard, zinc, x, y, .21, 5, 13, .42)
        box(yard, green, x, y, .43, 4.65, 12.65, .16)
        for dy in (-4, 4):
            post(yard, grain, x, y+dy, 2, .27, 3.2)
            post(yard, green, x, y+dy, 4.24, 2.44, 2.7, 8)
            post(yard, foliage, x, y+dy, 6.01, 1.84, 1.62, 8)
        post(yard, steel, x, y, 4.6, .17, 9.2)
        box(yard, steel, x, y, 9.24, 3.5, .8, .27)
        for dx in (-1.29, 1.29):
            box(yard, white, x+dx, y, 9.05, .87, .73, .14)
    for side in (-1, 1):
        box(yard, white, side*5.82, -39, .012, .16, 12, .024)
    pylon = -10*sign
    post(yard, steel, pylon, -40, 4.1, .38, 8.2)
    box(yard, accent, pylon, -40, 8.7, 6, .89, 4.55)
    icon(yard, pylon, -40.5, 8.7, 1.65)
    icon(yard, pylon, -39.5, 8.7, 1.65)
    return bays
