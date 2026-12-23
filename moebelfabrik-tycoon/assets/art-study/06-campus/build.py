from pathlib import Path
exec((Path(__file__).parent.parent/'03-line'/'factory.py').read_text(encoding='utf-8-sig'))

# All campuses share a 100 x 90 m footprint. Low front walls for sight lines.
line_src=(root.parent/'03-line'/'build.py').read_text(encoding='utf-8-sig')
exec(line_src[line_src.index('def parts'):line_src.index('poses={}')])
poses={}
obstacles=[]
def block(x,y,w,d):
    obstacles.append((x-w/2,y-d/2,x+w/2,y+d/2))
def hall(n,cx,x,y,w,d,entry):
    a=module(n,cx+x,y,0)
    for s in [-1,1]:
        a('Panel',s*(w/2-.12),0,1.05,.24,d,2.1,.03)
        a('Brand',s*(w/2-.12),0,2.2,.24,d,.2)
        block(x+s*(w/2-.12),y,.24,d)
    a('Panel',0,d/2-.13,1.66,w-.48,.26,3.32)
    a('Glass',0,d/2-.13,3.99,w-.48,.22,1.34)
    a('Steel',0,d/2-.13,4.84,w-.48,.36,.36)
    block(x,y+d/2-.13,w-.48,.26)
    for i in range(9):a('Steel',(w-.8)*(i/8-.5),d/2-.38,2.33,.25,.24,4.66)
    for l,r in [(-w/2+.24,entry-2.5),(entry+2.5,w/2-.24)]:
        a('Panel',(l+r)/2,-d/2+.1,.51,r-l,.2,1.02)
        a('Brand',(l+r)/2,-d/2+.1,1.10,r-l,.2,.16)
        block(x+(l+r)/2,y-d/2+.1,r-l,.2)
    for s in [-1,1]:a('Steel',entry+s*2.65,-d/2+.42,2.3,.3,.44,4.6)
    a('Brand',entry,-d/2+.42,4.83,5.6,.44,.46)
def auto(n,cx,x,y,upgrade):
    a=module(n,cx+x,y,0)
    a('Steel',0,0,.62,21,1.25,.25)
    a('Seal',0,0,.78,21,1.17,.07)
    for i in range(11):
        a('Steel',-10+i*2,0,.2475,.18,1,.495)
    for i in range(5):
        h=2.2 if upgrade and i==2 else 1.53
        dx=-6.5+i*3.47
        for s in [-1,1]:
            a('Panel',dx,s*.753,h/2,1.98,.256,h,.035)
            a('Steel',dx,s*.897,h*.52,1.62,.032,h*.57)
            a('Glass',dx,s*.929,h*.52,1.52,.032,h*.50)
        a('Brand',dx,0,h+.12,2.08,1.8,.24,.04)
        if upgrade and i==2:
            for j in [-1,1]:a('Steel',dx+j*.45,0,h+.43,.51,1.25,.38)
    for j in range(2 if upgrade else 1):
        a('Brand',8.69+j*.75,-.826,.60,.52,.402,.48,.015,1)
    for j in range(4 if upgrade else 2):
        a('Oak',-9.2,0,.94+.25*j,1.42,.98,.25,.012)
    block(x,y,21,2.22)
def building(n,cx,x,y,w,d,h):
    a=module(n,cx+x,y,0)
    a('Panel',0,0,h/2,w,d,h,.08)
    a('Steel',0,0,h+.12,w+.54,d+.54,.24)
    a('Brand',0,-d/2-.12,h-.31,w,.24,.62)
    for i in range(5):
        a('Steel',(i-2)*w*.17,-d/2-.074,h*.46,w*.145,.148,h*.54)
        a('Glass',(i-2)*w*.17,-d/2-.163,h*.46,w*.132,.03,h*.48)
    block(x,y,w,d+.4)
