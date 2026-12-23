"""Furniture for the last expansion. Local GLB metres, +Z faces the yard."""
def build(box,section):
    # Steel lumber racks with contrasting stacks, sticker spacers and offcuts.
    for cx in (-5.85, 5.85):
        for x in (cx-2.1, cx+2.1):
            box('steel',x-.065,x+.065,.20,2.96,-4.79,-4.05,.006)
            box('flame',x-.065,x+.065,.26,.54,-4.05,-4.02,0)
        for j,h in enumerate((.33,1.18,2.03,2.88)):
            box('steel',cx-2.035,cx+2.035,h,h+.085,-4.78,-3.98,.005)
            if j==3:
                continue
            for i in range(4-j):
                y=h+.085+i*.154
                dx=.075*((j+i)%3)
                box(('oak','cider','pine','beam')[(j+i)%4],cx-1.94+dx,cx+1.79-dx,y,y+.154,-4.72,-4.065+.038*(i%2),0)
    # A cabinet run and a wall-mounted sample library under the clerestory.
    box('zinc',-2.95,2.95,.2,1.03,-4.815,-4.08,.01)
    box('oak',-3,3,1.03,1.12,-4.82,-4,.012)
    for i in range(8):
        x=-2.56+i*.73
        box('slate',x-.35,x+.35,.27,.99,-4.08,-4.05,0)
        box('gold',x-.12,x+.12,.87,.904,-4.05,-4,0)
    box('dark',-2.95,2.95,1.12,2.72,-4.81,-4.71,.012)
    for i in range(17):
        x=(i-8)*.33
        box(('oak','pine','cider','beam','ivory')[i%5],x-.139,x+.139,1.31,2.49-.08*(i%3),-4.71,-4.65,0)
    # Low, stepped planting bands; the central four-metre gate stays free.
    for x in (-5.7,5.7):
        box('steel',x-1.98,x+1.98,.0575,.17,5.64,6.20,.012)
        box('cider',x-2,x+2,.17,.55,5.58,6.25,.016)
        box('dark',x-2,x+2,.55,.615,5.58,6.25,.007)
        for j in range(10):
            p=x+(j-4.5)*.381
            h=.86+.135*((j*7)%5)
            # Angular leaves on separate planes, tips arc away from centre.
            h=min(h,1.37)
            for k,(z,Z) in enumerate(((5.655,5.79),(5.8,5.99),(6,6.16))):
                dx=(k-1)*.056
                y=h+.065*(k==1)-.077*(k==2)
                section(('moss','slate','zinc')[(j+k)%3],z,Z,
                        [(p-.085,.615),(p+.085,.615),(p+.18+dx*.15,(y+.615)/2),
                         (p+dx,y),(p-.18+dx*.15,(y+.615)/2)],0)
