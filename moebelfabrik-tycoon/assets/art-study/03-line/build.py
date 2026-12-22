from pathlib import Path
exec((Path(__file__).parent.parent/'03-line'/'factory.py').read_text(encoding='utf-8-sig'))

exec((root.parent/'03-line'/'motion.py').read_text(encoding='utf-8-sig'))
def parts(name,x,y,z,smooth):
    a=module(name,x,y,z)
    a('Panel' if smooth else 'Steel',0,0,.012,.535,.44,.024)
    a('Oak',-.055,0,.0365,.4,.4,.025)
    for i in range(4):
        a('OakDark',.174+.037*(i%2),0,.0415+.035*(i//2),.035,.425,.035)
        a('Oak',-.19+.076*i,0,.059,.06,.29,.02)

def output(i,n,x,y,z):
    if i<2:parts(n,x,y,z,i==1)
    if i in (2,3):stool(n,x,y,z,i==3)
    if i==4:parcel(n,x,y,z)

poses={}
def station(i,level,x,y):
    n=['Cut','Sand','Join','Coat','Wrap'][i]+str(level)
    a=module(n,x,y,0)
    for s in [-1,1]:
        for t in [-1,1]:
            a('Steel',s*.73,t*.36,.405,.1,.1,.81)
            a('Nickel',s*.73,t*.414,.71,.026,.008,.026,.002,1)
        a('Steel',0,s*.36,.72,1.36,.096,.14)
    a('Oak' if not level else 'Panel',0,0,.855,1.68,.94,.09,.009)
    a('Brand',0,-.478,.846,1.64,.016,.045)
    a('Panel',0,0,.19,1.36,.8,.046)
    if i==0:pack(n+'Supply',0,0,.213)
    if i==2:
        for j in range(3):
            a('Brand',-.45+j*.45,0,.275,.4,.42,.124)
            for t in range(6):a('Nickel',-.57+j*.45+.046*t,0,.35,.035,.035,.026,.002,2)
    if i==3:
        for j in range(3):
            a('Panel',-.4+j*.4,0,.353,.27,.27,.28,.005,2)
            a('Finish',-.4+j*.4,0,.506,.28,.28,.026,.005,2)
    if i==4:
        for j in range(4):a('Carton',0,0,.226+j*.026,1.08,.67,.026)
    if i<2:a('Oak',0,-.12,.925,.64,.36,.05)
    elif i<4:stool(n+'Work',x,y-.12,.90)
    else:parcel(n+'Work',x,y-.12,.9)
    # Three output trays in the operator's reach from the aisle
    for s in [-1,1]:
        for t in [-1,1]:a('Steel',1.81+s*.85,t*.251,.34,.06,.06,.68)
    a('Steel',1.81,0,.65,1.81,.09,.06)
    for j in range(3):
        dx=1.19+j*.62
        a('Panel',dx,0,.71,.62,.58,.06)
        a('Brand',dx,-.297,.71,.54,.014,.026)
        output(i,n+'Slot'+str(j),x+dx,y,.74)
    z=[.95,.95,1.35,1.35,1.412][i]
    if level>=2:
        for s in [-1,1]:
            a('Steel',s*.735,0,1.39,.133,.82,.98)
            a('Panel',s*.812,0,1.39,.021,.78,.93)
        a('Steel',0,0,1.97,1.602,.82,.18,.016)
        a('Brand',0,-.422,1.97,1.56,.024,.13)
        a('Panel',0,.385,1.39,1.337,.05,.98)
        a('Glass',0,-.389,1.39,1.337,.024,.98)
        a('Safety',0,-.406,.946,1.33,.01,.065)
        for j,k in enumerate(['Run','Wait','Stop']):
            a(k,.735,-.424,1.49+.12*j,.072,.028,.072,.004,1)
        for j in range(4):a('Seal',-.59+j*.083,-.44,1.97,.048,.012,.076)
        services(n,i,x,y,z)
    elif level==1:
        a('Steel',0,.32,1.149,.14,.123,.498)
        a('Brand',0,.069,1.435,.169,.63,.074)
        a('Nickel',0,-.12,1.248,.064,.064,.30,.004,2)
    tool=module(n+'Tool',x,y-.12,z)
    if i==0:
        if level:
            if level==1:tool('Nickel',0,0,.074,.148,.018,.148,.002,1)
            tool('Steel',0,0,.121,.19,.09,.054)
        else:
            tool('Nickel',0,0,.052,.49,.012,.104)
            tool('Steel',0,-.01,.12,.49,.032,.032)
    if i==1:
        tool('Seal',0,0,.023,.24,.14,.046)
        tool('Brand',0,0,.097,.18,.12,.102)
    if i==2:
        tool('Nickel',0,0,.043,.018,.018,.086,.002,2)
        tool('Steel',0,0,.117,.088,.088,.062,.003,2)
    if i==3:
        if level<2:tool('Finish',0,0,.029,.21,.058,.058,.002,0)
        tool('Nickel',0,0,.103,.018,.018,.09)
    if i==4:
        if level==2:tool('Motor',0,0,.135,.04,.021,.026)
        if level<2:tool('Tape',0,0,.074,.148,.068,.148,.003,1)
    if not level:
        top=[.136,.148,.148,.148,.148][i]
        tool('Steel',0,-.09,top+.025,.05,.24,.05)
        tool('Brand',0,-.29,top+.025,.045,.16,.045,.004,1)
        # Grip samples as Blender empties, attached to the same travel as the tool
        shift=[.068,.068,0,.068,.068][i]
        for j,t in enumerate([-1,0,1]):
            point=(x+t*shift,y-.41,z+top+.025+(.08*abs(t) if i==2 else 0))
            b.ops.object.empty_add(type='PLAIN_AXES',location=point)
            marker=b.context.object
            marker.name=n+'Grip'+str(j)
            marker.empty_display_size=.06
            poses[marker.name]=point
            assert math.dist(point,(x,y-.74,1.34))<.61
        assert shift+[.245,.12,.009,.105,.074][i] <= [.32,.32,.2,.2,.23][i]
for i in range(5):
    station(i,0,i*4.05,0)
    station(i,2,i*4.05,4)
station(0,1,0,8)
ground=module('Floor',8.9,3.8,0)
ground('Concrete',0,0,-.072,22,11,.144)
views=[('Line',(13,-23,18),(9,2,.81),23),
       ('Manual',(2,-6,3),(.89,0,.77),4.45),
       ('Power',(2,2,3),(.89,8,.77),4.45),
       ('Industry',(2,-2,3),(.89,4,1.27),5.58)]
finish('Line',views,dict(grips=poses,slots=33))