for stage,cx in enumerate([-135,0,135]):
    name=['Start','Manual','Industrial'][stage]
    a=module(name+'Land',cx,0,0)
    a('Grass',0,0,-.294,100,90,.32)
    a('Concrete',0,0,-.067,90,84,.134,.02)

    a('Asphalt',24,-43.5,-.067,8,3,.134)
    for s in [-1,1]:
        a('Panel',24+s*3,-37,.007,.13,15.9,.014)
    for j in range(7):
        a('Panel',-38+j*3,-38,.007,.09,6,.014)
    for i in range(3):a('Grass',-43,(-25+i*26),.125,2.8,20,.25)
    hall(name+'Hall',cx,-23,2,32,26,11)
    for row in range(2 if stage==2 else 1):
        for i in range(1 if stage==0 else 5):
            # Compact massing at campus scale, AS-03 dimensions
            x=-36+4.05*i
            y=-6+row*5
            m=module(name+'Station%d%d'%(row,i),cx+x,y,0)
            for s in [-1,1]:
                for t in [-1,1]:
                    m('Steel',s*.73,t*.36,.405,.1,.1,.81)
                    m('Steel',1.81+s*.85,t*.251,.34,.06,.06,.68)
            m('Oak',0,0,.855,1.68,.94,.09)
            m('Brand',0,-.48,.84,1.68,.02,.08)
            m('Panel',1.81,0,.71,1.86,.58,.06)
            m('Steel',0,0,1.02,.45,.12,.24)
            if stage:
                for j in range(3):output(i,name+'Item%d%d%d'%(i,row,j),cx+x+1.19+j*.62,y,.74)
            block(x+.95,y,3.7,1.1)
    if stage:building(name+'Office',cx,-10,-24,12,10,5.5)
    if stage==2:
        for i,y in enumerate([4,9]):auto('StarterAuto'+str(i),cx,-26,y,i==1)
        for j,(x,y) in enumerate([(20,2),(-23,29),(20,29)]):
            hall('Extension'+str(j),cx,x,y,32,20,11)
            for i in range(2):auto('Auto%d%d'%(j,i),cx,x-3,y-4+i*8,False)
        building('Market',cx,-32,-24,18,12,5)
        building('Warehouse',cx,24,-20.5,26,13,7)
        a('Concrete',24,-28.5,.48,6,3,.96)
        a('Steel',24,-27.38,3.21,5,.31,4.5)
        a('Brand',24,-27.4,5.66,5.5,.4,.4)
        block(24,-28.5,6,3)
        for i in range(6):
            a('Steel',-36.5+i*3,-38,.46,1.94,4.7,.92)
            a('Brand',-36.5+i*3,-38.64,1.29,1.86,2.1,.74)
            block(-36.5+i*3,-38,1.94,4.7)
# Axis-aligned swept envelopes, including margin for a turn on pedestrian routes
def clear(path,r):
    for (x,y),(u,v) in zip(path,path[1:]):
        assert x==u or y==v
        for l,b0,h,t in obstacles:
            if max(x,u)+r>l and min(x,u)-r<h and max(y,v)+r>b0 and min(y,v)-r<t:return False
    return True
paths={'Foot':[.48,[(-12,-16),(-12,-8),(-36,-8)]],
       'Pallet':[1.37,[(8,-16),(-12,-16),(-12,1.5),(-35,1.5)]],
       'Truck':[1.53,[(24,-45),(24,-31.58)]]}
for k,(r,path) in paths.items():assert clear(path,r),k
assert not clear([(24,-44),(24,-29)],1.53)
# The 7.88 m body backs straight to the dock. Check full length as well as width.
def truck_sweep(x,rear):
    return not any(x+1.53>l and x-1.53<h and rear>b0 and -45<t for l,b0,h,t in obstacles)
assert truck_sweep(24,-30.05) and not truck_sweep(24,-29.95)
for j,(x,y) in enumerate([(31,2),(-12,29),(31,29)]):
    via= -11 if j==0 else 17
    route=[(8,-16),(0,-16),(0,via),(x,via),(x,y)]
    assert clear(route,1.37),j
    paths['Extension'+str(j)]=[1.37,route]
views=[(name,(cx,-118,128),(cx,0,0),136) for name,cx in zip(['Start','Manual','Industrial'],[-135,0,135])]
views.append(('Upgrades',(113,-11,11),(109,6,1),24))
finish('Campus',views,dict(routes=paths,obstacles=obstacles))


